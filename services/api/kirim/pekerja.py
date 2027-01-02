"""Pekerja antrean webhook keluar dan penyapu perpindahan status karena waktu."""

from __future__ import annotations

import json
import logging
import os
import signal
import threading
import time
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import httpx
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Connection

from kirim.tanda import buat_tanda_webhook, buat_token_mitra
from konfigurasi import ambil_pengaturan

log = logging.getLogger("nourbie.kirim.pekerja")

JEDA_COBA_ULANG_DETIK: tuple[int, ...] = (5, 30, 120, 600)
SEWA_DETIK = 30
BATAS_WAKTU_HTTP_DETIK = 10.0
INTERVAL_SAPU_DETIK = 30.0
INTERVAL_ANTREAN_KOSONG_DETIK = 0.5


def _pastikan_utc(waktu: datetime | None) -> datetime:
    if waktu is None:
        return datetime.now(UTC)
    return waktu.replace(tzinfo=UTC) if waktu.tzinfo is None else waktu.astimezone(UTC)


def tentukan_status_pesanan(status_item: Sequence[str]) -> str | None:
    """Tentukan status pesanan dari daftar status item sesuai tabel prioritas."""
    if "DIMINTA" in status_item:
        return None
    if not status_item:
        return "HANGUS"
    if "DISANGGUPI" in status_item:
        return "DISANGGUPI"
    if "HABIS" in status_item or "HARGA_NAIK" in status_item:
        return "DITOLAK"
    if "TIDAK_DIJAWAB" in status_item:
        return "HANGUS"
    return "DIBATALKAN" if all(s == "DIBATALKAN" for s in status_item) else None


def _cari_rahasia(webhook_secrets: dict[str, str], *kandidat: str | None) -> str | None:
    for kunci in kandidat:
        if not kunci:
            continue
        for variasi in (kunci, kunci.lower(), kunci.upper()):
            if webhook_secrets.get(variasi):
                return webhook_secrets[variasi]
    return None


def _normalisasi_url(url_tujuan: str, base_url: str) -> str:
    if url_tujuan.startswith(("http://", "https://")):
        return url_tujuan
    return f"{base_url.rstrip('/')}/{url_tujuan.lstrip('/')}"


def _set_pengiriman(conn: Connection, baris_id: int, status: str, **kolom: Any) -> None:
    tambahan = ", ".join(f"{k} = :{k}" for k in kolom)
    sql = f"UPDATE pengiriman SET status = :st{', ' + tambahan if tambahan else ''} WHERE id = :id"
    conn.execute(text(sql), {"id": baris_id, "st": status, **kolom})


def _tandai_rujukan(conn: Connection, rujukan_id: Any, status_baru: str) -> None:
    sql = (
        "UPDATE rujukan SET status = :sb, versi = versi + 1 "
        "WHERE id = :rid AND status = 'DISETUJUI'"
    )
    conn.execute(text(sql), {"rid": rujukan_id, "sb": status_baru})


def _tandai_mati(conn: Connection, baris_id: int, jenis: str, rujukan_id: Any, galat: str) -> None:
    _set_pengiriman(conn, baris_id, "MATI", sewa_sampai=None, galat=galat[:120])
    if rujukan_id is not None and jenis == "RUJUKAN_BARU":
        _tandai_rujukan(conn, rujukan_id, "GAGAL_KIRIM")


