"""Rute paket data referensi berversi (F-06, F-18).

Catatan akses publik: GET /v1/paket dan GET /v1/paket/{jenis}/{versi} sengaja
tidak mewajibkan token sesi karena hanya memuat paket referensi publik
(katalog, harga, resep, aturan klinis, atlas) tanpa data pengguna atau anak,
sesuai tugas 3.7 pada 15-rencana-bangun.md.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Response
from sqlalchemy import select
from sqlalchemy.engine import Connection

from db.mesin import ambil_koneksi
from db.tabel import versi_data
from galat import GalatApi
from skema.galat import respons_galat
from skema.sesi_paket import DaftarPaketResponse, PaketItem

router = APIRouter(prefix="/v1", tags=["paket"])

_JENIS_SAH = frozenset({"KATALOG", "HARGA", "RESEP", "ATURAN_KLINIS", "ATLAS"})


@router.get("/paket", response_model=DaftarPaketResponse)
def daftar_paket(
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> DaftarPaketResponse:
    """Kembalikan metadata seluruh paket data aktif."""
    baris_list = (
        conn.execute(
            select(
                versi_data.c.jenis,
                versi_data.c.versi,
                versi_data.c.sha256,
                versi_data.c.versi_minimum,
                versi_data.c.untuk_demo,
                versi_data.c.disahkan_oleh,
                versi_data.c.disahkan_pada,
            )
            .where(versi_data.c.aktif.is_(True))
            .order_by(versi_data.c.jenis)
        )
        .mappings()
        .all()
    )
    items = [
        PaketItem(
            jenis=baris["jenis"],
            versi=baris["versi"],
            sha256=str(baris["sha256"]).strip(),
            versi_minimum=baris["versi_minimum"],
            untuk_demo=bool(baris["untuk_demo"]),
            disahkan_oleh=baris["disahkan_oleh"],
            disahkan_pada=baris["disahkan_pada"],
        )
        for baris in baris_list
    ]
    return DaftarPaketResponse(paket=items)


@router.get("/paket/{jenis}/{versi}", responses=respons_galat(404))
def ambil_isi_paket(
    jenis: str,
    versi: str,
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> Response:
    """Kembalikan isi JSON mentah satu paket beserta header ETag SHA-256."""
    jenis_norm = jenis.strip().upper()
    if jenis_norm not in _JENIS_SAH:
        raise GalatApi(404, "TIDAK_ADA", "Paket data tidak ditemukan.")

    baris = (
        conn.execute(
            select(versi_data.c.isi, versi_data.c.sha256).where(
                versi_data.c.jenis == jenis_norm,
                versi_data.c.versi == versi,
            )
        )
        .mappings()
        .first()
    )
    if baris is None:
        raise GalatApi(404, "TIDAK_ADA", "Paket data tidak ditemukan.")

    sha256 = str(baris["sha256"]).strip()
    return Response(
        content=str(baris["isi"]),
        media_type="application/json; charset=utf-8",
        headers={"ETag": f'"{sha256}"'},
    )
