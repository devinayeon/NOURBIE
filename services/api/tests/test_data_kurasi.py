"""Uji integrasi dataset terkurasi (panganku.org + USDA + Bapanas + 75 resep + 62 emas AI)."""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
from collections.abc import Iterator
from datetime import UTC, date, datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, text
from sqlalchemy.engine import Engine, make_url

from agen.adaptor_palsu import AdaptorPalsu
from agen.penafsir import JENIS_PERUBAHAN_SAH, deteksi_tanda_bahaya, validasi_perubahan
from db.mesin import atur_mesin_untuk_uji
from db.tabel import bahan_gizi, penawaran, versi_data
from konfigurasi import reset_pengaturan
from main import buat_aplikasi
from optimasi import PermintaanMenu, susun_menu, verifikasi_menu
from rute.rencana_katalog import muat_data_katalog
from tests.bantu import (
    DATA_DIR,
    ROOT_DIR,
    auth_headers,
    buat_rencana_api,
    buat_sesi_api,
    buat_snapshot_api,
    setujui_pesanan_api,
    waktu_iso_utc,
)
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


@pytest.fixture()
def client_kurasi(mesin_kurasi: Engine, engine: Engine) -> Iterator[TestClient]:
    """TestClient FastAPI yang mengarah ke database profil kurasi secara terisolasi."""
    atur_mesin_untuk_uji(mesin_kurasi)
    app = buat_aplikasi(penafsir=AdaptorPalsu())
    try:
        with TestClient(app) as tc:
            yield tc
    finally:
        atur_mesin_untuk_uji(engine)


