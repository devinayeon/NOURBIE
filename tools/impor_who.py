"""Unduh 10 tabel resmi WHO, ekspor ke CSV bersih di data/who/, dan tulis checksum SHA-256."""

from __future__ import annotations

import csv
import hashlib
import json
import random
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
WHO_XLSX_DIR = ROOT / "plan-dev" / "uji" / "klinis" / "who"
WHO_CSV_DIR = ROOT / "data" / "who"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

SUMBER_WHO: list[dict[str, str]] = [
    {
        "xlsx": "wfa_girls.xlsx",
        "csv": "wfa_girls_lms.csv",
        "jenis": "wfa",
        "jk": "P",
        "url": "https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/weight-for-age/expanded-tables/wfa-girls-zscore-expanded-tables.xlsx",
    },
    {
        "xlsx": "wfa_boys.xlsx",
        "csv": "wfa_boys_lms.csv",
        "jenis": "wfa",
        "jk": "L",
        "url": "https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/weight-for-age/expanded-tables/wfa-boys-zscore-expanded-tables.xlsx",
    },
    {
        "xlsx": "lfa_girls.xlsx",
        "csv": "lfa_girls_lms.csv",
        "jenis": "lfa",
        "jk": "P",
        "url": "https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/length-height-for-age/expandable-tables/lhfa-girls-zscore-expanded-tables.xlsx",
    },
    {
        "xlsx": "lfa_boys.xlsx",
        "csv": "lfa_boys_lms.csv",
        "jenis": "lfa",
        "jk": "L",
        "url": "https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/length-height-for-age/expandable-tables/lhfa-boys-zscore-expanded-tables.xlsx",
    },
    {
        "xlsx": "wfl_girls.xlsx",
        "csv": "wfl_girls_lms.csv",
        "jenis": "wfl",
        "jk": "P",
        "url": "https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/weight-for-length-height/expanded-tables/wfl-girls-zscore-expanded-table.xlsx",
    },
    {
        "xlsx": "wfl_boys.xlsx",
        "csv": "wfl_boys_lms.csv",
        "jenis": "wfl",
        "jk": "L",
        "url": "https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/weight-for-length-height/expanded-tables/wfl-boys-zscore-expanded-table.xlsx",
    },
    {
        "xlsx": "kecepatan_girls_1.xlsx",
        "csv": "velocity_girls_1m.csv",
        "jenis": "vel_1m",
        "jk": "P",
        "url": "https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/weight-velocity/ttt-weight-girls-1mon-p.xlsx",
    },
    {
        "xlsx": "kecepatan_boys_1.xlsx",
        "csv": "velocity_boys_1m.csv",
        "jenis": "vel_1m",
        "jk": "L",
        "url": "https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/weight-velocity/ttt-weight-boys-1mon-p.xlsx",
    },
    {
        "xlsx": "kecepatan_girls_2.xlsx",
        "csv": "velocity_girls_2m.csv",
        "jenis": "vel_2m",
        "jk": "P",
        "url": "https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/weight-velocity/ttt-weight-girls-2mon-p.xlsx",
    },
    {
        "xlsx": "kecepatan_boys_2.xlsx",
        "csv": "velocity_boys_2m.csv",
        "jenis": "vel_2m",
        "jk": "L",
        "url": "https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/weight-velocity/ttt-weight-boys-2mon-p.xlsx",
    },
]


def _sha256_file(path: Path, *, normalisasi_lf: bool = False) -> str:
    raw = path.read_bytes()
    if normalisasi_lf:
        raw = raw.replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest()


def _baca_baris_xlsx(jalur: Path) -> list[list[str]]:
    hasil: list[list[str]] = []
    with zipfile.ZipFile(jalur) as z:
        teks: list[str] = []
        if "xl/sharedStrings.xml" in z.namelist():
            root_ss = ET.fromstring(z.read("xl/sharedStrings.xml"))
            teks = [
                "".join(t.text or "" for t in si.iter(NS + "t"))
                for si in root_ss.findall(NS + "si")
            ]
        lembar = min(n for n in z.namelist() if n.startswith("xl/worksheets/sheet"))
        root_sh = ET.fromstring(z.read(lembar))
        for r in root_sh.iter(NS + "row"):
            isi: list[str] = []
            for c in r.findall(NS + "c"):
                ref = c.get("r") or ""
                kolom = 0
                for huruf in filter(str.isalpha, ref):
                    kolom = kolom * 26 + ord(huruf) - 64
                if kolom > len(isi):
                    isi.extend([""] * (kolom - 1 - len(isi)))
                v = c.find(NS + "v")
                raw = "" if v is None or v.text is None else v.text
                isi.append(teks[int(raw)] if c.get("t") == "s" and raw else raw)
            hasil.append(isi)
    return hasil


