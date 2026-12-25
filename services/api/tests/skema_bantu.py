"""Pembantu port plan-dev/uji/uji_server.mjs terhadap PostgreSQL 17 asli."""

from __future__ import annotations

import hashlib
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.engine import Connection

CONTOH_BAHAN = {
    "gram_per_satuan": 100,
    "faktor_bdd": 0.6,
    "tahan_hari_ruang": 1,
    "tahan_hari_kulkas": 2,
    "maks_gram_per_hari": 60,
}


def sha(teks: str) -> str:
    """SHA-256 hex UTF-8."""
    return hashlib.sha256(teks.encode("utf-8")).hexdigest()


def nanti(menit: int) -> datetime:
    """Waktu relatif terhadap sekarang dalam UTC."""
    return datetime.now(UTC) + timedelta(minutes=menit)


def satu(conn: Connection, sql: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    """Ambil satu baris sebagai dict."""
    row = conn.execute(text(sql), params or {}).mappings().first()
    assert row is not None
    return dict(row)


def isi(conn: Connection, tabel: str, data: dict[str, Any]) -> dict[str, Any]:
    """INSERT baris ke tabel dan kembalikan RETURNING *."""
    kolom = ", ".join(data.keys())
    param = ", ".join(f":{k}" for k in data.keys())
    return satu(conn, f"INSERT INTO {tabel} ({kolom}) VALUES ({param}) RETURNING *", data)


def ditolak(conn: Connection, aksi: Any, pesan: str = "") -> None:
    """Pastikan aksi gagal di dalam savepoint tanpa merusak transaksi uji."""
    with pytest.raises(Exception) as exc_info:
        with conn.begin_nested():
            aksi()
    if pesan:
        assert pesan in str(exc_info.value), f"Ditolak dengan alasan lain: {exc_info.value}"


def isi_data_dasar(conn: Connection) -> None:
    """Isi bahan, alergen, pedagang, dan penawaran persis seperti uji_server.mjs."""
    isi(
        conn,
        "bahan",
        {
            "id": 1,
            "kode": "kembung",
            "nama": "Kembung",
            "kelompok": "HEWANI",
            "jenis_hewani": "IKAN",
            "nama_satuan": "ekor",
            **CONTOH_BAHAN,
        },
    )
    isi(
        conn,
        "bahan",
        {
            "id": 2,
            "kode": "lele",
            "nama": "Lele",
            "kelompok": "HEWANI",
            "jenis_hewani": "IKAN",
            "nama_satuan": "ekor",
            **CONTOH_BAHAN,
        },
    )
    for bid in (1, 2):
        isi(conn, "bahan_alergen", {"bahan_id": bid, "alergen": "IKAN"})
    isi(
        conn,
        "pedagang",
        {
            "id": 1,
            "kode": "ikan-pak-dedi",
            "nama": "Lapak Ikan",
            "alamat": "Pasar simulasi, blok 3",
            "jenis": "IKAN",
            "jam_batas_pesan": "18:00",
            "url_webhook": "http://sim",
            "rahasia_ref": "S1",
        },
    )
    for bid, harga_rp in ((1, 10500), (2, 9000)):
        isi(
            conn,
            "penawaran",
            {
                "pedagang_id": 1,
                "bahan_id": bid,
                "nama_kemasan": "250 g",
                "isi_gram": 250,
                "harga_rp": harga_rp,
                "diamati_pada": nanti(-1),
                "berlaku_sampai": nanti(2880),
                "versi_harga": 12,
            },
        )


def penawaran_id(conn: Connection, bahan_id: int) -> int:
    """Ambil id penawaran hasil sequence untuk bahan_id tertentu."""
    row = satu(conn, "SELECT id FROM penawaran WHERE bahan_id = :b", {"b": bahan_id})
    return int(row["id"])


def sesi_baru(conn: Connection) -> dict[str, Any]:
    """Buat sesi demo baru."""
    return isi(
        conn,
        "sesi",
        {
            "token_hash": sha(str(uuid.uuid4())),
            "mode": "DEMO",
            "versi_izin_data": "v1",
            "izin_data_pada": nanti(0),
            "kedaluwarsa_at": nanti(1440),
        },
    )


def rencana_baru(conn: Connection, s: dict[str, Any], **extra: Any) -> dict[str, Any]:
    """Buat rencana uji."""
    data = {
        "sesi_id": s["id"],
        "kelompok_usia": "9-11",
        "minum_asi": True,
        "menu_diizinkan": True,
        "triase_berlaku_sampai": nanti(1440),
        "anggaran_harian_rp": 18000,
        "kas_per_belanja_rp": 70000,
        "kendala": "{}",
        "status_kelayakan": "SEBAGIAN",
        "hasil": "{}",
        "total_rp": 121800,
        "versi_harga": 12,
        "versi_aturan": "k1",
        "kedaluwarsa_at": nanti(600),
    }
    data.update(extra)
    return isi(conn, "rencana", data)


def snapshot_baru(
    conn: Connection, s: dict[str, Any], r: dict[str, Any] | None, **extra: Any
) -> dict[str, Any]:
    """Buat snapshot PESANAN atau RUJUKAN."""
    data = {
        "sesi_id": s["id"],
        "jenis": "PESANAN" if r is not None else "RUJUKAN",
        "rencana_id": r["id"] if r is not None else None,
        "isi_teks": "{}",
        "hash": sha("{}"),
        "kedaluwarsa_at": nanti(15),
    }
    data.update(extra)
    return isi(conn, "snapshot", data)


def putus(conn: Connection, x: dict[str, Any], **extra: Any) -> dict[str, Any]:
    """Buat baris persetujuan."""
    data = {
        "snapshot_id": x["id"],
        "hash": x["hash"],
        "keputusan": "SETUJU",
        "kunci_idempotensi": uuid.uuid4(),
    }
    data.update(extra)
    return isi(conn, "persetujuan", data)


def pesan_baru(conn: Connection, p: dict[str, Any], **extra: Any) -> dict[str, Any]:
    """Buat baris pesanan."""
    data = {
        "kode": f"NB-{uuid.uuid4()}",
        "persetujuan_id": p["id"],
        "pedagang_id": 1,
        "tanggal_ambil": "2026-12-24",
        "cara_ambil": "AMBIL_SENDIRI",
        "cara_bayar": "BAYAR_DI_WARUNG",
        "total_rp": 10500,
        "batas_jawab_at": nanti(120),
    }
    data.update(extra)
    return isi(conn, "pesanan", data)


def rujuk_baru(conn: Connection, p: dict[str, Any], **extra: Any) -> dict[str, Any]:
    """Buat baris rujukan."""
    data = {
        "kode": f"RJ-{uuid.uuid4()}",
        "persetujuan_id": p["id"],
        "tujuan": "Puskesmas simulasi",
    }
    data.update(extra)
    return isi(conn, "rujukan", data)


def siap_pesan(conn: Connection) -> dict[str, Any]:
    """Siapkan sesi, rencana, snapshot, dan persetujuan SETUJU."""
    s = sesi_baru(conn)
    r = rencana_baru(conn, s)
    x = snapshot_baru(conn, s, r)
    return {"s": s, "r": r, "x": x, "p": putus(conn, x)}
