"""Konfigurasi aplikasi berbasis variabel lingkungan."""

from __future__ import annotations

import json
from functools import lru_cache
from typing import cast

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_CORS_REGEX_BAWAAN = r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$"


def normalisasi_url_db(url: str) -> str:
    """Konversi skema postgres:// atau postgresql:// menjadi postgresql+psycopg://."""
    teks = url.strip()
    if teks.startswith("postgres://"):
        return "postgresql+psycopg://" + teks.removeprefix("postgres://")
    if teks.startswith("postgresql://"):
        return "postgresql+psycopg://" + teks.removeprefix("postgresql://")
    return teks


class Pengaturan(BaseSettings):
    """Setelan terpusat server NOURBIE."""

    database_url: str = "postgresql+psycopg://nourbie:nourbie@127.0.0.1:5432/nourbie"
    test_database_url: str = "postgresql+psycopg://nourbie:nourbie@127.0.0.1:55432/nourbie_test"
    data_profil: str = "demo"
    app_env: str = "lokal"
    base_url: str = "http://127.0.0.1:8000"
    hmac_secret: str = "dev-hmac-secret-ganti-di-produksi-min-32"
    webhook_secrets_json: str = (
        '{"PEDAGANG":"dev-pedagang-secret","KADER":"dev-kader-secret","TPG":"dev-tpg-secret"}'
    )
    ai_mode: str = "gemini"
    gemini_api_key: str = ""
    ai_model: str = "gemini-3.5-flash-lite"
    ai_thinking_level: str = "low"
    cors_allow_origins: str = ""
    cors_allow_origin_regex: str = _CORS_REGEX_BAWAAN
    enable_embedded_worker: bool = False
    sim_skenario: str = "sanggup"
    sim_jeda_detik: int = 60
    solver_max_concurrent: int = 2
    max_body_bytes: int = 32768
    rate_limit_rencana_per_min: int = 10
    rate_limit_asisten_per_min: int = 5
    rate_limit_asisten_per_day: int = 30
    zona_waktu: str = "Asia/Jakarta"

    model_config = SettingsConfigDict(
        env_file=(".env", "../../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("database_url", "test_database_url", mode="after")
    @classmethod
    def _normalisasi_skema_db(cls, nilai: str) -> str:
        return normalisasi_url_db(nilai)

    @property
    def webhook_secrets(self) -> dict[str, str]:
        """Urai JSON rahasia webhook per peran mitra."""
        data = json.loads(self.webhook_secrets_json)
        if not isinstance(data, dict):
            raise ValueError("WEBHOOK_SECRETS_JSON harus berupa objek JSON")
        return {str(k): str(v) for k, v in cast(dict[object, object], data).items()}

    @property
    def daftar_cors_origins(self) -> list[str]:
        """Daftar origin CORS eksplisit dari variabel lingkungan dipisah koma."""
        return [o.strip() for o in self.cors_allow_origins.split(",") if o.strip()]


@lru_cache(maxsize=1)
def ambil_pengaturan() -> Pengaturan:
    """Kembalikan konfigurasi ter-cache."""
    return Pengaturan()


def reset_pengaturan() -> None:
    """Hapus cache konfigurasi agar pengujian dapat memuat ulang env."""
    ambil_pengaturan.cache_clear()
