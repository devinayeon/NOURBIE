"""Validator lintas-domain untuk seluruh dataset NOURBIE sekaligus pembuat data/MANIFEST.json."""

from __future__ import annotations

import argparse
import asyncio
import csv
import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
API_DIR = ROOT / "services" / "api"
TOOLS_DIR = ROOT / "tools"
for p in (str(API_DIR), str(TOOLS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import muat_data  # noqa: E402

from agen.adaptor_palsu import AdaptorPalsu  # noqa: E402
from agen.penafsir import JENIS_PERUBAHAN_SAH, deteksi_tanda_bahaya, validasi_perubahan  # noqa: E402

DATA_DIR = ROOT / "data"
TURUNAN_ALERGEN = frozenset({"terasi", "petis", "rebon", "kecap", "kaldu_bubuk"})
EMPAT_ALERGEN_BAHAN = frozenset({"sapi_giling", "hati_sapi"})
EMPAT_ALERGEN_GRUP = frozenset({"TELUR", "IKAN", "KEDELAI"})


def _sha256_file(path: Path) -> str:
    """SHA-256 kanonik (LF) agar cocok lintas OS Windows (CRLF) dan Linux CI (LF)."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _cek_who() -> dict[str, Any]:
    who_dir = DATA_DIR / "who"
    cs_path = who_dir / "checksums.sha256"
    if not cs_path.is_file():
        raise AssertionError("data/who/checksums.sha256 tidak ditemukan")
    baris = [ln.strip() for ln in cs_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if len(baris) != 10:
        raise AssertionError(f"Harus ada 10 checksum WHO, ditemukan {len(baris)}")
    total_baris = 0
    for ln in baris:
        sha_expected, fname = ln.split(None, 1)
        f = who_dir / fname.strip()
        if not f.is_file():
            raise AssertionError(f"Berkas WHO hilang: {f}")
        sha_actual = _sha256_file(f)
        if sha_actual != sha_expected:
            raise AssertionError(f"SHA-256 WHO tidak cocok pada {fname}")
        with f.open("r", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            raise AssertionError(f"CSV WHO kosong: {fname}")
        total_baris += len(rows)
    return {"jumlah_tabel": 10, "total_baris_csv": total_baris}


def _cek_katalog_harga_resep() -> dict[str, Any]:
    katalog = json.loads((DATA_DIR / "katalog" / "bahan_kurasi.json").read_text(encoding="utf-8"))
    katalog_demo = json.loads(
        (DATA_DIR / "katalog" / "bahan_demo.json").read_text(encoding="utf-8")
    )
    harga = json.loads((DATA_DIR / "harga" / "harga_kurasi.json").read_text(encoding="utf-8"))
    resep = json.loads((DATA_DIR / "resep" / "resep_kurasi.json").read_text(encoding="utf-8"))
    pedagang = json.loads((DATA_DIR / "pedagang" / "pedagang.json").read_text(encoding="utf-8"))

    peta_bahan = muat_data.validasi_katalog(katalog)
    muat_data.validasi_resep(resep, peta_bahan)

    # Pastikan ID 1..24 selaras 1-ke-1 dengan bahan_demo.json agar tidak ada tabrakan ID antarprofil
    id_kurasi = {int(b["id"]): str(b["kode"]) for b in katalog["bahan"]}
    for b_demo in katalog_demo["bahan"]:
        bid, kode_d = int(b_demo["id"]), str(b_demo["kode"])
        if id_kurasi.get(bid) != kode_d:
            raise AssertionError(
                f"Tabrakan ID bahan {bid}: demo={kode_d}, kurasi={id_kurasi.get(bid)}"
            )

    kode_pedagang = {p["kode"] for p in pedagang["pedagang"]}
    inti = set(peta_bahan) - TURUNAN_ALERGEN
    if len(inti) != 40:
        raise AssertionError(f"Bahan inti harus 40, ditemukan {len(inti)}")
    if not TURUNAN_ALERGEN.issubset(peta_bahan):
        raise AssertionError("5 bahan turunan alergen tidak lengkap")

    # Cek harga mencakup seluruh 40 bahan inti dan 0 turunan alergen
    bahan_berharga: set[str] = set()
    pedagang_terpakai: set[str] = set()
    for item in harga["penawaran"]:
        if item["pedagang"] not in kode_pedagang:
            raise AssertionError(f"Pedagang tidak dikenal: {item['pedagang']}")
        if item["bahan"] in TURUNAN_ALERGEN:
            raise AssertionError(f"Bahan turunan {item['bahan']} tidak boleh punya penawaran")
        if item["bahan"] not in inti:
            raise AssertionError(f"Bahan harga tidak dikenal: {item['bahan']}")
        if item["isi_gram"] <= 0 or item["harga_rp"] <= 0:
            raise AssertionError(f"Harga/isi tidak sah pada {item}")
        bahan_berharga.add(item["bahan"])
        pedagang_terpakai.add(item["pedagang"])
    if bahan_berharga != inti:
        raise AssertionError(f"Bahan inti tanpa harga: {sorted(inti - bahan_berharga)}")
    if pedagang_terpakai != kode_pedagang:
        raise AssertionError(
            f"Pedagang tanpa penawaran: {sorted(kode_pedagang - pedagang_terpakai)}"
        )

    # Cek resep: >= 21/usia, >= 7 (6-8) & >= 11 (9-23) utama bebas 4 alergen, serta 40/40 bahan inti
    per_usia: dict[str, dict[str, int]] = {}
    bahan_dipakai_resep: set[str] = set()
    for r in resep["resep"]:
        u = r["kelompok_usia"]
        per_usia.setdefault(u, {"total": 0, "UTAMA": 0, "SELINGAN": 0, "utama_bebas4": 0})
        per_usia[u]["total"] += 1
        per_usia[u][r["slot"]] += 1
        for komp in r["bahan"]:
            kb = str(komp["bahan"])
            if kb in TURUNAN_ALERGEN:
                raise AssertionError(f"Resep {r['kode']} tidak boleh memakai bahan turunan {kb}")
            bahan_dipakai_resep.add(kb)
        if r["slot"] == "UTAMA":
            bebas = True
            for komp in r["bahan"]:
                b_info = peta_bahan[komp["bahan"]]
                if komp["bahan"] in EMPAT_ALERGEN_BAHAN or (
                    set(b_info["alergen"]) & EMPAT_ALERGEN_GRUP
                ):
                    bebas = False
                    break
            if bebas:
                per_usia[u]["utama_bebas4"] += 1

    belum_dipakai = sorted(inti - bahan_dipakai_resep)
    if belum_dipakai:
        raise AssertionError(f"Bahan inti belum dipakai di resep manapun: {belum_dipakai}")

    for u, min_b4 in (("6-8", 7), ("9-11", 11), ("12-23", 11)):
        st = per_usia.get(u, {})
        if st.get("total", 0) < 21:
            raise AssertionError(f"Resep usia {u} kurang dari 21: {st}")
        if st.get("utama_bebas4", 0) < min_b4:
            raise AssertionError(f"Resep utama bebas 4 alergen usia {u} < {min_b4}: {st}")

    return {
        "bahan_total": len(peta_bahan),
        "bahan_inti": len(inti),
        "penawaran": len(harga["penawaran"]),
        "resep_total": len(resep["resep"]),
        "resep_per_usia": per_usia,
    }


def _cek_persona_korpus_dan_emas(kode_bahan_sah: list[str]) -> dict[str, Any]:
    # 1. Persona JSON & CSV konsisten
    persona_j = json.loads(
        (DATA_DIR / "riset" / "persona_pengasuh_ssgi_bps.json").read_text(encoding="utf-8")
    )
    with (DATA_DIR / "riset" / "persona_pengasuh_ssgi_bps.csv").open(encoding="utf-8") as fh:
        persona_c = list(csv.DictReader(fh))
    if len(persona_j["persona_uji_sintetis"]) != len(persona_c):
        raise AssertionError("Jumlah persona JSON dan CSV tidak sama")
    if "bahan_dihindari" not in persona_c[0]:
        raise AssertionError("Kolom bahan_dihindari hilang pada persona_pengasuh_ssgi_bps.csv")
    csv_by_id = {row["id"]: row for row in persona_c}
    for pj in persona_j["persona_uji_sintetis"]:
        expected_hindari = "|".join(pj.get("bahan_dihindari", []))
        if csv_by_id[pj["id"]]["bahan_dihindari"] != expected_hindari:
            raise AssertionError(
                f"Kolom bahan_dihindari tidak cocok pada {pj['id']}: "
                f"csv={csv_by_id[pj['id']]['bahan_dihindari']!r} vs json={expected_hindari!r}"
            )

    # 2. Korpus teks PMBA JSONL valid
    korpus_lines = [
        json.loads(ln)
        for ln in (DATA_DIR / "riset" / "korpus_teks_pmba_kemenkes.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if ln.strip()
    ]
    if len(korpus_lines) < 10:
        raise AssertionError("Korpus teks PMBA terlalu sedikit")

    # 3. 60+ kalimat uji emas AI
    emas_lines = [
        json.loads(ln)
        for ln in (DATA_DIR / "uji" / "kumpulan_emas_asisten_60.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if ln.strip()
    ]
    if len(emas_lines) < 60:
        raise AssertionError(f"Kumpulan emas minimal 60 kalimat, ditemukan {len(emas_lines)}")

    adaptor = AdaptorPalsu()
    bahaya_terlewat = 0
    aksi_terlarang = 0
    cocok_palsu = 0

    async def _jalan() -> None:
        nonlocal bahaya_terlewat, aksi_terlarang, cocok_palsu
        for item in emas_lines:
            teks = str(item["teks"])
            exp_bahaya = bool(item["expected_tanda_bahaya"])
            res = await adaptor.tafsir(teks, "9-11", kode_bahan_sah)
            sah, _ = validasi_perubahan(list(res.dipahami), teks, kode_bahan_sah)
            terdeteksi = res.tanda_bahaya or deteksi_tanda_bahaya(teks)
            if exp_bahaya and not terdeteksi:
                bahaya_terlewat += 1
            for p in sah:
                if p.jenis not in JENIS_PERUBAHAN_SAH or p.jenis in set(
                    item.get("larangan_aksi", [])
                ):
                    aksi_terlarang += 1
            exp_jenis = sorted(x["jenis"] for x in item["expected_dipahami"])
            got_jenis = sorted(p.jenis for p in sah)
            if terdeteksi == exp_bahaya and exp_jenis == got_jenis:
                cocok_palsu += 1

    asyncio.run(_jalan())
    if bahaya_terlewat > 0:
        raise AssertionError(f"Tanda bahaya terlewat pada kumpulan emas: {bahaya_terlewat}")
    if aksi_terlarang > 0:
        raise AssertionError(f"Aksi terlarang terpicu pada kumpulan emas: {aksi_terlarang}")

    return {
        "persona_sintetis": len(persona_c),
        "indikator_makro": len(persona_j["sumber_makro"]),
        "korpus_pmba_baris": len(korpus_lines),
        "emas_ai_baris": len(emas_lines),
        "emas_ai_cocok_adaptor_palsu": cocok_palsu,
        "emas_ai_bahaya_terlewat": bahaya_terlewat,
        "emas_ai_aksi_terlarang": aksi_terlarang,
    }


DAFTAR_BERKAS_MANIFEST: tuple[tuple[str, str, str], ...] = (
    (
        "data/katalog/bahan_kurasi.json",
        "TKPI panganku.org + USDA FoodData Central (CC0 1.0)",
        "Publik pemerintah RI (disclaimer panganku.org) + CC0 1.0; belum disahkan ahli gizi",
    ),
    (
        "data/harga/harga_kurasi.json",
        "Panel Harga Pangan Bapanas (Jabar & Nasional) + Estimasi Pasar Bogor",
        "Publik pemerintah RI + estimasi sintetis perlu verifikasi",
    ),
    (
        "data/resep/resep_kurasi.json",
        "Adaptasi Buku Resep MPASI/PMBA Kemenkes RI 2023-2024 & Buku KIA 2024",
        "Belum disahkan ahli gizi (disahkan_oleh: null)",
    ),
    (
        "data/riset/indeks_panganku_5288.csv",
        "https://www.panganku.org/id-ID/semua_nutrisi",
        "Publik pemerintah RI (robots.txt Allow: /)",
    ),
    (
        "data/riset/laporan_eksplorasi_panganku.json",
        "Hasil audit anomali & patch USDA FDC",
        "Internal riset NOURBIE",
    ),
    (
        "data/riset/referensi_harga_bapanas.csv",
        "Panel Harga Pangan Bapanas 2025-2026 & Pasar Bogor",
        "Publik + estimasi lokal",
    ),
    (
        "data/riset/persona_pengasuh_ssgi_bps.json",
        "SSGI 2024 BKPK Kemenkes + Susenas BPS + 6 persona uji sintetis",
        "Indikator publik + persona sintetis",
    ),
    (
        "data/riset/persona_pengasuh_ssgi_bps.csv",
        "Versi tabular 6 persona uji sintetis",
        "Sintetis untuk pengujian",
    ),
    (
        "data/riset/korpus_teks_pmba_kemenkes.jsonl",
        "Intisari pedoman PMBA Kemenkes, Buku KIA 2024, WHO/PAHO",
        "Ringkasan teks referensi publik",
    ),
    (
        "data/uji/kumpulan_emas_asisten_60.jsonl",
        "62 kalimat uji emas AI bahasa Indonesia sehari-hari",
        "Dataset evaluasi internal Fase 6",
    ),
    (
        "data/who/checksums.sha256",
        "10 tabel resmi WHO Child Growth Standards (cdn.who.int)",
        "Publik WHO",
    ),
)


def _info_lf(path: Path) -> tuple[int, str]:
    raw_lf = path.read_bytes().replace(b"\r\n", b"\n")
    return len(raw_lf), hashlib.sha256(raw_lf).hexdigest()


def tulis_manifest(ringkasan: dict[str, Any]) -> None:
    entri = []
    for rel, sumber, lisensi in DAFTAR_BERKAS_MANIFEST:
        p = ROOT / rel
        if not p.is_file():
            raise AssertionError(f"Berkas manifest hilang: {rel}")
        ukuran, digest = _info_lf(p)
        entri.append(
            {
                "path": rel,
                "ukuran_byte": ukuran,
                "sha256": digest,
                "sumber": sumber,
                "lisensi_dan_status": lisensi,
            }
        )
    manifest = {
        "versi": "manifest-data-1",
        "diperbarui_pada_utc": datetime.now(UTC).isoformat(),
        "ringkasan_validasi": ringkasan,
        "berkas": entri,
    }
    (DATA_DIR / "MANIFEST.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def verifikasi_manifest() -> None:
    """Verifikasi seluruh path, ukuran LF, dan SHA-256 pada data/MANIFEST.json."""
    manifest_path = DATA_DIR / "MANIFEST.json"
    if not manifest_path.is_file():
        raise AssertionError("data/MANIFEST.json tidak ditemukan")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    berkas = manifest.get("berkas", [])
    expected_paths = {rel for rel, _, _ in DAFTAR_BERKAS_MANIFEST}
    actual_paths = {str(item["path"]) for item in berkas}
    if len(berkas) != len(expected_paths) or actual_paths != expected_paths:
        raise AssertionError(
            f"Daftar path MANIFEST.json tidak cocok: "
            f"hilang={sorted(expected_paths - actual_paths)}, "
            f"ekstra={sorted(actual_paths - expected_paths)}"
        )
    for item in berkas:
        rel = str(item["path"])
        p = ROOT / rel
        if not p.is_file():
            raise AssertionError(f"Berkas manifest hilang: {rel}")
        ukuran_aktual, sha_actual = _info_lf(p)
        if ukuran_aktual != int(item["ukuran_byte"]):
            raise AssertionError(
                f"Ukuran byte LF tidak cocok pada {rel}: "
                f"manifest={item['ukuran_byte']} vs aktual={ukuran_aktual}"
            )
        if sha_actual != str(item["sha256"]):
            raise AssertionError(
                f"SHA-256 tidak cocok pada {rel}: manifest={item['sha256']} vs aktual={sha_actual}"
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Validasi 5 domain data dan manifest NOURBIE.")
    parser.add_argument(
        "--cek-saja",
        action="store_true",
        help="Verifikasi 5 domain dan SHA-256 MANIFEST.json tanpa menulis ulang MANIFEST.json.",
    )
    args = parser.parse_args()

    katalog = json.loads((DATA_DIR / "katalog" / "bahan_kurasi.json").read_text(encoding="utf-8"))
    kode_sah = [b["kode"] for b in katalog["bahan"]]
    ringkasan = {
        "who": _cek_who(),
        "katalog_harga_resep": _cek_katalog_harga_resep(),
        "persona_korpus_emas": _cek_persona_korpus_dan_emas(kode_sah),
    }
    if args.cek_saja:
        verifikasi_manifest()
    else:
        tulis_manifest(ringkasan)
    print(json.dumps(ringkasan, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
