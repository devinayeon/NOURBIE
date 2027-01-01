"""Bangun data/resep/resep_kurasi.json (81 resep: 27/usia, 19 UTAMA + 8 SELINGAN)."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
KATALOG_PATH = ROOT / "data" / "katalog" / "bahan_kurasi.json"
OUT_RESEP = ROOT / "data" / "resep" / "resep_kurasi.json"

SUMBER_BUKU = (
    "Adaptasi Buku Resep MPASI/PMBA Kemenkes RI 2023-2024 & Buku KIA 2024 "
    "(nol gula/garam, belum disahkan ahli gizi)"
)

# 19 templat UTAMA: 11 bebas 4 alergen (telur, ikan, sapi, kedelai) + 8 ragam hewani/nabati
TEMPLAT_UTAMA: list[dict[str, Any]] = [
    {
        "slug": "ayam-bayam",
        "nama": ("Bubur Ayam Bayam Lumat", "Nasi Tim Ayam Bayam Cincang", "Nasi Ayam Tumis Bayam"),
        "bahan": [
            ("beras", 15, 22, 35),
            ("ayam_daging", 18, 24, 32),
            ("bayam", 12, 16, 25),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Tumis bawang dengan minyak, masak bahan pokok dan daging ayam hingga matang penuh, "
            "masukkan bayam di akhir lalu sesuaikan tekstur usia tanpa gula dan garam."
        ),
    },
    {
        "slug": "ayam-kentang-wortel",
        "nama": (
            "Bubur Kentang Ayam Wortel",
            "Tim Kentang Ayam Wortel",
            "Sup Kentang Ayam Wortel",
        ),
        "bahan": [
            ("kentang", 55, 70, 85),
            ("ayam_daging", 20, 25, 32),
            ("wortel", 15, 18, 25),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Kukus kentang, wortel, dan daging ayam sampai matang penuh, aduk dengan tumisan "
            "bawang dan minyak lalu sesuaikan tekstur usia tanpa garam."
        ),
    },
    {
        "slug": "ayam-ubi-labu",
        "nama": (
            "Bubur Ubi Ayam Labu Kuning",
            "Tim Ubi Ayam Labu Cincang",
            "Ubi Kukus Ayam Labu Kuning",
        ),
        "bahan": [
            ("ubi_kuning", 45, 60, 75),
            ("ayam_daging", 18, 24, 32),
            ("labu_kuning", 20, 25, 35),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Masak daging ayam dengan bawang tumis hingga matang penuh, kukus ubi kuning dan "
            "labu kuning hingga empuk lalu haluskan sesuai tekstur usia."
        ),
    },
    {
        "slug": "ayam-singkong-tomat",
        "nama": (
            "Bubur Singkong Ayam Tomat",
            "Tim Singkong Ayam Tomat",
            "Singkong Rebus Ayam Tomat",
        ),
        "bahan": [
            ("singkong", 35, 50, 65),
            ("ayam_daging", 18, 24, 32),
            ("tomat", 12, 16, 22),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Rebus singkong sampai sangat matang dan lunak, masak ayam cincang bersama tomat "
            "dan bawang tumis lalu padukan sesuai tekstur usia."
        ),
    },
    {
        "slug": "ayam-jagung-brokoli",
        "nama": (
            "Bubur Jagung Ayam Brokoli",
            "Tim Jagung Ayam Brokoli",
            "Nasi Jagung Ayam Brokoli",
        ),
        "bahan": [
            ("jagung_kuning", 35, 45, 55),
            ("beras", 10, 14, 22),
            ("ayam_daging", 18, 24, 30),
            ("brokoli", 15, 20, 25),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Masak beras dan pipilan jagung manis hingga empuk, tambahkan ayam tumis bawang "
            "dan kukusan brokoli lalu sesuaikan tekstur usia."
        ),
    },
    {
        "slug": "ayam-beras-buncis",
        "nama": (
            "Bubur Ayam Buncis Santan",
            "Nasi Tim Ayam Buncis Santan",
            "Nasi Ayam Gurih Buncis",
        ),
        "bahan": [
            ("beras", 15, 22, 34),
            ("ayam_daging", 18, 24, 30),
            ("buncis", 12, 16, 22),
            ("santan_segar", 12, 15, 20),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.0, 1.0, 1.0),
        ],
        "langkah": (
            "Tumis bawang dan ayam hingga matang penuh, masak bersama beras, buncis iris halus, "
            "dan santan segar hingga kental matang."
        ),
    },
    {
        "slug": "ayam-tepung-kelor",
        "nama": (
            "Bubur Tepung Beras Ayam Kelor",
            "Tim Beras Ayam Daun Kelor",
            "Nasi Ayam Bening Kelor",
        ),
        "bahan": [
            ("tepung_beras", 16, 22, 32),
            ("ayam_daging", 18, 24, 32),
            ("daun_kelor", 10, 12, 16),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Masak tepung beras menjadi bubur kental, masukkan ayam cincang matang tumis bawang "
            "dan daun kelor rebus sebentar lalu sesuaikan tekstur."
        ),
    },
    {
        "slug": "ayam-labu-siam-kacang-hijau",
        "nama": (
            "Bubur Ayam Kacang Hijau Labu Siam",
            "Tim Ayam Kacang Hijau Labu Siam",
            "Nasi Ayam Kacang Hijau Labu",
        ),
        "bahan": [
            ("beras", 12, 18, 28),
            ("kacang_hijau", 10, 14, 18),
            ("ayam_daging", 16, 22, 28),
            ("labu_siam", 15, 20, 25),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Rebus kacang hijau dan beras sampai lunak, tambahkan ayam tumis bawang dan labu "
            "siam potong kecil hingga matang sempurna."
        ),
    },
    {
        "slug": "ayam-kangkung-kacang-merah",
        "nama": (
            "Bubur Ayam Kacang Merah Kangkung",
            "Tim Ayam Kacang Merah Kangkung",
            "Sup Ayam Kacang Merah Kangkung",
        ),
        "bahan": [
            ("beras", 12, 18, 28),
            ("kacang_merah", 10, 14, 18),
            ("ayam_daging", 16, 22, 28),
            ("kangkung", 12, 15, 20),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Rebus kacang merah hingga sangat empuk bersama beras, masukkan ayam matang tumis "
            "bawang dan daun kangkung cincang."
        ),
    },
    {
        "slug": "hati-ayam-wortel",
        "nama": (
            "Bubur Hati Ayam Wortel Tomat",
            "Nasi Tim Hati Ayam Tomat",
            "Nasi Tumis Hati Ayam Wortel",
        ),
        "bahan": [
            ("beras", 16, 22, 35),
            ("hati_ayam", 7, 7, 7),
            ("wortel", 14, 18, 24),
            ("tomat", 12, 15, 20),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Masak beras bersama hati ayam maksimal 7 gram sampai matang penuh, tambahkan "
            "wortel, tomat, bawang tumis, dan minyak lalu sesuaikan tekstur."
        ),
    },
    {
        "slug": "kacang-hijau-ubi-santan",
        "nama": (
            "Bubur Kacang Hijau Ubi Santan",
            "Tim Kacang Hijau Ubi Kelor",
            "Nasi Kacang Hijau Ubi Santan",
        ),
        "bahan": [
            ("kacang_hijau", 16, 22, 28),
            ("ubi_kuning", 40, 55, 70),
            ("daun_kelor", 10, 12, 16),
            ("santan_segar", 15, 20, 25),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Rebus kacang hijau dan ubi kuning sampai empuk, masukkan santan segar, bawang "
            "tumis, dan daun kelor lalu lumatkan sesuai usia."
        ),
    },
    {
        "slug": "telur-tempe-wortel",
        "nama": (
            "Bubur Telur Tempe Wortel",
            "Nasi Tim Telur Tempe Wortel",
            "Nasi Orak-Arik Telur Tempe",
        ),
        "bahan": [
            ("beras", 14, 20, 32),
            ("telur_ayam", 22, 28, 36),
            ("tempe", 12, 16, 24),
            ("wortel", 14, 18, 22),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Masak beras, tempe, dan wortel hingga lunak, masukkan telur ayam kocok sampai "
            "matang penuh, aduk dengan tumisan bawang."
        ),
    },
    {
        "slug": "kembung-bayam-tomat",
        "nama": (
            "Bubur Kembung Bayam Tomat",
            "Nasi Tim Kembung Bayam",
            "Nasi Kembung Kukus Bayam",
        ),
        "bahan": [
            ("beras", 16, 22, 35),
            ("kembung", 22, 28, 36),
            ("bayam", 12, 16, 22),
            ("tomat", 12, 15, 20),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Kukus ikan kembung matang penuh dan buang semua duri secara teliti, campurkan "
            "dengan nasi, bayam, tomat, dan tumisan bawang."
        ),
    },
    {
        "slug": "lele-ubi-labu",
        "nama": (
            "Bubur Lele Ubi Labu Kuning",
            "Tim Lele Ubi Labu Cincang",
            "Ubi Lele Kukus Labu Tomat",
        ),
        "bahan": [
            ("ubi_kuning", 45, 58, 70),
            ("lele", 24, 30, 38),
            ("labu_kuning", 18, 24, 30),
            ("tomat", 10, 14, 18),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Kukus lele matang penuh dan pisahkan seluruh duri, padukan dengan ubi kukus, "
            "labu kuning, tomat, dan tumisan bawang."
        ),
    },
    {
        "slug": "nila-kentang-buncis",
        "nama": (
            "Bubur Nila Kentang Buncis",
            "Tim Nila Kentang Santan",
            "Kentang Kukus Nila Buncis",
        ),
        "bahan": [
            ("kentang", 55, 68, 82),
            ("nila", 26, 32, 40),
            ("buncis", 14, 18, 22),
            ("santan_segar", 12, 16, 20),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Kukus ikan nila matang penuh dan bersihkan duri, masak bersama kentang, buncis, "
            "santan segar, dan tumisan bawang."
        ),
    },
    {
        "slug": "tongkol-teri-kangkung",
        "nama": (
            "Bubur Tongkol Teri Kangkung",
            "Nasi Tim Tongkol Teri Kangkung",
            "Nasi Tongkol Teri Kangkung",
        ),
        "bahan": [
            ("beras", 16, 22, 34),
            ("tongkol", 18, 24, 30),
            ("teri_segar", 10, 14, 18),
            ("kangkung", 12, 16, 22),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Kukus tongkol sangat segar dan teri segar sampai matang penuh lalu buang duri dan "
            "haluskan, padukan dengan beras, kangkung, dan bawang tumis."
        ),
    },
    {
        "slug": "sapi-tahu-bayam",
        "nama": (
            "Bubur Sapi Tahu Bayam",
            "Kentang Tim Sapi Tahu Bayam",
            "Sup Sapi Tahu Kentang Bayam",
        ),
        "bahan": [
            ("kentang", 50, 65, 80),
            ("sapi_giling", 18, 24, 30),
            ("tahu", 16, 22, 30),
            ("bayam", 12, 16, 22),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Tumis bawang dan daging sapi sampai matang penuh, rebus bersama kentang, tahu "
            "potong kecil, dan bayam tanpa garam."
        ),
    },
    {
        "slug": "hati-sapi-brokoli",
        "nama": (
            "Bubur Hati Sapi Beras Brokoli",
            "Nasi Tim Hati Sapi Brokoli",
            "Nasi Tumis Hati Sapi Brokoli",
        ),
        "bahan": [
            ("beras", 16, 22, 35),
            ("hati_sapi", 3, 3, 3),
            ("sapi_giling", 14, 18, 24),
            ("brokoli", 15, 20, 25),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Masak beras bersama daging sapi dan hati sapi maksimal 3 gram (menjaga batas "
            "vitamin A) hingga matang penuh, tambah brokoli kukus dan bawang tumis."
        ),
    },
    {
        "slug": "udang-wortel-labu",
        "nama": (
            "Bubur Udang Wortel Labu Siam",
            "Nasi Tim Udang Wortel Labu",
            "Nasi Tumis Udang Wortel Labu",
        ),
        "bahan": [
            ("beras", 16, 22, 35),
            ("udang", 22, 28, 35),
            ("wortel", 14, 18, 24),
            ("labu_siam", 14, 18, 24),
            ("bawang", 2, 3, 4),
            ("minyak_sawit", 1.2, 1.0, 1.0),
        ],
        "langkah": (
            "Bersihkan udang segar dari kulit dan kepala lalu cincang halus, tumis bawang dan "
            "udang sampai berubah warna matang penuh, masak bersama beras, wortel, dan labu siam."
        ),
    },
]

# 8 templat SELINGAN (tanpa minyak tambahan, tanpa gula/garam)
TEMPLAT_SELINGAN: list[dict[str, Any]] = [
    {
        "slug": "pisang",
        "nama": ("Pisang Ambon Lumat", "Pisang Ambon Cincang Lunak", "Pisang Ambon Potong"),
        "bahan": [("pisang", 45, 55, 65)],
        "langkah": (
            "Pilih pisang ambon matang alami, kupas bersih lalu lumatkan atau potong sesuai "
            "kemampuan kunyah anak."
        ),
    },
    {
        "slug": "pepaya",
        "nama": ("Pepaya Matang Lumat", "Pepaya Potong Dadu Lunak", "Pepaya Matang Potong"),
        "bahan": [("pepaya", 50, 60, 70)],
        "langkah": (
            "Kupas dan buang biji pepaya matang, lumatkan atau potong kecil bersih tanpa "
            "tambahan gula."
        ),
    },
    {
        "slug": "alpukat-pisang",
        "nama": ("Puree Alpukat Pisang", "Alpukat Pisang Tumbuk", "Potongan Alpukat Pisang"),
        "bahan": [("alpukat", 35, 45, 55), ("pisang", 25, 30, 35)],
        "langkah": (
            "Kerok daging alpukat matang dan campurkan dengan pisang matang, sajikan lembut "
            "tanpa gula."
        ),
    },
    {
        "slug": "mangga-jeruk",
        "nama": ("Puree Mangga Jeruk Manis", "Mangga Potong Sari Jeruk", "Salad Mangga Jeruk"),
        "bahan": [("mangga", 40, 50, 60), ("jeruk", 25, 30, 40)],
        "langkah": (
            "Potong daging mangga harumanis matang dan buang biji jeruk manis, sajikan segar "
            "sesuai tekstur usia."
        ),
    },
    {
        "slug": "kacang-hijau-ubi",
        "nama": (
            "Puree Kacang Hijau Ubi",
            "Kacang Hijau Ubi Tumbuk",
            "Bola Kacang Hijau Ubi Kukus",
        ),
        "bahan": [("kacang_hijau", 12, 16, 20), ("ubi_kuning", 30, 40, 50)],
        "langkah": (
            "Rebus kacang hijau hingga pecah lunak bersama ubi kuning kukus, haluskan atau "
            "bentuk lembut tanpa gula."
        ),
    },
    {
        "slug": "labu-jagung-santan",
        "nama": (
            "Puree Labu Jagung Santan",
            "Puding Labu Jagung Santan",
            "Kukus Labu Jagung Santan",
        ),
        "bahan": [
            ("labu_kuning", 30, 40, 50),
            ("jagung_kuning", 20, 25, 30),
            ("santan_segar", 15, 20, 25),
        ],
        "langkah": (
            "Kukus labu kuning dan pipilan jagung manis sampai lunak, aduk dengan santan matang "
            "lalu saring atau potong sesuai usia."
        ),
    },
    {
        "slug": "telur-puyuh-kentang",
        "nama": (
            "Puree Kentang Telur Puyuh",
            "Kentang Tumbuk Telur Puyuh",
            "Kroket Kukus Kentang Puyuh",
        ),
        "bahan": [("kentang", 35, 45, 55), ("telur_puyuh", 18, 24, 30)],
        "langkah": (
            "Rebus telur puyuh sampai matang penuh lalu belah dan lumatkan bersama kentang "
            "kukus tanpa garam."
        ),
    },
    {
        "slug": "pisang-kacang-tanah",
        "nama": (
            "Puree Pisang Kacang Tanah Halus",
            "Pisang Tumbuk Kacang Tanah Halus",
            "Pisang Kukus Saus Kacang Halus",
        ),
        "bahan": [("pisang", 45, 55, 65), ("kacang_tanah_halus", 8, 10, 12)],
        "langkah": (
            "Campurkan kacang tanah sangrai giling sangat halus (pasta licin tanpa butiran keras) "
            "dengan pisang ambon matang lumat tanpa tambahan gula."
        ),
    },
]

USIA_CFG = [
    ("6-8", "LUMAT", 0),
    ("9-11", "CINCANG", 1),
    ("12-23", "KELUARGA", 2),
]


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
    katalog = json.loads(KATALOG_PATH.read_text(encoding="utf-8"))
    by_kode = {b["kode"]: b for b in katalog["bahan"]}

    resep_list: list[dict[str, Any]] = []
    for usia, tekstur, idx in USIA_CFG:
        for slot, daftar in (("UTAMA", TEMPLAT_UTAMA), ("SELINGAN", TEMPLAT_SELINGAN)):
            for tmpl in daftar:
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
