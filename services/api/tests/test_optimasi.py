"""Uji properti Hypothesis, katalog data/ nyata, AST verifikator, dan batas node_limit."""

from __future__ import annotations

import ast
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from optimasi import (
    BahanInfo,
    PenawaranInfo,
    PermintaanMenu,
    ResepBahanInfo,
    ResepInfo,
    SolverLamaError,
    saring_data,
    selesaikan_model,
    susun_menu,
    verifikasi_menu,
)
from tests.bantu import muat_katalog_json

_SEKARANG = datetime(2026, 12, 24, 3, 0, tzinfo=UTC)
_MULAI = date(2026, 12, 25)
_VERIFIKATOR_PATH = Path(__file__).resolve().parents[1] / "optimasi" / "verifikator.py"


def test_ast_verifikator_tidak_mengimpor_model_atau_formulasi() -> None:
    pohon = ast.parse(_VERIFIKATOR_PATH.read_text(encoding="utf-8"))
    terlarang = {"model", "_formulasi"}
    for simpul in ast.walk(pohon):
        if isinstance(simpul, ast.Import):
            for alias in simpul.names:
                bagian = set(alias.name.split("."))
                assert not (bagian & terlarang), alias.name
        elif isinstance(simpul, ast.ImportFrom):
            modul = simpul.module or ""
            bagian = set(modul.split("."))
            assert not (bagian & terlarang), modul
            for alias in simpul.names:
                assert alias.name not in terlarang, alias.name


@pytest.mark.parametrize("usia", ["6-8", "9-11", "12-23"])
@pytest.mark.parametrize("minum_asi", [True, False])
@pytest.mark.parametrize("punya_kulkas", [True, False])
def test_katalog_data_nyata_lulus_verifikator(
    usia: str, minum_asi: bool, punya_kulkas: bool
) -> None:
    bahan_l, resep_l, pen_l, versi, harga_per = muat_katalog_json(sekarang=_SEKARANG)
    req = PermintaanMenu(
        kelompok_usia=usia,
        minum_asi=minum_asi,
        anggaran_harian_rp=25000,
        kas_per_belanja_rp=100000,
        punya_kulkas=punya_kulkas,
        mulai=_MULAI,
    )
    hasil = susun_menu(req, bahan_l, resep_l, pen_l, versi, harga_per, sekarang=_SEKARANG)
    assert hasil.status_kelayakan in ("CUKUP", "SEBAGIAN", "TIDAK_LAYAK", "KATALOG_KURANG")
    if hasil.status_kelayakan in ("CUKUP", "SEBAGIAN"):
        assert hasil.total_rp <= hasil.batas_rp
        assert len(hasil.hari) == 7
        cek = verifikasi_menu(
            req, bahan_l, resep_l, pen_l, hasil.hari, hasil.belanja, versi, sekarang=_SEKARANG
        )
        assert cek.lulus, cek.pelanggaran


