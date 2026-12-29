"""Mesin SQLAlchemy Core sinkron (ADR-11)."""

from __future__ import annotations

import threading
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.engine import Connection, Engine

from konfigurasi import ambil_pengaturan

_kunci = threading.Lock()
_mesin: Engine | None = None
_milik_sendiri = False


def ambil_mesin() -> Engine:
    """Kembalikan engine PostgreSQL sinkron bersama (lazy singleton)."""
    global _mesin, _milik_sendiri
    if _mesin is not None:
        return _mesin
    with _kunci:
        if _mesin is None:
            pengaturan = ambil_pengaturan()
            _mesin = create_engine(
                pengaturan.database_url,
                pool_pre_ping=True,
                pool_size=5,
                max_overflow=10,
            )
            _milik_sendiri = True
        return _mesin


def atur_mesin_untuk_uji(engine: Engine) -> None:
    """Pasang engine khusus pengujian tanpa menutup engine milik caller."""
    global _mesin, _milik_sendiri
    with _kunci:
        if _mesin is not None and _milik_sendiri:
            _mesin.dispose()
        _mesin = engine
        _milik_sendiri = False


def reset_mesin() -> None:
    """Buang reference engine dan dispose bila dibuat oleh modul ini."""
    global _mesin, _milik_sendiri
    with _kunci:
        if _mesin is not None and _milik_sendiri:
            _mesin.dispose()
        _mesin = None
        _milik_sendiri = False


def ambil_koneksi() -> Iterator[Connection]:
    """Dependency sinkron FastAPI (berjalan di threadpool, ADR-11)."""
    with ambil_mesin().connect() as conn:
        yield conn
