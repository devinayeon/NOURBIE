"""Bangun data/resep/resep_kurasi.json (81 resep: 27/usia, 19 UTAMA + 8 SELINGAN)."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
TEMPLAT_JSON = TOOLS_DIR / "templat_resep.json"
ROOT = TOOLS_DIR.parent
KATALOG_PATH = ROOT / "data" / "katalog" / "bahan_kurasi.json"
OUT_RESEP = ROOT / "data" / "resep" / "resep_kurasi.json"

SUMBER_BUKU = (
    "Adaptasi Buku Resep MPASI/PMBA Kemenkes RI 2023-2024 & Buku KIA 2024 "
    "(nol gula/garam, belum disahkan ahli gizi)"
)
USIA_CFG = (
    ("6-8", "LUMAT", 0),
    ("9-11", "CINCANG", 1),
    ("12-23", "KELUARGA", 2),
)


def _takaran_rt(gram_bdd: float, info_b: dict[str, Any]) -> str:
    gps = float(info_b["gram_per_satuan"])
    bdd = float(info_b["faktor_bdd"])
    gram_kotor = gram_bdd / bdd
    rasio = gram_kotor / gps
    sat = str(info_b["nama_satuan"])
    if rasio < 0.35:
        return f"1/4 {sat}"
    if rasio < 0.65:
        return f"1/2 {sat}"
    if rasio < 0.9:
        return f"3/4 {sat}"
    if rasio < 1.25:
        return f"1 {sat}"
    if rasio < 1.75:
        return f"1 1/2 {sat}"
    if rasio < 2.25:
        return f"2 {sat}"
    return f"{round(rasio, 1):g} {sat}"


def main() -> None:
    templat = json.loads(TEMPLAT_JSON.read_text(encoding="utf-8"))
    katalog = json.loads(KATALOG_PATH.read_text(encoding="utf-8"))
    by_kode = {b["kode"]: b for b in katalog["bahan"]}

    resep_list: list[dict[str, Any]] = []
    for usia, tekstur, idx in USIA_CFG:
        for slot in ("UTAMA", "SELINGAN"):
            for tmpl in templat[slot]:
                kode = f"{tmpl['slug']}-{usia}"
                komp_list = []
                energi = 0.0
                for kode_b, g0, g1, g2 in tmpl["bahan"]:
                    gram = float((g0, g1, g2)[idx])
                    info_b = by_kode[kode_b]
                    e_100 = float(info_b["gizi"]["ENERGI_KKAL"]["per_100g"])
                    energi += e_100 * gram / 100.0
                    komp_list.append(
                        {
                            "bahan": kode_b,
                            "gram_bdd": gram,
                            "takaran_rt": _takaran_rt(gram, info_b),
                        }
                    )
                if usia == "6-8" and slot == "UTAMA" and energi < 75.0:
                    raise ValueError(f"Resep {kode} energi < 75 kkal: {energi:.1f}")
                resep_list.append(
                    {
                        "kode": kode,
                        "nama": tmpl["nama"][idx],
                        "slot": slot,
                        "kelompok_usia": usia,
                        "tekstur": tekstur,
                        "langkah": tmpl["langkah"],
                        "disahkan_oleh": None,
                        "sumber_acuan": SUMBER_BUKU,
                        "bahan": komp_list,
                    }
                )

    keluaran = {
        "versi": "resep-kurasi-1",
        "untuk_demo": True,
        "diperbarui_pada_utc": datetime.now(UTC).isoformat(),
        "sumber": SUMBER_BUKU,
        "resep": resep_list,
    }
    OUT_RESEP.parent.mkdir(parents=True, exist_ok=True)
    OUT_RESEP.write_text(
        json.dumps(keluaran, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"OK RESEP: {len(resep_list)} resep (27/usia: 19 UTAMA + 8 SELINGAN) -> {OUT_RESEP}")


if __name__ == "__main__":
    main()
