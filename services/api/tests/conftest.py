"""Fixture pytest dengan PostgreSQL terisolasi (TEST_DATABASE_URL atau PG 17 sementara)."""

from __future__ import annotations

import os
import shutil
import socket
import subprocess
import tempfile
import time
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Connection, Engine, make_url

from agen.adaptor_palsu import AdaptorPalsu
from db.mesin import atur_mesin_untuk_uji, reset_mesin
from keamanan import reset_pembatas_laju
from konfigurasi import reset_pengaturan
from main import buat_aplikasi

API_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = API_DIR.parents[1]
PG17_BIN = Path(r"C:\Program Files\PostgreSQL\17\bin")


def _cari_port_bebas() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _cari_bin_pg(nama: str) -> str:
    kandidat = PG17_BIN / (f"{nama}.exe" if os.name == "nt" else nama)
    if kandidat.is_file():
        return str(kandidat)
    dari_path = shutil.which(nama)
    if dari_path:
        return dari_path
    raise RuntimeError(f"Biner PostgreSQL '{nama}' tidak ditemukan dan TEST_DATABASE_URL kosong.")


def _hapus_dir_pg(folder: Path) -> None:
    for _ in range(10):
        try:
            if folder.exists():
                shutil.rmtree(folder)
            return
        except OSError:
            time.sleep(0.1)
    if folder.exists():
        shutil.rmtree(folder, ignore_errors=False)


def _buat_db_bila_belum_ada(admin_url: str, nama_db: str) -> None:
    admin_engine = create_engine(admin_url, isolation_level="AUTOCOMMIT")
    try:
        with admin_engine.connect() as conn:
            ada = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :nama"),
                {"nama": nama_db},
            ).first()
            if ada is None:
                conn.execute(text(f'CREATE DATABASE "{nama_db}"'))
    finally:
        admin_engine.dispose()


