"""Utilitas bersama untuk snapshot, persetujuan, pesanan, dan rujukan."""

from __future__ import annotations

import json
import secrets
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import func, insert, select
from sqlalchemy.engine import Connection

from db.tabel import (
    audit,
    bahan,
    pedagang,
    penawaran,
    pesanan,
    resep,
    resep_bahan,
    rujukan,
    snapshot,
    versi_data,
)
from galat import GalatApi
from keamanan import hash_sha256_bytes
from rute.hitl_serial import serialisasi_pesanan, serialisasi_rujukan

__all__ = [
    "ada_pesanan_hidup",
    "ambil_bahan_dari_resep",
    "buat_kode_unik",
    "buat_snapshot_rujukan_valid",
    "catat_audit",
    "format_rp",
    "format_waktu_utc",
    "kumpulkan_kode_resep_hari",
    "muat_hasil_persetujuan_tersimpan",
    "pastikan_utc",
    "serialisasi_pesanan",
    "serialisasi_rujukan",
    "urai_waktu_iso",
    "verifikasi_harga_dan_stok",
]

_ALFABET_KODE = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"
_KUNCI_RUJUKAN_WAJIB = frozenset(
    {
        "versi_skema",
        "versi_aturan",
        "versi_izin",
        "dibekukan_pada",
        "berlaku_sampai",
        "tingkat",
        "tanda_bahaya",
        "edema",
        "gejala",
        "anak",
        "ukuran",
        "alasan",
        "tujuan",
    }
)


def pastikan_utc(waktu: datetime) -> datetime:
    """Normalisasi datetime ke zona waktu UTC."""
    return waktu.replace(tzinfo=UTC) if waktu.tzinfo is None else waktu.astimezone(UTC)


def format_waktu_utc(waktu: datetime) -> str:
    """Format waktu UTC ke string ISO-8601 berakhiran Z tanpa mikrodetik."""
    return pastikan_utc(waktu).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def format_rp(nilai: Any) -> str:
    """Format bilangan bulat rupiah menjadi Rp10.500."""
    return f"Rp{int(nilai):,}".replace(",", ".")


def urai_waktu_iso(nilai: Any) -> datetime | None:
    """Urai string ISO-8601 berzona waktu menjadi datetime UTC."""
    if not isinstance(nilai, str) or not nilai.strip():
        return None
    teks = nilai.strip()
    if teks.endswith("Z"):
        teks = f"{teks[:-1]}+00:00"
    try:
        hasil = datetime.fromisoformat(teks)
    except ValueError:
        return None
    return hasil.astimezone(UTC) if hasil.tzinfo is not None else None


def catat_audit(
    conn: Connection,
    *,
    sesi_id: Any,
    pelaku: str,
    kejadian: str,
    objek: str,
    objek_id: str | None = None,
) -> None:
    """Tulis satu baris jejak audit tanpa data pribadi anak."""
    conn.execute(
        insert(audit).values(
            sesi_id=sesi_id,
            pelaku=pelaku,
            kejadian=kejadian,
            objek=objek,
            objek_id=objek_id,
        )
    )


def buat_kode_unik(conn: Connection, awalan: str, tabel: Any) -> str:
    """Buat kode pendek acak unik seperti NB-7K2M atau RJ-3F9Q."""
    for _ in range(20):
        kandidat = f"{awalan}-{''.join(secrets.choice(_ALFABET_KODE) for _ in range(4))}"
        if conn.execute(select(tabel.c.id).where(tabel.c.kode == kandidat)).first() is None:
            return kandidat
    raise GalatApi(500, "GALAT_SERVER", "Gagal membuat kode unik.")


