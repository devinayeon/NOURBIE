"""Titik masuk aplikasi FastAPI NOURBIE."""

from __future__ import annotations

import threading
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from galat import pasang_penangan_galat
from keamanan import pasang_middleware_keamanan
from kirim.pekerja import jalankan_pekerja
from konfigurasi import ambil_pengaturan
from rute import (
    router_asisten,
    router_bahan_dilarang,
    router_mitra,
    router_paket,
    router_persetujuan,
    router_pesanan,
    router_rencana,
    router_rujukan,
    router_sehat,
    router_sesi,
    router_simulasi,
    router_snapshot,
)

_ROUTERS = (
    router_sehat,
    router_sesi,
    router_paket,
    router_rencana,
    router_asisten,
    router_bahan_dilarang,
    router_snapshot,
    router_persetujuan,
    router_pesanan,
    router_rujukan,
    router_mitra,
    router_simulasi,
)
_STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def _lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Jalankan pekerja latar di thread terpisah bila ENABLE_EMBEDDED_WORKER=true."""
    pengaturan = ambil_pengaturan()
    if not pengaturan.enable_embedded_worker:
        yield
        return
    berhenti = threading.Event()
    utas = threading.Thread(
        target=jalankan_pekerja,
        kwargs={"stop_event": berhenti},
        name="nourbie-pekerja",
        daemon=True,
    )
    utas.start()
    try:
        yield
    finally:
        berhenti.set()
        utas.join(timeout=5.0)


def buat_aplikasi(penafsir: Any = None) -> FastAPI:
    """Bangun instance FastAPI NOURBIE lengkap dengan middleware, CORS, statis, dan 12 router."""
    pengaturan = ambil_pengaturan()
    aplikasi = FastAPI(
        title="NOURBIE API",
        version="0.1.0",
        openapi_url="/openapi.json",
        lifespan=_lifespan,
    )
    pasang_penangan_galat(aplikasi)
    pasang_middleware_keamanan(aplikasi)
    origins = pengaturan.daftar_cors_origins
    origin_regex = pengaturan.cors_allow_origin_regex.strip() or None
    if origins or origin_regex:
        aplikasi.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_origin_regex=origin_regex,
            allow_credentials=False,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
            allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "Accept"],
            expose_headers=["X-Request-Id", "ETag", "Retry-After"],
        )
    if _STATIC_DIR.is_dir():
        aplikasi.mount("/static", StaticFiles(directory=str(_STATIC_DIR)), name="static")
    aplikasi.state.penafsir = penafsir
    for router in _ROUTERS:
        aplikasi.include_router(router)
    return aplikasi


app = buat_aplikasi()
