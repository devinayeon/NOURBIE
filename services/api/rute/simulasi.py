"""Endpoint penerima webhook simulasi POST /sim/webhook/{peran} (T-10)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.engine import Connection

from db.mesin import ambil_koneksi
from kirim.simulasi import terima_webhook_simulasi
from konfigurasi import ambil_pengaturan
from skema.galat import WebhookGalatResponse

router = APIRouter(tags=["simulasi"])


async def _baca_body_mentah(request: Request) -> bytes:
    return await request.body()


@router.post(
    "/sim/webhook/{peran}",
    responses={
        400: {"model": WebhookGalatResponse, "description": "Payload webhook tidak sah."},
        401: {"model": WebhookGalatResponse, "description": "Tanda tangan webhook tidak sah."},
        403: {"model": WebhookGalatResponse, "description": "Peran webhook tidak dikenal."},
    },
)
def webhook_simulasi(
    peran: str,
    request: Request,
    body_bytes: bytes = Depends(_baca_body_mentah),  # noqa: B008
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> JSONResponse:
    """Terima webhook simulasi dengan verifikasi tanda tangan HMAC."""
    for nama_header in ("x-nb-waktu", "x-nb-tanda"):
        nilai_ganda = request.headers.getlist(nama_header)
        if len(set(nilai_ganda)) > 1:
            return JSONResponse(
                status_code=401,
                content={"diterima": False, "kode": "TANDA_TIDAK_SAH"},
            )
    pengaturan = ambil_pengaturan()
    status_http, isi = terima_webhook_simulasi(
        conn,
        peran=peran,
        headers=dict(request.headers.items()),
        body_bytes=body_bytes,
        webhook_secrets=pengaturan.webhook_secrets,
        sim_skenario=pengaturan.sim_skenario,
        sim_jeda_detik=pengaturan.sim_jeda_detik,
    )
    return JSONResponse(status_code=status_http, content=isi)
