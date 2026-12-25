"""Endpoint POST /v1/snapshot untuk membekukan isi pesanan."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy import insert, select
from sqlalchemy.engine import Connection

from db.mesin import ambil_koneksi
from db.tabel import rencana, snapshot
from galat import GalatApi
from keamanan import ambil_sesi, hash_sha256_teks, json_kanonik
from rute.hitl_bantu import (
    ada_pesanan_hidup,
    ambil_bahan_dari_resep,
    format_waktu_utc,
    kumpulkan_kode_resep_hari,
    pastikan_utc,
)
from skema.galat import respons_galat
from skema.hitl import SnapshotReq, SnapshotRes

router = APIRouter(prefix="/v1", tags=["hitl"])


def _kumpulkan_dikecualikan(kendala: dict[str, Any], bahan_dilarang_sesi: list[str]) -> list[str]:
    gabungan: set[str] = {str(x) for x in bahan_dilarang_sesi}
    for kunci in ("alergen_dibuang", "bahan_dihindari", "bahan_dilarang"):
        nilai = kendala.get(kunci)
        if isinstance(nilai, list):
            gabungan.update(str(x) for x in nilai)
    return sorted(gabungan)


def _normalkan_kekurangan(nilai: Any) -> list[str]:
    if not isinstance(nilai, list):
        return []
    hasil: list[str] = []
    for item in nilai:
        if isinstance(item, dict) and "nutrien" in item:
            hasil.append(str(item["nutrien"]))
        else:
            hasil.append(str(item))
    return hasil


@router.post(
    "/snapshot",
    response_model=SnapshotRes,
    status_code=201,
    responses=respons_galat(401, 404, 409, 410, 422),
)
def buat_snapshot_pesanan(
    req: SnapshotReq,
    sesi_aktif: dict[str, Any] = Depends(ambil_sesi),  # noqa: B008
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> dict[str, Any]:
    """Buat snapshot kanonik pesanan dari rencana milik sesi aktif."""
    sesi_id = sesi_aktif["id"]
    baris_rencana = (
        conn.execute(
            select(rencana).where(
                rencana.c.id == req.rencana_id,
                rencana.c.sesi_id == sesi_id,
            )
        )
        .mappings()
        .first()
    )
    if baris_rencana is None:
        raise GalatApi(404, "TIDAK_ADA", "Rencana tidak ditemukan.")

    sekarang = datetime.now(UTC)
    rencana_kedaluwarsa = pastikan_utc(baris_rencana["kedaluwarsa_at"])
    if rencana_kedaluwarsa <= sekarang:
        raise GalatApi(410, "KEDALUWARSA", "Rencana sudah kedaluwarsa. Perbarui menu dan harga.")

    if baris_rencana["status_kelayakan"] in ("TIDAK_LAYAK", "KATALOG_KURANG"):
        raise GalatApi(
            422,
            "MENU_TIDAK_LAYAK",
            "Menu belum layak dipesan. Sesuaikan anggaran atau bahan.",
        )

    hasil_raw = baris_rencana["hasil"]
    hasil = json.loads(hasil_raw) if isinstance(hasil_raw, str) else dict(hasil_raw or {})
    kendala_raw = baris_rencana["kendala"]
    kendala = json.loads(kendala_raw) if isinstance(kendala_raw, str) else dict(kendala_raw or {})

    bahan_dilarang_sesi = [str(x) for x in (sesi_aktif.get("bahan_dilarang") or [])]
    set_dilarang = {x.strip().lower() for x in bahan_dilarang_sesi if x.strip()}
    belanja_raw = hasil.get("belanja") or []
    bahan_terlarang: set[str] = set()
    for kelompok in belanja_raw:
        for item in kelompok.get("item", []):
            kode_bahan = str(item.get("bahan", "")).strip().lower()
            if kode_bahan in set_dilarang:
                bahan_terlarang.add(kode_bahan)
    peta_resep = ambil_bahan_dari_resep(conn, kumpulkan_kode_resep_hari(hasil))
    for kode_bahan_set in peta_resep.values():
        bahan_terlarang.update(kode_bahan_set & set_dilarang)
    if bahan_terlarang:
        raise GalatApi(
            422,
            "BAHAN_DILARANG",
            "Rencana memuat bahan yang sudah dilaporkan terlarang.",
            rincian={"bahan": sorted(bahan_terlarang)},
        )

    if ada_pesanan_hidup(conn, sesi_id):
        raise GalatApi(
            409,
            "PESANAN_MASIH_BERJALAN",
            "Masih ada pesanan berjalan. Selesaikan atau batalkan lebih dulu.",
        )

    kedaluwarsa_at = min(sekarang + timedelta(minutes=15), rencana_kedaluwarsa)
    dokumen = {
        "anggaran_7_hari_rp": int(baris_rencana["anggaran_harian_rp"]) * 7,
        "belanja": belanja_raw,
        "berlaku_sampai": format_waktu_utc(kedaluwarsa_at),
        "cara_ambil": req.cara_ambil,
        "cara_bayar": req.cara_bayar,
        "dibekukan_pada": format_waktu_utc(sekarang),
        "dikecualikan": _kumpulkan_dikecualikan(kendala, bahan_dilarang_sesi),
        "kekurangan": _normalkan_kekurangan(hasil.get("kekurangan")),
        "rencana_id": str(baris_rencana["id"]),
        "total_rp": int(baris_rencana["total_rp"]),
        "versi_harga": int(baris_rencana["versi_harga"]),
        "versi_skema": 1,
    }
    isi_teks = json_kanonik(dokumen)
    hash_isi = hash_sha256_teks(isi_teks)

    snap_row = (
        conn.execute(
            insert(snapshot)
            .values(
                sesi_id=sesi_id,
                jenis="PESANAN",
                rencana_id=baris_rencana["id"],
                isi_teks=isi_teks,
                hash=hash_isi,
                status="MENUNGGU",
                kedaluwarsa_at=kedaluwarsa_at,
            )
            .returning(
                snapshot.c.id, snapshot.c.isi_teks, snapshot.c.hash, snapshot.c.kedaluwarsa_at
            )
        )
        .mappings()
        .one()
    )
    conn.commit()
    return {
        "id": snap_row["id"],
        "isi_teks": str(snap_row["isi_teks"]),
        "hash": str(snap_row["hash"]),
        "kedaluwarsa_at": pastikan_utc(snap_row["kedaluwarsa_at"]),
    }
