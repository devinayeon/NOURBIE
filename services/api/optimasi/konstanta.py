"""Konstanta gizi, batas aman, jadwal blok, dan batas solver."""

from __future__ import annotations

HARI_RENCANA = 7
PEMBULATAN_ANGGARAN_RP = 500
ENERGI_SUSU_KKAL = 0.0

NUTRIEN_ENERGI = "ENERGI_KKAL"
NUTRIEN_PROTEIN = "PROTEIN_G"
NUTRIEN_BESI = "BESI_MG"
NUTRIEN_SENG = "SENG_MG"
NUTRIEN_FOLAT = "FOLAT_MCG"
NUTRIEN_KALSIUM = "KALSIUM_MG"
NUTRIEN_VIT_A = "VIT_A_PRAFORM_MCG"

URUTAN_NUTRIEN = (
    NUTRIEN_ENERGI,
    NUTRIEN_PROTEIN,
    NUTRIEN_BESI,
    NUTRIEN_SENG,
    NUTRIEN_FOLAT,
    NUTRIEN_KALSIUM,
)
NUTRIEN_PENURUN_STATUS = frozenset({NUTRIEN_ENERGI, NUTRIEN_PROTEIN, NUTRIEN_BESI, NUTRIEN_SENG})

KELOMPOK_USIA_VALID = ("6-8", "9-11", "12-23")
TEKSTUR_USIA: dict[str, str] = {
    "6-8": "LUMAT",
    "9-11": "CINCANG",
    "12-23": "KELUARGA",
}
USIA_MIN_KELOMPOK: dict[str, int] = {
    "6-8": 6,
    "9-11": 9,
    "12-23": 12,
}

# Target harian dari 10-mesin-optimasi.md (energi non-ASI belum dikurangi susu).
TARGET_HARIAN: dict[tuple[str, bool], dict[str, float]] = {
    ("6-8", True): {
        NUTRIEN_ENERGI: 200.0,
        NUTRIEN_PROTEIN: 9.0,
        NUTRIEN_BESI: 11.0,
        NUTRIEN_SENG: 3.0,
        NUTRIEN_FOLAT: 80.0,
        NUTRIEN_KALSIUM: 270.0,
    },
    ("6-8", False): {
        NUTRIEN_ENERGI: 600.0,
        NUTRIEN_PROTEIN: 15.0,
        NUTRIEN_BESI: 11.0,
        NUTRIEN_SENG: 3.0,
        NUTRIEN_FOLAT: 80.0,
        NUTRIEN_KALSIUM: 270.0,
    },
    ("9-11", True): {
        NUTRIEN_ENERGI: 300.0,
        NUTRIEN_PROTEIN: 9.0,
        NUTRIEN_BESI: 11.0,
        NUTRIEN_SENG: 3.0,
        NUTRIEN_FOLAT: 80.0,
        NUTRIEN_KALSIUM: 270.0,
    },
    ("9-11", False): {
        NUTRIEN_ENERGI: 700.0,
        NUTRIEN_PROTEIN: 15.0,
        NUTRIEN_BESI: 11.0,
        NUTRIEN_SENG: 3.0,
        NUTRIEN_FOLAT: 80.0,
        NUTRIEN_KALSIUM: 270.0,
    },
    ("12-23", True): {
        NUTRIEN_ENERGI: 550.0,
        NUTRIEN_PROTEIN: 11.0,
        NUTRIEN_BESI: 7.0,
        NUTRIEN_SENG: 3.0,
        NUTRIEN_FOLAT: 160.0,
        NUTRIEN_KALSIUM: 650.0,
    },
    ("12-23", False): {
        NUTRIEN_ENERGI: 900.0,
        NUTRIEN_PROTEIN: 20.0,
        NUTRIEN_BESI: 7.0,
        NUTRIEN_SENG: 3.0,
        NUTRIEN_FOLAT: 160.0,
        NUTRIEN_KALSIUM: 650.0,
    },
}

