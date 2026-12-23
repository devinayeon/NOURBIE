"""Uji acak aturan triase. Jalankan: python uji_acak.py [jumlah] [benih]

Yang diperiksa pada setiap anak acak:
1. menambah kabar buruk tidak pernah menurunkan tingkat atau melonggarkan izin menu;
2. menu tidak terbuka selama ada tanda bahaya, sakit lain, atau ukuran yang jelas kurus;
3. selalu ada tepat satu tingkat, dan HIJAU atau ABU penutup (R14, R15) tidak bercampur aturan lain;
4. hasilnya diterima skema/hp.sql.
"""
import collections
import json
import pathlib
import random
import sqlite3
import sys
from dataclasses import replace
from datetime import date, timedelta

from mesin import IZIN, LMS, TINGKAT, Masukan, nilai, tambah_bulan, usia_bulan

JUMLAH = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
R = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
TANDA = ["tidak_bisa_minum", "muntah_semua", "kejang", "sangat_lemas", "sesak"]
SAKIT = ["demam", "diare_berdarah", "diare_14", "batuk_14", "tb", "sulit_telan", "penyakit_lama", "tidak_yakin"]
REAKSI = ["sesak", "bengkak_wajah", "muntah", "lemas", "ruam"]
UJUNG_BULAN = [date(2025, 8, 31), date(2026, 1, 31), date(2028, 2, 29), date(2028, 1, 31), date(2026, 2, 28)]
hari = lambda n: timedelta(days=n)
kadang = lambda isi, peluang: tuple(x for x in isi if R.random() < peluang)


def anak_acak():
    lahir = R.choice(UJUNG_BULAN) if R.random() < .35 else date(2025, 1, 1) + hari(R.randrange(1100))
    tepi = R.random() < .6
    ukur = tambah_bulan(lahir, R.choice([5, 6, 8, 9, 11, 12, 23, 24])) + hari(R.randrange(-3, 4)) if tepi \
        else lahir + hari(R.randrange(100, 800))
    jk = R.choice("PL")
    prematur = R.choices(["TIDAK", "YA", "TIDAK_TAHU"], [8, 2, 1])[0]
    L, M, sebar = LMS["wfa", jk][(ukur - lahir).days]
    gram = lambda z: min(30000, max(1000, int(1000 * M * max(.2, 1 + L * sebar * z) ** (1 / L))))
    akhir = gram(R.gauss(-.6, 1.4) if R.random() < .85 else R.uniform(-7, 6))
    berat = {ukur: akhir} if R.random() < .97 else {}
    for _ in range(R.choice([0, 1, 1, 1, 2, 3]) if berat else 0):
        lalu = ukur - hari(R.choice([R.randrange(1, 201), 25, 26, 30, 35, 36, 53, 54, 60, 68, 69, 90, 91]))
        if lalu >= lahir:
            berat.setdefault(lalu, min(30000, max(1000, akhir - R.choice([R.randrange(-900, 900), 0, 80, 350]))))
    panjang = lila = ()
    if R.random() < .92:
        tp = max(lahir, ukur - hari(R.choice([0, 0, 0, 0, 30, 31, 45, R.randrange(120)])))
        _, tengah, s = LMS["lfa", jk][(tp - lahir).days]
        panjang = ((tp, int(10 * tengah * (1 + s * R.gauss(-.7, 1.3))), R.choice(["TELENTANG", "TELENTANG", "BERDIRI"])),)
    if R.random() < .45:
        lila = ((ukur - hari(R.choice([0, 0, 0, 31, 40, 90])), R.choice([R.randrange(105, 170), 114, 115, 124, 125, 140])),)
    return Masukan(
        hari_ini=ukur + hari(R.choice([0, 0, 0, 0, 1, 5, 20, 30, 31, 32, 45])), lahir=lahir, jk=jk, prematur=prematur,
        minggu=R.choice([None, *range(22, 37)]) if prematur == "YA" else None,
        tanda=kadang(TANDA, .012), edema=R.choices(["TIDAK", "SATU_KAKI", "DUA_KAKI", "TIDAK_YAKIN"], [93, 3, 2, 2])[0],
        reaksi=kadang(REAKSI, .015), gejala=kadang(SAKIT, .012), berat=tuple(berat.items()), panjang=panjang, lila=lila,
        kms=R.choices(["N", "T", "TIDAK_TAHU"], [6, 2, 2])[0], ada_ketik_ulang=R.random() < .01)


