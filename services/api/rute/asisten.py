"""Rute asisten ubah menu berbasis teks AI atau tombol cepat (F-09)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime
from functools import partial
from typing import Any
from uuid import UUID

import anyio
from fastapi import APIRouter, Request
from sqlalchemy import select

from agen import (
    AdaptorGemini,
    AdaptorPalsu,
    AiTidakTersediaError,
    Penafsir,
    PerubahanMenu,
    bandingkan_rencana,
    deteksi_tanda_bahaya,
    terapkan_perubahan,
    validasi_perubahan,
)
from agen.penafsir import (
    ALERGEN_SAH,
    JENIS_PERUBAHAN_SAH,
    KELOMPOK_BAHAN_SAH,
    KUNCI_PERUBAHAN_SAH,
    MAKS_ANGGARAN_HARIAN_RP,
)
from db.mesin import ambil_mesin
from db.tabel import rencana
from galat import GalatApi
from keamanan import ambil_sesi, pembatas_laju
from konfigurasi import ambil_pengaturan
from optimasi import SolverLamaError, susun_menu
from rute.rencana_bantu import (
    ambil_semaphore_solver,
    hitung_hari_hewani_hasil,
    hitung_kedaluwarsa_rencana,
    hitung_mulai_efektif,
    ke_utc,
    muat_data_katalog,
    normalisasi_stok_rumah,
    serialisasi_hasil_optimasi,
    simpan_rencana_db,
    susun_kendala_dan_permintaan,
)
from skema.galat import respons_galat
from skema.rencana_asisten import (
    AsistenTafsirRequest,
    AsistenTafsirResponse,
    BandingRencana,
    UsulanRencana,
)

router = APIRouter(prefix="/v1", tags=["asisten"])


def _galat_tombol(pesan: str) -> GalatApi:
    return GalatApi(422, "ISI_TIDAK_SAH", pesan)


def _validasi_tombol(
    items: Sequence[Mapping[str, Any]], kode_bahan_sah: Sequence[str]
) -> list[PerubahanMenu]:
    kode_sah = frozenset(k.strip().lower() for k in kode_bahan_sah)
    hasil: list[PerubahanMenu] = []
    for data in items:
        if not isinstance(data, Mapping) or set(data) - KUNCI_PERUBAHAN_SAH:
            raise _galat_tombol("Perubahan tombol memuat atribut tidak sah.")
        jenis = data.get("jenis")
        if not isinstance(jenis, str) or jenis not in JENIS_PERUBAHAN_SAH:
            raise _galat_tombol("Jenis perubahan tidak diizinkan.")
        if jenis == "TANDA_BAHAYA":
            hasil.append(PerubahanMenu(jenis=jenis))
        elif jenis == "HINDARI_BAHAN":
            b = data.get("bahan") or data.get("nilai")
            if not isinstance(b, str) or b.strip().lower() not in kode_sah:
                raise _galat_tombol("Kode bahan tidak ditemukan di katalog.")
            hasil.append(PerubahanMenu(jenis=jenis, bahan=b.strip().lower()))
        elif jenis == "HINDARI_BAHAN_KELOMPOK":
            kel = data.get("nilai")
            if not isinstance(kel, str) or kel.strip().upper() not in KELOMPOK_BAHAN_SAH:
                raise _galat_tombol("Kelompok bahan tidak sah.")
            hasil.append(PerubahanMenu(jenis=jenis, nilai=kel.strip().upper()))
        elif jenis == "SUDAH_PUNYA":
            b, jml, sat = data.get("bahan"), data.get("jumlah"), data.get("satuan")
            if not isinstance(b, str) or b.strip().lower() not in kode_sah:
                raise _galat_tombol("Kode bahan tidak ditemukan di katalog.")
            if not isinstance(jml, (int, float)) or isinstance(jml, bool) or jml <= 0:
                raise _galat_tombol("Jumlah bahan harus lebih dari nol.")
            if sat is not None and not isinstance(sat, str):
                raise _galat_tombol("Satuan bahan tidak sah.")
            jml_b: int | float = int(jml) if float(jml).is_integer() else float(jml)
            sat_b = sat.strip().lower() if isinstance(sat, str) and sat.strip() else None
            hasil.append(
                PerubahanMenu(jenis=jenis, bahan=b.strip().lower(), jumlah=jml_b, satuan=sat_b)
            )
        elif jenis == "UBAH_ANGGARAN":
            nilai = data.get("nilai")
            if (
                not isinstance(nilai, int)
                or isinstance(nilai, bool)
                or nilai <= 0
                or nilai > MAKS_ANGGARAN_HARIAN_RP
            ):
                raise _galat_tombol("Nilai anggaran harus bilangan bulat antara 1 dan 1.000.000.")
            hasil.append(PerubahanMenu(jenis=jenis, nilai=nilai))
        else:
            nilai, b = data.get("nilai"), data.get("bahan")
            if nilai is None and b is None:
                raise _galat_tombol("Alergen atau bahan wajib diisi.")
            if nilai is not None and (
                not isinstance(nilai, str) or nilai.strip().upper() not in ALERGEN_SAH
            ):
                raise _galat_tombol("Kode alergen tidak sah.")
            if b is not None and (not isinstance(b, str) or b.strip().lower() not in kode_sah):
                raise _galat_tombol("Kode bahan tidak ditemukan di katalog.")
            hasil.append(
                PerubahanMenu(
                    jenis=jenis,
                    nilai=nilai.strip().upper() if isinstance(nilai, str) else None,
                    bahan=b.strip().lower() if isinstance(b, str) else None,
                )
            )
    return hasil


def _ambil_penafsir(request: Request) -> Penafsir:
    penafsir = getattr(request.app.state, "penafsir", None)
    if penafsir is not None:
        return penafsir
    pengaturan = ambil_pengaturan()
    mode = pengaturan.ai_mode.strip().lower()
    if mode == "palsu":
        return AdaptorPalsu()
    if mode != "gemini":
        raise AiTidakTersediaError(f"Mode AI tidak dikenal: {pengaturan.ai_mode!r}")
    if pengaturan.gemini_api_key:
        return AdaptorGemini(
            api_key=pengaturan.gemini_api_key,
            model=pengaturan.ai_model,
            thinking_level=pengaturan.ai_thinking_level,
        )
    raise AiTidakTersediaError("Kunci layanan AI belum dikonfigurasi.")


def _siapkan_konteks_sync(
    request: Request, payload: AsistenTafsirRequest, sekarang_utc: datetime
) -> tuple[dict[str, Any], dict[str, Any], Any]:
    pengaturan = ambil_pengaturan()
    with ambil_mesin().connect() as conn:
        sesi_aktif = ambil_sesi(request, conn)
        sid_str = str(sesi_aktif["id"])
        pembatas_laju.periksa(sid_str, "asisten_menit", pengaturan.rate_limit_asisten_per_min, 60)
        pembatas_laju.periksa(sid_str, "asisten_hari", pengaturan.rate_limit_asisten_per_day, 86400)
        if ke_utc(payload.triase_berlaku_sampai) <= sekarang_utc:
            raise GalatApi(422, "MENU_TIDAK_DIIZINKAN", "Masa berlaku penapisan sudah habis.")
        induk = (
            conn.execute(
                select(rencana).where(
                    rencana.c.id == payload.rencana_id, rencana.c.sesi_id == sesi_aktif["id"]
                )
            )
            .mappings()
            .first()
        )
        if induk is None:
            raise GalatApi(404, "TIDAK_ADA", "Rencana induk tidak ditemukan.")
        katalog = muat_data_katalog(conn, sekarang_utc, pengaturan.zona_waktu)
    return sesi_aktif, dict(induk), katalog


def _simpan_usulan_sync(
    *,
    sesi_id: UUID,
    induk: dict[str, Any],
    payload: AsistenTafsirRequest,
    anggaran_baru: int,
    kendala_baru: dict[str, Any],
    hasil_dict: dict[str, Any],
    kedaluwarsa_at: datetime,
) -> UUID:
    with ambil_mesin().begin() as conn:
        return simpan_rencana_db(
            conn,
            sesi_id=sesi_id,
            kelompok_usia=str(induk["kelompok_usia"]),
            minum_asi=bool(induk["minum_asi"]),
            triase_berlaku_sampai=payload.triase_berlaku_sampai,
            anggaran_harian_rp=anggaran_baru,
            kas_per_belanja_rp=int(induk["kas_per_belanja_rp"]),
            kendala=kendala_baru,
            hasil_dict=hasil_dict,
            versi_aturan=str(induk["versi_aturan"]),
            kedaluwarsa_at=kedaluwarsa_at,
            induk_id=induk["id"],
        )


def _respons_bahaya(tidak_dipahami: list[str], sumber_tafsir: str) -> AsistenTafsirResponse:
    return AsistenTafsirResponse(
        dipahami=[{"jenis": "TANDA_BAHAYA"}],
        tidak_dipahami=tidak_dipahami,
        tanda_bahaya=True,
        usulan=None,
        sumber_tafsir=sumber_tafsir,  # type: ignore[arg-type]
    )


@router.post(
    "/asisten/tafsir",
    response_model=AsistenTafsirResponse,
    responses=respons_galat(401, 404, 422, 429, 503, 504),
)
async def tafsir_asisten(request: Request, payload: AsistenTafsirRequest) -> AsistenTafsirResponse:
    """Tafsirkan perubahan menu dari teks bebas (tanpa disimpan/dicatat) atau tombol cepat."""
    teks_bersih = payload.teks.strip() if payload.teks is not None else ""
    ada_teks, ada_perubahan = bool(teks_bersih), bool(payload.perubahan)
    if ada_teks == ada_perubahan:
        raise _galat_tombol("Kirim tepat satu: teks atau perubahan.")

    sekarang_utc = datetime.now(UTC)
    sesi_aktif, induk, katalog = await anyio.to_thread.run_sync(
        _siapkan_konteks_sync, request, payload, sekarang_utc
    )

    if ada_perubahan:
        dipahami = _validasi_tombol(payload.perubahan or [], katalog.kode_bahan_sah)
        tidak_dipahami: list[str] = []
        sumber_tafsir = "TOMBOL"
    else:
        if deteksi_tanda_bahaya(teks_bersih):
            return _respons_bahaya([], "TOMBOL")
        try:
            hasil_tafsir = await _ambil_penafsir(request).tafsir(
                teks=teks_bersih,
                kelompok_usia=str(induk["kelompok_usia"]),
                daftar_kode_bahan=katalog.kode_bahan_sah,
            )
        except AiTidakTersediaError as exc:
            raise GalatApi(
                503, "AI_TIDAK_TERSEDIA", "Asisten sedang tidak tersedia. Gunakan pilihan cepat."
            ) from exc
        sumber_tafsir = hasil_tafsir.sumber_tafsir
        tidak_dipahami = list(hasil_tafsir.tidak_dipahami)
        dipahami, ditolak = validasi_perubahan(
            list(hasil_tafsir.dipahami), teks_bersih, katalog.kode_bahan_sah
        )
        tidak_dipahami.extend(ditolak)
        if hasil_tafsir.tanda_bahaya:
            return _respons_bahaya(tidak_dipahami, sumber_tafsir)

    if any(p.jenis == "TANDA_BAHAYA" for p in dipahami):
        return _respons_bahaya(tidak_dipahami, sumber_tafsir)
    if not dipahami:
        return AsistenTafsirResponse(
            dipahami=[],
            tidak_dipahami=tidak_dipahami,
            tanda_bahaya=False,
            usulan=None,
            sumber_tafsir=sumber_tafsir,  # type: ignore[arg-type]
        )

    kendala_lama = dict(induk["kendala"]) if isinstance(induk.get("kendala"), Mapping) else {}
    dilarang_sesi = [str(b).strip().lower() for b in (sesi_aktif.get("bahan_dilarang") or [])]
    kendala_lama["bahan_dilarang"] = sorted(
        {str(b).strip().lower() for b in kendala_lama.get("bahan_dilarang", []) if str(b).strip()}
        | {b for b in dilarang_sesi if b}
    )
    kendala_baru, anggaran_baru, _ = terapkan_perubahan(
        kendala_lama,
        dipahami,
        int(induk["anggaran_harian_rp"]),
        katalog.peta_kelompok_alergen,
        gram_per_satuan=katalog.gram_per_satuan,
    )

    pengaturan = ambil_pengaturan()
    mulai_m = kendala_lama.get("mulai")
    mulai_efektif = hitung_mulai_efektif(
        date.fromisoformat(mulai_m) if isinstance(mulai_m, str) else None,
        katalog.pedagang_batas,
        sekarang_utc,
        pengaturan.zona_waktu,
    )
    kendala_simpan, permintaan, _ = susun_kendala_dan_permintaan(
        kelompok_usia=str(induk["kelompok_usia"]),
        minum_asi=bool(induk["minum_asi"]),
        anggaran_harian_rp=anggaran_baru,
        kas_per_belanja_rp=int(induk["kas_per_belanja_rp"]),
        punya_kulkas=bool(kendala_baru.get("punya_kulkas", False)),
        alergen_dibuang=kendala_baru.get("alergen_dibuang", []),
        alergen_belum_pernah=kendala_baru.get("alergen_belum_pernah", []),
        bahan_dihindari=kendala_baru.get("bahan_dihindari", []),
        bahan_dilarang=[*(kendala_baru.get("bahan_dilarang", [])), *dilarang_sesi],
        stok_rumah=normalisasi_stok_rumah(kendala_baru.get("stok_rumah", [])),
        mulai=mulai_efektif,
        versi_aturan=str(induk["versi_aturan"]),
        versi_aktif=katalog.versi_aktif,
    )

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
    rencana_baru_id = await anyio.to_thread.run_sync(
        partial(
            _simpan_usulan_sync,
            sesi_id=sesi_aktif["id"],
            induk=induk,
            payload=payload,
            anggaran_baru=anggaran_baru,
            kendala_baru=kendala_simpan,
            hasil_dict=hasil_dict,
            kedaluwarsa_at=kedaluwarsa_at,
        )
    )
    lama_dict = dict(induk["hasil"]) if isinstance(induk.get("hasil"), Mapping) else {}
    if "hari_hewani" not in lama_dict:
        lama_dict["hari_hewani"] = hitung_hari_hewani_hasil(lama_dict, katalog.resep_hewani_kode)
    return AsistenTafsirResponse(
        dipahami=[p.ke_dict() for p in dipahami],
        tidak_dipahami=tidak_dipahami,
        tanda_bahaya=False,
        usulan=UsulanRencana(
            rencana_id=rencana_baru_id,
            status_kelayakan=hasil_dict["status_kelayakan"],
            banding=BandingRencana(**bandingkan_rencana(lama_dict, hasil_dict)),
        ),
        sumber_tafsir=sumber_tafsir,  # type: ignore[arg-type]
    )