def verifikasi_harga_dan_stok(
    conn: Connection,
    isi_snapshot: dict[str, Any],
    bahan_dilarang_sesi: list[str] | set[str] | None,
    sekarang: datetime,
) -> tuple[bool, int, list[str]]:
    """Periksa versi harga aktif, stok, kedaluwarsa, dan bahan dilarang."""
    versi_row = conn.execute(
        select(versi_data.c.versi).where(
            versi_data.c.jenis == "HARGA", versi_data.c.aktif.is_(True)
        )
    ).first()
    if versi_row is None:
        return False, 0, ["versi_harga_tidak_aktif"]
    versi_aktif = int(versi_row[0])
    dilarang = {str(x) for x in (bahan_dilarang_sesi or [])}
    selisih_rp, alasan = 0, []
    for kelompok in isi_snapshot.get("belanja", []):
        ped_kode = str(kelompok["pedagang"])
        for it in kelompok.get("item", []):
            b_kode, kemasan = str(it["bahan"]), str(it["kemasan"])
            jumlah, harga_frozen = int(it["jumlah"]), int(it["harga_rp"])
            if b_kode in dilarang:
                alasan.append(f"bahan_dilarang:{b_kode}")
                continue
            baris = (
                conn.execute(
                    select(penawaran.c.harga_rp, penawaran.c.tersedia, penawaran.c.berlaku_sampai)
                    .join(pedagang, pedagang.c.id == penawaran.c.pedagang_id)
                    .join(bahan, bahan.c.id == penawaran.c.bahan_id)
                    .where(
                        pedagang.c.kode == ped_kode,
                        bahan.c.kode == b_kode,
                        penawaran.c.nama_kemasan == kemasan,
                        penawaran.c.versi_harga == versi_aktif,
                    )
                    .limit(1)
                )
                .mappings()
                .first()
            )
            if baris is None:
                alasan.append(f"penawaran_hilang:{ped_kode}:{b_kode}:{kemasan}")
            elif not baris["tersedia"]:
                alasan.append(f"habis:{b_kode}")
            elif pastikan_utc(baris["berlaku_sampai"]) <= pastikan_utc(sekarang):
                alasan.append(f"kedaluwarsa:{b_kode}")
            elif int(baris["harga_rp"]) > harga_frozen:
                selisih_rp += (int(baris["harga_rp"]) - harga_frozen) * jumlah
                alasan.append(f"harga_naik:{b_kode}")
    return len(alasan) == 0, selisih_rp, alasan


def buat_snapshot_rujukan_valid(
    isi_teks: str,
    hash_dikirim: str,
    sekarang: datetime,
) -> tuple[dict[str, Any], datetime]:
    """Validasi hash byte UTF-8 mentah, skema wajib, dan berlaku_sampai rujukan."""
    if hash_sha256_bytes(isi_teks.encode("utf-8")) != hash_dikirim:
        raise GalatApi(409, "HASH_BERBEDA", "Isi rujukan tidak cocok dengan hash.")
    try:
        data = json.loads(isi_teks)
    except json.JSONDecodeError as exc:
        raise GalatApi(422, "ISI_TIDAK_SAH", "Isi rujukan bukan JSON yang sah.") from exc
    if not isinstance(data, dict):
        raise GalatApi(422, "ISI_TIDAK_SAH", "Isi rujukan harus berupa objek JSON.")
    kurang = sorted(_KUNCI_RUJUKAN_WAJIB - set(data.keys()))
    if kurang:
        raise GalatApi(422, "ISI_TIDAK_SAH", "Isi rujukan belum lengkap.", {"kolom_kurang": kurang})
    if (
        isinstance(data["versi_skema"], bool)
        or not isinstance(data["versi_skema"], int)
        or not isinstance(data["tujuan"], str)
        or not data["tujuan"].strip()
        or not isinstance(data["tingkat"], str)
        or not isinstance(data["ukuran"], list)
        or not isinstance(data["alasan"], list)
    ):
        raise GalatApi(422, "ISI_TIDAK_SAH", "Format kolom rujukan tidak sah.")
    dibekukan = urai_waktu_iso(data["dibekukan_pada"])
    berlaku = urai_waktu_iso(data["berlaku_sampai"])
    if dibekukan is None or berlaku is None:
        raise GalatApi(422, "ISI_TIDAK_SAH", "Waktu berlaku rujukan tidak sah.")
    if berlaku <= pastikan_utc(sekarang):
        raise GalatApi(410, "KEDALUWARSA", "Hasil pemeriksaan sudah kedaluwarsa.")
    return data, berlaku


