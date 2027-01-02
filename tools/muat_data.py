"""Pemuat data demo/kurasi idempoten dan pembentuk 4 paket versi_data ber-SHA-256 (US-19)."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from sqlalchemy import Engine, create_engine, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.engine import Connection

TOOLS_DIR = Path(__file__).resolve().parent
ROOT = TOOLS_DIR.parent
API_DIR = ROOT / "services" / "api"
for p in (str(TOOLS_DIR), str(API_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from _validasi_muat import (  # noqa: E402
    NUTRIEN_WAJIB,
    PROFIL_BERKAS,
    TEKSTUR_USIA,
    WAJIB_NONZERO_HEWANI,
    baca_json,
    tentukan_profil_awal,
    validasi_katalog,
    validasi_resep,
)

from db.mesin import ambil_mesin  # noqa: E402
from db.tabel import (  # noqa: E402
    bahan,
    bahan_alergen,
    bahan_gizi,
    pedagang,
    penawaran,
    resep,
    resep_bahan,
    versi_data,
)
from keamanan import hash_sha256_teks, json_kanonik  # noqa: E402
from konfigurasi import ambil_pengaturan, normalisasi_url_db  # noqa: E402

__all__ = [
    "NUTRIEN_WAJIB",
    "PROFIL_BERKAS",
    "TEKSTUR_USIA",
    "WAJIB_NONZERO_HEWANI",
    "main",
    "muat_semua_data",
    "tentukan_profil_awal",
    "validasi_katalog",
    "validasi_resep",
]


def _aktifkan_versi_data(
    conn: Connection,
    *,
    jenis: str,
    versi: str,
    sumber: str,
    payload: dict[str, Any],
    untuk_demo: bool,
    versi_minimum: str | None = None,
) -> str:
    isi = json_kanonik(payload)
    digest = hash_sha256_teks(isi)
    ada = (
        conn.execute(
            select(
                versi_data.c.id,
                versi_data.c.sha256,
                versi_data.c.aktif,
                versi_data.c.ditarik_pada,
            ).where(versi_data.c.jenis == jenis, versi_data.c.versi == versi)
        )
        .mappings()
        .first()
    )
    if ada is not None:
        if str(ada["sha256"]).strip() != digest:
            raise ValueError(
                f"Versi {jenis}/{versi} sudah ada dengan SHA-256 berbeda; naikkan versi."
            )
        if ada["ditarik_pada"] is not None:
            raise ValueError(f"Versi {jenis}/{versi} sudah ditarik dan tidak boleh diaktifkan.")
        if bool(ada["aktif"]):
            return digest
        conn.execute(
            update(versi_data)
            .where(versi_data.c.jenis == jenis, versi_data.c.aktif.is_(True))
            .values(aktif=False)
        )
        conn.execute(update(versi_data).where(versi_data.c.id == ada["id"]).values(aktif=True))
        return digest

    conn.execute(
        update(versi_data)
        .where(versi_data.c.jenis == jenis, versi_data.c.aktif.is_(True))
        .values(aktif=False)
    )
    conn.execute(
        versi_data.insert().values(
            jenis=jenis,
            versi=versi,
            sumber=sumber,
            isi=isi,
            sha256=digest,
            versi_minimum=versi_minimum,
            untuk_demo=untuk_demo,
            aktif=True,
        )
    )
    return digest


def muat_semua_data(
    engine: Engine,
    data_dir: Path | None = None,
    *,
    profil: str = "demo",
) -> dict[str, Any]:
    """Muat pedagang, katalog, resep, harga, dan aturan klinis secara idempoten."""
    if profil not in PROFIL_BERKAS:
        raise ValueError(f"Profil data tidak dikenal: {profil} (pilihan: {sorted(PROFIL_BERKAS)})")
    nama_bahan, nama_resep, nama_harga = PROFIL_BERKAS[profil]
    base = data_dir if data_dir is not None else ROOT / "data"
    pedagang_data = baca_json(base / "pedagang" / "pedagang.json")
    katalog_data = baca_json(base / "katalog" / nama_bahan)
    resep_data = baca_json(base / "resep" / nama_resep)
    harga_data = baca_json(base / "harga" / nama_harga)
    aturan_data = baca_json(base / "aturan" / "aturan_klinis_demo.json")

    peta_bahan = validasi_katalog(katalog_data)
    validasi_resep(resep_data, peta_bahan)

    sumber_katalog = str(katalog_data["sumber"])
    versi_harga_int = int(harga_data["versi_harga"])
    sekarang = datetime.now(UTC)
    berlaku = sekarang + timedelta(days=int(harga_data.get("berlaku_hari", 30)))

    with engine.begin() as conn:
        katalog_aktif = conn.execute(
            select(versi_data.c.versi).where(
                versi_data.c.jenis == "KATALOG", versi_data.c.aktif.is_(True)
            )
        ).scalar_one_or_none()
        versi_katalog_target = str(katalog_data["versi"])
        if katalog_aktif is not None and str(katalog_aktif) != versi_katalog_target:
            raise ValueError(
                f"Database sudah memuat profil katalog lain ({katalog_aktif}); "
                f"gunakan database bersih untuk --profil {profil} agar data tidak tercampur."
            )

        id_pedagang: dict[str, int] = {}
        for p in pedagang_data["pedagang"]:
            stmt = (
                pg_insert(pedagang)
                .values(
                    id=int(p["id"]),
                    kode=str(p["kode"]),
                    nama=str(p["nama"]),
                    alamat=str(p["alamat"]),
                    jenis=str(p["jenis"]),
                    sintetis=bool(p.get("sintetis", True)),
                    jam_batas_pesan=str(p["jam_batas_pesan"]),
                    url_webhook=str(p["url_webhook"]),
                    rahasia_ref=str(p["rahasia_ref"]),
                )
                .on_conflict_do_nothing(index_elements=["id"])
            )
            conn.execute(stmt)
            id_pedagang[str(p["kode"])] = int(p["id"])

        id_bahan: dict[str, int] = {}
        for b in katalog_data["bahan"]:
            b_id = int(b["id"])
            id_bahan[str(b["kode"])] = b_id
            stmt = (
                pg_insert(bahan)
                .values(
                    id=b_id,
                    kode=str(b["kode"]),
                    nama=str(b["nama"]),
                    kelompok=str(b["kelompok"]),
                    jenis_hewani=b.get("jenis_hewani"),
                    kode_tkpi=b.get("kode_tkpi"),
                    nama_satuan=str(b["nama_satuan"]),
                    gram_per_satuan=b["gram_per_satuan"],
                    faktor_bdd=b["faktor_bdd"],
                    tahan_hari_ruang=int(b["tahan_hari_ruang"]),
                    tahan_hari_kulkas=int(b["tahan_hari_kulkas"]),
                    usia_min_bulan=int(b.get("usia_min_bulan", 6)),
                    maks_gram_per_hari=int(b["maks_gram_per_hari"]),
                    maks_kali_per_minggu=int(b.get("maks_kali_per_minggu", 7)),
                )
                .on_conflict_do_nothing(index_elements=["id"])
            )
            conn.execute(stmt)
            sumber_b = str(b.get("sumber", sumber_katalog))
            for nutrien, entri in b["gizi"].items():
                nilai = entri["per_100g"] if isinstance(entri, dict) else entri
                sumber_n = entri.get("sumber", sumber_b) if isinstance(entri, dict) else sumber_b
                conn.execute(
                    pg_insert(bahan_gizi)
                    .values(bahan_id=b_id, nutrien=nutrien, per_100g=nilai, sumber=str(sumber_n))
                    .on_conflict_do_nothing(index_elements=["bahan_id", "nutrien"])
                )
            for alergen in b.get("alergen", []):
                conn.execute(
                    pg_insert(bahan_alergen)
                    .values(bahan_id=b_id, alergen=str(alergen))
                    .on_conflict_do_nothing(index_elements=["bahan_id", "alergen"])
                )

        for r in resep_data["resep"]:
            kode_r = str(r["kode"])
            conn.execute(
                pg_insert(resep)
                .values(
                    kode=kode_r,
                    nama=str(r["nama"]),
                    slot=str(r["slot"]),
                    kelompok_usia=str(r["kelompok_usia"]),
                    tekstur=str(r["tekstur"]),
                    langkah=str(r["langkah"]),
                    disahkan_oleh=r.get("disahkan_oleh"),
                )
                .on_conflict_do_nothing(index_elements=["kode"])
            )
            resep_id = int(
                conn.execute(select(resep.c.id).where(resep.c.kode == kode_r)).scalar_one()
            )
            for komp in r["bahan"]:
                conn.execute(
                    pg_insert(resep_bahan)
                    .values(
                        resep_id=resep_id,
                        bahan_id=id_bahan[str(komp["bahan"])],
                        gram_bdd=komp["gram_bdd"],
                        takaran_rt=str(komp["takaran_rt"]),
                    )
                    .on_conflict_do_nothing(index_elements=["resep_id", "bahan_id"])
                )

        for item in harga_data["penawaran"]:
            conn.execute(
                pg_insert(penawaran)
                .values(
                    pedagang_id=id_pedagang[str(item["pedagang"])],
                    bahan_id=id_bahan[str(item["bahan"])],
                    nama_kemasan=str(item["nama_kemasan"]),
                    isi_gram=int(item["isi_gram"]),
                    harga_rp=int(item["harga_rp"]),
                    tersedia=bool(item.get("tersedia", True)),
                    diamati_pada=sekarang,
                    berlaku_sampai=berlaku,
                    versi_harga=versi_harga_int,
                )
                .on_conflict_do_nothing(
                    index_elements=["pedagang_id", "bahan_id", "nama_kemasan", "versi_harga"]
                )
            )

        sha_katalog = _aktifkan_versi_data(
            conn,
            jenis="KATALOG",
            versi=str(katalog_data["versi"]),
            sumber=sumber_katalog,
            payload=katalog_data,
            untuk_demo=bool(katalog_data.get("untuk_demo", True)),
        )
        sha_resep = _aktifkan_versi_data(
            conn,
            jenis="RESEP",
            versi=str(resep_data["versi"]),
            sumber=str(resep_data["sumber"]),
            payload=resep_data,
            untuk_demo=bool(resep_data.get("untuk_demo", True)),
        )
        sha_harga = _aktifkan_versi_data(
            conn,
            jenis="HARGA",
            versi=str(versi_harga_int),
            sumber=str(harga_data["sumber"]),
            payload=harga_data,
            untuk_demo=bool(harga_data.get("untuk_demo", True)),
        )
        sha_aturan = _aktifkan_versi_data(
            conn,
            jenis="ATURAN_KLINIS",
            versi=str(aturan_data["versi"]),
            sumber=str(aturan_data["sumber"]),
            payload=aturan_data,
            untuk_demo=bool(aturan_data.get("untuk_demo", True)),
            versi_minimum=str(aturan_data["versi_minimum"]),
        )

    return {
        "bahan": len(katalog_data["bahan"]),
        "pedagang": len(pedagang_data["pedagang"]),
        "resep": len(resep_data["resep"]),
        "penawaran": len(harga_data["penawaran"]),
        "sha256": {
            "KATALOG": sha_katalog,
            "HARGA": sha_harga,
            "RESEP": sha_resep,
            "ATURAN_KLINIS": sha_aturan,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Muat data NOURBIE secara idempoten.")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--database-url", type=str, default=None)
    parser.add_argument(
        "--profil",
        choices=("demo", "kurasi"),
        default=None,
        help="Profil data (mengalahkan env DATA_PROFIL; bawaan demo jika keduanya kosong).",
    )
    args = parser.parse_args()
    profil = tentukan_profil_awal(args.profil)
    engine = (
        create_engine(normalisasi_url_db(args.database_url)) if args.database_url else ambil_mesin()
    )
    if args.database_url is None:
        _ = ambil_pengaturan()
    hasil = muat_semua_data(engine, args.data_dir, profil=profil)
    print(json.dumps(hasil, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
