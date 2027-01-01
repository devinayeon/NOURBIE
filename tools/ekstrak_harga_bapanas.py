"""Susun referensi harga pasar (Jabar/Bogor + Nasional) & harga_kurasi.json untuk 40 bahan inti."""

from __future__ import annotations

import csv
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, NamedTuple

ROOT = Path(__file__).resolve().parent.parent
OUT_CSV = ROOT / "data" / "riset" / "referensi_harga_bapanas.csv"
OUT_HARGA = ROOT / "data" / "harga" / "harga_kurasi.json"

TANGGAL_ACUAN = "2026-12-29"
_BAP = "BAPANAS_PANEL_HARGA_2025_2026"
_BGR = "ESTIMASI_PASAR_BOGOR_PERLU_VERIFIKASI"
_K250 = (("250 g", 250),)
_K100 = (("100 g", 100),)


class RefHarga(NamedTuple):
    kode: str
    pedagang: str
    jabar: int
    nas: int
    sumber: str
    kemasan: tuple[tuple[str, int], ...]


REFERENSI_HARGA: tuple[RefHarga, ...] = (
    RefHarga("beras", "sembako-sari", 13400, 13600, _BAP, (("250 g", 250), ("500 g", 500))),
    RefHarga("kentang", "sayur-bu-rina", 18000, 18500, _BGR, _K250),
    RefHarga("ubi_kuning", "sayur-bu-rina", 10000, 11000, _BGR, _K250),
    RefHarga("singkong", "sayur-bu-rina", 6000, 6500, _BGR, _K250),
    RefHarga("jagung_kuning", "sayur-bu-rina", 12000, 12500, _BGR, _K250),
    RefHarga("tepung_beras", "sembako-sari", 16000, 16500, _BGR, (("200 g", 200),)),
    RefHarga(
        "telur_ayam",
        "telur-barokah",
        29000,
        29500,
        _BAP,
        (("60 g (1 butir)", 60), ("300 g (5 butir)", 300)),
    ),
    RefHarga("telur_puyuh", "telur-barokah", 36000, 38000, _BGR, (("120 g (10 butir)", 120),)),
    RefHarga(
        "ayam_daging", "daging-pak-jaya", 37000, 37500, _BAP, (("100 g", 100), ("250 g", 250))
    ),
    RefHarga("hati_ayam", "daging-pak-jaya", 32000, 33000, _BGR, _K100),
    RefHarga("sapi_giling", "daging-pak-jaya", 134000, 138000, _BAP, _K100),
    RefHarga("hati_sapi", "daging-pak-jaya", 90000, 95000, _BGR, _K100),
    RefHarga("kembung", "ikan-pak-dedi", 41000, 43000, _BAP, _K250),
    RefHarga("lele", "ikan-pak-dedi", 28000, 30000, _BGR, _K250),
    RefHarga("nila", "ikan-pak-dedi", 34000, 36000, _BGR, _K250),
    RefHarga("tongkol", "ikan-pak-dedi", 34000, 36000, _BGR, _K250),
    RefHarga("teri_segar", "ikan-pak-dedi", 36000, 38000, _BGR, _K100),
    RefHarga("udang", "ikan-pak-dedi", 68000, 72000, _BGR, _K100),
    RefHarga("tempe", "sayur-bu-rina", 14000, 15000, _BGR, _K250),
    RefHarga("tahu", "sayur-bu-rina", 12000, 13000, _BGR, _K250),
    RefHarga("kacang_hijau", "sembako-sari", 26000, 27000, _BGR, _K250),
    RefHarga("kacang_merah", "sembako-sari", 32000, 34000, _BGR, _K250),
    RefHarga("kacang_tanah_halus", "sembako-sari", 32000, 34000, _BGR, _K100),
    RefHarga("bayam", "sayur-bu-rina", 16000, 17000, _BGR, (("250 g (1 ikat)", 250),)),
    RefHarga("wortel", "sayur-bu-rina", 15000, 16000, _BGR, _K250),
    RefHarga("labu_kuning", "sayur-bu-rina", 12000, 13000, _BGR, _K250),
    RefHarga("labu_siam", "sayur-bu-rina", 10000, 11000, _BGR, _K250),
    RefHarga("buncis", "sayur-bu-rina", 18000, 19000, _BGR, _K250),
    RefHarga("brokoli", "sayur-bu-rina", 28000, 30000, _BGR, _K250),
    RefHarga("tomat", "sayur-bu-rina", 16000, 17000, _BGR, _K250),
    RefHarga("kangkung", "sayur-bu-rina", 14000, 15000, _BGR, (("250 g (1 ikat)", 250),)),
    RefHarga("daun_kelor", "sayur-bu-rina", 20000, 22000, _BGR, (("100 g (1 ikat)", 100),)),
    RefHarga("pisang", "buah-bu-nining", 16000, 17000, _BGR, _K250),
    RefHarga("pepaya", "buah-bu-nining", 12000, 13000, _BGR, _K250),
    RefHarga("alpukat", "buah-bu-nining", 26000, 28000, _BGR, _K250),
    RefHarga("jeruk", "buah-bu-nining", 22000, 24000, _BGR, _K250),
    RefHarga("mangga", "buah-bu-nining", 20000, 22000, _BGR, _K250),
    RefHarga("minyak_sawit", "sembako-sari", 18500, 18900, _BAP, _K250),
    RefHarga("santan_segar", "sembako-sari", 16000, 17000, _BGR, (("200 g", 200),)),
    RefHarga("bawang", "sayur-bu-rina", 39500, 40500, _BAP, _K100),
)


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
            lineterminator="\n",
        )
        writer.writeheader()
        for r in REFERENSI_HARGA:
            writer.writerow(
                {
                    "kode_bahan": r.kode,
                    "pedagang_kode": r.pedagang,
                    "harga_kg_jabar_rp": r.jabar,
                    "harga_kg_nasional_rp": r.nas,
                    "tanggal_acuan": TANGGAL_ACUAN,
                    "sumber": r.sumber,
                }
            )

    penawaran_list: list[dict[str, Any]] = []
    for r in REFERENSI_HARGA:
        for nama_kem, isi_g in r.kemasan:
            penawaran_list.append(
                {
                    "pedagang": r.pedagang,
                    "bahan": r.kode,
                    "nama_kemasan": nama_kem,
                    "isi_gram": isi_g,
                    "harga_rp": _bulat_rp(r.jabar * isi_g / 1000.0),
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