def lebih_buruk(m):
    for kolom, isi in (("tanda", TANDA), ("gejala", SAKIT), ("reaksi", REAKSI)):
        ada = getattr(m, kolom)
        for x in isi:
            if x not in ada:
                yield f"{kolom} {x}", replace(m, **{kolom: ada + (x,)})
    if m.edema == "TIDAK":
        for x in ("SATU_KAKI", "DUA_KAKI", "TIDAK_YAKIN"):
            yield f"edema {x}", replace(m, edema=x)
    if m.kms == "N":
        yield "KMS N menjadi T", replace(m, kms="T")


def ada_bahaya(m, h):
    lila = max(m.lila) if m.lila else None
    return bool(m.tanda or m.gejala or m.edema != "TIDAK" or set(m.reaksi) - {"ruam"} or m.ada_ketik_ulang
                or (h["wlz"] is not None and h["wlz"] < -2) or (h["waz"] is not None and h["waz"] < -3)
                or (lila and lila[1] < 125 and usia_bulan(m.lahir, lila[0]) >= 6))


db = sqlite3.connect(":memory:")
db.executescript((pathlib.Path(__file__).parents[2] / "skema" / "hp.sql").read_text(encoding="utf-8"))
db.execute("INSERT INTO anak(id,panggilan,jenis_kelamin,tanggal_lahir,lahir_prematur,dibuat_at) "
           "VALUES('a','Adik','P','2026-01-01','TIDAK','x')")


def simpan(i, m, h):
    kolom = dict(
        id=str(i), anak_id="a", tanda_bahaya=json.dumps({x: "YA" for x in m.tanda}),
        gejala=json.dumps({x: "YA" for x in m.gejala}), edema=m.edema, status_kms=m.kms,
        reaksi="BERAT" if set(m.reaksi) - {"ruam"} else "RINGAN" if m.reaksi else "TIDAK",
        tingkat=h["tingkat"], izin_menu=h["izin"], aturan_menyala=json.dumps(h["aturan"]), zscore="{}",
        kecepatan=h["kecepatan"], versi_aturan="x", dihitung_pada="t", berlaku_sampai="t", sesudah_merah="SALAH_TEKAN")
    db.execute(f"INSERT INTO penapisan({','.join(kolom)}) VALUES({','.join('?' * len(kolom))})", list(kolom.values()))


temuan, sebaran = collections.Counter(), collections.Counter()
for i in range(JUMLAH):
    m = anak_acak()
    h = nilai(m)
    sebaran[h["tingkat"]] += 1
    if {"R14", "R15", "DI_LUAR_USIA"} & set(h["aturan"]) and len(h["aturan"]) > 1:
        temuan["aturan penutup bercampur aturan lain"] += 1
    if h["izin"] in ("YA", "DAMPING") and ada_bahaya(m, h):
        temuan["menu terbuka padahal ada bahaya"] += 1
    for nama, buruk in lebih_buruk(m):
        b = nilai(buruk)
        if TINGKAT.index(b["tingkat"]) < TINGKAT.index(h["tingkat"]):
            temuan["tingkat turun sesudah " + nama] += 1
        if IZIN.index(b["izin"]) < IZIN.index(h["izin"]):
            temuan["izin melonggar sesudah " + nama] += 1
    try:
        simpan(i, m, h)
    except sqlite3.IntegrityError as galat:
        temuan[f"ditolak hp.sql: {galat}"] += 1

print(f"{JUMLAH} anak acak, sebaran {dict(sebaran)}")
for nama, n in temuan.most_common():
    print(f"  PELANGGARAN {n}x {nama}")
print("tanpa pelanggaran" if not temuan else "GAGAL")
sys.exit(bool(temuan))
