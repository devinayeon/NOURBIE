"""Endpoint GET /v1/rujukan dan POST /v1/rujukan/{id}/kirim-ulang."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import insert, select, update
from sqlalchemy.engine import Connection

from db.mesin import ambil_koneksi
from db.tabel import audit, pengiriman, rujukan
from galat import GalatApi
from keamanan import ambil_sesi
from konfigurasi import ambil_pengaturan
from rute.hitl_bantu import serialisasi_rujukan
from skema.galat import respons_galat
from skema.hitl import DaftarRujukanRes, RujukanRes

router = APIRouter(prefix="/v1", tags=["rujukan"])


@router.get(
    "/rujukan",
    response_model=DaftarRujukanRes,
    response_model_exclude_unset=True,
    responses=respons_galat(401),
)
def daftar_rujukan(
    sesi_aktif: dict[str, Any] = Depends(ambil_sesi),  # noqa: B008
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> dict[str, Any]:
    """Ambil seluruh rujukan milik sesi aktif."""
    pengaturan = ambil_pengaturan()
    baris = (
        conn.execute(
            select(rujukan)
            .where(rujukan.c.sesi_id == sesi_aktif["id"])
            .order_by(rujukan.c.dibuat_at.desc())
        )
        .mappings()
        .all()
    )
    return {
        "rujukan": [
            serialisasi_rujukan(
                conn,
                row,
                str(sesi_aktif["mode"]),
                pengaturan.base_url,
                pengaturan.hmac_secret,
            )
            for row in baris
        ]
    }


@router.post(
    "/rujukan/{rujukan_id}/kirim-ulang",
    response_model=RujukanRes,
    response_model_exclude_unset=True,
    responses=respons_galat(401, 404, 409),
)
def kirim_ulang_rujukan(
    rujukan_id: UUID,
    sesi_aktif: dict[str, Any] = Depends(ambil_sesi),  # noqa: B008
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> dict[str, Any]:
    """Antrekan ulang RUJUKAN_BARU dengan event_id yang sama."""
    pengaturan = ambil_pengaturan()
    sesi_id = sesi_aktif["id"]
    sekarang = datetime.now(UTC)

    ruj_row = (
        conn.execute(
            select(rujukan).where(rujukan.c.id == rujukan_id, rujukan.c.sesi_id == sesi_id)
        )
        .mappings()
        .first()
    )
    if ruj_row is None:
        raise GalatApi(404, "TIDAK_ADA", "Rujukan tidak ditemukan.")
    if str(ruj_row["status"]) != "GAGAL_KIRIM":
        raise GalatApi(
            409,
            "VERSI_BERUBAH",
            "Hanya rujukan yang gagal kirim yang dapat dikirim ulang.",
        )

    versi_lama = int(ruj_row["versi"])
    diubah = (
        conn.execute(
            update(rujukan)
            .where(
                rujukan.c.id == rujukan_id,
                rujukan.c.sesi_id == sesi_id,
                rujukan.c.versi == versi_lama,
                rujukan.c.status == "GAGAL_KIRIM",
            )
            .values(status="DISETUJUI", versi=versi_lama + 1)
            .returning(rujukan)
        )
        .mappings()
        .first()
    )
    if diubah is None:
        raise GalatApi(409, "VERSI_BERUBAH", "Status rujukan berubah. Muat ulang.")

    direset = conn.execute(
        update(pengiriman)
        .where(
            pengiriman.c.rujukan_id == rujukan_id,
            pengiriman.c.jenis == "RUJUKAN_BARU",
        )
        .values(
            status="ANTRE",
            percobaan=0,
            coba_lagi_at=sekarang,
            sewa_sampai=None,
            galat=None,
        )
    )
    if (direset.rowcount or 0) == 0:
        raise GalatApi(404, "TIDAK_ADA", "Catatan pengiriman rujukan tidak ditemukan.")

    conn.execute(
        insert(audit).values(
            sesi_id=sesi_id,
            pelaku="PENGASUH",
            kejadian="KIRIM_ULANG_RUJUKAN",
            objek="RUJUKAN",
            objek_id=str(rujukan_id),
        )
    )
    conn.commit()
    return serialisasi_rujukan(
        conn, diubah, str(sesi_aktif["mode"]), pengaturan.base_url, pengaturan.hmac_secret
    )
