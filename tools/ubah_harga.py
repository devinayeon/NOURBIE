"""CLI pembaruan harga berversi tanpa menimpa baris penawaran lama (US-19)."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from sqlalchemy import Engine, create_engine, select, update

ROOT = Path(__file__).resolve().parent.parent
API_DIR = ROOT / "services" / "api"
if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

from db.mesin import ambil_mesin  # noqa: E402
from db.tabel import bahan, pedagang, penawaran, versi_data  # noqa: E402
from keamanan import hash_sha256_teks, json_kanonik  # noqa: E402


def _hitung_harga_baru(harga_lama: int, harga_rp: int | None, persen: float | None) -> int:
    if harga_rp is not None:
        if harga_rp <= 0:
            raise ValueError("Nilai --harga harus bilangan bulat positif")
        return int(harga_rp)
    if persen is not None:
        baru = round(harga_lama * (1.0 + persen / 100.0))
        if baru <= 0:
            raise ValueError("Harga hasil penyesuaian persen harus > 0")
        return int(baru)
    raise ValueError("Salah satu dari --harga atau --persen wajib diisi")


def ubah_harga_bahan(
    engine: Engine,
    *,
    kode_bahan: str,
    harga_rp: int | None = None,
    persen: float | None = None,
    nama_kemasan: str | None = None,
    kode_pedagang: str | None = None,
    berlaku_hari: int = 30,
) -> dict[str, Any]:
    """Buat versi_harga baru, salin seluruh penawaran aktif, dan ubah harga bahan target."""
    if (harga_rp is None) == (persen is None):
        raise ValueError("Isi tepat satu dari harga_rp atau persen")
    if berlaku_hari <= 0:
        raise ValueError("berlaku_hari harus > 0")

    sekarang = datetime.now(UTC)
    berlaku_sampai = sekarang + timedelta(days=berlaku_hari)

    with engine.begin() as conn:
        versi_aktif = (
            conn.execute(
                select(
                    versi_data.c.id,
                    versi_data.c.versi,
                    versi_data.c.sumber,
                    versi_data.c.untuk_demo,
                )
                .where(versi_data.c.jenis == "HARGA", versi_data.c.aktif.is_(True))
                .with_for_update()
            )
            .mappings()
            .first()
        )
        if versi_aktif is None:
            raise ValueError("Belum ada versi_data HARGA yang aktif. Jalankan tools/muat_data.py.")

        versi_lama = int(versi_aktif["versi"])
        versi_baru = versi_lama + 1

        stmt = (
            select(
                penawaran.c.pedagang_id,
                penawaran.c.bahan_id,
                penawaran.c.nama_kemasan,
                penawaran.c.isi_gram,
                penawaran.c.harga_rp,
                penawaran.c.tersedia,
                bahan.c.kode.label("kode_bahan"),
                pedagang.c.kode.label("kode_pedagang"),
            )
            .join(bahan, bahan.c.id == penawaran.c.bahan_id)
            .join(pedagang, pedagang.c.id == penawaran.c.pedagang_id)
            .where(penawaran.c.versi_harga == versi_lama)
            .order_by(pedagang.c.kode, bahan.c.kode, penawaran.c.nama_kemasan)
        )
        baris_lama = list(conn.execute(stmt).mappings())
        if not baris_lama:
            raise ValueError(f"Tidak ada penawaran untuk versi_harga={versi_lama}")

        diubah: list[dict[str, Any]] = []
        paket_penawaran: list[dict[str, Any]] = []
        for row in baris_lama:
            cocok = row["kode_bahan"] == kode_bahan
            if nama_kemasan is not None:
                cocok = cocok and row["nama_kemasan"] == nama_kemasan
            if kode_pedagang is not None:
                cocok = cocok and row["kode_pedagang"] == kode_pedagang

            harga_lama_item = int(row["harga_rp"])
            harga_baru_item = (
                _hitung_harga_baru(harga_lama_item, harga_rp, persen) if cocok else harga_lama_item
            )
            if cocok:
                diubah.append(
                    {
                        "pedagang": str(row["kode_pedagang"]),
                        "bahan": str(row["kode_bahan"]),
                        "nama_kemasan": str(row["nama_kemasan"]),
                        "harga_lama_rp": harga_lama_item,
                        "harga_baru_rp": harga_baru_item,
                    }
                )

            conn.execute(
                penawaran.insert().values(
                    pedagang_id=int(row["pedagang_id"]),
                    bahan_id=int(row["bahan_id"]),
                    nama_kemasan=str(row["nama_kemasan"]),
                    isi_gram=int(row["isi_gram"]),
                    harga_rp=harga_baru_item,
                    tersedia=bool(row["tersedia"]),
                    diamati_pada=sekarang,
                    berlaku_sampai=berlaku_sampai,
                    versi_harga=versi_baru,
                )
            )
            paket_penawaran.append(
                {
                    "pedagang": str(row["kode_pedagang"]),
                    "bahan": str(row["kode_bahan"]),
                    "nama_kemasan": str(row["nama_kemasan"]),
                    "isi_gram": int(row["isi_gram"]),
                    "harga_rp": harga_baru_item,
                    "tersedia": bool(row["tersedia"]),
                }
            )

        if not diubah:
            raise ValueError(f"Tidak ditemukan penawaran cocok untuk bahan={kode_bahan}")

        payload = {
            "versi_harga": versi_baru,
            "untuk_demo": bool(versi_aktif["untuk_demo"]),
            "sumber": str(versi_aktif["sumber"]),
            "berlaku_hari": berlaku_hari,
            "penawaran": paket_penawaran,
        }
        isi = json_kanonik(payload)
        digest = hash_sha256_teks(isi)

        conn.execute(
            update(versi_data).where(versi_data.c.id == versi_aktif["id"]).values(aktif=False)
        )
        conn.execute(
            versi_data.insert().values(
                jenis="HARGA",
                versi=str(versi_baru),
                sumber=str(versi_aktif["sumber"]),
                isi=isi,
                sha256=digest,
                untuk_demo=bool(versi_aktif["untuk_demo"]),
                aktif=True,
            )
        )

    return {
        "versi_lama": versi_lama,
        "versi_baru": versi_baru,
        "diubah_count": len(diubah),
        "diubah": diubah,
        "sha256": digest,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Terbitkan versi harga baru tanpa menimpa data lama."
    )
    parser.add_argument("--bahan", required=True, help="Kode bahan target, mis. kembung")
    grup = parser.add_mutually_exclusive_group(required=True)
    grup.add_argument("--harga", type=int, default=None, help="Harga baru (rupiah per kemasan)")
    grup.add_argument(
        "--persen", type=float, default=None, help="Perubahan persen, mis. 20 atau -10"
    )
    parser.add_argument("--kemasan", type=str, default=None, help="Filter nama kemasan")
    parser.add_argument("--pedagang", type=str, default=None, help="Filter kode pedagang")
    parser.add_argument("--berlaku-hari", type=int, default=30)
    parser.add_argument("--database-url", type=str, default=None)
    args = parser.parse_args()

    engine = create_engine(args.database_url) if args.database_url else ambil_mesin()
    hasil = ubah_harga_bahan(
        engine,
        kode_bahan=args.bahan,
        harga_rp=args.harga,
        persen=args.persen,
        nama_kemasan=args.kemasan,
        kode_pedagang=args.pedagang,
        berlaku_hari=args.berlaku_hari,
    )
    print(json.dumps(hasil, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
