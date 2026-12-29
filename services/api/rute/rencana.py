"""Rute penyusunan dan pembacaan rencana menu 7 hari (F-07, F-08)."""

from __future__ import annotations

from datetime import UTC, datetime
from functools import partial
from typing import Any
from uuid import UUID

import anyio
from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.engine import Connection

from db.mesin import ambil_koneksi, ambil_mesin
from db.tabel import rencana
from galat import GalatApi
from keamanan import ambil_sesi, pembatas_laju
from konfigurasi import ambil_pengaturan
from optimasi import SolverLamaError, susun_menu
from rute.rencana_bantu import (
    ambil_semaphore_solver,
    cari_rencana_tersimpan,
    hitung_kedaluwarsa_rencana,
    hitung_mulai_efektif,
    ke_utc,
    muat_data_katalog,
    normalisasi_stok_rumah,
    serialisasi_hasil_optimasi,
    simpan_rencana_db,
    susun_kendala_dan_permintaan,
    validasi_versi_aturan,
)
from skema.galat import respons_galat
from skema.rencana_asisten import BuatRencanaRequest, RencanaResponse

router = APIRouter(prefix="/v1", tags=["rencana"])


def _bangun_respons(
    rencana_id: UUID, hasil: dict[str, Any], sumber: str, kedaluwarsa_at: datetime
) -> RencanaResponse:
    return RencanaResponse(
        id=rencana_id,
        status_kelayakan=hasil["status_kelayakan"],
        sumber=sumber,  # type: ignore[arg-type]
        total_rp=int(hasil["total_rp"]),
        batas_rp=int(hasil["batas_rp"]),
        versi_harga=int(hasil["versi_harga"]),
        harga_per=str(hasil["harga_per"]),
        kekurangan=hasil.get("kekurangan", []),
        hari=hasil.get("hari", []),
        belanja=hasil.get("belanja", []),
        anggaran_minimum_rp=hasil.get("anggaran_minimum_rp"),
        penyebab=hasil.get("penyebab"),
        kedaluwarsa_at=ke_utc(kedaluwarsa_at),
    )


def _siapkan_atau_cache_sync(
    request: Request, payload: BuatRencanaRequest, sekarang_utc: datetime
) -> tuple[str, Any]:
    pengaturan = ambil_pengaturan()
    with ambil_mesin().connect() as conn:
        sesi_aktif = ambil_sesi(request, conn)
        sesi_id: UUID = sesi_aktif["id"]
        pembatas_laju.periksa(
            str(sesi_id), "rencana_menit", pengaturan.rate_limit_rencana_per_min, 60
        )
        if not payload.menu_diizinkan or ke_utc(payload.triase_berlaku_sampai) <= sekarang_utc:
            raise GalatApi(
                422,
                "MENU_TIDAK_DIIZINKAN",
                "Penyusunan menu belum diizinkan atau masa berlaku penapisan habis.",
            )
        validasi_versi_aturan(conn, payload.versi_aturan)
        katalog = muat_data_katalog(conn, sekarang_utc, pengaturan.zona_waktu)

        stok_dict = normalisasi_stok_rumah([item.model_dump() for item in payload.stok_rumah])
        mulai_efektif = hitung_mulai_efektif(
            payload.mulai, katalog.pedagang_batas, sekarang_utc, pengaturan.zona_waktu
        )
        kendala, permintaan, kunci_cache = susun_kendala_dan_permintaan(
            kelompok_usia=payload.kelompok_usia,
            minum_asi=payload.minum_asi,
            anggaran_harian_rp=payload.anggaran_harian_rp,
            kas_per_belanja_rp=payload.kas_per_belanja_rp,
            punya_kulkas=payload.punya_kulkas,
            alergen_dibuang=payload.alergen_dibuang,
            alergen_belum_pernah=payload.alergen_belum_pernah,
            bahan_dihindari=payload.bahan_dihindari,
            bahan_dilarang=sesi_aktif.get("bahan_dilarang") or [],
            stok_rumah=stok_dict,
            mulai=mulai_efektif,
            versi_aturan=payload.versi_aturan,
            versi_aktif=katalog.versi_aktif,
        )

        hasil_cache = cari_rencana_tersimpan(conn, kunci_cache, katalog.versi_harga, sekarang_utc)
        if hasil_cache is not None:
            kedaluwarsa_at = hitung_kedaluwarsa_rencana(
                hasil_cache.get("belanja", []),
                mulai_efektif,
                katalog.pedagang_batas,
                pengaturan.zona_waktu,
            )
            if conn.in_transaction():
                conn.rollback()
            with conn.begin():
                rencana_id = simpan_rencana_db(
                    conn,
                    sesi_id=sesi_id,
                    kelompok_usia=payload.kelompok_usia,
                    minum_asi=payload.minum_asi,
                    triase_berlaku_sampai=payload.triase_berlaku_sampai,
                    anggaran_harian_rp=payload.anggaran_harian_rp,
                    kas_per_belanja_rp=payload.kas_per_belanja_rp,
                    kendala=kendala,
                    hasil_dict=hasil_cache,
                    versi_aturan=payload.versi_aturan,
                    kedaluwarsa_at=kedaluwarsa_at,
                )
            return "HIT", _bangun_respons(rencana_id, hasil_cache, "TERSIMPAN", kedaluwarsa_at)

    return "MISS", (sesi_id, katalog, permintaan, kendala, mulai_efektif)


