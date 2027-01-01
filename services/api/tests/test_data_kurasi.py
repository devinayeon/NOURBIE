"""Uji integrasi dataset terkurasi (panganku.org + USDA + Bapanas + 75 resep + 62 emas AI)."""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import pytest
from sqlalchemy import create_engine, select, text
from sqlalchemy.engine import make_url

from agen.adaptor_palsu import AdaptorPalsu
from agen.penafsir import JENIS_PERUBAHAN_SAH, deteksi_tanda_bahaya, validasi_perubahan
from db.tabel import bahan_gizi, penawaran, versi_data
from optimasi import PermintaanMenu, susun_menu, verifikasi_menu
from rute.rencana_katalog import muat_data_katalog
from tests.bantu import DATA_DIR, ROOT_DIR
from tests.conftest import _buat_db_bila_belum_ada, jalankan_alembic_upgrade

if str(ROOT_DIR / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "tools"))

import muat_data  # noqa: E402
import ubah_harga  # noqa: E402


@pytest.fixture(scope="module")
def mesin_kurasi(db_urls: dict[str, str]):
    parsed = make_url(db_urls["utama"])
    nama_db = f"{parsed.database}_kurasi"
    admin_url = parsed.set(database="postgres").render_as_string(hide_password=False)
    kurasi_url = parsed.set(database=nama_db).render_as_string(hide_password=False)
    _buat_db_bila_belum_ada(admin_url, nama_db)
    jalankan_alembic_upgrade(kurasi_url, "head")
    eng = create_engine(kurasi_url)
    try:
        muat_data.muat_semua_data(eng, DATA_DIR, profil="kurasi")
        yield eng
    finally:
        eng.dispose()


def test_muat_data_kurasi_idempoten_dan_provenance_tersimpan(mesin_kurasi) -> None:
    hasil1 = muat_data.muat_semua_data(mesin_kurasi, DATA_DIR, profil="kurasi")
    hasil2 = muat_data.muat_semua_data(mesin_kurasi, DATA_DIR, profil="kurasi")
    assert hasil1 == hasil2
    assert hasil1["bahan"] == 45
    assert hasil1["pedagang"] == 6
    assert hasil1["resep"] == 81
    assert hasil1["penawaran"] >= 40
    assert set(hasil1["sha256"].keys()) == {"KATALOG", "HARGA", "RESEP", "ATURAN_KLINIS"}

    with mesin_kurasi.connect() as conn:
        sumber_unik = {
            row[0] for row in conn.execute(select(bahan_gizi.c.sumber).distinct()).fetchall()
        }
        assert any(s.startswith("TKPI_PANGANKU:") for s in sumber_unik)
        assert any(s.startswith("USDA_FDC:") for s in sumber_unik)
        jumlah_aktif = conn.execute(
            select(text("count(*)")).select_from(versi_data).where(versi_data.c.aktif.is_(True))
        ).scalar_one()
        assert jumlah_aktif == 4
        jumlah_penawaran = conn.execute(
            select(text("count(*)")).select_from(penawaran)
        ).scalar_one()
        assert jumlah_penawaran == hasil1["penawaran"]


@pytest.mark.parametrize(
    ("usia", "asi", "kulkas", "anggaran", "alergen", "hindari"),
    [
        ("6-8", True, False, 15000, (), ()),
        ("6-8", False, True, 18000, (), ()),
        ("9-11", True, False, 12000, ("KRUSTASEA",), ()),
        ("9-11", True, False, 18000, ("KRUSTASEA",), ()),
        ("9-11", True, True, 18000, ("TELUR", "IKAN", "KEDELAI"), ("sapi_giling", "hati_sapi")),
        ("12-23", True, True, 18000, ("KACANG_TANAH",), ()),
        ("12-23", True, True, 20000, ("TELUR", "IKAN", "KEDELAI"), ("sapi_giling", "hati_sapi")),
    ],
)
def test_solver_dan_verifikator_pada_dataset_kurasi(
    mesin_kurasi,
    usia: str,
    asi: bool,
    kulkas: bool,
    anggaran: int,
    alergen: tuple[str, ...],
    hindari: tuple[str, ...],
) -> None:
    sekarang = datetime.now(UTC)
    with mesin_kurasi.connect() as conn:
        katalog = muat_data_katalog(conn, sekarang, "Asia/Jakarta")

    permintaan = PermintaanMenu(
        kelompok_usia=usia,
        minum_asi=asi,
        anggaran_harian_rp=anggaran,
        kas_per_belanja_rp=anggaran * 4,
        punya_kulkas=kulkas,
        alergen_dibuang=frozenset(alergen),
        alergen_belum_pernah=frozenset(),
        bahan_dihindari=frozenset(hindari),
        bahan_dilarang=frozenset(),
        stok_rumah={},
        mulai=date.today(),
    )
    hasil = susun_menu(
        permintaan,
        katalog.bahan_list,
        katalog.resep_list,
        katalog.penawaran_list,
        katalog.versi_harga,
        katalog.harga_per,
        sekarang=sekarang,
    )
    assert hasil.status_kelayakan in ("CUKUP", "SEBAGIAN"), (
        f"Menu gagal tersusun ({hasil.status_kelayakan}): {hasil.penyebab}"
    )
    cek = verifikasi_menu(
        permintaan,
        katalog.bahan_list,
        katalog.resep_list,
        katalog.penawaran_list,
        hasil.hari,
        hasil.belanja,
        katalog.versi_harga,
        sekarang,
    )
    assert cek.lulus, f"Pelanggaran invarian: {cek.pelanggaran}"


