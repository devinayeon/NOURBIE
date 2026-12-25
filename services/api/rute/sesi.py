"""Rute pembuatan dan penghapusan sesi anonim (F-01, F-17)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi import APIRouter, Depends, Response
from sqlalchemy import delete, insert
from sqlalchemy.engine import Connection

from db.mesin import ambil_koneksi
from db.tabel import audit, sesi
from keamanan import ambil_sesi, buat_token_sesi, hash_sha256_teks
from skema.galat import respons_galat
from skema.sesi_paket import BuatSesiRequest, BuatSesiResponse

router = APIRouter(prefix="/v1", tags=["sesi"])

_UMUR_SESI_JAM = 24


def _ke_utc(waktu: datetime) -> datetime:
    return waktu.replace(tzinfo=UTC) if waktu.tzinfo is None else waktu.astimezone(UTC)


@router.post("/sesi", response_model=BuatSesiResponse, status_code=201)
def buat_sesi(
    payload: BuatSesiRequest,
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> BuatSesiResponse:
    """Buat sesi demo atau pilot baru dan simpan hanya hash SHA-256 tokennya."""
    sekarang = datetime.now(UTC)
    kedaluwarsa_at = sekarang + timedelta(hours=_UMUR_SESI_JAM)
    token = buat_token_sesi()
    token_hash = hash_sha256_teks(token)
    izin_pada = _ke_utc(payload.izin_data_pada)

    with conn.begin():
        sesi_id = conn.execute(
            insert(sesi)
            .values(
                token_hash=token_hash,
                mode=payload.mode,
                versi_izin_data=payload.versi_izin_data.strip(),
                izin_data_pada=izin_pada,
                kedaluwarsa_at=kedaluwarsa_at,
            )
            .returning(sesi.c.id)
        ).scalar_one()
        conn.execute(
            insert(audit).values(
                sesi_id=sesi_id,
                pelaku="PENGASUH",
                kejadian="BUAT_SESI",
                objek="SESI",
                objek_id=None,
            )
        )

    return BuatSesiResponse(token=token, kedaluwarsa_at=kedaluwarsa_at)


@router.delete("/sesi", status_code=204, responses=respons_galat(401))
def hapus_sesi(
    sesi_aktif: dict[str, Any] = Depends(ambil_sesi),  # noqa: B008
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> Response:
    """Hapus sesi pemanggil beserta seluruh turunannya (ON DELETE CASCADE)."""
    sesi_id = sesi_aktif["id"]
    if conn.in_transaction():
        conn.rollback()
    with conn.begin():
        conn.execute(
            insert(audit).values(
                sesi_id=sesi_id,
                pelaku="PENGASUH",
                kejadian="HAPUS_SESI",
                objek="SESI",
                objek_id=None,
            )
        )
        conn.execute(delete(sesi).where(sesi.c.id == sesi_id))
    return Response(status_code=204)
