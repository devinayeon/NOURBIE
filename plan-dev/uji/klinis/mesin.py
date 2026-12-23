"""Mesin acuan untuk ../../09-mesin-klinis.md. Belum disahkan tenaga kesehatan.

Dipakai untuk menghitung vektor uji. Kode aplikasi ada di packages/klinis dan ditulis terpisah;
bila keduanya berbeda, cari tahu mana yang salah, jangan menyalin salah satunya.
Tabel WHO dibaca dari folder who/ di sebelah berkas ini. Alamat unduhnya ada di ../README.md.
"""
import calendar
import math
import pathlib
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import date, timedelta

FOLDER = pathlib.Path(__file__).parent / "who"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


# ---------- Tabel WHO ----------
def baris_xlsx(jalur):
    with zipfile.ZipFile(jalur) as z:
        teks = []
        if "xl/sharedStrings.xml" in z.namelist():
            teks = ["".join(t.text or "" for t in si.iter(NS + "t"))
                    for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(NS + "si")]
        lembar = min(n for n in z.namelist() if n.startswith("xl/worksheets/sheet"))
        for r in ET.fromstring(z.read(lembar)).iter(NS + "row"):
            isi = []
            for c in r.findall(NS + "c"):
                kolom = 0
                for huruf in filter(str.isalpha, c.get("r")):
                    kolom = kolom * 26 + ord(huruf) - 64
                isi += [""] * (kolom - 1 - len(isi))
                v = c.find(NS + "v")
                v = "" if v is None else v.text
                isi.append(teks[int(v)] if c.get("t") == "s" and v else v)
            yield isi


def tabel_lms(jalur, skala):
    """Kunci: usia dalam hari, atau panjang dalam milimeter bila skala 10."""
    return {round(float(r[0]) * skala): tuple(map(float, r[1:4]))
            for r in list(baris_xlsx(jalur))[1:] if len(r) > 3 and r[0]}


def tabel_kecepatan(jalur, selang):
    """Kunci: usia akhir dalam bulan. Nilai: p5 dan p15 dalam gram."""
    return {n + selang: (float(r[7]), float(r[8])) for n, r in enumerate(list(baris_xlsx(jalur))[1:])}


LMS = {(i, jk): tabel_lms(FOLDER / f"{i}_{b}.xlsx", 10 if i == "wfl" else 1)
       for i in ("wfa", "lfa", "wfl") for jk, b in (("P", "girls"), ("L", "boys"))}
KECEPATAN = {(s, jk): tabel_kecepatan(FOLDER / f"kecepatan_{b}_{s}.xlsx", s)
             for s in (1, 2) for jk, b in (("P", "girls"), ("L", "boys"))}


def kbm(jk, bulan):
    """Kenaikan berat minimum dalam gram untuk usia 6-24 bulan, Buku KIA 2024 hlm. 131 dan 143."""
    batas_400, batas_300 = (7, 11) if jk == "L" else (6, 10)
    return 400 if bulan <= batas_400 else 300 if bulan <= batas_300 else 200


# ---------- Masukan ----------
@dataclass(frozen=True)
class Masukan:
    hari_ini: date
    lahir: date
    jk: str = "P"
    prematur: str = "TIDAK"        # TIDAK, YA, TIDAK_TAHU
    minggu: int = None             # 22-36, hanya bila prematur YA
    tanda: tuple = ()              # tanda bahaya R1 yang dijawab ada atau tidak yakin
    edema: str = "TIDAK"           # TIDAK, SATU_KAKI, DUA_KAKI, TIDAK_YAKIN
    reaksi: tuple = ()             # sesak, bengkak_wajah, muntah, lemas, ruam
    gejala: tuple = ()             # sakit lain di S-20
    berat: tuple = ()              # (tanggal, gram)
    panjang: tuple = ()            # (tanggal, mm, TELENTANG atau BERDIRI)
    lila: tuple = ()               # (tanggal, mm)
    kms: str = "TIDAK_TAHU"        # N, T, TIDAK_TAHU; milik penimbangan terakhir
    ada_ketik_ulang: bool = False  # ukuran terakhir tidak WAJAR
    dua_kali_r2: bool = False      # ukuran terakhir BELUM_SAH_MERAH
    hanya_tanda: bool = False      # berhenti di S-02, ukuran belum ditanya


