"""Validasi US-19, validasi resep, dan resolusi profil data untuk tools/muat_data.py."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
API_DIR = ROOT / "services" / "api"
if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

from konfigurasi import ambil_pengaturan  # noqa: E402

NUTRIEN_WAJIB = (
    "ENERGI_KKAL",
    "PROTEIN_G",
    "LEMAK_G",
    "BESI_MG",
    "SENG_MG",
    "KALSIUM_MG",
    "FOLAT_MCG",
    "VIT_A_PRAFORM_MCG",
    "VIT_C_MG",
)
WAJIB_NONZERO_HEWANI = (
    "ENERGI_KKAL",
    "PROTEIN_G",
    "LEMAK_G",
    "BESI_MG",
    "SENG_MG",
    "KALSIUM_MG",
    "FOLAT_MCG",
)
TEKSTUR_USIA = {"6-8": "LUMAT", "9-11": "CINCANG", "12-23": "KELUARGA"}
PROFIL_BERKAS: dict[str, tuple[str, str, str]] = {
    "demo": ("bahan_demo.json", "resep_demo.json", "harga_demo.json"),
    "kurasi": ("bahan_kurasi.json", "resep_kurasi.json", "harga_kurasi.json"),
}


def baca_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError(f"Berkas JSON harus berupa objek: {path}")
    return data


def tentukan_profil_awal(profil_cli: str | None = None) -> str:
    """Tentukan profil data dengan prioritas: --profil CLI > DATA_PROFIL / .env > demo."""
    if profil_cli is not None and profil_cli.strip():
        kandidat = profil_cli.strip().lower()
    else:
        env_val = os.environ.get("DATA_PROFIL")
        if env_val is not None:
            kandidat = env_val.strip().lower() or "demo"
        else:
            kandidat = ambil_pengaturan().data_profil.strip().lower() or "demo"
    if kandidat not in PROFIL_BERKAS:
        raise ValueError(
            f"Profil data tidak dikenal: {kandidat} (pilihan: {sorted(PROFIL_BERKAS)})"
        )
    return kandidat


def validasi_katalog(katalog: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Validasi US-19: setiap bahan punya 9 nutrien bersumber dan hewani tidak bernilai 0."""
    sumber_default = str(katalog.get("sumber", "")).strip()
    indeks: dict[str, dict[str, Any]] = {}
    for item in katalog.get("bahan", []):
        kode = str(item["kode"])
        gizi = item.get("gizi")
        if not isinstance(gizi, dict):
            raise ValueError(f"Bahan {kode} tidak memiliki objek gizi")
        sumber_item = str(item.get("sumber", sumber_default)).strip()
        if not sumber_item:
            raise ValueError(f"Bahan {kode} tidak memiliki sumber gizi (US-19)")
        for nutrien in NUTRIEN_WAJIB:
            if nutrien not in gizi or gizi[nutrien] is None:
                raise ValueError(f"Bahan {kode} kekurangan nutrien {nutrien} (US-19)")
            entri = gizi[nutrien]
            if isinstance(entri, dict):
                nilai = float(entri["per_100g"])
                sumber_n = str(entri.get("sumber", sumber_item)).strip()
            else:
                nilai = float(entri)
                sumber_n = sumber_item
            if not sumber_n:
                raise ValueError(f"Bahan {kode} nutrien {nutrien} tanpa sumber (US-19)")
            if nilai < 0:
                raise ValueError(f"Bahan {kode} nutrien {nutrien} bernilai negatif")
            if item.get("kelompok") == "HEWANI" and nutrien in WAJIB_NONZERO_HEWANI and nilai <= 0:
                raise ValueError(
                    f"Bahan hewani {kode} nutrien {nutrien} bernilai 0; dianggap tanpa data (US-19)"
                )
        indeks[kode] = item
    if not indeks:
        raise ValueError("Daftar bahan katalog kosong")
    return indeks


def validasi_resep(resep_data: dict[str, Any], peta_bahan: dict[str, dict[str, Any]]) -> None:
    """Validasi tekstur, batas hati/minyak, takaran RT, dan energi minimal 6-8 bulan."""
    for item in resep_data.get("resep", []):
        kode = str(item["kode"])
        usia = str(item["kelompok_usia"])
        tekstur = str(item["tekstur"])
        if TEKSTUR_USIA.get(usia) != tekstur:
            raise ValueError(f"Resep {kode} memiliki pasangan usia/tekstur tidak sah")
        slot = str(item["slot"])
        energi = 0.0
        for komposisi in item.get("bahan", []):
            kode_b = str(komposisi["bahan"])
            if kode_b not in peta_bahan:
                raise ValueError(f"Resep {kode} merujuk bahan tidak dikenal: {kode_b}")
            gram = float(komposisi["gram_bdd"])
            if gram <= 0:
                raise ValueError(f"Resep {kode} memiliki gram_bdd <= 0 untuk {kode_b}")
            if not str(komposisi.get("takaran_rt", "")).strip():
                raise ValueError(f"Resep {kode} kekurangan takaran_rt untuk {kode_b}")
            if kode_b == "hati_ayam" and gram > 8.0:
                raise ValueError(f"Resep {kode} melebihi batas hati ayam 8 g/sajian")
            if kode_b == "hati_sapi" and gram > 4.0:
                raise ValueError(f"Resep {kode} melebihi batas aman hati sapi 4 g/sajian")
            if kode_b == "minyak_sawit" and slot == "SELINGAN":
                raise ValueError(f"Resep selingan {kode} tidak boleh memakai minyak tambahan")
            raw_e = peta_bahan[kode_b]["gizi"]["ENERGI_KKAL"]
            e_100 = float(raw_e["per_100g"] if isinstance(raw_e, dict) else raw_e)
            energi += e_100 * gram / 100.0
        if usia == "6-8" and slot == "UTAMA" and energi < 75.0:
            raise ValueError(f"Resep {kode} (6-8 UTAMA) kurang dari 75 kkal: {energi:.1f}")
