"""Port kasus 01-15 plan-dev/uji/uji_server.mjs terhadap PostgreSQL 17 asli."""

from __future__ import annotations

import uuid

import pytest
from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine

from tests.skema_bantu import (
    ditolak,
    isi,
    isi_data_dasar,
    nanti,
    pesan_baru,
    putus,
    rencana_baru,
    rujuk_baru,
    satu,
    sesi_baru,
    sha,
    siap_pesan,
    snapshot_baru,
)


@pytest.fixture()
def pg_skema(skema_engine: Engine):
    conn = skema_engine.connect()
    tx = conn.begin()
    try:
        isi_data_dasar(conn)
        yield conn
    finally:
        tx.rollback()
        conn.close()


def test_01_rencana_tanpa_izin_menu_ditolak(pg_skema: Connection) -> None:
    s = sesi_baru(pg_skema)
    ditolak(pg_skema, lambda: rencana_baru(pg_skema, s, menu_diizinkan=False), "menu_diizinkan")


def test_02_total_rencana_maks_anggaran_tujuh_hari(pg_skema: Connection) -> None:
    s = sesi_baru(pg_skema)
    rencana_baru(pg_skema, s, total_rp=126000)
    ditolak(pg_skema, lambda: rencana_baru(pg_skema, s, total_rp=126001))


def test_03_menyetujui_mengubah_status_snapshot(pg_skema: Connection) -> None:
    ctx = siap_pesan(pg_skema)
    row = satu(pg_skema, "SELECT status FROM snapshot WHERE id = :id", {"id": ctx["x"]["id"]})
    assert row["status"] == "DISETUJUI"


def test_04_hash_berbeda_ditolak(pg_skema: Connection) -> None:
    s = sesi_baru(pg_skema)
    x = snapshot_baru(pg_skema, s, rencana_baru(pg_skema, s))
    ditolak(pg_skema, lambda: putus(pg_skema, x, hash=sha("lain")), "HASH_BERBEDA")


def test_05_snapshot_hanya_diputuskan_sekali(pg_skema: Connection) -> None:
    ctx = siap_pesan(pg_skema)
    ditolak(pg_skema, lambda: putus(pg_skema, ctx["x"]), "SNAPSHOT_TIDAK_MENUNGGU")


def test_06_kunci_idempotensi_tidak_bisa_dipakai_ulang(pg_skema: Connection) -> None:
    ctx = siap_pesan(pg_skema)
    y = snapshot_baru(pg_skema, ctx["s"], ctx["r"])
    ditolak(pg_skema, lambda: putus(pg_skema, y, kunci_idempotensi=ctx["p"]["kunci_idempotensi"]))


def test_07_snapshot_kedaluwarsa_atau_gugur_ditolak_kode_sendiri(pg_skema: Connection) -> None:
    s = sesi_baru(pg_skema)
    r = rencana_baru(pg_skema, s)
    s_exp_t = snapshot_baru(pg_skema, s, r, kedaluwarsa_at=nanti(-1))
    ditolak(pg_skema, lambda: putus(pg_skema, s_exp_t), "SNAPSHOT_KEDALUWARSA")
    s_exp_st = snapshot_baru(pg_skema, s, r, status="KEDALUWARSA")
    ditolak(pg_skema, lambda: putus(pg_skema, s_exp_st), "SNAPSHOT_KEDALUWARSA")
    s_gugur = snapshot_baru(pg_skema, s, r, status="GUGUR")
    ditolak(pg_skema, lambda: putus(pg_skema, s_gugur), "SNAPSHOT_GUGUR")


def test_08_snapshot_rujukan_tidak_membawa_rencana(pg_skema: Connection) -> None:
    s = sesi_baru(pg_skema)
    r = rencana_baru(pg_skema, s)
    ditolak(pg_skema, lambda: snapshot_baru(pg_skema, s, r, jenis="RUJUKAN"))


def test_09_setuju_ditolak_saat_pesanan_lama_hidup_tolak_boleh(pg_skema: Connection) -> None:
    ctx = siap_pesan(pg_skema)
    pesan_baru(pg_skema, ctx["p"])
    y = snapshot_baru(pg_skema, ctx["s"], ctx["r"])
    ditolak(pg_skema, lambda: putus(pg_skema, y), "PESANAN_MASIH_BERJALAN")
    tolak = putus(pg_skema, y, keputusan="TOLAK")
    assert tolak["keputusan"] == "TOLAK"


