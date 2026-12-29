"""Skema Pydantic v2 untuk pemeriksaan hidup, sesi anonim, dan paket data."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SehatResponse(BaseModel):
    """Respons pemeriksaan kesehatan server."""

    status: Literal["ok"]


class BuatSesiRequest(BaseModel):
    """Permintaan pembuatan sesi anonim beserta catatan izin data."""

    model_config = ConfigDict(extra="forbid")

    mode: Literal["DEMO", "PILOT"] = "DEMO"
    versi_izin_data: str = Field(min_length=1, max_length=64)
    izin_data_pada: datetime


class BuatSesiResponse(BaseModel):
    """Respons pembuatan sesi baru (token hanya dikembalikan sekali)."""

    token: str
    kedaluwarsa_at: datetime


class PaketItem(BaseModel):
    """Ringkasan satu paket data referensi aktif."""

    jenis: Literal["KATALOG", "HARGA", "RESEP", "ATURAN_KLINIS", "ATLAS"]
    versi: str
    sha256: str
    versi_minimum: str | None = None
    untuk_demo: bool
    disahkan_oleh: str | None = None
    disahkan_pada: datetime | None = None


class DaftarPaketResponse(BaseModel):
    """Daftar seluruh paket data aktif yang tersedia di server."""

    paket: list[PaketItem]
