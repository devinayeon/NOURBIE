"""Uji konkurensi nyata multi-thread dan multi-koneksi di PostgreSQL 17 (tugas 5a.7)."""

from __future__ import annotations

import threading
import uuid
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.engine import Engine

from db.tabel import kunci_ditarik, pengiriman, persetujuan, pesanan, pesanan_item, sesi
from tests.bantu import (
    auth_headers,
    buat_rencana_api,
    buat_sesi_api,
    buat_snapshot_api,
    setujui_pesanan_api,
)


def _ambil_id_sesi(engine: Engine, token: str):
    from keamanan import hash_sha256_teks

    with engine.connect() as conn:
        return conn.execute(
            select(sesi.c.id).where(sesi.c.token_hash == hash_sha256_teks(token))
        ).scalar_one()


def test_dua_persetujuan_bersamaan_kunci_berbeda_hanya_satu_pesanan(
    client: TestClient, engine: Engine
) -> None:
    sesi_info = buat_sesi_api(client)
    tok = sesi_info["token"]
    sesi_id = _ambil_id_sesi(engine, tok)
    rencana = buat_rencana_api(client, tok)
    snap1 = buat_snapshot_api(client, tok, rencana["id"])
    snap2 = buat_snapshot_api(client, tok, rencana["id"])

    barrier = threading.Barrier(2)

    def _kirim(snap: dict):
        barrier.wait(timeout=5)
        _, resp = setujui_pesanan_api(client, tok, snap)
        return resp

    with ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(_kirim, snap1)
        f2 = pool.submit(_kirim, snap2)
        r1, r2 = f1.result(timeout=15), f2.result(timeout=15)

    statuses = sorted([r1.status_code, r2.status_code])
    assert statuses == [201, 409], (r1.text, r2.text)
    kalah = r1 if r1.status_code == 409 else r2
    assert kalah.json()["kode"] == "PESANAN_MASIH_BERJALAN"

    menang = r1 if r1.status_code == 201 else r2
    jumlah_kelompok = len(menang.json()["pesanan"])
    assert jumlah_kelompok >= 1

    with engine.connect() as conn:
        jml_pers = conn.execute(
            select(func.count())
            .select_from(persetujuan)
            .where(persetujuan.c.snapshot_id.in_([snap1["id"], snap2["id"]]))
        ).scalar_one()
        jml_pes = conn.execute(
            select(func.count()).select_from(pesanan).where(pesanan.c.sesi_id == sesi_id)
        ).scalar_one()
    assert jml_pers == 1
    assert jml_pes == jumlah_kelompok


def test_dua_persetujuan_bersamaan_kunci_sama_idempoten(client: TestClient, engine: Engine) -> None:
    sesi_info = buat_sesi_api(client)
    tok = sesi_info["token"]
    sesi_id = _ambil_id_sesi(engine, tok)
    rencana = buat_rencana_api(client, tok)
    snap = buat_snapshot_api(client, tok, rencana["id"])
    kunci = str(uuid.uuid4())
    barrier = threading.Barrier(2)

    def _kirim():
        barrier.wait(timeout=5)
        _, resp = setujui_pesanan_api(client, tok, snap, kunci=kunci)
        return resp

    with ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(_kirim)
        f2 = pool.submit(_kirim)
        r1, r2 = f1.result(timeout=15), f2.result(timeout=15)

    assert r1.status_code == 201, r1.text
    assert r2.status_code == 201, r2.text
    assert r1.json()["pesanan"] == r2.json()["pesanan"]

    with engine.connect() as conn:
        jml_pers = conn.execute(
            select(func.count())
            .select_from(persetujuan)
            .where(persetujuan.c.kunci_idempotensi == uuid.UUID(kunci))
        ).scalar_one()
        jml_pes = conn.execute(
            select(func.count()).select_from(pesanan).where(pesanan.c.sesi_id == sesi_id)
        ).scalar_one()
    assert jml_pers == 1
    assert jml_pes == len(r1.json()["pesanan"])


def test_balapan_sanggup_mitra_lawan_batal_pengasuh(client: TestClient, engine: Engine) -> None:
    sesi_info = buat_sesi_api(client)
    tok = sesi_info["token"]
    rencana = buat_rencana_api(client, tok)
    snap = buat_snapshot_api(client, tok, rencana["id"])
    _, r_setuju = setujui_pesanan_api(client, tok, snap)
    assert r_setuju.status_code == 201, r_setuju.text

    daftar = client.get("/v1/pesanan", headers=auth_headers(tok)).json()["pesanan"]
    pes = daftar[0]
    pes_id = pes["id"]
    item_id = pes["item"][0]["id"]
    mitra_token = pes["tautan_simulasi"].rsplit("/m/", 1)[1]

    barrier = threading.Barrier(2)

    def _sanggup():
        barrier.wait(timeout=5)
        return client.post(
            f"/m/{mitra_token}/aksi",
            headers={"Accept": "application/json"},
            json={"aksi": "SANGGUP", "item_id": item_id, "versi": 1},
        )

    def _batal():
        barrier.wait(timeout=5)
        return client.post(f"/v1/pesanan/{pes_id}/batal", headers=auth_headers(tok))

    with ThreadPoolExecutor(max_workers=2) as pool:
        f_mitra = pool.submit(_sanggup)
        f_batal = pool.submit(_batal)
        r_mitra, r_batal = f_mitra.result(timeout=15), f_batal.result(timeout=15)

    assert sorted([r_mitra.status_code, r_batal.status_code]) == [200, 409], (
        r_mitra.text,
        r_batal.text,
    )
    kalah = r_mitra if r_mitra.status_code == 409 else r_batal
    assert kalah.json()["kode"] == "VERSI_BERUBAH"

    with engine.connect() as conn:
        row_p = (
            conn.execute(select(pesanan).where(pesanan.c.id == uuid.UUID(pes_id))).mappings().one()
        )
        row_it = (
            conn.execute(select(pesanan_item).where(pesanan_item.c.id == item_id)).mappings().one()
        )
    assert int(row_p["versi"]) == 2
    if r_batal.status_code == 200:
        assert row_p["status"] == "DIBATALKAN"
        assert row_it["status"] == "DIBATALKAN"
    else:
        assert row_it["status"] == "DISANGGUPI"