def _ambil_tujuan_dan_rahasia(
    conn: Connection, baris: dict[str, Any], base_url: str, webhook_secrets: dict[str, str]
) -> tuple[bool, str | None, str | None, str | None]:
    """Kembalikan (abaikan, url, rahasia, galat)."""
    jenis = str(baris["jenis"])
    if baris["pesanan_id"] is not None:
        sql = (
            "SELECT p.url_webhook, p.rahasia_ref, p.kode AS pedagang_kode, "
            "o.status AS objek_status FROM pesanan o "
            "JOIN pedagang p ON p.id = o.pedagang_id WHERE o.id = :pid"
        )
        info = conn.execute(text(sql), {"pid": baris["pesanan_id"]}).mappings().first()
        if info is None or (jenis == "PESANAN_BARU" and info["objek_status"] == "DIBATALKAN"):
            return True, None, None, None
        url = _normalisasi_url(str(info["url_webhook"]), base_url)
        rahasia = _cari_rahasia(
            webhook_secrets, str(info["rahasia_ref"]), str(info["pedagang_kode"]), "PEDAGANG"
        )
        return (
            (False, url, rahasia, None)
            if rahasia
            else (
                False,
                url,
                None,
                "RAHASIA_WEBHOOK_TIDAK_ADA",
            )
        )
    sql = "SELECT status AS objek_status FROM rujukan WHERE id = :rid"
    info = conn.execute(text(sql), {"rid": baris["rujukan_id"]}).mappings().first()
    if info is None or (jenis == "RUJUKAN_BARU" and info["objek_status"] == "DITARIK"):
        return True, None, None, None
    url = _normalisasi_url("/sim/webhook/tpg", base_url)
    rahasia = _cari_rahasia(webhook_secrets, "TPG", "RUJUKAN")
    return (
        (False, url, rahasia, None)
        if rahasia
        else (
            False,
            url,
            None,
            "RAHASIA_WEBHOOK_TIDAK_ADA",
        )
    )


