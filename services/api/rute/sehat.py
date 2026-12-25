"""Rute pemeriksaan kesehatan server dan koneksi database."""

from __future__ import annotations

from fastapi import APIRouter
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from db.mesin import ambil_mesin
from galat import GalatApi
from skema.galat import respons_galat
from skema.sesi_paket import SehatResponse

router = APIRouter(tags=["sistem"])


@router.get("/sehat", response_model=SehatResponse, responses=respons_galat(503))
def sehat() -> SehatResponse:
    """Periksa apakah API dan koneksi database PostgreSQL dapat dijangkau."""
    try:
        with ambil_mesin().connect() as conn:
            conn.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise GalatApi(503, "LAYANAN_TIDAK_TERSEDIA", "Database tidak tersedia.") from exc
    return SehatResponse(status="ok")
