"""Helper cache, batas pesan, semaphore solver, dan serialisasi rencana."""

from __future__ import annotations

import asyncio
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime, time, timedelta
from typing import Any
from uuid import UUID
from weakref import WeakKeyDictionary
from zoneinfo import ZoneInfo

from sqlalchemy import insert, select
from sqlalchemy.engine import Connection

from db.tabel import penawaran, rencana
from keamanan import hash_sha256_teks, json_kanonik
from optimasi import HasilOptimasi, PermintaanMenu
from rute.rencana_katalog import (
    JENIS_VERSI_CACHE,
    DataKatalog,
    ke_utc,
    muat_data_katalog,
    validasi_versi_aturan,
)

__all__ = [
    "DataKatalog",
    "ambil_semaphore_solver",
    "cari_rencana_tersimpan",
    "hitung_hari_hewani_hasil",
    "hitung_kedaluwarsa_rencana",
    "hitung_mulai_efektif",
    "ke_utc",
    "muat_data_katalog",
    "normalisasi_stok_rumah",
    "serialisasi_hasil_optimasi",
    "simpan_rencana_db",
    "susun_kendala_dan_permintaan",
    "validasi_versi_aturan",
]

_SEMAPHORE_PER_LOOP: WeakKeyDictionary[asyncio.AbstractEventLoop, tuple[int, asyncio.Semaphore]] = (
    WeakKeyDictionary()
)


def ambil_semaphore_solver(maks: int) -> asyncio.Semaphore:
    """Ambil Semaphore per event loop agar aman saat pytest memakai banyak loop."""
    batas, loop = max(1, int(maks)), asyncio.get_running_loop()
    tersimpan = _SEMAPHORE_PER_LOOP.get(loop)
    if tersimpan is None or tersimpan[0] != batas:
        sem = asyncio.Semaphore(batas)
        _SEMAPHORE_PER_LOOP[loop] = (batas, sem)
        return sem
    return tersimpan[1]


def normalisasi_stok_rumah(stok_items: Sequence[Mapping[str, Any]]) -> dict[str, int]:
    """Gabungkan entri stok rumah menjadi kamus kode lowercase -> gram positif."""
    hasil: dict[str, int] = {}
    for item in stok_items:
        kode = str(item.get("bahan", "")).strip().lower()
        gram = int(item.get("gram", 0))
        if kode and gram > 0:
            hasil[kode] = hasil.get(kode, 0) + gram
    return dict(sorted(hasil.items()))


def hitung_mulai_efektif(
    mulai_diminta: date | None,
    pedagang_batas: Mapping[str, time],
    sekarang_utc: datetime,
    zona_waktu: str = "Asia/Jakarta",
) -> date:
    """Geser tanggal mulai ke hari pertama yang belum lewat batas pesan."""
    tz = ZoneInfo(zona_waktu)
    skrg = ke_utc(sekarang_utc).astimezone(tz)
    batas = min(pedagang_batas.values()) if pedagang_batas else time(18, 0)
    min_tgl = skrg.date() + timedelta(days=1)
    kandidat = max(mulai_diminta, min_tgl) if mulai_diminta is not None else min_tgl
    while datetime.combine(kandidat - timedelta(days=1), batas, tzinfo=tz) <= skrg:
        kandidat += timedelta(days=1)
    return kandidat


def hitung_kedaluwarsa_rencana(
    belanja: Sequence[Any],
    mulai_efektif: date,
    pedagang_batas: Mapping[str, time],
    zona_waktu: str = "Asia/Jakarta",
) -> datetime:
    """Hitung batas pesan paling awal (UTC) dari daftar belanja rencana."""
    tz = ZoneInfo(zona_waktu)
    batas = min(pedagang_batas.values()) if pedagang_batas else time(18, 0)
    cutoffs: list[datetime] = []
    for item in belanja:
        tgl_m = item["tanggal"] if isinstance(item, Mapping) else item.tanggal
        tgl = date.fromisoformat(tgl_m) if isinstance(tgl_m, str) else tgl_m
        ped = str(item["pedagang"] if isinstance(item, Mapping) else item.pedagang)
        jam = pedagang_batas.get(ped, batas)
        cutoffs.append(datetime.combine(tgl - timedelta(days=1), jam, tzinfo=tz).astimezone(UTC))
    if cutoffs:
        return min(cutoffs)
    return datetime.combine(mulai_efektif - timedelta(days=1), batas, tzinfo=tz).astimezone(UTC)