def test_prioritas_data_profil_cli_dan_env(
    db_urls: dict[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("DATA_PROFIL", raising=False)
    reset_pengaturan()
    assert muat_data.tentukan_profil_awal(None) == "demo"

    monkeypatch.setenv("DATA_PROFIL", "kurasi")
    reset_pengaturan()
    assert muat_data.tentukan_profil_awal(None) == "kurasi"
    assert muat_data.tentukan_profil_awal("demo") == "demo"

    monkeypatch.setenv("DATA_PROFIL", "tidak_sah")
    reset_pengaturan()
    with pytest.raises(ValueError, match="Profil data tidak dikenal"):
        muat_data.tentukan_profil_awal(None)

    parsed = make_url(db_urls["utama"])
    admin_url = parsed.set(database="postgres").render_as_string(hide_password=False)

    # 1. Env DATA_PROFIL=kurasi tanpa flag --profil -> memuat profil kurasi (45 bahan, 81 resep).
    db_env = f"{parsed.database}_env_kurasi"
    url_env = parsed.set(database=db_env).render_as_string(hide_password=False)
    _buat_db_bila_belum_ada(admin_url, db_env)
    jalankan_alembic_upgrade(url_env, "head")
    env_kurasi = {**os.environ, "DATA_PROFIL": "kurasi"}
    proc_env = subprocess.run(
        [
            sys.executable,
            str(ROOT_DIR / "tools" / "muat_data.py"),
            "--data-dir",
            str(DATA_DIR),
            "--database-url",
            url_env,
        ],
        env=env_kurasi,
        capture_output=True,
        text=True,
        check=True,
    )
    hasil_env = json.loads(proc_env.stdout)
    assert hasil_env["bahan"] == 45
    assert hasil_env["resep"] == 81

    # 2. Flag --profil demo mengalahkan env DATA_PROFIL=kurasi -> memuat profil demo (24, 36).
    db_cli = f"{parsed.database}_cli_override"
    url_cli = parsed.set(database=db_cli).render_as_string(hide_password=False)
    _buat_db_bila_belum_ada(admin_url, db_cli)
    jalankan_alembic_upgrade(url_cli, "head")
    proc_cli = subprocess.run(
        [
            sys.executable,
            str(ROOT_DIR / "tools" / "muat_data.py"),
            "--profil",
            "demo",
            "--data-dir",
            str(DATA_DIR),
            "--database-url",
            url_cli,
        ],
        env=env_kurasi,
        capture_output=True,
        text=True,
        check=True,
    )
    hasil_cli = json.loads(proc_cli.stdout)
    assert hasil_cli["bahan"] == 24
    assert hasil_cli["resep"] == 36


def test_alur_http_penuh_pada_dataset_kurasi(client_kurasi: TestClient) -> None:
    # 1. GET /v1/paket dan /v1/paket/KATALOG/katalog-kurasi-1 + ETag SHA-256
    r_paket = client_kurasi.get("/v1/paket")
    assert r_paket.status_code == 200, r_paket.text
    by_jenis = {item["jenis"]: item for item in r_paket.json()["paket"]}
    assert by_jenis["KATALOG"]["versi"] == "katalog-kurasi-1"
    assert by_jenis["RESEP"]["versi"] == "resep-kurasi-1"
    assert by_jenis["HARGA"]["versi"] == "1"
    assert by_jenis["ATURAN_KLINIS"]["versi"] == "klinis-1.0.0"

    r_kat = client_kurasi.get("/v1/paket/KATALOG/katalog-kurasi-1")
    assert r_kat.status_code == 200, r_kat.text
    assert r_kat.headers.get("etag") == f'"{by_jenis["KATALOG"]["sha256"]}"'
    assert len(r_kat.json()["bahan"]) == 45

    # 2. POST /v1/sesi -> POST /v1/rencana memakai katalog 45 bahan & 81 resep
    tok = buat_sesi_api(client_kurasi)["token"]
    rencana = buat_rencana_api(
        client_kurasi,
        tok,
        kelompok_usia="9-11",
        minum_asi=True,
        punya_kulkas=False,
        anggaran_harian_rp=18000,
        kas_per_belanja_rp=72000,
        alergen_dibuang=["KRUSTASEA"],
    )
    assert len(rencana["hari"]) == 7
    assert len(rencana["belanja"]) >= 1
    assert rencana["total_rp"] <= 18000 * 7

    # 3. POST /v1/asisten/tafsir: tombol cepat, teks alami, dan tanda bahaya
    r_tombol = client_kurasi.post(
        "/v1/asisten/tafsir",
        headers=auth_headers(tok),
        json={
            "rencana_id": rencana["id"],
            "triase_berlaku_sampai": waktu_iso_utc(60 * 24),
            "perubahan": [{"jenis": "UBAH_ANGGARAN", "nilai": 15000}],
        },
    )
    assert r_tombol.status_code == 200, r_tombol.text
    d_tombol = r_tombol.json()
    assert d_tombol["sumber_tafsir"] == "TOMBOL"
    assert d_tombol["tanda_bahaya"] is False
    assert d_tombol["usulan"] is not None

    r_teks = client_kurasi.post(
        "/v1/asisten/tafsir",
        headers=auth_headers(tok),
        json={
            "rencana_id": rencana["id"],
            "triase_berlaku_sampai": waktu_iso_utc(60 * 24),
            "teks": "di rumah masih ada 3 telur",
        },
    )
    assert r_teks.status_code == 200, r_teks.text
    d_teks = r_teks.json()
    assert d_teks["sumber_tafsir"] == "PALSU"
    assert d_teks["tanda_bahaya"] is False
    assert any(
        p["jenis"] == "SUDAH_PUNYA" and p.get("bahan") == "telur_ayam" for p in d_teks["dipahami"]
    )

    r_bahaya = client_kurasi.post(
        "/v1/asisten/tafsir",
        headers=auth_headers(tok),
        json={
            "rencana_id": rencana["id"],
            "triase_berlaku_sampai": waktu_iso_utc(60 * 24),
            "teks": "anak kejang dan lemas sekali",
        },
    )
    assert r_bahaya.status_code == 200, r_bahaya.text
    assert r_bahaya.json()["tanda_bahaya"] is True
    assert r_bahaya.json()["usulan"] is None

    # 4. POST /v1/snapshot -> POST /v1/persetujuan -> GET /v1/pesanan
    snap = buat_snapshot_api(client_kurasi, tok, rencana["id"])
    assert json.loads(snap["isi_teks"])["total_rp"] == rencana["total_rp"]
    _, r_ok = setujui_pesanan_api(client_kurasi, tok, snap)
    assert r_ok.status_code == 201, r_ok.text
    pesanan_dibuat = r_ok.json()["pesanan"]
    assert len(pesanan_dibuat) >= 1

    r_daftar = client_kurasi.get("/v1/pesanan", headers=auth_headers(tok))
    assert r_daftar.status_code == 200, r_daftar.text
    daftar_pesanan = r_daftar.json()["pesanan"]
    assert len(daftar_pesanan) == len(pesanan_dibuat)
    assert sum(int(p["total_rp"]) for p in daftar_pesanan) == rencana["total_rp"]
