"""V1 sampai V35 dari ../../09-mesin-klinis.md. Jalankan: python uji_vektor.py"""
import sys
from dataclasses import replace
from datetime import date, timedelta

from mesin import Masukan, nilai

TIMBANG = date(2026, 12, 21)
LAHIR = date(2026, 2, 21)
TDN = "TIDAK_DAPAT_DINILAI"


def anak(g0, g1, kms="N", pb=700, selang=30, umur_panjang=0, **lain):
    k = dict(jk="P", lahir=LAHIR) | lain
    return Masukan(hari_ini=k.pop("hari_ini", TIMBANG), kms=kms,
                   berat=((TIMBANG - timedelta(selang), g0), (TIMBANG, g1)),
                   panjang=((TIMBANG - timedelta(umur_panjang), pb, "TELENTANG"),), **k)


V2 = anak(7600, 7950)
V13 = anak(7600, 7950, selang=45)
LILA = lambda mm: replace(V2, lila=((TIMBANG, mm),))
BLN14 = dict(lahir=date(2025, 10, 21), pb=760)
FEB = lambda u: Masukan(u, date(2026, 2, 1), kms="N", berat=((u - timedelta(30), 6700), (u, 7200)),
                        panjang=((u, 655, "TELENTANG"),))

VEKTOR = [
    ("V1", anak(7600, 7680, "T"), "KUNING DAMPING R8", "P15_KE_ATAS"),
    ("V2", V2, "HIJAU YA R14", "P15_KE_ATAS"),
    ("V3", anak(7600, 7500), "KUNING DAMPING R8 R9", "DI_BAWAH_P5"),
    ("V4", anak(7600, 7630), "KUNING DAMPING R9", "P5_P15"),
    ("V5", anak(7600, 7530), "KUNING DAMPING R8 R9", "P5_P15"),
    ("V6", anak(7600, 7641), "HIJAU YA R14", "P15_KE_ATAS"),
    ("V7", anak(8800, 9000, "TIDAK_TAHU", **BLN14), "ABU TAHAN R13", TDN),
    ("V8", anak(8900, 9000, selang=60, **BLN14), "KUNING DAMPING R9", "P5_P15"),
    ("V9", anak(8800, 8734, pb=730, jk="L"), "KUNING DAMPING R8 R9", "P5_P15"),
    ("V10", anak(7600, 8100, edema="DUA_KAKI"), "MERAH TIDAK R2", "P15_KE_ATAS"),
    ("V11", Masukan(TIMBANG, LAHIR, tanda=("kejang",), hanya_tanda=True), "MERAH TIDAK R1", TDN),
    ("V12", replace(V2, gejala=("diare_14",)), "ORANYE TAHAN R6", "P15_KE_ATAS"),
    ("V13", V13, "ABU DAMPING R15", TDN),
    ("V14 hari ke-6 bulan", FEB(date(2026, 8, 1)), "HIJAU YA R14", None),
    ("V14 sehari sebelumnya", FEB(date(2026, 7, 31)), "ABU TAHAN DI_LUAR_USIA", None),
    ("V15", Masukan(TIMBANG, LAHIR, edema="TIDAK_YAKIN", hanya_tanda=True), "MERAH TIDAK R2", TDN),
    ("V16", replace(V2, reaksi=("ruam",)), "KUNING DAMPING R12", "P15_KE_ATAS"),
    ("V17", replace(V2, reaksi=("sesak",)), "MERAH TIDAK R3", "P15_KE_ATAS"),
    ("V18", anak(6550, 6900, pb=745), "MERAH TIDAK R2", "P15_KE_ATAS"),
    ("V19", anak(6550, 6900, "T", pb=745, umur_panjang=45, lila=((TIMBANG, 128),)), "MERAH TIDAK R2 R8", "P15_KE_ATAS"),
    ("V20", LILA(114), "MERAH TIDAK R2", "P15_KE_ATAS"),
    ("V21 LiLA 11,5", LILA(115), "ORANYE TAHAN R5", "P15_KE_ATAS"),
    ("V21 LiLA 12,5", LILA(125), "HIJAU YA R14", "P15_KE_ATAS"),
    ("V22", replace(V2, edema="SATU_KAKI"), "ORANYE TAHAN R4", "P15_KE_ATAS"),
    ("V23", anak(8000, 7200, selang=91), "ORANYE TAHAN R4 R8", TDN),
    ("V24", anak(6900, 7250, pb=730), "ORANYE TAHAN R5", "P15_KE_ATAS"),
    ("V25", anak(5600, 5900, pb=640), "ORANYE TAHAN R4 R10", "P15_KE_ATAS"),
    ("V26", anak(6300, 6600, pb=660), "KUNING DAMPING R7 R10", "P15_KE_ATAS"),
    ("V27", Masukan(TIMBANG, date(2026, 6, 22), gejala=("demam",)), "ORANYE TAHAN R6", TDN),
    ("V28", anak(5900, 6500, pb=620, lahir=date(2026, 5, 21), prematur="YA", minggu=32), "KUNING TAHAN R11", "P15_KE_ATAS"),
    ("V29 usia 8 bulan", anak(7200, 7600, pb=680, lahir=date(2026, 4, 21), prematur="TIDAK_TAHU"), "KUNING TAHAN R11", "P15_KE_ATAS"),
    ("V29 usia 10 bulan", replace(V2, prematur="TIDAK_TAHU"), "HIJAU YA R14", "P15_KE_ATAS"),
    ("V30 KMS T", replace(V13, kms="T"), "KUNING DAMPING R8", TDN),
    ("V30 ruam", replace(V13, reaksi=("ruam",)), "KUNING DAMPING R12", TDN),
    ("V31", replace(V2, ada_ketik_ulang=True), "ORANYE TAHAN R4", "P15_KE_ATAS"),
    ("V32 KMS N", replace(V2, hari_ini=TIMBANG + timedelta(32)), "ABU TAHAN R13", "P15_KE_ATAS"),
    ("V32 KMS T", replace(V2, hari_ini=TIMBANG + timedelta(32), kms="T"), "KUNING TAHAN R8 R13", "P15_KE_ATAS"),
    ("V33", anak(7600, 7850, "TIDAK_TAHU"), "KUNING DAMPING R8", "P15_KE_ATAS"),
    ("V34", anak(7600, 7900, "TIDAK_TAHU"), "ABU DAMPING R15", "P15_KE_ATAS"),
    ("V35", replace(V2, ada_ketik_ulang=True, dua_kali_r2=True), "MERAH TIDAK R2 R4", "P15_KE_ATAS"),
]

gagal = 0
for nama, masukan, harap, laju in VEKTOR:
    h = nilai(masukan)
    dapat = " ".join([h["tingkat"], h["izin"], *h["aturan"]])
    z = " ".join(f"{k.upper()} {h[k]:.2f}" for k in ("waz", "laz", "wlz") if h[k] is not None)
    if dapat != harap or (laju and h["kecepatan"] != laju):
        gagal += 1
        print(f"GAGAL {nama}: {dapat} {h['kecepatan']}, seharusnya {harap} {laju}")
    elif "-v" in sys.argv:
        print(f"lolos {nama}: {dapat} {h['kecepatan']} {z}")
print(f"{len(VEKTOR) - gagal}/{len(VEKTOR)} lolos")
sys.exit(gagal > 0)
