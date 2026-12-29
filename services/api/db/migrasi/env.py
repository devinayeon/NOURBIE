"""Lingkungan migrasi Alembic yang membaca URL database dari Pengaturan."""

from __future__ import annotations

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from db.tabel import metadata
from konfigurasi import ambil_pengaturan

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

target_metadata = metadata


def _ambil_url() -> str:
    return ambil_pengaturan().database_url


def run_migrations_offline() -> None:
    """Jalankan migrasi dalam mode offline."""
    context.configure(
        url=_ambil_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Jalankan migrasi online memakai NullPool agar tidak menyisakan koneksi."""
    opsi = dict(config.get_section(config.config_ini_section, {}))
    opsi["sqlalchemy.url"] = _ambil_url()
    connectable = engine_from_config(
        opsi,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