def susun_kendala_dan_permintaan(
    *,
    kelompok_usia: str,
    minum_asi: bool,
    anggaran_harian_rp: int,
    kas_per_belanja_rp: int,
    punya_kulkas: bool,
    alergen_dibuang: Sequence[str],
    alergen_belum_pernah: Sequence[str],
    bahan_dihindari: Sequence[str],
    bahan_dilarang: Sequence[str],
    stok_rumah: Mapping[str, int],
    mulai: date,
    versi_aturan: str,
    versi_aktif: Mapping[str, str],
) -> tuple[dict[str, Any], PermintaanMenu, str]:
    """Normalisasi kendala, hitung kunci cache SHA-256, dan bentuk PermintaanMenu."""
    ad = sorted({str(a).strip().upper() for a in alergen_dibuang if str(a).strip()})
    ab = sorted({str(a).strip().upper() for a in alergen_belum_pernah if str(a).strip()})
    bh = sorted({str(b).strip().lower() for b in bahan_dihindari if str(b).strip()})
    bd = sorted({str(b).strip().lower() for b in bahan_dilarang if str(b).strip()})
    stok_list = [{"bahan": k, "gram": int(v)} for k, v in sorted(stok_rumah.items()) if int(v) > 0]
    versi_dict = {k: str(versi_aktif.get(k, "")) for k in JENIS_VERSI_CACHE}
    inti = {
        "alergen_dibuang": ad,
        "alergen_belum_pernah": ab,
        "bahan_dihindari": bh,
        "bahan_dilarang": bd,
        "stok_rumah": stok_list,
        "punya_kulkas": bool(punya_kulkas),
        "mulai": mulai.isoformat(),
        "versi_data": versi_dict,
    }
    kunci_cache = hash_sha256_teks(
        json_kanonik(
            {
                **inti,
                "kelompok_usia": kelompok_usia,
                "minum_asi": bool(minum_asi),
                "anggaran_harian_rp": int(anggaran_harian_rp),
                "kas_per_belanja_rp": int(kas_per_belanja_rp),
                "versi_aturan": versi_aturan,
            }
        )
    )
    permintaan = PermintaanMenu(
        kelompok_usia=kelompok_usia,
        minum_asi=bool(minum_asi),
        anggaran_harian_rp=int(anggaran_harian_rp),
        kas_per_belanja_rp=int(kas_per_belanja_rp),
        punya_kulkas=bool(punya_kulkas),
        alergen_dibuang=frozenset(ad),
        alergen_belum_pernah=frozenset(ab),
        bahan_dihindari=frozenset(bh),
        bahan_dilarang=frozenset(bd),
        stok_rumah={item["bahan"]: float(item["gram"]) for item in stok_list},
        mulai=mulai,
    )
    return {**inti, "kunci_cache": kunci_cache}, permintaan, kunci_cache


def cari_rencana_tersimpan(
    conn: Connection, kunci_cache: str, versi_harga_aktif: int, sekarang_utc: datetime
) -> dict[str, Any] | None:
    """Cari hasil hitung tersimpan yang seluruh penawarannya masih aktif dan berlaku."""
    acuan = ke_utc(sekarang_utc)
    q = (
        select(rencana.c.hasil)
        .where(
            rencana.c.kendala["kunci_cache"].astext == kunci_cache,
            rencana.c.versi_harga == versi_harga_aktif,
        )
        .order_by(rencana.c.dibuat_at.desc())
        .limit(5)
    )
    for mentah in conn.execute(q).scalars():
        hasil = dict(mentah) if isinstance(mentah, Mapping) else {}
        pen_ids = {
            int(item["penawaran_id"])
            for bh in hasil.get("belanja", [])
            if isinstance(bh, Mapping)
            for item in bh.get("item", [])
            if isinstance(item, Mapping) and "penawaran_id" in item
        }
        if pen_ids:
            qv = select(penawaran.c.id).where(
                penawaran.c.id.in_(pen_ids),
                penawaran.c.tersedia.is_(True),
                penawaran.c.berlaku_sampai > acuan,
                penawaran.c.versi_harga == versi_harga_aktif,
            )
            if len(conn.execute(qv).scalars().all()) != len(pen_ids):
                continue
        return hasil
    return None


