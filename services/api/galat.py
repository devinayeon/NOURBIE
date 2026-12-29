"""Definisi galat API tunggal dan pemetaan galat database (T-08)."""

from __future__ import annotations

import logging
import secrets
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("nourbie.api")


class GalatApi(Exception):
    """Galat terstruktur dengan amplop tunggal sesuai 08-kontrak-api.md."""

    def __init__(
        self,
        status_http: int,
        kode: str,
        pesan: str,
        rincian: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(pesan)
        self.status_http = status_http
        self.kode = kode
        self.pesan = pesan
        self.rincian = rincian if rincian is not None else {}
        self.headers = headers


_PETA_GALAT_DB: tuple[tuple[str, int, str, str], ...] = (
    ("PERSETUJUAN_DITARIK", 410, "PERSETUJUAN_DITARIK", "Persetujuan sudah ditarik."),
    ("HASH_BERBEDA", 409, "HASH_BERBEDA", "Isi yang disetujui tidak sama dengan salinan beku."),
    ("SNAPSHOT_GUGUR", 409, "SNAPSHOT_GUGUR", "Harga berubah. Periksa lagi sebelum memesan."),
    ("SNAPSHOT_TIDAK_MENUNGGU", 409, "SNAPSHOT_TIDAK_MENUNGGU", "Salinan ini sudah diputuskan."),
    ("SNAPSHOT_KEDALUWARSA", 410, "KEDALUWARSA", "Salinan sudah kedaluwarsa."),
    ("PESANAN_MASIH_BERJALAN", 409, "PESANAN_MASIH_BERJALAN", "Masih ada pesanan berjalan."),
    (
        "TANPA_PERSETUJUAN_YANG_SESUAI",
        409,
        "SNAPSHOT_TIDAK_MENUNGGU",
        "Tindakan tidak memiliki persetujuan yang sesuai.",
    ),
    (
        "snapshot_rujukan_sekali",
        409,
        "SNAPSHOT_TIDAK_MENUNGGU",
        "Rujukan dengan isi yang sama sudah ada.",
    ),
    ("pesanan_satu_hidup", 409, "PESANAN_MASIH_BERJALAN", "Masih ada pesanan berjalan."),
)


def ambil_id_permintaan(request: Request) -> str:
    """Ambil ID permintaan dari state middleware atau buat ID sementara."""
    nilai = getattr(request.state, "id_permintaan", None)
    if isinstance(nilai, str) and nilai:
        return nilai
    return f"req_{secrets.token_hex(6)}"


def buat_respons_galat(
    request: Request,
    status_http: int,
    kode: str,
    pesan: str,
    rincian: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    """Susun respons JSON galat dengan amplop kontrak API."""
    isi = {
        "kode": kode,
        "pesan": pesan,
        "id_permintaan": ambil_id_permintaan(request),
        "rincian": rincian if rincian is not None else {},
    }
    return JSONResponse(status_code=status_http, content=isi, headers=headers)


def petakan_galat_db(exc: BaseException) -> GalatApi | None:
    """Petakan exception trigger atau indeks PostgreSQL menjadi GalatApi."""
    pesan_db = str(getattr(exc, "orig", exc))
    for kunci, status_http, kode, pesan in _PETA_GALAT_DB:
        if kunci in pesan_db:
            rincian: dict[str, Any] = {}
            if kunci != kode:
                rincian["sebab_db"] = kunci
            return GalatApi(status_http, kode, pesan, rincian=rincian)
    return None


def _bersihkan_rincian_validasi(errors: list[Any]) -> list[dict[str, Any]]:
    """Buang kolom input dan nilai mentah dari galat validasi Pydantic (T-08)."""
    hasil: list[dict[str, Any]] = []
    for err in errors:
        if not isinstance(err, dict):
            continue
        lokasi = [str(bagian) for bagian in err.get("loc", ())]
        hasil.append(
            {
                "lokasi": lokasi,
                "jenis": str(err.get("type", "")),
                "pesan": str(err.get("msg", "")),
            }
        )
    return hasil


def pasang_penangan_galat(app: FastAPI) -> None:
    """Pasang seluruh penangan galat seragam pada aplikasi FastAPI."""

    @app.exception_handler(GalatApi)
    async def tangani_galat_api(request: Request, exc: GalatApi) -> JSONResponse:
        return buat_respons_galat(
            request,
            exc.status_http,
            exc.kode,
            exc.pesan,
            rincian=exc.rincian,
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def tangani_validasi(request: Request, exc: RequestValidationError) -> JSONResponse:
        masalah = _bersihkan_rincian_validasi(list(exc.errors()))
        return buat_respons_galat(
            request,
            422,
            "ISI_TIDAK_SAH",
            "Isian permintaan tidak sah.",
            rincian={"kolom": masalah},
        )

    @app.exception_handler(SQLAlchemyError)
    async def tangani_galat_db(request: Request, exc: SQLAlchemyError) -> JSONResponse:
        dipetakan = petakan_galat_db(exc)
        if dipetakan is not None:
            return buat_respons_galat(
                request,
                dipetakan.status_http,
                dipetakan.kode,
                dipetakan.pesan,
                rincian=dipetakan.rincian,
                headers=dipetakan.headers,
            )
        logger.error(
            "galat_db id_permintaan=%s tipe=%s",
            ambil_id_permintaan(request),
            type(exc).__name__,
        )
        return buat_respons_galat(
            request,
            500,
            "GALAT_SERVER",
            "Terjadi gangguan pada server.",
        )

    @app.exception_handler(StarletteHTTPException)
    async def tangani_http(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        peta_kode = {
            401: "SESI_HABIS",
            404: "TIDAK_ADA",
            405: "ISI_TIDAK_SAH",
            413: "ISI_TIDAK_SAH",
            429: "TERLALU_SERING",
        }
        kode = peta_kode.get(exc.status_code, "GALAT_SERVER")
        pesan = "Data tidak ditemukan." if exc.status_code == 404 else str(exc.detail)
        headers = dict(exc.headers) if exc.headers else None
        return buat_respons_galat(request, exc.status_code, kode, pesan, headers=headers)

    @app.exception_handler(Exception)
    async def tangani_umum(request: Request, exc: Exception) -> JSONResponse:
        logger.error(
            "galat_tak_terduga id_permintaan=%s tipe=%s",
            ambil_id_permintaan(request),
            type(exc).__name__,
        )
        return buat_respons_galat(
            request,
            500,
            "GALAT_SERVER",
            "Terjadi gangguan pada server.",
        )
