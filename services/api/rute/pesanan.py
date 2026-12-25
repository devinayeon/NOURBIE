"""Endpoint GET /v1/pesanan, batal pesanan, dan lewati item."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import insert, select, update
from sqlalchemy.engine import Connection

from db.mesin import ambil_koneksi
from db.tabel import audit, pengiriman, pesanan, pesanan_item, token_mitra
from galat import GalatApi
from keamanan import ambil_sesi
from konfigurasi import ambil_pengaturan
from rute.hitl_bantu import serialisasi_pesanan
from skema.galat import respons_galat
from skema.hitl import DaftarPesananRes, PesananRes

router = APIRouter(prefix="/v1", tags=["pesanan"])


@router.get(
    "/pesanan",
    response_model=DaftarPesananRes,
    response_model_exclude_unset=True,
    responses=respons_galat(401),
)
def daftar_pesanan(
    sesi_aktif: dict[str, Any] = Depends(ambil_sesi),  # noqa: B008
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> dict[str, Any]:
    """Ambil seluruh pesanan milik sesi aktif."""
    pengaturan = ambil_pengaturan()
    baris = (
        conn.execute(
            select(pesanan)
            .where(pesanan.c.sesi_id == sesi_aktif["id"])
            .order_by(pesanan.c.dibuat_at.desc(), pesanan.c.tanggal_ambil.asc())
        )
        .mappings()
        .all()
    )
    return {
        "pesanan": [
            serialisasi_pesanan(
                conn,
                row,
                str(sesi_aktif["mode"]),
                pengaturan.base_url,
                pengaturan.hmac_secret,
            )
            for row in baris
        ]
    }


@router.post(
    "/pesanan/{pesanan_id}/batal",
    response_model=PesananRes,
    response_model_exclude_unset=True,
    responses=respons_galat(401, 404, 409),
)
def batal_pesanan(
    pesanan_id: UUID,
    sesi_aktif: dict[str, Any] = Depends(ambil_sesi),  # noqa: B008
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> dict[str, Any]:
    """Batalkan satu pesanan bila belum berstatus SIAP."""
    pengaturan = ambil_pengaturan()
    sesi_id = sesi_aktif["id"]
    sekarang = datetime.now(UTC)

    pes_row = (
        conn.execute(
            select(pesanan).where(pesanan.c.id == pesanan_id, pesanan.c.sesi_id == sesi_id)
        )
        .mappings()
        .first()
    )
    if pes_row is None:
        raise GalatApi(404, "TIDAK_ADA", "Pesanan tidak ditemukan.")

    status_awal = str(pes_row["status"])
    if status_awal == "SIAP":
        raise GalatApi(
            409,
            "SUDAH_SIAP",
            "Sudah disiapkan. Datang ke warung untuk membatalkan.",
        )
    if status_awal == "DIBATALKAN":
        return serialisasi_pesanan(
            conn, pes_row, str(sesi_aktif["mode"]), pengaturan.base_url, pengaturan.hmac_secret
        )
    if status_awal not in ("MENUNGGU_PEDAGANG", "DISANGGUPI"):
        raise GalatApi(409, "VERSI_BERUBAH", "Pesanan sudah tidak dapat dibatalkan.")

    versi_lama = int(pes_row["versi"])
    versi_baru = versi_lama + 1
    diubah = (
        conn.execute(
            update(pesanan)
            .where(
                pesanan.c.id == pesanan_id,
                pesanan.c.sesi_id == sesi_id,
                pesanan.c.versi == versi_lama,
            )
            .values(status="DIBATALKAN", versi=versi_baru)
            .returning(pesanan)
        )
        .mappings()
        .first()
    )
    if diubah is None:
        raise GalatApi(409, "VERSI_BERUBAH", "Status pesanan berubah. Muat ulang.")

    conn.execute(
        update(pesanan_item)
        .where(
            pesanan_item.c.pesanan_id == pesanan_id,
            pesanan_item.c.status.in_(("DIMINTA", "DISANGGUPI")),
        )
        .values(status="DIBATALKAN")
    )
    conn.execute(
        update(pengiriman)
        .where(
            pengiriman.c.pesanan_id == pesanan_id,
            pengiriman.c.jenis == "PESANAN_BARU",
            pengiriman.c.status.in_(("ANTRE", "MENGIRIM")),
        )
        .values(status="DIABAIKAN", sewa_sampai=None)
    )
    conn.execute(
        insert(pengiriman).values(
            jenis="PESANAN_BATAL",
            versi_objek=versi_baru,
            pesanan_id=pesanan_id,
            payload={
                "jenis": "PESANAN_BATAL",
                "kode": str(diubah["kode"]),
                "versi": versi_baru,
            },
        )
    )
    conn.execute(
        update(token_mitra)
        .where(
            token_mitra.c.pesanan_id == pesanan_id,
            token_mitra.c.dicabut_at.is_(None),
        )
        .values(dicabut_at=sekarang)
    )
    conn.execute(
        insert(audit).values(
            sesi_id=sesi_id,
            pelaku="PENGASUH",
            kejadian="BATAL_PESANAN",
            objek="PESANAN",
            objek_id=str(pesanan_id),
        )
    )
    conn.commit()
    return serialisasi_pesanan(
        conn, diubah, str(sesi_aktif["mode"]), pengaturan.base_url, pengaturan.hmac_secret
    )


@router.post(
    "/pesanan/{pesanan_id}/item/{item_id}/lewati",
    response_model=PesananRes,
    response_model_exclude_unset=True,
    responses=respons_galat(401, 404, 422),
)
def lewati_item_pesanan(
    pesanan_id: UUID,
    item_id: int,
    sesi_aktif: dict[str, Any] = Depends(ambil_sesi),  # noqa: B008
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> dict[str, Any]:
    """Tandai 'Lanjut tanpa ini' tanpa mengubah jawaban warung."""
    pengaturan = ambil_pengaturan()
    sesi_id = sesi_aktif["id"]
    pes_row = (
        conn.execute(
            select(pesanan).where(pesanan.c.id == pesanan_id, pesanan.c.sesi_id == sesi_id)
        )
        .mappings()
        .first()
    )
    if pes_row is None:
        raise GalatApi(404, "TIDAK_ADA", "Pesanan tidak ditemukan.")

    item_row = (
        conn.execute(
            select(pesanan_item).where(
                pesanan_item.c.id == item_id,
                pesanan_item.c.pesanan_id == pesanan_id,
            )
        )
        .mappings()
        .first()
    )
    if item_row is None:
        raise GalatApi(404, "TIDAK_ADA", "Item pesanan tidak ditemukan.")
    if str(item_row["status"]) not in ("HABIS", "HARGA_NAIK"):
        raise GalatApi(
            422,
            "ISI_TIDAK_SAH",
            "Hanya item habis atau harga naik yang dapat dilewati.",
        )

    if item_row["dilewati_pada"] is None:
        conn.execute(
            update(pesanan_item)
            .where(pesanan_item.c.id == item_id, pesanan_item.c.pesanan_id == pesanan_id)
            .values(dilewati_pada=datetime.now(UTC))
        )
        conn.execute(
            insert(audit).values(
                sesi_id=sesi_id,
                pelaku="PENGASUH",
                kejadian="LEWATI_ITEM",
                objek="PESANAN_ITEM",
                objek_id=str(item_id),
            )
        )
        conn.commit()
    return serialisasi_pesanan(
        conn, pes_row, str(sesi_aktif["mode"]), pengaturan.base_url, pengaturan.hmac_secret
    )