def hitung_hari_hewani_hasil(hasil_dict: Mapping[str, Any], resep_hewani: frozenset[str]) -> int:
    """Hitung jumlah hari yang memuat minimal satu sajian berbahan hewani."""
    return sum(
        1
        for h in hasil_dict.get("hari", [])
        if isinstance(h, Mapping)
        and any(
            isinstance(s, Mapping) and str(s.get("resep", "")) in resep_hewani
            for s in h.get("sajian", [])
        )
    )


def serialisasi_hasil_optimasi(
    hasil: HasilOptimasi, resep_hewani: frozenset[str]
) -> dict[str, Any]:
    """Ubah HasilOptimasi menjadi kamus JSON kontrak API plus hari_hewani."""
    data = {
        "status_kelayakan": hasil.status_kelayakan,
        "total_rp": int(hasil.total_rp),
        "batas_rp": int(hasil.batas_rp),
        "versi_harga": int(hasil.versi_harga),
        "harga_per": str(hasil.harga_per),
        "kekurangan": [{"nutrien": k.nutrien, "tingkat": k.tingkat} for k in hasil.kekurangan],
        "hari": [
            {
                "tanggal": h.tanggal.isoformat(),
                "sajian": [
                    {"slot": s.slot, "resep": s.resep, "porsi": float(s.porsi)} for s in h.sajian
                ],
            }
            for h in hasil.hari
        ],
        "belanja": [
            {
                "tanggal": b.tanggal.isoformat(),
                "pedagang": b.pedagang,
                "subtotal_rp": int(b.subtotal_rp),
                "item": [
                    {
                        "penawaran_id": int(i.penawaran_id),
                        "bahan": i.bahan,
                        "nama": i.nama,
                        "kemasan": i.kemasan,
                        "jumlah": int(i.jumlah),
                        "harga_rp": int(i.harga_rp),
                    }
                    for i in b.item
                ],
            }
            for b in hasil.belanja
        ],
        "anggaran_minimum_rp": (
            int(hasil.anggaran_minimum_rp) if hasil.anggaran_minimum_rp is not None else None
        ),
        "penyebab": hasil.penyebab,
    }
    data["hari_hewani"] = hitung_hari_hewani_hasil(data, resep_hewani)
    return data


def simpan_rencana_db(
    conn: Connection,
    *,
    sesi_id: UUID,
    kelompok_usia: str,
    minum_asi: bool,
    triase_berlaku_sampai: datetime,
    anggaran_harian_rp: int,
    kas_per_belanja_rp: int,
    kendala: dict[str, Any],
    hasil_dict: dict[str, Any],
    versi_aturan: str,
    kedaluwarsa_at: datetime,
    induk_id: UUID | None = None,
) -> UUID:
    """Simpan baris rencana baru milik sesi pemanggil."""
    stmt = insert(rencana).values(
        sesi_id=sesi_id,
        kelompok_usia=kelompok_usia,
        minum_asi=bool(minum_asi),
        menu_diizinkan=True,
        triase_berlaku_sampai=ke_utc(triase_berlaku_sampai),
        anggaran_harian_rp=int(anggaran_harian_rp),
        kas_per_belanja_rp=int(kas_per_belanja_rp),
        kendala=kendala,
        status_kelayakan=str(hasil_dict["status_kelayakan"]),
        hasil=hasil_dict,
        total_rp=int(hasil_dict["total_rp"]),
        versi_harga=int(hasil_dict["versi_harga"]),
        versi_aturan=versi_aturan,
        induk_id=induk_id,
        kedaluwarsa_at=ke_utc(kedaluwarsa_at),
    )
    return conn.execute(stmt.returning(rencana.c.id)).scalar_one()