def test_10_persetujuan_sudah_ditarik_ditolak_rujukan_dan_pesanan(pg_skema: Connection) -> None:
    s = sesi_baru(pg_skema)
    for x in (
        snapshot_baru(pg_skema, s, None),
        snapshot_baru(pg_skema, s, rencana_baru(pg_skema, s)),
    ):
        kunci = uuid.uuid4()
        isi(pg_skema, "kunci_ditarik", {"kunci_idempotensi": kunci, "sesi_id": s["id"]})
        ditolak(pg_skema, lambda x=x, k=kunci: putus(pg_skema, x, kunci_idempotensi=k), "DITARIK")


def test_11_rujukan_sama_sekali_kecuali_lama_sudah_ditarik(pg_skema: Connection) -> None:
    s = sesi_baru(pg_skema)
    x = snapshot_baru(pg_skema, s, None)
    ditolak(pg_skema, lambda: snapshot_baru(pg_skema, s, None), "snapshot_rujukan_sekali")
    pg_skema.execute(text("UPDATE snapshot SET isi_teks = '' WHERE id = :id"), {"id": x["id"]})
    y = snapshot_baru(pg_skema, s, None)
    assert y["id"] != x["id"]


def test_12_pesanan_hanya_dari_persetujuan_setuju_berjenis_pesanan(pg_skema: Connection) -> None:
    ctx = siap_pesan(pg_skema)
    pesan_baru(pg_skema, ctx["p"])
    tolak = putus(pg_skema, snapshot_baru(pg_skema, ctx["s"], ctx["r"]), keputusan="TOLAK")
    ditolak(pg_skema, lambda: pesan_baru(pg_skema, tolak), "TANPA_PERSETUJUAN")
    ruj_pers = putus(pg_skema, snapshot_baru(pg_skema, ctx["s"], None))
    ditolak(pg_skema, lambda: pesan_baru(pg_skema, ruj_pers), "TANPA_PERSETUJUAN")
    rujuk_baru(pg_skema, ruj_pers)
    ditolak(pg_skema, lambda: rujuk_baru(pg_skema, ctx["p"]), "TANPA_PERSETUJUAN")


def test_13_sesi_pesanan_diambil_dari_snapshot_bukan_pemanggil(pg_skema: Connection) -> None:
    ctx = siap_pesan(pg_skema)
    sesi_lain = sesi_baru(pg_skema)
    pes = pesan_baru(pg_skema, ctx["p"], sesi_id=sesi_lain["id"])
    assert pes["sesi_id"] == ctx["s"]["id"]


def test_14_dua_pesanan_hidup_warung_dan_tanggal_sama_ditolak(pg_skema: Connection) -> None:
    s = sesi_baru(pg_skema)
    r = rencana_baru(pg_skema, s)
    a = putus(pg_skema, snapshot_baru(pg_skema, s, r))
    b = putus(pg_skema, snapshot_baru(pg_skema, s, r))
    o = pesan_baru(pg_skema, a)
    ditolak(pg_skema, lambda: pesan_baru(pg_skema, a))
    ditolak(pg_skema, lambda: pesan_baru(pg_skema, b), "pesanan_satu_hidup")
    pg_skema.execute(
        text("UPDATE pesanan SET status = 'DIBATALKAN' WHERE id = :id"), {"id": o["id"]}
    )
    o2 = pesan_baru(pg_skema, b)
    assert o2["status"] == "MENUNGGU_PEDAGANG"


def test_15_titip_uang_hanya_bersama_titip_kader(pg_skema: Connection) -> None:
    ctx = siap_pesan(pg_skema)
    ditolak(pg_skema, lambda: pesan_baru(pg_skema, ctx["p"], cara_bayar="TITIP_UANG_KADER"))
    ok = pesan_baru(pg_skema, ctx["p"], cara_bayar="TITIP_UANG_KADER", cara_ambil="TITIP_KADER")
    assert ok["cara_bayar"] == "TITIP_UANG_KADER"