def _bangun_payload_kirim(
    baris: dict[str, Any],
    *,
    base_url: str,
    hmac_secret: str,
    event_id_tautan: str | None = None,
) -> tuple[str, bytes]:
    mentah = baris["payload"]
    isi = json.loads(mentah) if isinstance(mentah, str) else dict(mentah or {})
    event_id_str = str(baris["event_id"])
    isi["event_id"] = event_id_str
    isi.setdefault("jenis", str(baris["jenis"]))
    isi.setdefault("versi", int(baris["versi_objek"]))
    if event_id_tautan is not None:
        isi["tautan"] = f"{base_url.rstrip('/')}/m/{buat_token_mitra(hmac_secret, event_id_tautan)}"
    else:
        isi.pop("tautan", None)
    body_bytes = json.dumps(isi, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return event_id_str, body_bytes


def _kirim_http(
    http_client: httpx.Client,
    url: str,
    rahasia: str,
    event_id_str: str,
    body_bytes: bytes,
    waktu_epoch: int,
) -> tuple[bool, bool, str | None]:
    """Kembalikan (berhasil, langsung_mati, kode_galat)."""
    tanda = buat_tanda_webhook(rahasia, waktu_epoch, event_id_str, body_bytes)
    headers = {
        "Content-Type": "application/json",
        "X-NB-Waktu": str(waktu_epoch),
        "X-NB-Tanda": tanda,
    }
    try:
        resp = http_client.post(
            url, content=body_bytes, headers=headers, timeout=BATAS_WAKTU_HTTP_DETIK
        )
    except httpx.HTTPError as exc:
        return False, False, type(exc).__name__
    if 200 <= resp.status_code < 300:
        return True, False, None
    langsung_mati = 400 <= resp.status_code < 500 and resp.status_code not in (408, 429)
    return False, langsung_mati, f"HTTP_{resp.status_code}"


def proses_satu_pengiriman(
    conn: Connection,
    *,
    base_url: str,
    hmac_secret: str,
    webhook_secrets: dict[str, str],
    http_client: httpx.Client,
    sekarang: datetime | None = None,
) -> bool:
    """Ambil dan kirim satu item antrean webhook dengan FOR UPDATE SKIP LOCKED."""
    waktu = _pastikan_utc(sekarang)
    sql_ambil = (
        "SELECT id, event_id, jenis, versi_objek, pesanan_id, rujukan_id, "
        "payload, percobaan FROM pengiriman "
        "WHERE (status = 'ANTRE' AND coba_lagi_at <= :now) "
        "OR (status = 'MENGIRIM' AND sewa_sampai IS NOT NULL AND sewa_sampai <= :now) "
        "ORDER BY coba_lagi_at ASC, id ASC LIMIT 1 FOR UPDATE SKIP LOCKED"
    )
    baris_row = conn.execute(text(sql_ambil), {"now": waktu}).mappings().first()
    if baris_row is None:
        return False

    baris = dict(baris_row)
    bid = int(baris["id"])
    jenis = str(baris["jenis"])
    percobaan_baru = int(baris["percobaan"]) + 1
    sewa = waktu + timedelta(seconds=SEWA_DETIK)
    _set_pengiriman(conn, bid, "MENGIRIM", percobaan=percobaan_baru, sewa_sampai=sewa)

    abaikan, url, rahasia, galat_awal = _ambil_tujuan_dan_rahasia(
        conn, baris, base_url, webhook_secrets
    )
    if abaikan:
        _set_pengiriman(conn, bid, "DIABAIKAN", sewa_sampai=None, galat=None)
        conn.commit()
        return True
    if galat_awal or not url or not rahasia:
        _tandai_mati(conn, bid, jenis, baris["rujukan_id"], galat_awal or "KONFIG_KOSONG")
        conn.commit()
        return True
    event_id_tautan: str | None
    if jenis in ("PESANAN_BARU", "RUJUKAN_BARU"):
        event_id_tautan = str(baris["event_id"])
    elif jenis == "ITEM_BATAL" and baris["pesanan_id"] is not None:
        row_awal = conn.execute(
            text(
                "SELECT event_id FROM pengiriman "
                "WHERE pesanan_id = :pid AND jenis = 'PESANAN_BARU' "
                "ORDER BY id DESC LIMIT 1"
            ),
            {"pid": baris["pesanan_id"]},
        ).first()
        event_id_tautan = str(row_awal[0]) if row_awal is not None else None
    else:
        event_id_tautan = None
    conn.commit()

    event_id_str, body_bytes = _bangun_payload_kirim(
        baris,
        base_url=base_url,
        hmac_secret=hmac_secret,
        event_id_tautan=event_id_tautan,
    )
    berhasil, langsung_mati, galat_kirim = _kirim_http(
        http_client, url, rahasia, event_id_str, body_bytes, int(waktu.timestamp())
    )
    if berhasil:
        _set_pengiriman(conn, bid, "TERKIRIM", sewa_sampai=None, galat=None)
        if baris["rujukan_id"] is not None and jenis == "RUJUKAN_BARU":
            _tandai_rujukan(conn, baris["rujukan_id"], "TERKIRIM")
    elif langsung_mati or percobaan_baru > len(JEDA_COBA_ULANG_DETIK):
        _tandai_mati(conn, bid, jenis, baris["rujukan_id"], galat_kirim or "GAGAL_KIRIM")
    else:
        jeda = JEDA_COBA_ULANG_DETIK[percobaan_baru - 1]
        coba_lagi = _pastikan_utc(sekarang) + timedelta(seconds=jeda)
        _set_pengiriman(
            conn,
            bid,
            "ANTRE",
            sewa_sampai=None,
            coba_lagi_at=coba_lagi,
            galat=(galat_kirim or "COBA_ULANG")[:120],
        )
    conn.commit()
    return True


def sapu_kedaluwarsa_sekali(
    conn: Connection, *, zona_waktu: str = "Asia/Jakarta", sekarang: datetime | None = None
) -> dict[str, int]:
    """Jalankan satu sapuan kedaluwarsa snapshot, pesanan, dan sesi."""
    waktu = _pastikan_utc(sekarang)
    tgl = waktu.astimezone(ZoneInfo(zona_waktu)).date()
    sql_snap = (
        "UPDATE snapshot SET status = 'KEDALUWARSA' "
        "WHERE status = 'MENUNGGU' AND kedaluwarsa_at <= :now"
    )
    hasil_snap = conn.execute(text(sql_snap), {"now": waktu})

    sql_kand = (
        "SELECT id, versi FROM pesanan "
        "WHERE status = 'MENUNGGU_PEDAGANG' AND batas_jawab_at <= :now FOR UPDATE SKIP LOCKED"
    )
    pesanan_jawab = 0
    for row in conn.execute(text(sql_kand), {"now": waktu}).mappings().all():
        pid = row["id"]
        conn.execute(
            text(
                "UPDATE pesanan_item SET status = 'TIDAK_DIJAWAB' "
                "WHERE pesanan_id = :pid AND status = 'DIMINTA'"
            ),
            {"pid": pid},
        )
        items = conn.execute(
            text("SELECT status FROM pesanan_item WHERE pesanan_id = :pid"), {"pid": pid}
        ).all()
        status_baru = tentukan_status_pesanan([str(r[0]) for r in items])
        if status_baru is None:
            continue
        upd = conn.execute(
            text(
                "UPDATE pesanan SET status = :sb, versi = versi + 1 "
                "WHERE id = :pid AND versi = :v AND status = 'MENUNGGU_PEDAGANG'"
            ),
            {"pid": pid, "v": row["versi"], "sb": status_baru},
        )
        pesanan_jawab += upd.rowcount or 0

    sql_ambil = (
        "UPDATE pesanan SET status = 'TIDAK_DIAMBIL', versi = versi + 1 "
        "WHERE status IN ('DISANGGUPI', 'SIAP') AND tanggal_ambil < :tgl"
    )
    hasil_ambil = conn.execute(text(sql_ambil), {"tgl": tgl})
    hasil_sesi = conn.execute(text("DELETE FROM sesi WHERE kedaluwarsa_at <= :now"), {"now": waktu})
    conn.commit()
    return {
        "snapshot_kedaluwarsa": hasil_snap.rowcount or 0,
        "pesanan_batas_jawab": pesanan_jawab,
        "pesanan_tidak_diambil": hasil_ambil.rowcount or 0,
        "sesi_dihapus": hasil_sesi.rowcount or 0,
    }


def jalankan_pekerja(
    *, stop_event: threading.Event | None = None, max_iterasi: int | None = None
) -> None:
    """Jalankan loop pekerja pengiriman dan penyapu berkala setiap 30 detik."""
    pengaturan = ambil_pengaturan()
    database_url = pengaturan.database_url
    base_url = pengaturan.base_url
    hmac_secret = pengaturan.hmac_secret
    webhook_secrets = pengaturan.webhook_secrets
    zona_waktu = pengaturan.zona_waktu
    jeda_kosong = float(os.environ.get("PEKERJA_JEDA_DETIK", INTERVAL_ANTREAN_KOSONG_DETIK))
    jeda_sapu = float(os.environ.get("PEKERJA_SAPU_DETIK", INTERVAL_SAPU_DETIK))

    berhenti = stop_event or threading.Event()
    if threading.current_thread() is threading.main_thread() and stop_event is None:
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, lambda _s, _f: berhenti.set())

    engine = create_engine(database_url, pool_pre_ping=True, pool_size=1, max_overflow=1)
    sapu_berikut = 0.0
    iterasi = 0
    with httpx.Client(timeout=BATAS_WAKTU_HTTP_DETIK) as http_client:
        while not berhenti.is_set() and (max_iterasi is None or iterasi < max_iterasi):
            iterasi += 1
            kini_mono = time.monotonic()
            try:
                with engine.connect() as conn:
                    if kini_mono >= sapu_berikut:
                        sapu_kedaluwarsa_sekali(conn, zona_waktu=zona_waktu)
                        sapu_berikut = kini_mono + jeda_sapu
                    diproses = proses_satu_pengiriman(
                        conn,
                        base_url=base_url,
                        hmac_secret=hmac_secret,
                        webhook_secrets=webhook_secrets,
                        http_client=http_client,
                    )
            except Exception:
                log.exception("Galat sementara pada loop pekerja; mencoba ulang.")
                berhenti.wait(timeout=5.0)
                continue
            if not diproses:
                berhenti.wait(timeout=jeda_kosong)
    engine.dispose()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    jalankan_pekerja()
