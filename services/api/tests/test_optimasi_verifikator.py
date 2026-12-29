"""Uji mutasi negatif membuktikan verifikator menangkap INV-01..05 dan INV-11..13."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

from optimasi import (
    BahanInfo,
    BelanjaHari,
    HariMenu,
    ItemBelanja,
    PenawaranInfo,
    PermintaanMenu,
    ResepBahanInfo,
    ResepInfo,
    SajianHari,
    verifikasi_menu,
)

_SEKARANG = datetime(2026, 12, 24, 3, 0, tzinfo=UTC)
_MULAI = date(2026, 12, 25)


def _baseline():
    bahan = [
        BahanInfo(
            id=1,
            kode="beras",
            nama="Beras",
            kelompok="POKOK",
            jenis_hewani=None,
            faktor_bdd=1.0,
            tahan_hari_ruang=30,
            tahan_hari_kulkas=30,
            usia_min_bulan=6,
            maks_gram_per_hari=100,
            maks_kali_per_minggu=21,
            gizi_per_100g={"ENERGI_KKAL": 350.0, "PROTEIN_G": 8.0, "SENG_MG": 0.5},
        ),
        BahanInfo(
            id=2,
            kode="hati_ayam",
            nama="Hati Ayam",
            kelompok="HEWANI",
            jenis_hewani="UNGGAS",
            faktor_bdd=1.0,
            tahan_hari_ruang=1,
            tahan_hari_kulkas=2,
            usia_min_bulan=6,
            maks_gram_per_hari=8,
            maks_kali_per_minggu=1,
            gizi_per_100g={"ENERGI_KKAL": 260.0, "VIT_A_PRAFORM_MCG": 4957.0, "SENG_MG": 3.4},
        ),
        BahanInfo(
            id=3,
            kode="minyak_sawit",
            nama="Minyak",
            kelompok="LEMAK",
            jenis_hewani=None,
            faktor_bdd=1.0,
            tahan_hari_ruang=30,
            tahan_hari_kulkas=30,
            usia_min_bulan=6,
            maks_gram_per_hari=10,
            maks_kali_per_minggu=21,
            gizi_per_100g={"ENERGI_KKAL": 884.0, "VIT_A_PRAFORM_MCG": 1350.0},
        ),
        BahanInfo(
            id=4,
            kode="kembung",
            nama="Kembung",
            kelompok="HEWANI",
            jenis_hewani="IKAN",
            faktor_bdd=1.0,
            tahan_hari_ruang=1,
            tahan_hari_kulkas=2,
            usia_min_bulan=6,
            maks_gram_per_hari=50,
            maks_kali_per_minggu=7,
            gizi_per_100g={"ENERGI_KKAL": 125.0, "PROTEIN_G": 21.0, "SENG_MG": 1.1},
            alergen=frozenset({"IKAN"}),
        ),
        BahanInfo(
            id=5,
            kode="tempe",
            nama="Tempe",
            kelompok="NABATI",
            jenis_hewani=None,
            faktor_bdd=1.0,
            tahan_hari_ruang=7,
            tahan_hari_kulkas=7,
            usia_min_bulan=6,
            maks_gram_per_hari=50,
            maks_kali_per_minggu=14,
            gizi_per_100g={"ENERGI_KKAL": 200.0, "PROTEIN_G": 20.0, "SENG_MG": 1.7},
            alergen=frozenset({"KEDELAI"}),
        ),
    ]
    resep = [
        ResepInfo(
            id=i,
            kode=f"beras-{i}",
            nama=f"Beras {i}",
            slot="UTAMA",
            kelompok_usia="6-8",
            tekstur="LUMAT",
            bahan=(ResepBahanInfo(bahan_id=1, gram_bdd=20.0),),
        )
        for i in range(1, 5)
    ]
    penawaran = [
        PenawaranInfo(
            id=1,
            pedagang_id=1,
            pedagang_kode="warung-a",
            bahan_id=1,
            nama_kemasan="500 g",
            isi_gram=500,
            harga_rp=5000,
            tersedia=True,
            diamati_pada=_SEKARANG,
            berlaku_sampai=_SEKARANG + timedelta(days=10),
            versi_harga=1,
        )
    ]
    req = PermintaanMenu(
        kelompok_usia="6-8",
        minum_asi=True,
        anggaran_harian_rp=10000,
        kas_per_belanja_rp=50000,
        punya_kulkas=True,
        mulai=_MULAI,
    )
    hari = [
        HariMenu(
            tanggal=_MULAI + timedelta(days=d),
            sajian=(SajianHari(slot="UTAMA", resep=f"beras-{(d % 4) + 1}", porsi=1.0),),
        )
        for d in range(7)
    ]
    belanja = [
        BelanjaHari(
            tanggal=_MULAI,
            pedagang="warung-a",
            subtotal_rp=5000,
            item=(
                ItemBelanja(
                    penawaran_id=1,
                    bahan="beras",
                    nama="Beras",
                    kemasan="500 g",
                    jumlah=1,
                    harga_rp=5000,
                ),
            ),
        )
    ]
    cek = verifikasi_menu(req, bahan, resep, penawaran, hari, belanja, 1, _SEKARANG)
    assert cek.lulus, cek.pelanggaran
    return req, bahan, resep, penawaran, hari, belanja


def _harus_gagal(prefix: str, req, bahan, resep, penawaran, hari, belanja) -> None:
    cek = verifikasi_menu(req, bahan, resep, penawaran, hari, belanja, 1, _SEKARANG)
    assert not cek.lulus, f"Seharusnya gagal {prefix}"
    assert any(p.startswith(prefix) for p in cek.pelanggaran), cek.pelanggaran


def test_mutasi_inv01_alergen_dibuang() -> None:
    req, bahan, resep, penawaran, hari, belanja = _baseline()
    resep_ikan = [
        *resep,
        ResepInfo(
            id=9,
            kode="ikan-uji",
            nama="Ikan Uji",
            slot="UTAMA",
            kelompok_usia="6-8",
            tekstur="LUMAT",
            bahan=(ResepBahanInfo(bahan_id=4, gram_bdd=15.0),),
        ),
    ]
    hari[0] = HariMenu(tanggal=_MULAI, sajian=(SajianHari("UTAMA", "ikan-uji", 1.0),))
    req_dibuang = replace(req, alergen_dibuang=frozenset({"IKAN"}))
    _harus_gagal("INV-01", req_dibuang, bahan, resep_ikan, penawaran, hari, belanja)


def test_mutasi_inv02_subtotal_dan_anggaran() -> None:
    req, bahan, resep, penawaran, hari, belanja = _baseline()
    belanja_salah = [replace(belanja[0], subtotal_rp=9999)]
    _harus_gagal("INV-02", req, bahan, resep, penawaran, hari, belanja_salah)
    req_sempit = replace(req, anggaran_harian_rp=100)
    _harus_gagal("INV-02", req_sempit, bahan, resep, penawaran, hari, belanja)


def test_mutasi_inv03_vit_a_melebihi_600_mcg() -> None:
    req, bahan, resep, penawaran, hari, belanja = _baseline()
    bahan_tinggi = [
        replace(b, gizi_per_100g={**b.gizi_per_100g, "VIT_A_PRAFORM_MCG": 5000.0})
        if b.id == 1
        else b
        for b in bahan
    ]
    _harus_gagal("INV-03", req, bahan_tinggi, resep, penawaran, hari, belanja)


def test_mutasi_inv04_pemakaian_melebihi_stok() -> None:
    req, bahan, resep, penawaran, hari, _ = _baseline()
    _harus_gagal("INV-04", req, bahan, resep, penawaran, hari, [])


def test_mutasi_inv05_jumlah_kemasan_boolean_dan_nol() -> None:
    req, bahan, resep, penawaran, hari, belanja = _baseline()
    item_bool = replace(belanja[0].item[0], jumlah=True)  # type: ignore[arg-type]
    belanja_bool = [replace(belanja[0], item=(item_bool,))]
    _harus_gagal("INV-05", req, bahan, resep, penawaran, hari, belanja_bool)
    item_nol = replace(belanja[0].item[0], jumlah=0)
    belanja_nol = [replace(belanja[0], item=(item_nol,))]
    _harus_gagal("INV-05", req, bahan, resep, penawaran, hari, belanja_nol)


def test_mutasi_inv11_dua_alergen_belum_pernah() -> None:
    req, bahan, resep, penawaran, hari, belanja = _baseline()
    resep_baru = [
        *resep,
        ResepInfo(
            id=10,
            kode="ikan-tempe",
            nama="Ikan Tempe",
            slot="UTAMA",
            kelompok_usia="6-8",
            tekstur="LUMAT",
            bahan=(
                ResepBahanInfo(bahan_id=4, gram_bdd=10.0),
                ResepBahanInfo(bahan_id=5, gram_bdd=10.0),
            ),
        ),
    ]
    hari[0] = HariMenu(tanggal=_MULAI, sajian=(SajianHari("UTAMA", "ikan-tempe", 1.0),))
    req_baru = replace(req, alergen_belum_pernah=frozenset({"IKAN", "KEDELAI"}))
    _harus_gagal("INV-11", req_baru, bahan, resep_baru, penawaran, hari, belanja)


def test_mutasi_inv12_pengulangan_resep_berlebih_dan_tekstur_salah() -> None:
    req, bahan, resep, penawaran, hari, belanja = _baseline()
    hari_ulang = [
        HariMenu(tanggal=_MULAI + timedelta(days=d), sajian=(SajianHari("UTAMA", "beras-1", 1.0),))
        for d in range(7)
    ]
    _harus_gagal("INV-12", req, bahan, resep, penawaran, hari_ulang, belanja)
    resep_salah = [replace(r, tekstur="KELUARGA") if r.id == 1 else r for r in resep]
    _harus_gagal("INV-12", req, bahan, resep_salah, penawaran, hari, belanja)


def test_mutasi_inv13_hati_lebih_dari_sekali_seminggu() -> None:
    req, bahan, resep, penawaran, hari, belanja = _baseline()
    resep_hati = [
        *resep,
        ResepInfo(
            id=11,
            kode="hati-uji",
            nama="Hati Uji",
            slot="UTAMA",
            kelompok_usia="6-8",
            tekstur="LUMAT",
            bahan=(ResepBahanInfo(bahan_id=2, gram_bdd=8.0),),
        ),
    ]
    hari[0] = HariMenu(tanggal=_MULAI, sajian=(SajianHari("UTAMA", "hati-uji", 1.0),))
    hari[1] = HariMenu(
        tanggal=_MULAI + timedelta(days=1), sajian=(SajianHari("UTAMA", "hati-uji", 1.0),)
    )
    _harus_gagal("INV-13", req, bahan, resep_hati, penawaran, hari, belanja)
