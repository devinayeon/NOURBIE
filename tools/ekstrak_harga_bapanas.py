"""Susun referensi harga pasar (Jabar/Bogor + Nasional) & harga_kurasi.json untuk 40 bahan inti."""

from __future__ import annotations

import csv
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
OUT_CSV = ROOT / "data" / "riset" / "referensi_harga_bapanas.csv"
OUT_HARGA = ROOT / "data" / "harga" / "harga_kurasi.json"

# Sumber komoditas strategis: Panel Harga Pangan Bapanas (Jawa Barat & Nasional 2025-2026)
# Sumber komoditas hortikultura/non-panel: estimasi eceran pasar Bogor (ditandai PERLU_VERIFIKASI)
TANGGAL_ACUAN = "2026-12-29"

REFERENSI_HARGA: list[dict[str, Any]] = [
    # kode, pedagang, harga_kg_jabar, harga_kg_nasional, sumber, list kemasan (nama, isi_gram)
    {
        "kode": "beras",
        "pedagang": "sembako-sari",
        "jabar": 13400,
        "nas": 13600,
        "sumber": "BAPANAS_PANEL_HARGA_2025_2026",
        "kemasan": [("250 g", 250), ("500 g", 500)],
    },
    {
        "kode": "kentang",
        "pedagang": "sayur-bu-rina",
        "jabar": 18000,
        "nas": 18500,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "ubi_kuning",
        "pedagang": "sayur-bu-rina",
        "jabar": 10000,
        "nas": 11000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "singkong",
        "pedagang": "sayur-bu-rina",
        "jabar": 6000,
        "nas": 6500,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "jagung_kuning",
        "pedagang": "sayur-bu-rina",
        "jabar": 12000,
        "nas": 12500,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "tepung_beras",
        "pedagang": "sembako-sari",
        "jabar": 16000,
        "nas": 16500,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("200 g", 200)],
    },
    {
        "kode": "telur_ayam",
        "pedagang": "telur-barokah",
        "jabar": 29000,
        "nas": 29500,
        "sumber": "BAPANAS_PANEL_HARGA_2025_2026",
        "kemasan": [("60 g (1 butir)", 60), ("300 g (5 butir)", 300)],
    },
    {
        "kode": "telur_puyuh",
        "pedagang": "telur-barokah",
        "jabar": 36000,
        "nas": 38000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("120 g (10 butir)", 120)],
    },
    {
        "kode": "ayam_daging",
        "pedagang": "daging-pak-jaya",
        "jabar": 37000,
        "nas": 37500,
        "sumber": "BAPANAS_PANEL_HARGA_2025_2026",
        "kemasan": [("100 g", 100), ("250 g", 250)],
    },
    {
        "kode": "hati_ayam",
        "pedagang": "daging-pak-jaya",
        "jabar": 32000,
        "nas": 33000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("100 g", 100)],
    },
    {
        "kode": "sapi_giling",
        "pedagang": "daging-pak-jaya",
        "jabar": 134000,
        "nas": 138000,
        "sumber": "BAPANAS_PANEL_HARGA_2025_2026",
        "kemasan": [("100 g", 100)],
    },
    {
        "kode": "hati_sapi",
        "pedagang": "daging-pak-jaya",
        "jabar": 90000,
        "nas": 95000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("100 g", 100)],
    },
    {
        "kode": "kembung",
        "pedagang": "ikan-pak-dedi",
        "jabar": 41000,
        "nas": 43000,
        "sumber": "BAPANAS_PANEL_HARGA_2025_2026",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "lele",
        "pedagang": "ikan-pak-dedi",
        "jabar": 28000,
        "nas": 30000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "nila",
        "pedagang": "ikan-pak-dedi",
        "jabar": 34000,
        "nas": 36000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "tongkol",
        "pedagang": "ikan-pak-dedi",
        "jabar": 34000,
        "nas": 36000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "teri_segar",
        "pedagang": "ikan-pak-dedi",
        "jabar": 36000,
        "nas": 38000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("100 g", 100)],
    },
    {
        "kode": "udang",
        "pedagang": "ikan-pak-dedi",
        "jabar": 68000,
        "nas": 72000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("100 g", 100)],
    },
    {
        "kode": "tempe",
        "pedagang": "sayur-bu-rina",
        "jabar": 14000,
        "nas": 15000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "tahu",
        "pedagang": "sayur-bu-rina",
        "jabar": 12000,
        "nas": 13000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "kacang_hijau",
        "pedagang": "sembako-sari",
        "jabar": 26000,
        "nas": 27000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "kacang_merah",
        "pedagang": "sembako-sari",
        "jabar": 32000,
        "nas": 34000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "kacang_tanah_halus",
        "pedagang": "sembako-sari",
        "jabar": 32000,
        "nas": 34000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("100 g", 100)],
    },
    {
        "kode": "bayam",
        "pedagang": "sayur-bu-rina",
        "jabar": 16000,
        "nas": 17000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g (1 ikat)", 250)],
    },
    {
        "kode": "wortel",
        "pedagang": "sayur-bu-rina",
        "jabar": 15000,
        "nas": 16000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "labu_kuning",
        "pedagang": "sayur-bu-rina",
        "jabar": 12000,
        "nas": 13000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "labu_siam",
        "pedagang": "sayur-bu-rina",
        "jabar": 10000,
        "nas": 11000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "buncis",
        "pedagang": "sayur-bu-rina",
        "jabar": 18000,
        "nas": 19000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "brokoli",
        "pedagang": "sayur-bu-rina",
        "jabar": 28000,
        "nas": 30000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "tomat",
        "pedagang": "sayur-bu-rina",
        "jabar": 16000,
        "nas": 17000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "kangkung",
        "pedagang": "sayur-bu-rina",
        "jabar": 14000,
        "nas": 15000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g (1 ikat)", 250)],
    },
    {
        "kode": "daun_kelor",
        "pedagang": "sayur-bu-rina",
        "jabar": 20000,
        "nas": 22000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("100 g (1 ikat)", 100)],
    },
    {
        "kode": "pisang",
        "pedagang": "buah-bu-nining",
        "jabar": 16000,
        "nas": 17000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "pepaya",
        "pedagang": "buah-bu-nining",
        "jabar": 12000,
        "nas": 13000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "alpukat",
        "pedagang": "buah-bu-nining",
        "jabar": 26000,
        "nas": 28000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "jeruk",
        "pedagang": "buah-bu-nining",
        "jabar": 22000,
        "nas": 24000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "mangga",
        "pedagang": "buah-bu-nining",
        "jabar": 20000,
        "nas": 22000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "minyak_sawit",
        "pedagang": "sembako-sari",
        "jabar": 18500,
        "nas": 18900,
        "sumber": "BAPANAS_PANEL_HARGA_2025_2026",
        "kemasan": [("250 g", 250)],
    },
    {
        "kode": "santan_segar",
        "pedagang": "sembako-sari",
        "jabar": 16000,
        "nas": 17000,
        "sumber": "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "kemasan": [("200 g", 200)],
    },
    {
        "kode": "bawang",
        "pedagang": "sayur-bu-rina",
        "jabar": 39500,
        "nas": 40500,
        "sumber": "BAPANAS_PANEL_HARGA_2025_2026",
        "kemasan": [("100 g", 100)],
    },
]