def test_cukup_tidak_diturunkan_oleh_folat_atau_kalsium() -> None:
    # Fixture kecil: semua nutrien penurun status tercapai, tetapi folat dan kalsium 0.
    bahan_l = [
        BahanInfo(
            id=1,
            kode="beras",
            nama="Beras Fortifikasi Uji",
            kelompok="HEWANI",
            jenis_hewani="UNGGAS",
            faktor_bdd=1.0,
            tahan_hari_ruang=30,
            tahan_hari_kulkas=30,
            usia_min_bulan=6,
            maks_gram_per_hari=200,
            maks_kali_per_minggu=21,
            gizi_per_100g={
                "ENERGI_KKAL": 100.0,
                "PROTEIN_G": 6.0,
                "LEMAK_G": 3.0,
                "BESI_MG": 11.0,
                "SENG_MG": 1.6,
                "KALSIUM_MG": 0.0,
                "FOLAT_MCG": 0.0,
                "VIT_A_PRAFORM_MCG": 100.0,
                "VIT_C_MG": 20.0,
            },
        )
    ]
    resep_l = [
        ResepInfo(
            id=i,
            kode=f"r-{i}",
            nama=f"Resep {i}",
            slot="UTAMA",
            kelompok_usia="6-8",
            tekstur="LUMAT",
            bahan=(ResepBahanInfo(bahan_id=1, gram_bdd=100.0, takaran_rt="1 mangkuk"),),
        )
        for i in range(1, 8)
    ]
    pen_l = [
        PenawaranInfo(
            id=1,
            pedagang_id=1,
            pedagang_kode="uji",
            bahan_id=1,
            nama_kemasan="1 kg",
            isi_gram=1000,
            harga_rp=5000,
            tersedia=True,
            diamati_pada=_SEKARANG,
            berlaku_sampai=_SEKARANG + timedelta(days=30),
            versi_harga=1,
        )
    ]
    req = PermintaanMenu(
        kelompok_usia="6-8",
        minum_asi=True,
        anggaran_harian_rp=20000,
        kas_per_belanja_rp=100000,
        punya_kulkas=True,
        mulai=_MULAI,
    )
    hasil = susun_menu(req, bahan_l, resep_l, pen_l, 1, "2026-12-24", sekarang=_SEKARANG)
    assert hasil.status_kelayakan == "CUKUP"
    kurang = {k.nutrien for k in hasil.kekurangan}
    assert "KALSIUM_MG" in kurang
    assert "FOLAT_MCG" in kurang


def test_inv08_deterministik_dan_batas_node_limit() -> None:
    bahan_l, resep_l, pen_l, versi, harga_per = muat_katalog_json(sekarang=_SEKARANG)
    req = PermintaanMenu(
        kelompok_usia="9-11",
        minum_asi=True,
        anggaran_harian_rp=22000,
        kas_per_belanja_rp=90000,
        punya_kulkas=True,
        mulai=_MULAI,
    )
    h1 = susun_menu(req, bahan_l, resep_l, pen_l, versi, harga_per, sekarang=_SEKARANG)
    h2 = susun_menu(req, bahan_l, resep_l, pen_l, versi, harga_per, sekarang=_SEKARANG)
    assert h1 == h2

    saring = saring_data(req, bahan_l, resep_l, pen_l, versi, _SEKARANG)
    with pytest.raises(SolverLamaError) as exc_info:
        selesaikan_model(
            req,
            saring,
            node_limit_tahap1=1,
            node_limit_tahap2_4=1,
            node_limit_cek_katalog=1,
            node_limit_biaya_min=1,
            time_limit_tahap1=0.0001,
            time_limit_tahap2_4=0.0001,
            time_limit_cek_katalog=0.0001,
            time_limit_biaya_min=0.0001,
        )
    assert exc_info.value.sebab == "BATAS_WAKTU"


@settings(
    max_examples=12,
    derandomize=True,
    deadline=None,
    suppress_health_check=[HealthCheck.too_slow],
)
@given(
    usia=st.sampled_from(["6-8", "9-11", "12-23"]),
    asi=st.booleans(),
    kulkas=st.booleans(),
    alergen=st.frozensets(st.sampled_from(["TELUR", "IKAN", "KEDELAI", "KRUSTASEA"]), max_size=2),
    anggaran=st.sampled_from([15000, 22000, 30000]),
)
def test_hypothesis_inv01_sampai_inv13(
    usia: str, asi: bool, kulkas: bool, alergen: frozenset[str], anggaran: int
) -> None:
    bahan_l, resep_l, pen_l, versi, harga_per = muat_katalog_json(sekarang=_SEKARANG)
    req = PermintaanMenu(
        kelompok_usia=usia,
        minum_asi=asi,
        anggaran_harian_rp=anggaran,
        kas_per_belanja_rp=120000,
        punya_kulkas=kulkas,
        alergen_dibuang=alergen,
        mulai=_MULAI,
    )
    hasil = susun_menu(req, bahan_l, resep_l, pen_l, versi, harga_per, sekarang=_SEKARANG)
    if hasil.status_kelayakan in ("CUKUP", "SEBAGIAN"):
        assert hasil.total_rp == sum(b.subtotal_rp for b in hasil.belanja)
        assert hasil.total_rp <= hasil.batas_rp
        cek = verifikasi_menu(
            req, bahan_l, resep_l, pen_l, hasil.hari, hasil.belanja, versi, sekarang=_SEKARANG
        )
        assert cek.lulus, cek.pelanggaran


