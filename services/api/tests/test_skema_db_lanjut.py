"""Port kasus 16-27 plan-dev/uji/uji_server.mjs terhadap PostgreSQL 17 asli."""

from __future__ import annotations

import uuid
from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine

from tests.skema_bantu import (
    ditolak,
    isi,
    isi_data_dasar,
    nanti,
    penawaran_id,
    pesan_baru,
    putus,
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


def test_16_harga_akhir_item_tidak_melewati_yang_disetujui(pg_skema: Connection) -> None:
    ctx = siap_pesan(pg_skema)
    o = pesan_baru(pg_skema, ctx["p"])
    base = {
        "pesanan_id": o["id"],
        "penawaran_id": penawaran_id(pg_skema, 1),
        "jumlah_kemasan": 1,
        "harga_disetujui_rp": 10500,
    }
    ditolak(
        pg_skema,
        lambda: isi(
            pg_skema, "pesanan_item", {**base, "status": "DISANGGUPI", "harga_akhir_rp": 10501}
        ),
    )
    ditolak(pg_skema, lambda: isi(pg_skema, "pesanan_item", {**base, "status": "DISANGGUPI"}))
    ok = isi(pg_skema, "pesanan_item", {**base, "status": "DISANGGUPI", "harga_akhir_rp": 9000})
    assert ok["harga_akhir_rp"] == 9000


def test_17_lanjut_tanpa_ini_tidak_menimpa_jawaban_warung(pg_skema: Connection) -> None:
    ctx = siap_pesan(pg_skema)
    o = pesan_baru(pg_skema, ctx["p"])
    base = {
        "pesanan_id": o["id"],
        "jumlah_kemasan": 1,
        "harga_disetujui_rp": 10500,
    }
    p1 = penawaran_id(pg_skema, 1)
    p2 = penawaran_id(pg_skema, 2)
    it1 = isi(
        pg_skema,
        "pesanan_item",
        {**base, "penawaran_id": p1, "status": "HABIS", "dilewati_pada": nanti(0)},
    )
    assert it1["status"] == "HABIS"
    ditolak(
        pg_skema,
        lambda: isi(
            pg_skema, "pesanan_item", {**base, "penawaran_id": p2, "dilewati_pada": nanti(0)}
        ),
    )
    it2 = isi(pg_skema, "pesanan_item", {**base, "penawaran_id": p2, "status": "TIDAK_DIJAWAB"})
    assert it2["status"] == "TIDAK_DIJAWAB"


def test_18_melaporkan_kelompok_alergen_meluas_ke_semua_bahan(pg_skema: Connection) -> None:
    sql = (
        "SELECT DISTINCT b.kode FROM bahan b "
        "LEFT JOIN bahan_alergen a ON a.bahan_id = b.id "
        "WHERE b.kode = ANY(:b) OR a.alergen = ANY(:a) ORDER BY 1"
    )
    rows = pg_skema.execute(text(sql), {"b": ["kembung"], "a": ["IKAN"]}).scalars().all()
    assert rows == ["kembung", "lele"]


def test_19_penyapu_menghanguskan_pesanan_tidak_dijawab(pg_skema: Connection) -> None:
    ctx = siap_pesan(pg_skema)
    o = pesan_baru(pg_skema, ctx["p"], batas_jawab_at=nanti(-1))
    sql = (
        "UPDATE pesanan SET status = 'HANGUS', versi = versi + 1 "
        "WHERE status = 'MENUNGGU_PEDAGANG' AND batas_jawab_at <= now()"
    )
    pg_skema.execute(text(sql))
    row = satu(pg_skema, "SELECT status FROM pesanan WHERE id = :id", {"id": o["id"]})
    assert row["status"] == "HANGUS"


def test_20_tautan_mitra_sesuai_perannya(pg_skema: Connection) -> None:
    ctx = siap_pesan(pg_skema)
    o = pesan_baru(pg_skema, ctx["p"])
    j = rujuk_baru(pg_skema, putus(pg_skema, snapshot_baru(pg_skema, ctx["s"], None)))

    def _tok(peran: str, pid: Any, rid: Any) -> dict[str, Any]:
        return isi(
            pg_skema,
            "token_mitra",
            {
                "token_hash": sha(str(uuid.uuid4())),
                "peran": peran,
                "pesanan_id": pid,
                "rujukan_id": rid,
                "kedaluwarsa_at": nanti(60),
            },
        )

    _tok("PEDAGANG", o["id"], None)
    _tok("TPG", None, j["id"])
    ditolak(pg_skema, lambda: _tok("PEDAGANG", None, j["id"]))
    ditolak(pg_skema, lambda: _tok("TPG", o["id"], None))


def test_21_pesan_yang_sama_tidak_mengantre_dua_kali(pg_skema: Connection) -> None:
    ctx = siap_pesan(pg_skema)
    o = pesan_baru(pg_skema, ctx["p"])
    base = {"jenis": "PESANAN_BARU", "pesanan_id": o["id"], "versi_objek": 1, "payload": "{}"}
    isi(pg_skema, "pengiriman", base)
    ditolak(pg_skema, lambda: isi(pg_skema, "pengiriman", base), "pengiriman_sekali")
    k2 = isi(pg_skema, "pengiriman", {**base, "jenis": "PESANAN_BATAL", "versi_objek": 2})
    assert k2["versi_objek"] == 2


def test_22_waktu_dibuka_tetap_ada_sesudah_rujukan_ditarik(pg_skema: Connection) -> None:
    s = sesi_baru(pg_skema)
    j = rujuk_baru(
        pg_skema,
        putus(pg_skema, snapshot_baru(pg_skema, s, None)),
        status="DIBUKA",
        dibuka_at=nanti(0),
    )
    sql = (
        "UPDATE rujukan SET status = 'DITARIK' WHERE id = :id "
        "RETURNING dibuka_at IS NOT NULL AS ada"
    )
    row = satu(pg_skema, sql, {"id": j["id"]})
    assert row["ada"] is True


def test_23_versi_data_satu_aktif_ditarik_tidak_aktif_non_demo_disahkan(
    pg_skema: Connection,
) -> None:
    base = {"jenis": "ATURAN_KLINIS", "sumber": "x", "isi": "{}", "sha256": sha("x"), "aktif": True}
    ditolak(
        pg_skema, lambda: isi(pg_skema, "versi_data", {**base, "versi": "1", "untuk_demo": False})
    )
    ditolak(
        pg_skema,
        lambda: isi(pg_skema, "versi_data", {**base, "versi": "1", "ditarik_pada": nanti(0)}),
    )
    isi(pg_skema, "versi_data", {**base, "versi": "1"})
    ditolak(
        pg_skema,
        lambda: isi(pg_skema, "versi_data", {**base, "versi": "2"}),
        "versi_data_satu_aktif",
    )
    v2 = isi(pg_skema, "versi_data", {**base, "versi": "2", "aktif": False})
    assert v2["aktif"] is False


def test_24_versi_harga_berupa_angka(pg_skema: Connection) -> None:
    base = {"jenis": "HARGA", "sumber": "x", "isi": "{}", "sha256": sha("x")}
    isi(pg_skema, "versi_data", {**base, "versi": "12"})
    ditolak(pg_skema, lambda: isi(pg_skema, "versi_data", {**base, "versi": "desember"}))


def test_25_tekstur_resep_sesuai_kelompok_usia(pg_skema: Connection) -> None:
    base = {"nama": "x", "slot": "UTAMA", "kelompok_usia": "6-8", "langkah": "x"}
    isi(pg_skema, "resep", {**base, "kode": "rLUMAT", "tekstur": "LUMAT"})
    ditolak(
        pg_skema,
        lambda: isi(pg_skema, "resep", {**base, "kode": "rKELUARGA", "tekstur": "KELUARGA"}),
    )


def test_26_menghapus_sesi_cascade_dan_audit_sesi_id_null(pg_skema: Connection) -> None:
    ctx = siap_pesan(pg_skema)
    o = pesan_baru(pg_skema, ctx["p"])
    isi(
        pg_skema,
        "pesanan_item",
        {
            "pesanan_id": o["id"],
            "penawaran_id": penawaran_id(pg_skema, 1),
            "jumlah_kemasan": 1,
            "harga_disetujui_rp": 1,
        },
    )
    rujuk_baru(pg_skema, putus(pg_skema, snapshot_baru(pg_skema, ctx["s"], None)))
    a = isi(
        pg_skema,
        "audit",
        {
            "sesi_id": ctx["s"]["id"],
            "pelaku": "PENGASUH",
            "kejadian": "LEWATI",
            "objek": "PESANAN_ITEM",
            "objek_id": "118",
        },
    )
    pg_skema.execute(text("DELETE FROM sesi WHERE id = :id"), {"id": ctx["s"]["id"]})
    for t in ("rencana", "snapshot", "pesanan", "rujukan", "kunci_ditarik"):
        cnt = satu(
            pg_skema,
            f"SELECT count(*)::int AS n FROM {t} WHERE sesi_id = :id",
            {"id": ctx["s"]["id"]},
        )
        assert cnt["n"] == 0, t
    it_cnt = satu(
        pg_skema,
        "SELECT count(*)::int AS n FROM pesanan_item WHERE pesanan_id = :id",
        {"id": o["id"]},
    )
    assert it_cnt["n"] == 0
    aud = satu(pg_skema, "SELECT sesi_id FROM audit WHERE id = :id", {"id": a["id"]})
    assert aud["sesi_id"] is None


def test_27_penyapu_menghapus_sesi_kedaluwarsa(pg_skema: Connection) -> None:
    s = sesi_baru(pg_skema)
    pg_skema.execute(text("UPDATE sesi SET kedaluwarsa_at = now() WHERE id = :id"), {"id": s["id"]})
    pg_skema.execute(text("DELETE FROM sesi WHERE kedaluwarsa_at <= now()"))
    cnt = satu(pg_skema, "SELECT count(*)::int AS n FROM sesi WHERE id = :id", {"id": s["id"]})
    assert cnt["n"] == 0
