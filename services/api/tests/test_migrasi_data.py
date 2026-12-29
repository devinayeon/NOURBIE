"""Uji migrasi Alembic bolak-balik, idempotensi muat_data, US-19, dan ubah_harga."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.engine import Engine, make_url

from db.tabel import metadata, penawaran, versi_data
from tests.bantu import DATA_DIR, ROOT_DIR
from tests.conftest import (
    _buat_db_bila_belum_ada,
    jalankan_alembic_downgrade,
    jalankan_alembic_upgrade,
)

if str(ROOT_DIR / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "tools"))

import muat_data  # noqa: E402
import ubah_harga  # noqa: E402


def _baca_katalog() -> dict:
    return json.loads((DATA_DIR / "katalog" / "bahan_demo.json").read_text(encoding="utf-8"))


def test_alembic_upgrade_downgrade_upgrade_dan_kolom_cocok(db_urls: dict[str, str]) -> None:
    parsed = make_url(db_urls["utama"])
    nama_db = f"{parsed.database}_migrasi"
    admin_url = parsed.set(database="postgres").render_as_string(hide_password=False)
    migrasi_url = parsed.set(database=nama_db).render_as_string(hide_password=False)
    _buat_db_bila_belum_ada(admin_url, nama_db)

    jalankan_alembic_upgrade(migrasi_url, "head")
    jalankan_alembic_downgrade(migrasi_url, "base")
    eng = create_engine(migrasi_url)
    try:
        assert set(inspect(eng).get_table_names()) - {"alembic_version"} == set()
        jalankan_alembic_upgrade(migrasi_url, "head")
        tabel_db = set(inspect(eng).get_table_names()) - {"alembic_version"}
        assert tabel_db == set(metadata.tables.keys())
        assert len(tabel_db) == 20
        insp = inspect(eng)
        for nama, tabel in metadata.tables.items():
            kolom_db = {c["name"] for c in insp.get_columns(nama)}
            assert kolom_db == set(tabel.columns.keys()), nama
    finally:
        eng.dispose()


def test_muat_data_idempoten_dan_ubah_harga_berversi(db_urls: dict[str, str]) -> None:
    parsed = make_url(db_urls["utama"])
    nama_db = f"{parsed.database}_seed"
    admin_url = parsed.set(database="postgres").render_as_string(hide_password=False)
    seed_url = parsed.set(database=nama_db).render_as_string(hide_password=False)
    _buat_db_bila_belum_ada(admin_url, nama_db)
    jalankan_alembic_upgrade(seed_url, "head")

    eng = create_engine(seed_url)
    try:
        hasil1 = muat_data.muat_semua_data(eng, DATA_DIR)
        hasil2 = muat_data.muat_semua_data(eng, DATA_DIR)
        assert hasil1 == hasil2
        assert hasil1["bahan"] == 24
        assert hasil1["pedagang"] == 6
        assert hasil1["resep"] == 36
        assert hasil1["penawaran"] == 21
        assert set(hasil1["sha256"].keys()) == {"KATALOG", "HARGA", "RESEP", "ATURAN_KLINIS"}

        with eng.connect() as conn:
            jumlah_v = conn.execute(text("SELECT count(*) FROM versi_data")).scalar_one()
            jumlah_p = conn.execute(text("SELECT count(*) FROM penawaran")).scalar_one()
            assert jumlah_v == 4
            assert jumlah_p == 21

        ubah = ubah_harga.ubah_harga_bahan(eng, kode_bahan="kembung", harga_rp=12000)
        assert ubah["versi_lama"] == 1
        assert ubah["versi_baru"] == 2
        assert ubah["diubah_count"] == 1
        assert ubah["diubah"][0]["harga_lama_rp"] == 10500
        assert ubah["diubah"][0]["harga_baru_rp"] == 12000

        with eng.connect() as conn:
            aktif = conn.execute(
                select(versi_data.c.versi).where(
                    versi_data.c.jenis == "HARGA", versi_data.c.aktif.is_(True)
                )
            ).scalar_one()
            assert aktif == "2"
            harga_v1 = conn.execute(
                select(penawaran.c.harga_rp).where(
                    penawaran.c.versi_harga == 1, penawaran.c.harga_rp == 10500
                )
            ).scalar_one()
            assert harga_v1 == 10500
    finally:
        eng.dispose()


def test_us19_menolak_nutrien_hilang() -> None:
    kat = copy.deepcopy(_baca_katalog())
    del kat["bahan"][0]["gizi"]["BESI_MG"]
    with pytest.raises(ValueError, match="kekurangan nutrien BESI_MG"):
        muat_data.validasi_katalog(kat)


def test_us19_menolak_sumber_kosong() -> None:
    kat = copy.deepcopy(_baca_katalog())
    kat["sumber"] = "   "
    with pytest.raises(ValueError, match="tidak memiliki sumber gizi"):
        muat_data.validasi_katalog(kat)


def test_us19_menolak_nol_pada_protein_hewani() -> None:
    kat = copy.deepcopy(_baca_katalog())
    for item in kat["bahan"]:
        if item["kelompok"] == "HEWANI":
            item["gizi"]["BESI_MG"] = 0.0
            break
    with pytest.raises(ValueError, match="bernilai 0"):
        muat_data.validasi_katalog(kat)


def test_muat_data_engine_utama_terisi(engine: Engine) -> None:
    with engine.connect() as conn:
        jml_bahan = conn.execute(text("SELECT count(*) FROM bahan")).scalar_one()
        jml_resep = conn.execute(text("SELECT count(*) FROM resep")).scalar_one()
        assert jml_bahan == 24
        assert jml_resep == 36
    assert Path(DATA_DIR / "aturan" / "aturan_klinis_demo.json").is_file()
