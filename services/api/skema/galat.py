"""Skema respons galat amplop tunggal dan pembantu dokumentasi OpenAPI."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class GalatResponse(BaseModel):
    """Amplop respons galat tunggal sesuai kontrak API."""

    kode: str
    pesan: str
    id_permintaan: str
    rincian: dict[str, Any] | None = None


class WebhookGalatResponse(BaseModel):
    """Respons penolakan webhook simulasi."""

    diterima: bool
    kode: str


_DESKRIPSI_GALAT: dict[int, str] = {
    401: "Sesi tidak ditemukan atau sudah berakhir.",
    404: "Data tidak ditemukan.",
    409: "Konflik status, versi, atau hash data.",
    410: "Sumber daya sudah kedaluwarsa atau ditarik.",
    422: "Isian permintaan tidak sah atau tidak diizinkan.",
    429: "Permintaan terlalu sering.",
    503: "Layanan sementara tidak tersedia.",
    504: "Waktu pemrosesan optimasi terlampaui.",
}


def respons_galat(*status_codes: int) -> dict[int | str, dict[str, Any]]:
    """Susun pemetaan responses OpenAPI berbasis GalatResponse."""
    return {
        kode: {
            "model": GalatResponse,
            "description": _DESKRIPSI_GALAT.get(kode, "Terjadi galat."),
        }
        for kode in status_codes
    }