@settings(
    max_examples=10,
    derandomize=True,
    deadline=None,
    suppress_health_check=[HealthCheck.too_slow],
)
@given(
    dasar=st.frozensets(st.sampled_from(["TELUR", "IKAN", "KEDELAI"]), max_size=1),
    tambah=st.sampled_from(["TELUR", "IKAN", "KEDELAI", "KRUSTASEA"]),
)
def test_inv07_menambah_alergen_tidak_menambah_bahan(dasar: frozenset[str], tambah: str) -> None:
    bahan_l, resep_l, pen_l, versi, _ = muat_katalog_json(sekarang=_SEKARANG)
    req_a = PermintaanMenu(
        kelompok_usia="9-11",
        minum_asi=True,
        anggaran_harian_rp=25000,
        kas_per_belanja_rp=100000,
        punya_kulkas=True,
        alergen_dibuang=dasar,
        mulai=_MULAI,
    )
    req_b = PermintaanMenu(
        kelompok_usia="9-11",
        minum_asi=True,
        anggaran_harian_rp=25000,
        kas_per_belanja_rp=100000,
        punya_kulkas=True,
        alergen_dibuang=dasar | {tambah},
        mulai=_MULAI,
    )
    sa = saring_data(req_a, bahan_l, resep_l, pen_l, versi, _SEKARANG)
    sb = saring_data(req_b, bahan_l, resep_l, pen_l, versi, _SEKARANG)
    boleh_a = {r.kode for r in sa.resep_valid}
    boleh_b = {r.kode for r in sb.resep_valid}
    assert boleh_b.issubset(boleh_a)
    assert sb.bahan_tersedia_ids.issubset(sa.bahan_tersedia_ids)


def test_inv06_menaikkan_anggaran_tidak_memperburuk_kekurangan() -> None:
    bahan_l, resep_l, pen_l, versi, harga_per = muat_katalog_json(sekarang=_SEKARANG)
    req_rendah = PermintaanMenu(
        kelompok_usia="9-11",
        minum_asi=True,
        anggaran_harian_rp=12000,
        kas_per_belanja_rp=100000,
        punya_kulkas=True,
        mulai=_MULAI,
    )
    req_tinggi = PermintaanMenu(
        kelompok_usia="9-11",
        minum_asi=True,
        anggaran_harian_rp=30000,
        kas_per_belanja_rp=150000,
        punya_kulkas=True,
        mulai=_MULAI,
    )
    h_rendah = susun_menu(req_rendah, bahan_l, resep_l, pen_l, versi, harga_per, sekarang=_SEKARANG)
    h_tinggi = susun_menu(req_tinggi, bahan_l, resep_l, pen_l, versi, harga_per, sekarang=_SEKARANG)
    urutan = {"KATALOG_KURANG": 0, "TIDAK_LAYAK": 1, "SEBAGIAN": 2, "CUKUP": 3}
    assert urutan[h_tinggi.status_kelayakan] >= urutan[h_rendah.status_kelayakan]
    if h_rendah.status_kelayakan in ("CUKUP", "SEBAGIAN") and h_tinggi.status_kelayakan in (
        "CUKUP",
        "SEBAGIAN",
    ):
        assert len(h_tinggi.kekurangan) <= len(h_rendah.kekurangan)
