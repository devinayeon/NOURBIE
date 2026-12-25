"""Titik masuk aplikasi FastAPI NOURBIE."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI

from galat import pasang_penangan_galat
from keamanan import pasang_middleware_keamanan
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


def buat_aplikasi(penafsir: Any = None) -> FastAPI:
    """Bangun instance FastAPI NOURBIE lengkap dengan middleware dan 12 router."""
    aplikasi = FastAPI(
        title="NOURBIE API",
        version="0.1.0",
        openapi_url="/openapi.json",
    )
    pasang_penangan_galat(aplikasi)
    pasang_middleware_keamanan(aplikasi)
    aplikasi.state.penafsir = penafsir
    for router in _ROUTERS:
        aplikasi.include_router(router)
    return aplikasi


app = buat_aplikasi()
