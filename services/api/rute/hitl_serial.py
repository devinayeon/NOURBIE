"""Serialisasi pesanan dan rujukan sesuai kontrak 08-kontrak-api.md."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.engine import Connection

from db.tabel import bahan, pedagang, penawaran, pengiriman, pesanan_item
from kirim.tanda import buat_token_mitra


def _pastikan_utc(waktu: datetime) -> datetime:
    return waktu.replace(tzinfo=UTC) if waktu.tzinfo is None else waktu.astimezone(UTC)


def _buat_tautan_simulasi(
    conn: Connection,
    *,
    jenis_awal: str,
    kolom_fk: Any,
    objek_id: UUID,
    mode_sesi: str,
    base_url: str,
    hmac_secret: str,
) -> str | None:
    if mode_sesi != "DEMO":
        return None
    baris = conn.execute(
        select(pengiriman.c.event_id)
        .where(kolom_fk == objek_id, pengiriman.c.jenis == jenis_awal)
        .order_by(pengiriman.c.id.desc())
        .limit(1)
    ).first()
    if baris is None:
        return None
    return f"{base_url.rstrip('/')}/m/{buat_token_mitra(hmac_secret, str(baris[0]))}"


def serialisasi_pesanan(
    conn: Connection,
    pesanan_row: Any,
    mode_sesi: str,
    base_url: str,
    hmac_secret: str,
) -> dict[str, Any]:
    """Serialisasi satu baris pesanan sesuai bentuk kontrak GET /v1/pesanan."""
    pid = pesanan_row["id"]
    warung = (
        conn.execute(
            select(pedagang.c.nama, pedagang.c.alamat).where(
                pedagang.c.id == pesanan_row["pedagang_id"]
            )
        )
        .mappings()
        .one()
    )
    baris_item = (
        conn.execute(
            select(
                pesanan_item.c.id,
                bahan.c.kode.label("bahan"),
                bahan.c.nama,
                penawaran.c.nama_kemasan.label("kemasan"),
                pesanan_item.c.jumlah_kemasan.label("jumlah"),
                pesanan_item.c.status,
                pesanan_item.c.harga_akhir_rp,
                pesanan_item.c.dilewati_pada,
            )
            .join(penawaran, penawaran.c.id == pesanan_item.c.penawaran_id)
            .join(bahan, bahan.c.id == penawaran.c.bahan_id)
            .where(pesanan_item.c.pesanan_id == pid)
            .order_by(pesanan_item.c.id.asc())
        )
        .mappings()
        .all()
    )
    daftar_item: list[dict[str, Any]] = []
    bayar_rp = 0
    for it in baris_item:
        if it["status"] == "DISANGGUPI" and it["harga_akhir_rp"] is not None:
            bayar_rp += int(it["harga_akhir_rp"]) * int(it["jumlah"])
        daftar_item.append(
            {
                "id": int(it["id"]),
                "bahan": str(it["bahan"]),
                "nama": str(it["nama"]),
                "kemasan": str(it["kemasan"]),
                "jumlah": int(it["jumlah"]),
                "status": str(it["status"]),
                "harga_akhir_rp": (
                    int(it["harga_akhir_rp"]) if it["harga_akhir_rp"] is not None else None
                ),
                "dilewati": it["dilewati_pada"] is not None,
            }
        )
    kirim = conn.execute(
        select(pengiriman.c.status)
        .where(pengiriman.c.pesanan_id == pid)
        .order_by(pengiriman.c.id.desc())
        .limit(1)
    ).first()
    hasil: dict[str, Any] = {
        "id": pid,
        "kode": str(pesanan_row["kode"]),
        "status": str(pesanan_row["status"]),
        "versi": int(pesanan_row["versi"]),
        "warung": {"nama": str(warung["nama"]), "alamat": str(warung["alamat"])},
        "tanggal_ambil": pesanan_row["tanggal_ambil"],
        "batas_jawab_at": _pastikan_utc(pesanan_row["batas_jawab_at"]),
        "total_rp": int(pesanan_row["total_rp"]),
        "bayar_rp": bayar_rp,
        "item": daftar_item,
        "pesan_sampai": True if kirim is None else str(kirim[0]) != "MATI",
    }
    tautan = _buat_tautan_simulasi(
        conn,
        jenis_awal="PESANAN_BARU",
        kolom_fk=pengiriman.c.pesanan_id,
        objek_id=pid,
        mode_sesi=mode_sesi,
        base_url=base_url,
        hmac_secret=hmac_secret,
    )
    if tautan is not None:
        hasil["tautan_simulasi"] = tautan
    return hasil


def serialisasi_rujukan(
    conn: Connection,
    rujukan_row: Any,
    mode_sesi: str,
    base_url: str,
    hmac_secret: str,
) -> dict[str, Any]:
    """Serialisasi satu baris rujukan sesuai bentuk kontrak GET /v1/rujukan."""
    rid = rujukan_row["id"]
    dibuka = rujukan_row["dibuka_at"]
    hasil: dict[str, Any] = {
        "id": rid,
        "kode": str(rujukan_row["kode"]),
        "status": str(rujukan_row["status"]),
        "dibuka_at": _pastikan_utc(dibuka) if dibuka is not None else None,
        "dibuat_at": _pastikan_utc(rujukan_row["dibuat_at"]),
    }
    tautan = _buat_tautan_simulasi(
        conn,
        jenis_awal="RUJUKAN_BARU",
        kolom_fk=pengiriman.c.rujukan_id,
        objek_id=rid,
        mode_sesi=mode_sesi,
        base_url=base_url,
        hmac_secret=hmac_secret,
    )
    if tautan is not None:
        hasil["tautan_simulasi"] = tautan
    return hasil