def _konfig_alembic(db_url: str) -> Config:
    os.environ["DATABASE_URL"] = db_url
    reset_pengaturan()
    cfg = Config(str(API_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(API_DIR / "db" / "migrasi"))
    return cfg


def jalankan_alembic_upgrade(db_url: str, target: str = "head") -> None:
    """Jalankan alembic upgrade terhadap URL tertentu."""
    command.upgrade(_konfig_alembic(db_url), target)


def jalankan_alembic_downgrade(db_url: str, target: str = "base") -> None:
    """Jalankan alembic downgrade terhadap URL tertentu."""
    command.downgrade(_konfig_alembic(db_url), target)


@pytest.fixture(scope="session")
def db_urls() -> Iterator[dict[str, str]]:
    """Pakai TEST_DATABASE_URL (CI) atau jalankan klaster PG 17 sementara yang terisolasi."""
    env_url = os.environ.get("TEST_DATABASE_URL", "").strip()
    if env_url:
        parsed = make_url(env_url)
        nama_skema = f"{parsed.database}_skema"
        admin_url = parsed.set(database="postgres").render_as_string(hide_password=False)
        skema_url = parsed.set(database=nama_skema).render_as_string(hide_password=False)
        _buat_db_bila_belum_ada(admin_url, nama_skema)
        yield {"utama": env_url, "skema": skema_url}
        return

    initdb = _cari_bin_pg("initdb")
    pg_ctl = _cari_bin_pg("pg_ctl")
    port = _cari_port_bebas()
    temp_dir = Path(tempfile.mkdtemp(prefix="nourbie_pg17_"))
    data_dir = temp_dir / "data"
    log_file = temp_dir / "pg.log"
    started = False
    try:
        subprocess.run(
            [
                initdb,
                "-E",
                "UTF8",
                "--locale=C",
                "-U",
                "postgres",
                "-A",
                "trust",
                "-D",
                str(data_dir),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        proc_start = subprocess.run(
            [
                pg_ctl,
                "-D",
                str(data_dir),
                "-l",
                str(log_file),
                "-o",
                f"-p {port} -h 127.0.0.1",
                "-w",
                "start",
            ],
            check=False,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if proc_start.returncode != 0:
            isi_log = (
                log_file.read_text(encoding="utf-8", errors="ignore") if log_file.exists() else ""
            )
            raise RuntimeError(f"Gagal menyalakan PostgreSQL 17 sementara:\n{isi_log}")
        started = True
        admin_url = f"postgresql+psycopg://postgres@127.0.0.1:{port}/postgres"
        utama_url = f"postgresql+psycopg://postgres@127.0.0.1:{port}/nourbie_test"
        skema_url = f"postgresql+psycopg://postgres@127.0.0.1:{port}/nourbie_skema_test"
        _buat_db_bila_belum_ada(admin_url, "nourbie_test")
        _buat_db_bila_belum_ada(admin_url, "nourbie_skema_test")
        yield {"utama": utama_url, "skema": skema_url}
    finally:
        reset_mesin()
        if started:
            subprocess.run(
                [pg_ctl, "-D", str(data_dir), "stop", "-m", "fast", "-w"],
                check=False,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        _hapus_dir_pg(temp_dir)


@pytest.fixture(scope="session")
def engine(db_urls: dict[str, str]) -> Iterator[Engine]:
    """Engine DB utama yang dimigrasi ke head dan diisi data demo via tools/muat_data.py."""
    import sys

    if str(REPO_ROOT / "tools") not in sys.path:
        sys.path.insert(0, str(REPO_ROOT / "tools"))
    import muat_data

    utama_url = db_urls["utama"]
    old_url = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = utama_url
    reset_pengaturan()
    eng = create_engine(utama_url, pool_pre_ping=True, pool_size=8, max_overflow=8)
    try:
        jalankan_alembic_upgrade(utama_url, "head")
        muat_data.muat_semua_data(eng)
        atur_mesin_untuk_uji(eng)
        yield eng
    finally:
        reset_mesin()
        eng.dispose()
        if old_url is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = old_url
        reset_pengaturan()


@pytest.fixture(scope="session")
def skema_engine(db_urls: dict[str, str], engine: Engine) -> Iterator[Engine]:
    """Engine DB kosong terpisah untuk 27 uji trigger/constraint dan uji migrasi Alembic."""
    del engine
    skema_url = db_urls["skema"]
    utama_url = db_urls["utama"]
    eng = create_engine(skema_url, pool_pre_ping=True, pool_size=4, max_overflow=4)
    try:
        jalankan_alembic_upgrade(skema_url, "head")
        yield eng
    finally:
        eng.dispose()
        os.environ["DATABASE_URL"] = utama_url
        reset_pengaturan()


@pytest.fixture(autouse=True)
def reset_lingkungan_uji(
    engine: Engine,
    db_urls: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[None]:
    """Setel ulang pembatas laju, pengaturan, dan engine aktif sebelum/sesudah tiap uji."""
    monkeypatch.setenv("DATABASE_URL", db_urls["utama"])
    monkeypatch.setenv("DATA_PROFIL", "demo")
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("BASE_URL", "http://testserver")
    monkeypatch.setenv("HMAC_SECRET", "test-hmac-secret-deterministik-32-byte")
    monkeypatch.setenv(
        "WEBHOOK_SECRETS_JSON",
        '{"PEDAGANG":"test-pedagang-secret","KADER":"test-kader-secret","TPG":"test-tpg-secret"}',
    )
    monkeypatch.setenv("AI_MODE", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("AI_MODEL", "gemini-3.5-flash-lite")
    monkeypatch.setenv("AI_THINKING_LEVEL", "low")
    monkeypatch.setenv("ENABLE_EMBEDDED_WORKER", "false")
    monkeypatch.setenv("ZONA_WAKTU", "Asia/Jakarta")
    reset_pengaturan()
    reset_pembatas_laju()
    atur_mesin_untuk_uji(engine)
    yield
    reset_pembatas_laju()
    reset_pengaturan()


@pytest.fixture()
def seeded_db(engine: Engine) -> Iterator[Connection]:
    """Koneksi langsung ke DB utama yang sudah berisi data demo."""
    with engine.connect() as conn:
        yield conn


@pytest.fixture()
def client(engine: Engine) -> Iterator[TestClient]:
    """TestClient dengan AdaptorPalsu offline terpasang."""
    del engine
    app = buat_aplikasi(penafsir=AdaptorPalsu())
    with TestClient(app) as tc:
        yield tc


@pytest.fixture(scope="session")
def mesin_kurasi(db_urls: dict[str, str], engine: Engine) -> Iterator[Engine]:
    """Engine DB terisolasi yang dimigrasi ke head dan diisi profil kurasi."""
    import sys

    del engine
    if str(REPO_ROOT / "tools") not in sys.path:
        sys.path.insert(0, str(REPO_ROOT / "tools"))
    import muat_data

    parsed = make_url(db_urls["utama"])
    nama_db = f"{parsed.database}_kurasi"
    admin_url = parsed.set(database="postgres").render_as_string(hide_password=False)
    kurasi_url = parsed.set(database=nama_db).render_as_string(hide_password=False)
    _buat_db_bila_belum_ada(admin_url, nama_db)
    try:
        jalankan_alembic_upgrade(kurasi_url, "head")
    finally:
        os.environ["DATABASE_URL"] = db_urls["utama"]
        reset_pengaturan()
    eng = create_engine(kurasi_url)
    try:
        muat_data.muat_semua_data(eng, REPO_ROOT / "data", profil="kurasi")
        yield eng
    finally:
        eng.dispose()
