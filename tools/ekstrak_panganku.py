"""Ekstrak indeks penuh 5.288 pangan & detail gizi target dari www.panganku.org/id-ID."""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "mentah"
RISET_DIR = ROOT / "data" / "riset"
INDEX_CSV = RISET_DIR / "indeks_panganku_5288.csv"
DETAIL_RAW_JSON = RAW_DIR / "panganku_detail.json"
LAPORAN_JSON = RISET_DIR / "laporan_eksplorasi_panganku.json"

BASE_URL = "https://www.panganku.org/id-ID"
USER_AGENT = "NOURBIE-DataEngineer/1.0 (+https://github.com/devinayeon/NOURBIE)"

_RE_ROW = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S | re.I)
_RE_TD = re.compile(r"<td[^>]*>(.*?)</td>", re.S | re.I)
_RE_TAG = re.compile(r"<[^>]+>")


def _bersih(raw: str) -> str:
    txt = html.unescape(_RE_TAG.sub(" ", raw))
    return re.sub(r"\s+", " ", txt).strip()


def ambil_indeks(client: httpx.Client) -> list[dict[str, str]]:
    """Ambil seluruh tabel /id-ID/semua_nutrisi dalam satu permintaan GET."""
    resp = client.get(f"{BASE_URL}/semua_nutrisi", timeout=40.0)
    resp.raise_for_status()
    m_tbody = re.search(r"<tbody[^>]*>(.*?)</tbody>", resp.text, re.S | re.I)
    if not m_tbody:
        raise RuntimeError("Elemen <tbody> tidak ditemukan di /id-ID/semua_nutrisi")
    rows: list[dict[str, str]] = []
    for m_tr in _RE_ROW.finditer(m_tbody.group(1)):
        cols = [_bersih(m.group(1)) for m in _RE_TD.finditer(m_tr.group(1))]
        if len(cols) >= 5:
            rows.append(
                {
                    "nomor": cols[0],
                    "kode_pangan": cols[1],
                    "nama_pangan": cols[2],
                    "kelompok": cols[3],
                    "tipe_bahan": cols[4],
                }
            )
    if not rows:
        raise RuntimeError("Tidak ada baris pangan yang berhasil diparsing")
    return rows


def simpan_indeks(rows: list[dict[str, str]]) -> None:
    RISET_DIR.mkdir(parents=True, exist_ok=True)
    with INDEX_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=["nomor", "kode_pangan", "nama_pangan", "kelompok", "tipe_bahan"]
        )
        writer.writeheader()
        writer.writerows(rows)


def _parse_angka_id(raw: str) -> float | None:
    """Parse angka gaya panganku.org (koma pemisah ribuan, titik desimal; '-' -> None)."""
    s = raw.strip()
    if not s or s == "-" or s.lower() in ("tr", "na", "n/a", "null"):
        return None
    s = s.replace(",", "")
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    return float(m.group(0)) if m else None