def muat_hasil_persetujuan_tersimpan(
    conn: Connection,
    pers_row: Any,
    mode_sesi: str,
    base_url: str,
    hmac_secret: str,
) -> dict[str, Any]:
    """Muat ulang hasil persetujuan untuk replay idempoten."""
    keputusan = str(pers_row["keputusan"])
    snap = (
        conn.execute(select(snapshot.c.jenis).where(snapshot.c.id == pers_row["snapshot_id"]))
        .mappings()
        .one()
    )
    if keputusan == "TOLAK":
        return (
            {"keputusan": "TOLAK", "pesanan": []}
            if snap["jenis"] == "PESANAN"
            else {"keputusan": "TOLAK"}
        )
    if snap["jenis"] == "PESANAN":
        rows = (
            conn.execute(
                select(
                    pesanan.c.id,
                    pesanan.c.kode,
                    pedagang.c.kode.label("pedagang"),
                    pesanan.c.status,
                )
                .join(pedagang, pedagang.c.id == pesanan.c.pedagang_id)
                .where(pesanan.c.persetujuan_id == pers_row["id"])
                .order_by(pesanan.c.tanggal_ambil.asc(), pedagang.c.kode.asc())
            )
            .mappings()
            .all()
        )
        return {
            "keputusan": "SETUJU",
            "pesanan": [
                {
                    "id": r["id"],
                    "kode": str(r["kode"]),
                    "pedagang": str(r["pedagang"]),
                    "status": str(r["status"]),
                }
                for r in rows
            ],
        }
    ruj_row = (
        conn.execute(select(rujukan).where(rujukan.c.persetujuan_id == pers_row["id"]))
        .mappings()
        .first()
    )
    if ruj_row is None:
        return {"keputusan": "SETUJU"}
    return {
        "keputusan": "SETUJU",
        "rujukan": serialisasi_rujukan(conn, ruj_row, mode_sesi, base_url, hmac_secret),
    }


def kumpulkan_kode_resep_hari(hasil: Any) -> set[str]:
    """Kumpulkan seluruh kode resep dari hasil['hari'] secara aman."""
    if not isinstance(hasil, dict):
        return set()
    hari = hasil.get("hari")
    if not isinstance(hari, list):
        return set()
    kode_resep: set[str] = set()
    for item_hari in hari:
        if not isinstance(item_hari, dict):
            continue
        sajian = item_hari.get("sajian")
        if not isinstance(sajian, list):
            continue
        for item_sajian in sajian:
            if not isinstance(item_sajian, dict):
                continue
            kode = item_sajian.get("resep")
            if isinstance(kode, str) and kode.strip():
                kode_resep.add(kode.strip())
    return kode_resep


def ambil_bahan_dari_resep(conn: Connection, kode_resep: set[str]) -> dict[str, set[str]]:
    """Petakan kode resep ke himpunan kode bahan (lowercase) penyusunnya."""
    if not kode_resep:
        return {}
    rows = conn.execute(
        select(resep.c.kode, bahan.c.kode)
        .select_from(
            resep.join(resep_bahan, resep.c.id == resep_bahan.c.resep_id).join(
                bahan, resep_bahan.c.bahan_id == bahan.c.id
            )
        )
        .where(resep.c.kode.in_(sorted(kode_resep)))
    ).all()
    peta: dict[str, set[str]] = {}
    for r_kode, b_kode in rows:
        peta.setdefault(str(r_kode), set()).add(str(b_kode).lower())
    return peta


def ada_pesanan_hidup(conn: Connection, sesi_id: UUID) -> bool:
    """Cek apakah sesi masih memiliki pesanan berstatus hidup."""
    jumlah = conn.execute(
        select(func.count())
        .select_from(pesanan)
        .where(
            pesanan.c.sesi_id == sesi_id,
            pesanan.c.status.in_(("MENUNGGU_PEDAGANG", "DISANGGUPI", "SIAP")),
        )
    ).scalar_one()
    return int(jumlah) > 0
