"""Gabungkan ekstraksi panganku.org (TKPI) dengan tambalan USDA FDC (CC0) ke bahan_kurasi.json."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
SPEK_JSON = TOOLS_DIR / "spek_bahan.json"
ROOT = TOOLS_DIR.parent
PANGANKU_RAW = ROOT / "data" / "mentah" / "panganku_detail.json"
USDA_RAW = ROOT / "data" / "mentah" / "usda_patch.json"
OUT_KATALOG = ROOT / "data" / "katalog" / "bahan_kurasi.json"
OUT_LAPORAN = ROOT / "data" / "riset" / "laporan_eksplorasi_panganku.json"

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
CATATAN_EKSPLORASI = [
    (
        "Temuan 1 (Kritis Keamanan): Sapi, hati, segar (FR0031) pada panganku.org memuat "
        "Retinol 13.303 mcg/100 g. Pada 8 g sajian, asupan mencapai 1.064 mcg (> batas atas "
        "harian 600 mcg). Batas maks_gram_per_hari hati_sapi diturunkan ke 4 g (maks 3.5 g "
        "di resep) agar INV-03 aman."
    ),
    (
        "Temuan 2 (Kualitas Data): panganku.org membulatkan beberapa mikronutrien < 1 mg/g "
        "menjadi 0.00 (Besi kembung/lele/nila, Seng ayam/hati ayam/nila/teri, Lemak udang "
        "kecil). Seluruh nilai 0.00 pangan hewani ditambal dari USDA FoodData Central SR "
        "Legacy (CC0 1.0) dengan sumber eksplisit per nutrien."
    ),
    (
        "Temuan 3 (Seleksi Entri): Sapi, daging, cincang, segar (FR0054) di panganku.org "
        "memiliki 56 g lemak dan hanya 9 g protein/100 g; dipilih FR0026 (Sapi, daging, "
        "lemak sedang, segar: 18 g protein, 14 g lemak) yang sesuai MPASI."
    ),
    (
        "Temuan 4 (Outlier Folat Hati Ayam): FR0007 di panganku.org mencantumkan Folat "
        "2.493 mcg/100 g (USDA 171060: 588 mcg/100 g). Angka panganku.org dipertahankan "
        "demi kesetiaan sumber primer dan ditandai untuk verifikasi ahli gizi."
    ),
    (
        "Temuan 5 (Fortifikasi Minyak Sawit): KR0012 di panganku.org mencantumkan Retinol "
        "0 mcg. Nilai VIT_A_PRAFORM_MCG disetel 1350 mcg/100 g (13,5 mcg/g) mengikuti "
        "aturan_klinis_demo.json dan fortifikasi BPOM/SNI 7709 (PERLU VERIFIKASI)."
    ),
]


def main() -> None:
    spek_bahan: list[dict[str, Any]] = json.loads(SPEK_JSON.read_text(encoding="utf-8"))
    panganku = json.loads(PANGANKU_RAW.read_text(encoding="utf-8"))["item"]
    usda = json.loads(USDA_RAW.read_text(encoding="utf-8"))["item"]

    bahan_keluaran: list[dict[str, Any]] = []
    log_patch: list[dict[str, Any]] = []

    for spec in spek_bahan:
        kode_b = str(spec["kode"])
        kode_t = str(spec["tkpi"])
        src = panganku[kode_t]
        g_raw = src["gizi_ringkas"]
        bdd = src["faktor_bdd"]
        if bdd is None or bdd <= 0 or bdd > 1.0:
            raise ValueError(f"BDD tidak sah pada {kode_b} ({kode_t}): {bdd}")

        gizi_obj: dict[str, dict[str, Any]] = {}
        for nut in NUTRIEN_WAJIB:
            val = g_raw.get(nut)
            sumber_sel = f"TKPI_PANGANKU:{kode_t}"

            if kode_b == "minyak_sawit" and nut == "VIT_A_PRAFORM_MCG":
                val = 1350.0
                sumber_sel = "BPOM_SNI_7709_FORTIFIKASI_PERLU_VERIFIKASI"
                log_patch.append(
                    {
                        "bahan": kode_b,
                        "kode_tkpi": kode_t,
                        "nutrien": nut,
                        "nilai_panganku": g_raw.get(nut),
                        "nilai_akhir": val,
                        "sumber_patch": sumber_sel,
                        "alasan": (
                            "Minyak sawit di Indonesia wajib fortifikasi Vitamin A "
                            "(13,5 mcg/g sesuai aturan_klinis)."
                        ),
                    }
                )
            elif (
                spec["kelompok"] == "HEWANI"
                and nut in WAJIB_NONZERO_HEWANI
                and (val is None or float(val) <= 0.0)
            ):
                u_rec = usda.get(kode_b)
                if not u_rec or nut not in u_rec["gizi"] or float(u_rec["gizi"][nut]) <= 0.0:
                    raise ValueError(f"Tambalan USDA tidak tersedia untuk {kode_b}.{nut}")
                val_baru = float(u_rec["gizi"][nut])
                sumber_sel = f"USDA_FDC:{u_rec['fdc_id']}"
                log_patch.append(
                    {
                        "bahan": kode_b,
                        "kode_tkpi": kode_t,
                        "nutrien": nut,
                        "nilai_panganku": val,
                        "nilai_akhir": val_baru,
                        "sumber_patch": sumber_sel,
                        "deskripsi_usda": u_rec["description"],
                        "alasan": (
                            "Nilai 0.00/kosong pada pangan hewani di panganku.org melanggar US-19."
                        ),
                    }
                )
                val = val_baru
            elif val is None:
                val = 0.0

            gizi_obj[nut] = {"per_100g": round(float(val), 3), "sumber": sumber_sel}

        bahan_keluaran.append(
            {
                "id": spec["id"],
                "kode": kode_b,
                "nama": spec["nama"],
                "kelompok": spec["kelompok"],
                "jenis_hewani": spec["jenis_hewani"],
                "kode_tkpi": kode_t,
                "nama_tkpi": src["nama"],
                "nama_satuan": spec["satuan"],
                "gram_per_satuan": spec["gram"],
                "faktor_bdd": bdd,
                "tahan_hari_ruang": spec["ruang"],
                "tahan_hari_kulkas": spec["kulkas"],
                "usia_min_bulan": spec["usia"],
                "maks_gram_per_hari": spec["maks_g"],
                "maks_kali_per_minggu": spec["maks_m"],
                "alergen": list(spec["alergen"]),
                "gizi": gizi_obj,
            }
        )

    katalog_final = {
        "versi": "katalog-kurasi-1",
        "untuk_demo": True,
        "disahkan_oleh": None,
        "diperbarui_pada_utc": datetime.now(UTC).isoformat(),
        "sumber": "TKPI_PANGANKU_2026+USDA_FDC_CC0_BELUM_DISAHKAN_AHLI_GIZI",
        "bahan": bahan_keluaran,
    }
    OUT_KATALOG.parent.mkdir(parents=True, exist_ok=True)
    OUT_KATALOG.write_text(
        json.dumps(katalog_final, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    laporan = {
        "diperbarui_pada_utc": datetime.now(UTC).isoformat(),
        "sumber_primer": "https://www.panganku.org/id-ID/semua_nutrisi (5.288 entri, 1.710 Mentah)",
        "sumber_sekunder": "USDA FoodData Central SR Legacy (CC0 1.0 Public Domain)",
        "jumlah_bahan_kurasi": len(bahan_keluaran),
        "jumlah_bahan_inti": 40,
        "jumlah_turunan_alergen": 5,
        "jumlah_sel_ditambal": len(log_patch),
        "catatan_eksplorasi": CATATAN_EKSPLORASI,
        "rincian_tambalan": log_patch,
    }
    OUT_LAPORAN.parent.mkdir(parents=True, exist_ok=True)
    OUT_LAPORAN.write_text(
        json.dumps(laporan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        f"OK KATALOG: {len(bahan_keluaran)} bahan "
        f"({len(log_patch)} tambalan tercatat) -> {OUT_KATALOG}"
    )


if __name__ == "__main__":
    main()
