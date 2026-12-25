"""Ekspor seluruh router FastAPI NOURBIE (inti, HITL, mitra, dan simulasi)."""

from rute.asisten import router as router_asisten
from rute.bahan_dilarang import router as router_bahan_dilarang
from rute.mitra import router as router_mitra
from rute.paket import router as router_paket
from rute.persetujuan import router as router_persetujuan
from rute.pesanan import router as router_pesanan
from rute.rencana import router as router_rencana
from rute.rujukan import router as router_rujukan
from rute.sehat import router as router_sehat
from rute.sesi import router as router_sesi
from rute.simulasi import router as router_simulasi
from rute.snapshot import router as router_snapshot

__all__ = [
    "router_asisten",
    "router_bahan_dilarang",
    "router_mitra",
    "router_paket",
    "router_persetujuan",
    "router_pesanan",
    "router_rencana",
    "router_rujukan",
    "router_sehat",
    "router_sesi",
    "router_simulasi",
    "router_snapshot",
]