def _bulat_rp(nilai: float) -> int:
    """Bulatkan ke kelipatan Rp50 terdekat agar realistis di warung."""
    return max(500, int(round(nilai / 50.0) * 50))


def main() -> None:
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    OUT_HARGA.parent.mkdir(parents=True, exist_ok=True)

    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "kode_bahan",
                "pedagang_kode",
                "harga_kg_jabar_rp",
                "harga_kg_nasional_rp",
                "tanggal_acuan",
                "sumber",
            ],
        )
        writer.writeheader()
        for r in REFERENSI_HARGA:
            writer.writerow(
                {
                    "kode_bahan": r["kode"],
                    "pedagang_kode": r["pedagang"],
                    "harga_kg_jabar_rp": r["jabar"],
                    "harga_kg_nasional_rp": r["nas"],
                    "tanggal_acuan": TANGGAL_ACUAN,
                    "sumber": r["sumber"],
                }
            )

    penawaran_list: list[dict[str, Any]] = []
    for r in REFERENSI_HARGA:
        for nama_kem, isi_g in r["kemasan"]:
            harga_kem = _bulat_rp(r["jabar"] * isi_g / 1000.0)
            penawaran_list.append(
                {
                    "pedagang": r["pedagang"],
                    "bahan": r["kode"],
                    "nama_kemasan": nama_kem,
                    "isi_gram": isi_g,
                    "harga_rp": harga_kem,
                    "tersedia": True,
                }
            )

    keluaran = {
        "versi_harga": 1,
        "untuk_demo": True,
        "wilayah_acuan": "Jawa Barat / Bogor (IPB)",
        "diperbarui_pada_utc": datetime.now(UTC).isoformat(),
        "sumber": "BAPANAS_PANEL_HARGA_JABAR_2025_2026+ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI",
        "berlaku_hari": 30,
        "penawaran": penawaran_list,
    }
    OUT_HARGA.write_text(
        json.dumps(keluaran, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        f"OK HARGA: {len(REFERENSI_HARGA)} bahan -> {len(penawaran_list)} penawaran -> {OUT_HARGA}"
    )


if __name__ == "__main__":
    main()