def parse_detail_html(html_text: str, kode_pangan: str) -> dict[str, Any]:
    """Parse halaman POST /id-ID/view menjadi kamus terstruktur bebas rancu."""
    teks = _bersih(html_text)

    def _cari_meta(label: str, batas: str) -> str:
        m = re.search(rf"{re.escape(label)}\s*:\s*(.*?)\s*{re.escape(batas)}", teks)
        return m.group(1).strip() if m else ""

    nama = _cari_meta("Nama", "Nama Latin")
    nama_latin = _cari_meta("Nama Latin", "Asal")
    kategori = _cari_meta("Kategori", "Tipe Bahan")
    tipe_bahan = _cari_meta("Tipe Bahan", "Keterangan")

    m_bdd = re.search(r"berat yang dapat dimakan\s+(\d+(?:\.\d+)?)\s*%", teks, re.I)
    bdd_persen = float(m_bdd.group(1)) if m_bdd else None

    # Parse seluruh baris tabel <tr><td>Label</td><td>:</td><td>Nilai Satuan</td></tr>
    nutrien_raw: dict[str, dict[str, Any]] = {}
    for m_tr in _RE_ROW.finditer(html_text):
        cols = [_bersih(m.group(1)) for m in _RE_TD.finditer(m_tr.group(1))]
        if len(cols) >= 3 and cols[1] == ":":
            kunci, nilai_str = cols[0], cols[2]
        elif len(cols) == 2 and ":" in cols[1]:
            kunci, nilai_str = cols[0], cols[1].lstrip(":").strip()
        elif len(cols) == 2 and ":" in cols[0]:
            kunci, nilai_str = cols[0].rstrip(":").strip(), cols[1]
        else:
            continue
        if kunci in ("Kode", "Nama", "Nama Latin", "Asal", "Kategori", "Tipe Bahan", "Keterangan"):
            continue
        angka = _parse_angka_id(nilai_str)
        satuan_m = re.search(r"(kkal|kcal|mcg|mg|g|%)\s*$", nilai_str, re.I)
        nutrien_raw[kunci] = {
            "raw": nilai_str,
            "nilai": angka,
            "satuan": satuan_m.group(1).lower() if satuan_m else "",
        }

    def _ambil_pertama(*pola_list: str) -> float | None:
        for pola in pola_list:
            for k, v in nutrien_raw.items():
                if re.search(pola, k, re.I) and v["nilai"] is not None:
                    return float(v["nilai"])
        return None

    return {
        "kode_pangan": kode_pangan,
        "nama": nama,
        "nama_latin": nama_latin,
        "kategori": kategori,
        "tipe_bahan": tipe_bahan,
        "bdd_persen": bdd_persen,
        "faktor_bdd": round(bdd_persen / 100.0, 3) if bdd_persen is not None else None,
        "gizi_ringkas": {
            "ENERGI_KKAL": _ambil_pertama(r"\(ENERC\)", r"^Energi"),
            "PROTEIN_G": _ambil_pertama(r"^Total Protein", r"\(PROT\)"),
            "LEMAK_G": _ambil_pertama(r"\(FATCE\)", r"^Lemak"),
            "BESI_MG": _ambil_pertama(r"\(FE\)", r"^Besi"),
            "SENG_MG": _ambil_pertama(r"\(ZN\)", r"^Seng"),
            "KALSIUM_MG": _ambil_pertama(r"\(CA\)", r"^Kalsium"),
            "FOLAT_MCG": _ambil_pertama(r"\(FOLDFE", r"\(FOL\)", r"^Folate"),
            "VIT_A_PRAFORM_MCG": _ambil_pertama(r"\(RETOL\)", r"^Retinol"),
            "VIT_A_RAE_MCG": _ambil_pertama(r"retinol activity equivalents"),
            "BETA_KAROTEN_MCG": _ambil_pertama(r"\(CARTB\)", r"Beta-carotene"),
            "VIT_C_MG": _ambil_pertama(r"\(VITC\)", r"^Vitamin C"),
        },
        "nutrien_lengkap": nutrien_raw,
    }


def ambil_detail_kode(
    client: httpx.Client, kode_list: list[str], jeda_detik: float = 0.5
) -> dict[str, dict[str, Any]]:
    """Ambil detail gizi tiap kode pangan dengan jeda sopan."""
    hasil: dict[str, dict[str, Any]] = {}
    for idx, kode in enumerate(kode_list):
        resp = client.post(
            f"{BASE_URL}/view",
            data={"haha": kode},
            headers={"Referer": f"{BASE_URL}/semua_nutrisi"},
            timeout=30.0,
        )
        resp.raise_for_status()
        hasil[kode] = parse_detail_html(resp.text, kode)
        if idx + 1 < len(kode_list):
            time.sleep(jeda_detik)
    return hasil


def main() -> None:
    parser = argparse.ArgumentParser(description="Ekstrak indeks & detail gizi panganku.org")
    parser.add_argument(
        "--hanya-indeks", action="store_true", help="Hanya unduh indeks 5.288 baris"
    )
    parser.add_argument(
        "--kode",
        nargs="*",
        default=None,
        help="Daftar kode pangan spesifik untuk diambil detailnya",
    )
    parser.add_argument("--jeda", type=float, default=0.5, help="Jeda antar permintaan (detik)")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    RISET_DIR.mkdir(parents=True, exist_ok=True)

    with httpx.Client(headers={"User-Agent": USER_AGENT}, follow_redirects=True) as client:
        rows = ambil_indeks(client)
        simpan_indeks(rows)
        mentah_count = sum(1 for r in rows if r["tipe_bahan"].lower() == "mentah")
        print(f"OK INDEKS: {len(rows)} baris ({mentah_count} Mentah) -> {INDEX_CSV}")

        if args.hanya_indeks or not args.kode:
            return

        detail = ambil_detail_kode(client, args.kode, jeda_detik=args.jeda)
        keluaran = {
            "sumber": "https://www.panganku.org/id-ID/view",
            "diambil_pada_utc": datetime.now(UTC).isoformat(),
            "jumlah_kode": len(detail),
            "item": detail,
        }
        DETAIL_RAW_JSON.write_text(
            json.dumps(keluaran, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"OK DETAIL: {len(detail)} kode -> {DETAIL_RAW_JSON}")


if __name__ == "__main__":
    main()