VIT_A_PRAFORM_MAKS_MCG = 600.0
VIT_A_MINYAK_MCG_PER_G = 13.5
SENG_MAKS_MG: dict[str, float] = {
    "6-8": 5.0,
    "9-11": 5.0,
    "12-23": 7.0,
}
MINYAK_MAKS_G = 10.0
HATI_MAKS_G = 8.0
HATI_MAKS_PER_MINGGU = 1

BAHAN_HATI = frozenset({"hati_ayam", "hati_sapi"})
BAHAN_MINYAK = frozenset({"minyak_sawit", "minyak"})

# (slot_utama, slot_selingan) per hari.
SLOT_MAKAN: dict[tuple[str, bool], tuple[int, int]] = {
    ("6-8", True): (2, 1),
    ("6-8", False): (3, 1),
    ("9-11", True): (3, 1),
    ("9-11", False): (4, 1),
    ("12-23", True): (3, 2),
    ("12-23", False): (4, 2),
}
MAKAN_UTAMA_MIN: dict[str, int] = {
    "6-8": 2,
    "9-11": 3,
    "12-23": 3,
}
PORSI_PILIHAN: dict[bool, tuple[float, ...]] = {
    True: (1.0, 1.5),
    False: (1.0, 1.5, 2.0),
}
ULANG_RESEP_MAKS = 2
ENERGI_MAKS_RASIO = 1.2
ENERGI_MAKS_BLOK_PENDEK_RASIO = 1.3
SENG_PENJAGA_JADWAL_RASIO = 0.9

JENIS_HEWANI_VARIASI = ("UNGGAS", "TELUR", "IKAN", "DAGING", "KRUSTASEA")
MIN_JENIS_HEWANI = 2

AMBANG_CUKUP_EP = 0.95
AMBANG_LAYAK_EP = 0.80
AMBANG_CUKUP_MIKRO = 0.80

TOLERANSI_TAHAP = (0.01, 0.0, 0.02, 0.0)

# Batas node utama untuk determinisme (INV-08) dan batas waktu sebagai pengaman luar.
NODE_LIMIT_TAHAP1 = 50_000
NODE_LIMIT_TAHAP2_4 = 20_000
NODE_LIMIT_CEK_KATALOG = 25_000
NODE_LIMIT_BIAYA_MIN = 80_000

TIME_LIMIT_TAHAP1 = 2.0
TIME_LIMIT_TAHAP2_4 = 0.8
TIME_LIMIT_CEK_KATALOG = 1.0
TIME_LIMIT_BIAYA_MIN = 3.0

MIP_REL_GAP_TAHAP = 0.01
MIP_REL_GAP_BIAYA_MIN = 0.03


def ambil_target_harian(
    kelompok_usia: str,
    minum_asi: bool,
    energi_susu_kkal: float = ENERGI_SUSU_KKAL,
) -> dict[str, float]:
    """Kembalikan salinan target harian dengan pengurang energi susu (saat ini 0)."""
    target = dict(TARGET_HARIAN[(kelompok_usia, minum_asi)])
    if not minum_asi and energi_susu_kkal > 0:
        target[NUTRIEN_ENERGI] = max(0.0, target[NUTRIEN_ENERGI] - energi_susu_kkal)
    return target


def bobot_tahap3(kelompok_usia: str) -> dict[str, float]:
    """Bobot kekurangan mikronutrien tahap 3 (kalsium masuk untuk 12-23 bulan)."""
    return {
        NUTRIEN_BESI: 1.0,
        NUTRIEN_SENG: 1.0,
        NUTRIEN_FOLAT: 1.0,
        NUTRIEN_KALSIUM: 1.0 if kelompok_usia == "12-23" else 0.0,
    }


def tentukan_blok_belanja(telur_boleh: bool, punya_kulkas: bool) -> tuple[int, ...]:
    """Tentukan panjang blok belanja 7 hari berdasarkan telur dan kulkas."""
    if telur_boleh:
        return (3, 4)
    if punya_kulkas:
        return (2, 2, 3)
    return (2, 2, 2, 1)