def _simpan_hasil_baru_sync(
    *,
    sesi_id: UUID,
    payload: BuatRencanaRequest,
    kendala: dict[str, Any],
    hasil_dict: dict[str, Any],
    kedaluwarsa_at: datetime,
) -> UUID:
    with ambil_mesin().begin() as conn:
        return simpan_rencana_db(
            conn,
            sesi_id=sesi_id,
            kelompok_usia=payload.kelompok_usia,
            minum_asi=payload.minum_asi,
            triase_berlaku_sampai=payload.triase_berlaku_sampai,
            anggaran_harian_rp=payload.anggaran_harian_rp,
            kas_per_belanja_rp=payload.kas_per_belanja_rp,
            kendala=kendala,
            hasil_dict=hasil_dict,
            versi_aturan=payload.versi_aturan,
            kedaluwarsa_at=kedaluwarsa_at,
        )


@router.post(
    "/rencana",
    response_model=RencanaResponse,
    responses=respons_galat(401, 422, 429, 503, 504),
)
async def buat_rencana(request: Request, payload: BuatRencanaRequest) -> RencanaResponse:
    """Susun menu 7 hari (async def sesuai ADR-11; Semaphore hanya membungkus solver)."""
    sekarang_utc = datetime.now(UTC)
    status_cache, isi = await anyio.to_thread.run_sync(
        _siapkan_atau_cache_sync, request, payload, sekarang_utc
    )
    if status_cache == "HIT":
        return isi

    sesi_id, katalog, permintaan, kendala, mulai_efektif = isi
    pengaturan = ambil_pengaturan()
    sem = ambil_semaphore_solver(pengaturan.solver_max_concurrent)
    try:
        async with sem:
            hasil_opt = await anyio.to_thread.run_sync(
                partial(
                    susun_menu,
                    permintaan,
                    katalog.bahan_list,
                    katalog.resep_list,
                    katalog.penawaran_list,
                    katalog.versi_harga,
                    katalog.harga_per,
                    sekarang=sekarang_utc,
                )
            )
    except SolverLamaError as exc:
        raise GalatApi(504, "SOLVER_LAMA", exc.pesan, rincian={"sebab": exc.sebab}) from exc

    hasil_dict = serialisasi_hasil_optimasi(hasil_opt, katalog.resep_hewani_kode)
    kedaluwarsa_at = hitung_kedaluwarsa_rencana(
        hasil_dict["belanja"], mulai_efektif, katalog.pedagang_batas, pengaturan.zona_waktu
    )
    rencana_id = await anyio.to_thread.run_sync(
        partial(
            _simpan_hasil_baru_sync,
            sesi_id=sesi_id,
            payload=payload,
            kendala=kendala,
            hasil_dict=hasil_dict,
            kedaluwarsa_at=kedaluwarsa_at,
        )
    )
    return _bangun_respons(rencana_id, hasil_dict, "LANGSUNG", kedaluwarsa_at)


@router.get(
    "/rencana/{id}",
    response_model=RencanaResponse,
    responses=respons_galat(401, 404),
)
def ambil_rencana(
    id: UUID,
    sesi_aktif: dict[str, Any] = Depends(ambil_sesi),  # noqa: B008
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> RencanaResponse:
    """Ambil ulang satu rencana milik sesi pemanggil (404 untuk milik sesi lain, T-01)."""
    baris = (
        conn.execute(
            select(rencana.c.id, rencana.c.hasil, rencana.c.kedaluwarsa_at).where(
                rencana.c.id == id, rencana.c.sesi_id == sesi_aktif["id"]
            )
        )
        .mappings()
        .first()
    )
    if baris is None:
        raise GalatApi(404, "TIDAK_ADA", "Rencana tidak ditemukan.")
    return _bangun_respons(baris["id"], dict(baris["hasil"]), "TERSIMPAN", baris["kedaluwarsa_at"])