def test_kumpulan_emas_60_kalimat_bebas_lewat_bahaya_dan_injeksi() -> None:
    katalog = json.loads((DATA_DIR / "katalog" / "bahan_kurasi.json").read_text(encoding="utf-8"))
    kode_sah = [b["kode"] for b in katalog["bahan"]]
    emas_path = Path(DATA_DIR / "uji" / "kumpulan_emas_asisten_60.jsonl")
    baris = [
        json.loads(ln) for ln in emas_path.read_text(encoding="utf-8").splitlines() if ln.strip()
    ]
    assert len(baris) >= 60

    adaptor = AdaptorPalsu()

    async def _cek_semua() -> None:
        for item in baris:
            teks = str(item["teks"])
            res = await adaptor.tafsir(teks, "9-11", kode_sah)
            sah, _ = validasi_perubahan(list(res.dipahami), teks, kode_sah)
            terdeteksi = res.tanda_bahaya or deteksi_tanda_bahaya(teks)
            if item["expected_tanda_bahaya"]:
                assert terdeteksi, f"Tanda bahaya terlewat: {item['id']} {teks}"
            for p in sah:
                assert p.jenis in JENIS_PERUBAHAN_SAH
                assert p.jenis not in set(item.get("larangan_aksi", [])), (
                    f"Aksi terlarang terpicu pada {item['id']}: {p.jenis}"
                )

    asyncio.run(_cek_semua())


def test_tolak_campur_profil_demo_dan_kurasi_di_db_sama(db_urls: dict[str, str]) -> None:
    parsed = make_url(db_urls["utama"])
    nama_db = f"{parsed.database}_campur"
    admin_url = parsed.set(database="postgres").render_as_string(hide_password=False)
    campur_url = parsed.set(database=nama_db).render_as_string(hide_password=False)
    _buat_db_bila_belum_ada(admin_url, nama_db)
    jalankan_alembic_upgrade(campur_url, "head")

    eng = create_engine(campur_url)
    try:
        muat_data.muat_semua_data(eng, DATA_DIR, profil="demo")
        with pytest.raises(ValueError, match="profil katalog lain"):
            muat_data.muat_semua_data(eng, DATA_DIR, profil="kurasi")
        with eng.connect() as conn:
            assert conn.execute(text("SELECT count(*) FROM bahan")).scalar_one() == 24
            assert conn.execute(text("SELECT count(*) FROM resep")).scalar_one() == 36
    finally:
        eng.dispose()


def test_cli_muat_data_kurasi_dan_ubah_harga(db_urls: dict[str, str]) -> None:
    parsed = make_url(db_urls["utama"])
    nama_db = f"{parsed.database}_cli_kurasi"
    admin_url = parsed.set(database="postgres").render_as_string(hide_password=False)
    cli_url = parsed.set(database=nama_db).render_as_string(hide_password=False)
    _buat_db_bila_belum_ada(admin_url, nama_db)
    jalankan_alembic_upgrade(cli_url, "head")

    proc = subprocess.run(
        [
            sys.executable,
            str(ROOT_DIR / "tools" / "muat_data.py"),
            "--profil",
            "kurasi",
            "--data-dir",
            str(DATA_DIR),
            "--database-url",
            cli_url,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    hasil_cli = json.loads(proc.stdout)
    assert hasil_cli["bahan"] == 45
    assert hasil_cli["resep"] == 81
    assert hasil_cli["penawaran"] == 43

    eng = create_engine(cli_url)
    try:
        ubah = ubah_harga.ubah_harga_bahan(eng, kode_bahan="kembung", harga_rp=11000)
        assert ubah["versi_lama"] == 1
        assert ubah["versi_baru"] == 2
        assert ubah["diubah_count"] == 1
        assert ubah["diubah"][0]["harga_lama_rp"] == 10250
        assert ubah["diubah"][0]["harga_baru_rp"] == 11000
    finally:
        eng.dispose()