# ---------- Hitungan ----------
def tambah_bulan(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    y, m = d.year + y, m + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def usia_bulan(lahir, t):
    n = 0
    while tambah_bulan(lahir, n + 1) <= t:
        n += 1
    return n


def z_lms(x, lms, batasi):
    L, M, S = lms
    z = math.log(x / M) / S if L == 0 else ((x / M) ** L - 1) / (L * S)
    if batasi and abs(z) > 3:
        sd = lambda k: M * (1 + L * S * k) ** (1 / L) if L else M * math.exp(S * k)
        return 3 + (x - sd(3)) / (sd(3) - sd(2)) if z > 0 else -3 + (x - sd(-3)) / (sd(-2) - sd(-3))
    return z


def lahir_koreksi(m):
    return m.lahir + timedelta(weeks=40 - m.minggu) if m.prematur == "YA" and m.minggu else m.lahir


def lahir_menu(m):
    if m.prematur != "TIDAK" and m.minggu is None:
        return m.lahir + timedelta(weeks=12)
    return lahir_koreksi(m)


def z_skor(m):
    """WAZ, LAZ, WLZ, dan batas atas WLZ dari panjang yang lebih tua dari 30 hari."""
    waz = laz = wlz = batas_atas = None
    lahir = lahir_koreksi(m)
    if m.berat:
        tb, gram = max(m.berat)
        acuan = LMS["wfa", m.jk].get((tb - lahir).days)
        waz = acuan and z_lms(gram / 1000, acuan, True)
    if m.panjang:
        tp, mm, posisi = max(m.panjang)
        if posisi == "BERDIRI" and usia_bulan(m.lahir, tp) < 24:
            mm += 7
        acuan = LMS["lfa", m.jk].get((tp - lahir).days)
        laz = acuan and z_lms(mm / 10, acuan, False)
        acuan = LMS["wfl", m.jk].get(mm)
        if m.berat and acuan:
            z = z_lms(gram / 1000, acuan, True)
            if abs((tp - tb).days) <= 30:
                wlz = z
            elif tp < tb:
                batas_atas = z
    return waz, laz, wlz, batas_atas


def kecepatan(m):
    b = sorted(m.berat)
    hasil = []
    if len(b) > 1:
        t1, g1 = b[-1]
        bulan = round((t1 - lahir_koreksi(m)).days / 30.4375)
        for t0, g0 in b[:-1]:
            hari = (t1 - t0).days
            selang = 1 if 26 <= hari <= 35 and bulan <= 12 else 2 if 54 <= hari <= 68 and bulan <= 24 else None
            batas = selang and KECEPATAN[selang, m.jk].get(bulan)
            if batas:
                hasil.append(0 if g1 - g0 < batas[0] else 1 if g1 - g0 < batas[1] else 2)
    return ("DI_BAWAH_P5", "P5_P15", "P15_KE_ATAS")[min(hasil)] if hasil else "TIDAK_DAPAT_DINILAI"


# ---------- Aturan ----------
TINGKAT = ["HIJAU", "ABU", "KUNING", "ORANYE", "MERAH"]
IZIN = ["YA", "DAMPING", "TAHAN", "TIDAK"]
ATURAN = {
    "R1": ("MERAH", "TIDAK"), "R2": ("MERAH", "TIDAK"), "R3": ("MERAH", "TIDAK"),
    "R4": ("ORANYE", "TAHAN"), "R5": ("ORANYE", "TAHAN"), "R6": ("ORANYE", "TAHAN"),
    "R7": ("KUNING", "DAMPING"), "R8": ("KUNING", "DAMPING"), "R9": ("KUNING", "DAMPING"),
    "R10": ("KUNING", "DAMPING"), "R11": ("KUNING", "TAHAN"), "R12": ("KUNING", "DAMPING"),
    "R13": ("ABU", "TAHAN"), "R14": ("HIJAU", "YA"), "R15": ("ABU", "DAMPING"),
    "DI_LUAR_USIA": ("ABU", "TAHAN"),
}


def nilai(m):
    menyala = {}
    def nyala(kode, syarat):
        if syarat:
            menyala[kode] = True

    b = sorted(m.berat)
    ukur = b[-1][0] if b else m.hari_ini
    waz, laz, wlz, batas_atas = z_skor(m)
    laju = kecepatan(m)
    kurus = wlz if wlz is not None else batas_atas
    lila = max(m.lila) if m.lila else None
    lila_segar = lila and (m.hari_ini - lila[0]).days <= 31
    lingkar = lila[1] if lila and usia_bulan(m.lahir, lila[0]) >= 6 else None

    # Berlaku di semua usia
    nyala("R1", m.tanda)
    nyala("R2", m.edema in ("DUA_KAKI", "TIDAK_YAKIN") or (kurus is not None and kurus < -3)
          or (lingkar is not None and lingkar < 115) or m.dua_kali_r2)
    nyala("R3", set(m.reaksi) - {"ruam"})
    nyala("R4", m.edema == "SATU_KAKI")
    nyala("R6", m.gejala)

    if tambah_bulan(m.lahir, 6) <= ukur < tambah_bulan(m.lahir, 24):
        nyala("R4", m.ada_ketik_ulang or (waz is not None and waz < -3))
        if len(b) > 1:
            (t0, g0), (t1, g1) = b[-2:]
            puncak = max([g for t, g in b[:-1] if (t1 - t).days <= 90] or [g0])
            nyala("R4", (puncak - g1) * 100 >= 5 * puncak)
            nyala("R8", g1 <= g0)
            nyala("R8", m.kms == "TIDAK_TAHU" and 26 <= (t1 - t0).days <= 35
                  and g1 - g0 < kbm(m.jk, usia_bulan(m.lahir, t1)))
        nyala("R5", (kurus is not None and -3 <= kurus < -2) or (lingkar is not None and 115 <= lingkar < 125))
        nyala("R7", waz is not None and -3 <= waz < -2)
        nyala("R8", m.kms == "T")
        nyala("R9", laju in ("DI_BAWAH_P5", "P5_P15"))
        nyala("R10", (laz is not None and laz < -2) or (waz is not None and waz > 1) or (wlz is not None and wlz > 2))
        nyala("R11", ukur < tambah_bulan(lahir_menu(m), 6))
        nyala("R12", "ruam" in m.reaksi)
        if not m.hanya_tanda:
            basi = not b or (m.hari_ini - ukur).days > 31
            nyala("R13", (wlz is None and not lila_segar) or basi
                  or (m.kms == "TIDAK_TAHU" and laju == "TIDAK_DAPAT_DINILAI"))
            if not menyala:
                lengkap = None not in (waz, laz, wlz) and m.kms == "N" and laju == "P15_KE_ATAS"
                nyala("R14" if lengkap else "R15", True)
    elif not menyala:
        nyala("DI_LUAR_USIA", True)

    urut = [k for k in ATURAN if k in menyala]
    return {
        "tingkat": max((ATURAN[k][0] for k in urut), key=TINGKAT.index),
        "izin": max((ATURAN[k][1] for k in urut), key=IZIN.index),
        "aturan": urut, "kecepatan": laju, "waz": waz, "laz": laz, "wlz": wlz,
    }
