"""Pembantu transaksi untuk pembuatan dan replay persetujuan HITL."""

from __future__ import annotations

import uuid
from datetime import UTC, date, datetime, time, timedelta
from typing import Any
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import insert, select, update
from sqlalchemy.engine import Connection

from db.tabel import (
    kunci_ditarik,
    pedagang,
    pengiriman,
    persetujuan,
    pesanan,
    pesanan_item,
    rujukan,
    sesi,
    snapshot,
    token_mitra,
)
from galat import GalatApi
from keamanan import hash_sha256_bytes
from kirim.tanda import buat_token_mitra, hash_token_mitra
from rute.hitl_bantu import (
    buat_kode_unik,
    catat_audit,
    muat_hasil_persetujuan_tersimpan,
    pastikan_utc,
    serialisasi_rujukan,
)
from skema.hitl import PersetujuanPesananReq, PersetujuanRujukanReq


def kunci_sesi(conn: Connection, sesi_id: UUID) -> dict[str, Any]:
    """Kunci baris sesi FOR UPDATE untuk mencegah balapan antarpermintaan."""
    baris = (
        conn.execute(
            select(sesi.c.id, sesi.c.mode, sesi.c.bahan_dilarang, sesi.c.kedaluwarsa_at)
            .where(sesi.c.id == sesi_id)
            .with_for_update()
        )
        .mappings()
        .first()
    )
    if baris is None:
        raise GalatApi(401, "SESI_HABIS", "Sesi tidak ditemukan atau sudah berakhir.")
    return dict(baris)


def cek_idempotensi_dan_tarik(
    conn: Connection,
    *,
    sesi_row: dict[str, Any],
    kunci_idempotensi: UUID,
    req: PersetujuanPesananReq | PersetujuanRujukanReq,
    base_url: str,
    hmac_secret: str,
) -> dict[str, Any] | None:
    """Kembalikan hasil tersimpan untuk replay idempoten atau tolak kunci ditarik."""
    pers_row = (
        conn.execute(
            select(persetujuan).where(persetujuan.c.kunci_idempotensi == kunci_idempotensi)
        )
        .mappings()
        .first()
    )
    if pers_row is not None:
        snap_row = (
            conn.execute(
                select(snapshot.c.id, snapshot.c.sesi_id, snapshot.c.jenis).where(
                    snapshot.c.id == pers_row["snapshot_id"]
                )
            )
            .mappings()
            .one()
        )
        if snap_row["sesi_id"] != sesi_row["id"]:
            raise GalatApi(422, "KUNCI_DIPAKAI_ISI_LAIN", "Kunci idempotensi sudah dipakai.")
        if isinstance(req, PersetujuanPesananReq):
            cocok = (
                snap_row["jenis"] == "PESANAN"
                and snap_row["id"] == req.snapshot_id
                and str(pers_row["hash"]) == req.hash
                and str(pers_row["keputusan"]) == req.keputusan
            )
        else:
            cocok = (
                snap_row["jenis"] == "RUJUKAN"
                and str(pers_row["hash"]) == req.hash
                and str(pers_row["keputusan"]) == req.keputusan
                and hash_sha256_bytes(req.isi_teks.encode("utf-8")) == req.hash
            )
        if not cocok:
            raise GalatApi(
                422,
                "KUNCI_DIPAKAI_ISI_LAIN",
                "Kunci idempotensi sudah dipakai untuk isi yang berbeda.",
            )
        return muat_hasil_persetujuan_tersimpan(
            conn, pers_row, str(sesi_row["mode"]), base_url, hmac_secret
        )

    ditarik_row = (
        conn.execute(
            select(kunci_ditarik.c.sesi_id).where(
                kunci_ditarik.c.kunci_idempotensi == kunci_idempotensi
            )
        )
        .mappings()
        .first()
    )
    if ditarik_row is not None:
        if ditarik_row["sesi_id"] != sesi_row["id"]:
            raise GalatApi(422, "KUNCI_DIPAKAI_ISI_LAIN", "Kunci idempotensi sudah dipakai.")
        raise GalatApi(410, "PERSETUJUAN_DITARIK", "Persetujuan sudah ditarik.")
    return None