def _unduh_xlsx(url: str, tujuan: Path, ulang: bool = False) -> None:
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    if tujuan.exists() and not ulang and tujuan.stat().st_size > 1000:
        return
    req = urllib.request.Request(url, headers={"User-Agent": "NOURBIE-DataEngineer/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read()
    tujuan.write_bytes(data)


def _konversi_csv(item: dict[str, str], xlsx_path: Path, csv_path: Path) -> list[dict[str, Any]]:
    baris = _baca_baris_xlsx(xlsx_path)
    header_raw = [h.strip() for h in baris[0]]
    data_rows = baris[1:]
    jenis = item["jenis"]
    rekaman: list[dict[str, Any]] = []

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    if jenis in ("wfa", "lfa", "wfl"):
        # Kolom baku WHO expanded: [0]=Day/Length, [1]=L, [2]=M, [3]=S, [4..]=SD4neg..SD4
        idx_map = {h.lower(): idx for idx, h in enumerate(header_raw)}
        kol_sd3n = idx_map.get("sd3neg")
        kol_sd2n = idx_map.get("sd2neg")
        kol_sd2 = idx_map.get("sd2")
        kol_sd3 = idx_map.get("sd3")
        kunci_kol = "length_mm" if jenis == "wfl" else "day"
        skala = 10 if jenis == "wfl" else 1
        fields = [kunci_kol, "L", "M", "S"]
        if all(k is not None for k in (kol_sd3n, kol_sd2n, kol_sd2, kol_sd3)):
            fields.extend(["SD3neg", "SD2neg", "SD2", "SD3"])

        with csv_path.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            for r in data_rows:
                if len(r) < 4 or not r[0].strip():
                    continue
                row_dict: dict[str, Any] = {
                    kunci_kol: round(float(r[0]) * skala),
                    "L": f"{float(r[1]):.6g}",
                    "M": f"{float(r[2]):.6g}",
                    "S": f"{float(r[3]):.6g}",
                }
                if (
                    len(fields) == 8
                    and kol_sd3n is not None
                    and kol_sd2n is not None
                    and kol_sd2 is not None
                    and kol_sd3 is not None
                ):
                    row_dict["SD3neg"] = f"{float(r[kol_sd3n]):.6g}"
                    row_dict["SD2neg"] = f"{float(r[kol_sd2n]):.6g}"
                    row_dict["SD2"] = f"{float(r[kol_sd2]):.6g}"
                    row_dict["SD3"] = f"{float(r[kol_sd3]):.6g}"
                writer.writerow(row_dict)
                rekaman.append(row_dict)
    else:
        # Velocity: baris ke-n -> end_month = n + selang; kolom P5, P15, P99 dibaca dari header.
        selang = 1 if jenis == "vel_1m" else 2
        idx_map = {h.lower(): idx for idx, h in enumerate(header_raw)}
        kol_p5 = idx_map.get("p5", 7)
        kol_p15 = idx_map.get("p15", 8)
        kol_p99 = idx_map.get("p99", len(header_raw) - 1)
        fields = ["interval", "end_month", "p5_g", "p15_g", "p99_g"]
        with csv_path.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            for n, r in enumerate(data_rows):
                if len(r) <= max(kol_p5, kol_p15) or not r[0].strip():
                    continue
                p99_val = r[kol_p99] if kol_p99 < len(r) and r[kol_p99] else ""
                row_dict = {
                    "interval": r[0].strip(),
                    "end_month": n + selang,
                    "p5_g": f"{float(r[kol_p5]):.6g}",
                    "p15_g": f"{float(r[kol_p15]):.6g}",
                    "p99_g": f"{float(p99_val):.6g}" if p99_val else "",
                }
                writer.writerow(row_dict)
                rekaman.append(row_dict)
    return rekaman


def main() -> None:
    WHO_XLSX_DIR.mkdir(parents=True, exist_ok=True)
    WHO_CSV_DIR.mkdir(parents=True, exist_ok=True)

    meta_berkas: list[dict[str, Any]] = []
    baris_checksum: list[str] = []
    kolam_sampel: list[dict[str, Any]] = []

    for item in SUMBER_WHO:
        xlsx_path = WHO_XLSX_DIR / item["xlsx"]
        csv_path = WHO_CSV_DIR / item["csv"]
        _unduh_xlsx(item["url"], xlsx_path)
        rekaman = _konversi_csv(item, xlsx_path, csv_path)
        sha_xlsx = _sha256_file(xlsx_path)
        sha_csv = _sha256_file(csv_path, normalisasi_lf=True)
        baris_checksum.append(f"{sha_csv}  {item['csv']}")
        meta_berkas.append(
            {
                "csv": item["csv"],
                "xlsx": item["xlsx"],
                "jenis": item["jenis"],
                "jk": item["jk"],
                "url": item["url"],
                "jumlah_baris": len(rekaman),
                "sha256_xlsx": sha_xlsx,
                "sha256_csv": sha_csv,
            }
        )
        for row in rekaman:
            kolam_sampel.append({"berkas": item["csv"], **row})

    (WHO_CSV_DIR / "checksums.sha256").write_text(
        "\n".join(baris_checksum) + "\n", encoding="utf-8", newline="\n"
    )

    rng = random.Random(20270102)
    sampel_20 = rng.sample(kolam_sampel, k=min(20, len(kolam_sampel)))
    sumber_json = {
        "sumber": "WHO Child Growth Standards (cdn.who.int)",
        "diunduh_pada_utc": datetime.now(UTC).isoformat(),
        "catatan": "10 tabel resmi WHO dikonversi dengan skrip deterministik tanpa ketik manual.",
        "berkas": meta_berkas,
        "sampel_verifikasi_20_baris": sampel_20,
    }
    (WHO_CSV_DIR / "sumber.json").write_text(
        json.dumps(sumber_json, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"OK WHO: {len(meta_berkas)} tabel diunduh & dikonversi ke {WHO_CSV_DIR}")


if __name__ == "__main__":
    main()