def test_persetujuan_lawan_tarik_terserialisasi_tanpa_pesanan_yatim(
    client: TestClient, engine: Engine
) -> None:
    sesi_info = buat_sesi_api(client)
    tok = sesi_info["token"]
    sesi_id = _ambil_id_sesi(engine, tok)
    rencana = buat_rencana_api(client, tok)

    # Kasus A: kunci sesi ditahan sehingga tarik masuk setelah kunci dilepas lebih dulu.
    snap_a = buat_snapshot_api(client, tok, rencana["id"])
    kunci_a = str(uuid.uuid4())
    tunggu = threading.Event()
    with engine.connect() as lock_conn:
        tx = lock_conn.begin()
        lock_conn.execute(select(sesi.c.id).where(sesi.c.id == sesi_id).with_for_update()).one()

        def _tarik_dulu():
            tunggu.set()
            return client.post(
                f"/v1/persetujuan/{kunci_a}/tarik",
                headers=auth_headers(tok),
            )

        with ThreadPoolExecutor(max_workers=1) as pool:
            fut_tarik = pool.submit(_tarik_dulu)
            assert tunggu.wait(timeout=5)
            tx.commit()
            r_tarik_a = fut_tarik.result(timeout=15)

    assert r_tarik_a.status_code == 200
    assert r_tarik_a.json() == {
        "ditemukan": False,
        "sudah_dibuka": False,
        "pesanan_tidak_bisa_batal": [],
    }
    _, r_setuju_a = setujui_pesanan_api(client, tok, snap_a, kunci=kunci_a)
    assert r_setuju_a.status_code == 410
    assert r_setuju_a.json()["kode"] == "PERSETUJUAN_DITARIK"

    # Kasus B: balapan sejati antara POST /v1/persetujuan dan POST /v1/persetujuan/{kunci}/tarik.
    snap_b = buat_snapshot_api(client, tok, rencana["id"])
    kunci_b = str(uuid.uuid4())
    barrier = threading.Barrier(2)

    def _setuju():
        barrier.wait(timeout=5)
        _, resp = setujui_pesanan_api(client, tok, snap_b, kunci=kunci_b)
        return resp

    def _tarik():
        barrier.wait(timeout=5)
        return client.post(f"/v1/persetujuan/{kunci_b}/tarik", headers=auth_headers(tok))

    with ThreadPoolExecutor(max_workers=2) as pool:
        f_s = pool.submit(_setuju)
        f_t = pool.submit(_tarik)
        r_s, r_t = f_s.result(timeout=15), f_t.result(timeout=15)

    assert r_t.status_code == 200, r_t.text
    assert r_s.status_code in (201, 410), r_s.text

    with engine.connect() as conn:
        ada_tarik = (
            conn.execute(
                select(kunci_ditarik.c.kunci_idempotensi).where(
                    kunci_ditarik.c.kunci_idempotensi == uuid.UUID(kunci_b)
                )
            ).first()
            is not None
        )
        pes_hidup = conn.execute(
            select(func.count())
            .select_from(pesanan)
            .where(
                pesanan.c.sesi_id == sesi_id,
                pesanan.c.status.in_(("MENUNGGU_PEDAGANG", "DISANGGUPI", "SIAP")),
            )
        ).scalar_one()
        baru_antre = conn.execute(
            select(func.count())
            .select_from(pengiriman)
            .join(pesanan, pesanan.c.id == pengiriman.c.pesanan_id)
            .where(
                pesanan.c.sesi_id == sesi_id,
                pengiriman.c.jenis == "PESANAN_BARU",
                pengiriman.c.status.in_(("ANTRE", "MENGIRIM")),
            )
        ).scalar_one()

    if r_s.status_code == 410:
        assert r_s.json()["kode"] == "PERSETUJUAN_DITARIK"
        assert ada_tarik is True
        assert r_t.json()["ditemukan"] is False
        assert pes_hidup == 0
    else:
        # Jika persetujuan menang duluan dan tarik menyusul, pesanan otomatis batal.
        if r_t.json()["ditemukan"] is True:
            assert pes_hidup == 0
            assert baru_antre == 0