def buat_pesanan_dari_snapshot(
    conn: Connection,
    *,
    sesi_row: dict[str, Any],
    persetujuan_id: UUID,
    isi_snap: dict[str, Any],
    sekarang: datetime,
    hmac_secret: str,
    zona_waktu: str,
) -> list[dict[str, Any]]:
    """Buat pesanan per (pedagang, tanggal), item, pengiriman, token mitra, dan audit."""
    tz = ZoneInfo(zona_waktu)
    daftar_hasil: list[dict[str, Any]] = []
    tanggal_terakhir: date | None = None

    for kelompok in sorted(
        isi_snap.get("belanja", []),
        key=lambda k: (str(k["tanggal"]), str(k["pedagang"])),
    ):
        ped_kode = str(kelompok["pedagang"])
        ped_row = conn.execute(select(pedagang.c.id).where(pedagang.c.kode == ped_kode)).first()
        if ped_row is None:
            raise GalatApi(422, "ISI_TIDAK_SAH", "Pedagang tidak dikenal.")
        tanggal_ambil = date.fromisoformat(str(kelompok["tanggal"]))
        if tanggal_terakhir is None or tanggal_ambil > tanggal_terakhir:
            tanggal_terakhir = tanggal_ambil
        items = list(kelompok.get("item", []))
        total_rp = sum(int(it["harga_rp"]) * int(it["jumlah"]) for it in items)
        kode = buat_kode_unik(conn, "NB", pesanan)

        pes_row = (
            conn.execute(
                insert(pesanan)
                .values(
                    kode=kode,
                    sesi_id=sesi_row["id"],
                    persetujuan_id=persetujuan_id,
                    pedagang_id=int(ped_row[0]),
                    tanggal_ambil=tanggal_ambil,
                    cara_ambil=str(isi_snap["cara_ambil"]),
                    cara_bayar=str(isi_snap["cara_bayar"]),
                    status="MENUNGGU_PEDAGANG",
                    total_rp=total_rp,
                    batas_jawab_at=sekarang + timedelta(hours=2),
                )
                .returning(pesanan.c.id, pesanan.c.kode, pesanan.c.status)
            )
            .mappings()
            .one()
        )
        pid = pes_row["id"]
        for it in items:
            conn.execute(
                insert(pesanan_item).values(
                    pesanan_id=pid,
                    penawaran_id=int(it["penawaran_id"]),
                    jumlah_kemasan=int(it["jumlah"]),
                    harga_disetujui_rp=int(it["harga_rp"]),
                    status="DIMINTA",
                )
            )
        event_id = uuid.uuid4()
        conn.execute(
            insert(pengiriman).values(
                event_id=event_id,
                jenis="PESANAN_BARU",
                versi_objek=1,
                pesanan_id=pid,
                payload={"jenis": "PESANAN_BARU", "kode": kode, "versi": 1},
            )
        )
        token_raw = buat_token_mitra(hmac_secret, str(event_id))
        exp = datetime.combine(
            tanggal_ambil + timedelta(days=1), time(23, 59, 59), tzinfo=tz
        ).astimezone(UTC)
        conn.execute(
            insert(token_mitra).values(
                token_hash=hash_token_mitra(token_raw),
                peran="PEDAGANG",
                pesanan_id=pid,
                kedaluwarsa_at=exp,
            )
        )
        catat_audit(
            conn,
            sesi_id=sesi_row["id"],
            pelaku="PENGASUH",
            kejadian="SETUJU_PESANAN",
            objek="PESANAN",
            objek_id=str(pid),
        )
        daftar_hasil.append(
            {
                "id": pid,
                "kode": str(pes_row["kode"]),
                "pedagang": ped_kode,
                "status": str(pes_row["status"]),
            }
        )

    if tanggal_terakhir is not None:
        batas_sesi = datetime.combine(
            tanggal_terakhir + timedelta(days=2), time(23, 59, 59), tzinfo=tz
        ).astimezone(UTC)
        sesi_baru = max(pastikan_utc(sesi_row["kedaluwarsa_at"]), batas_sesi)
        conn.execute(
            update(sesi).where(sesi.c.id == sesi_row["id"]).values(kedaluwarsa_at=sesi_baru)
        )
    return daftar_hasil


def buat_rujukan_dari_snapshot(
    conn: Connection,
    *,
    sesi_row: dict[str, Any],
    persetujuan_id: UUID,
    data_rujukan: dict[str, Any],
    sekarang: datetime,
    base_url: str,
    hmac_secret: str,
) -> dict[str, Any]:
    """Buat rujukan, pengiriman tipis, token TPG 7 hari, audit, dan perpanjang sesi."""
    kode = buat_kode_unik(conn, "RJ", rujukan)
    ruj_row = (
        conn.execute(
            insert(rujukan)
            .values(
                kode=kode,
                sesi_id=sesi_row["id"],
                persetujuan_id=persetujuan_id,
                tujuan=str(data_rujukan["tujuan"]),
                status="DISETUJUI",
            )
            .returning(rujukan)
        )
        .mappings()
        .one()
    )
    rid = ruj_row["id"]
    event_id = uuid.uuid4()
    conn.execute(
        insert(pengiriman).values(
            event_id=event_id,
            jenis="RUJUKAN_BARU",
            versi_objek=1,
            rujukan_id=rid,
            payload={"jenis": "RUJUKAN_BARU", "kode": kode, "versi": 1},
        )
    )
    batas = sekarang + timedelta(days=7)
    conn.execute(
        insert(token_mitra).values(
            token_hash=hash_token_mitra(buat_token_mitra(hmac_secret, str(event_id))),
            peran="TPG",
            rujukan_id=rid,
            kedaluwarsa_at=batas,
        )
    )
    catat_audit(
        conn,
        sesi_id=sesi_row["id"],
        pelaku="PENGASUH",
        kejadian="SETUJU_RUJUKAN",
        objek="RUJUKAN",
        objek_id=str(rid),
    )
    sesi_baru = max(pastikan_utc(sesi_row["kedaluwarsa_at"]), batas)
    conn.execute(update(sesi).where(sesi.c.id == sesi_row["id"]).values(kedaluwarsa_at=sesi_baru))
    return serialisasi_rujukan(conn, ruj_row, str(sesi_row["mode"]), base_url, hmac_secret)
