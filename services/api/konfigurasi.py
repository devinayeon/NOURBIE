"""Konfigurasi aplikasi berbasis variabel lingkungan."""

from __future__ import annotations

import json
from functools import lru_cache
from typing import cast

from pydantic_settings import BaseSettings, SettingsConfigDict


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
    gemini_api_key: str = ""
    ai_model: str = "gemini-3.5-flash-lite"
    ai_thinking_level: str = "low"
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

    @property
    def webhook_secrets(self) -> dict[str, str]:
        """Urai JSON rahasia webhook per peran mitra."""
        data = json.loads(self.webhook_secrets_json)
        if not isinstance(data, dict):
            raise ValueError("WEBHOOK_SECRETS_JSON harus berupa objek JSON")
        return {str(k): str(v) for k, v in cast(dict[object, object], data).items()}


@lru_cache(maxsize=1)
def ambil_pengaturan() -> Pengaturan:
    """Kembalikan konfigurasi ter-cache."""
    return Pengaturan()


def reset_pengaturan() -> None:
    """Hapus cache konfigurasi agar pengujian dapat memuat ulang env."""
    ambil_pengaturan.cache_clear()
