"""Uji alur HITL: pesanan, ubah_harga GUGUR, replay, rujukan, tarik, T-01, bahan-dilarang."""

from __future__ import annotations

import json
import sys
import uuid
from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import delete, select, update
from sqlalchemy.engine import Engine

from db.tabel import penawaran, persetujuan, pesanan, pesanan_item, rujukan, snapshot, versi_data
from tests.bantu import (
    ROOT_DIR,
    auth_headers,
    buat_rencana_api,
    buat_sesi_api,
    buat_snapshot_api,
    payload_rujukan_mentah,
    setujui_pesanan_api,
)

if str(ROOT_DIR / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "tools"))

import ubah_harga  # noqa: E402


def _pulihkan_versi_harga_v1(engine: Engine, versi_baru: int) -> None:
    with engine.begin() as conn:
        conn.execute(delete(penawaran).where(penawaran.c.versi_harga == versi_baru))
        conn.execute(
            delete(versi_data).where(
                versi_data.c.jenis == "HARGA", versi_data.c.versi == str(versi_baru)
            )
        )
        conn.execute(
            update(versi_data)
            .where(versi_data.c.jenis == "HARGA", versi_data.c.versi == "1")
            .values(aktif=True)
        )


def test_alur_pesanan_penuh_replay_setelah_kedaluwarsa_dan_tolak(
    client: TestClient, engine: Engine
) -> None:
    tok = buat_sesi_api(client)["token"]
    rencana = buat_rencana_api(client, tok)
    snap = buat_snapshot_api(client, tok, rencana["id"])
    assert json.loads(snap["isi_teks"])["total_rp"] == rencana["total_rp"]

    # Keputusan TOLAK
    snap_tolak = buat_snapshot_api(client, tok, rencana["id"])
    _, r_tolak = setujui_pesanan_api(client, tok, snap_tolak, keputusan="TOLAK")
    assert r_tolak.status_code == 201
    assert r_tolak.json() == {"keputusan": "TOLAK", "pesanan": []}

    # SETUJU -> buat pesanan
    kunci, r_ok = setujui_pesanan_api(client, tok, snap)
    assert r_ok.status_code == 201, r_ok.text
    pesanan_dibuat = r_ok.json()["pesanan"]
    assert len(pesanan_dibuat) >= 1

    # Ubah kedaluwarsa snapshot menjadi lampau; replay idempoten tetap mengembalikan pesanan lama.
    with engine.begin() as conn:
        conn.execute(
            update(snapshot)
            .where(snapshot.c.id == uuid.UUID(snap["id"]))
            .values(kedaluwarsa_at=datetime.now(UTC) - timedelta(minutes=5))
        )
    _, r_replay = setujui_pesanan_api(client, tok, snap, kunci=kunci)
    assert r_replay.status_code == 201
    assert r_replay.json()["pesanan"] == pesanan_dibuat

    # Kunci sama dengan isi berbeda -> 422 KUNCI_DIPAKAI_ISI_LAIN
    _, r_beda = setujui_pesanan_api(client, tok, snap_tolak, kunci=kunci)
    assert r_beda.status_code == 422
    assert r_beda.json()["kode"] == "KUNCI_DIPAKAI_ISI_LAIN"


def test_ubah_harga_naik_gugur_tx2_dan_turun_berhasil(client: TestClient, engine: Engine) -> None:
    tok = buat_sesi_api(client)["token"]
    rencana = buat_rencana_api(client, tok)
    item_pertama = rencana["belanja"][0]["item"][0]
    kode_bahan = item_pertama["bahan"]
    harga_lama = int(item_pertama["harga_rp"])
    kemasan = item_pertama["kemasan"]
    pedagang = rencana["belanja"][0]["pedagang"]
    qty = int(item_pertama["jumlah"])

    snap_naik = buat_snapshot_api(client, tok, rencana["id"])
    versi_baru_list: list[int] = []
    try:
        hasil_naik = ubah_harga.ubah_harga_bahan(
            engine,
            kode_bahan=kode_bahan,
            harga_rp=harga_lama + 1500,
            nama_kemasan=kemasan,
            kode_pedagang=pedagang,
        )
        versi_baru_list.append(int(hasil_naik["versi_baru"]))

        _, r_gugur = setujui_pesanan_api(client, tok, snap_naik)
        assert r_gugur.status_code == 409, r_gugur.text
        body = r_gugur.json()
        assert body["kode"] == "SNAPSHOT_GUGUR"
        assert body["rincian"]["selisih_rp"] == 1500 * qty

        # Status GUGUR benar-benar tersimpan di DB lewat tx2.
        with engine.connect() as conn:
            st = conn.execute(
                select(snapshot.c.status).where(snapshot.c.id == uuid.UUID(snap_naik["id"]))
            ).scalar_one()
        assert st == "GUGUR"

        # Harga turun dibanding snapshot -> persetujuan tetap berhasil.
        hasil_turun = ubah_harga.ubah_harga_bahan(
            engine,
            kode_bahan=kode_bahan,
            harga_rp=max(100, harga_lama - 500),
            nama_kemasan=kemasan,
            kode_pedagang=pedagang,
        )
        versi_baru_list.append(int(hasil_turun["versi_baru"]))

        snap_turun = buat_snapshot_api(client, tok, rencana["id"])
        # Buat harga turun lagi terhadap snap_turun.
        hasil_turun2 = ubah_harga.ubah_harga_bahan(
            engine,
            kode_bahan=kode_bahan,
            harga_rp=max(100, harga_lama - 1000),
            nama_kemasan=kemasan,
            kode_pedagang=pedagang,
        )
        versi_baru_list.append(int(hasil_turun2["versi_baru"]))
        _, r_turun = setujui_pesanan_api(client, tok, snap_turun)
        assert r_turun.status_code == 201, r_turun.text
    finally:
        for vb in sorted(set(versi_baru_list), reverse=True):
            _pulihkan_versi_harga_v1(engine, vb)


def test_rujukan_hash_mentah_non_kanonik_dan_tarik_setelah_buka(
    client: TestClient, engine: Engine
) -> None:
    tok = buat_sesi_api(client)["token"]
    # Tarik sebelum persetujuan sampai di server -> persetujuan terlambat 410.
    kunci_awal = str(uuid.uuid4())
    r_pre = client.post(f"/v1/persetujuan/{kunci_awal}/tarik", headers=auth_headers(tok))
    assert r_pre.status_code == 200
    assert r_pre.json() == {
        "ditemukan": False,
        "sudah_dibuka": False,
        "pesanan_tidak_bisa_batal": [],
    }
    isi_raw, digest = payload_rujukan_mentah(non_kanonik=True)
    r_late = client.post(
        "/v1/persetujuan",
        headers={**auth_headers(tok), "Idempotency-Key": kunci_awal},
        json={"jenis": "RUJUKAN", "isi_teks": isi_raw, "hash": digest, "keputusan": "SETUJU"},
    )
    assert r_late.status_code == 410
    assert r_late.json()["kode"] == "PERSETUJUAN_DITARIK"

    # Rujukan valid dengan UTF-8 non-kanonik + non-ASCII.
    kunci_ruj = str(uuid.uuid4())
    r_ruj = client.post(
        "/v1/persetujuan",
        headers={**auth_headers(tok), "Idempotency-Key": kunci_ruj},
        json={"jenis": "RUJUKAN", "isi_teks": isi_raw, "hash": digest, "keputusan": "SETUJU"},
    )
    assert r_ruj.status_code == 201, r_ruj.text
    ruj_data = r_ruj.json()["rujukan"]
    tpg_token = ruj_data["tautan_simulasi"].rsplit("/m/", 1)[1]

    # TPG menekan BUKA
    r_buka = client.post(
        f"/m/{tpg_token}/aksi",
        headers={"Accept": "application/json"},
        json={"aksi": "BUKA", "versi": 1},
    )
    assert r_buka.status_code == 200
    assert r_buka.json()["isi_teks"] == isi_raw

    # Tarik setelah dibuka: isi_teks dikosongkan, dibuka_at tetap ada.
    r_tarik = client.post(f"/v1/persetujuan/{kunci_ruj}/tarik", headers=auth_headers(tok))
    assert r_tarik.status_code == 200
    assert r_tarik.json() == {
        "ditemukan": True,
        "sudah_dibuka": True,
        "pesanan_tidak_bisa_batal": [],
    }
    with engine.connect() as conn:
        row_r = (
            conn.execute(select(rujukan).where(rujukan.c.id == uuid.UUID(ruj_data["id"])))
            .mappings()
            .one()
        )
        assert row_r["status"] == "DITARIK"
        assert row_r["dibuka_at"] is not None
        snap_isi = conn.execute(
            select(snapshot.c.isi_teks)
            .join(persetujuan, persetujuan.c.snapshot_id == snapshot.c.id)
            .where(persetujuan.c.id == row_r["persetujuan_id"])
        ).scalar_one()
        assert snap_isi == ""


def test_t01_isolasi_lintas_sesi_404(client: TestClient) -> None:
    tok_a = buat_sesi_api(client)["token"]
    tok_b = buat_sesi_api(client)["token"]

    rencana_a = buat_rencana_api(client, tok_a)
    snap_a = buat_snapshot_api(client, tok_a, rencana_a["id"])
    kunci_a, r_setuju = setujui_pesanan_api(client, tok_a, snap_a)
    assert r_setuju.status_code == 201
    pes_a = client.get("/v1/pesanan", headers=auth_headers(tok_a)).json()["pesanan"][0]
    item_a_id = pes_a["item"][0]["id"]

    isi_ruj, digest_ruj = payload_rujukan_mentah(non_kanonik=False)
    r_ruj = client.post(
        "/v1/persetujuan",
        headers={**auth_headers(tok_a), "Idempotency-Key": str(uuid.uuid4())},
        json={"jenis": "RUJUKAN", "isi_teks": isi_ruj, "hash": digest_ruj, "keputusan": "SETUJU"},
    )
    assert r_ruj.status_code == 201
    ruj_a_id = r_ruj.json()["rujukan"]["id"]

    # Sesi B tidak bisa mengakses resource sesi A -> 404 TIDAK_ADA.
    assert (
        client.get(f"/v1/rencana/{rencana_a['id']}", headers=auth_headers(tok_b)).status_code == 404
    )
    assert (
        client.post(
            "/v1/snapshot",
            headers=auth_headers(tok_b),
            json={"jenis": "PESANAN", "rencana_id": rencana_a["id"]},
        ).status_code
        == 404
    )
    assert (
        client.post(f"/v1/persetujuan/{kunci_a}/tarik", headers=auth_headers(tok_b)).status_code
        == 404
    )
    assert (
        client.post(f"/v1/pesanan/{pes_a['id']}/batal", headers=auth_headers(tok_b)).status_code
        == 404
    )
    assert (
        client.post(
            f"/v1/pesanan/{pes_a['id']}/item/{item_a_id}/lewati", headers=auth_headers(tok_b)
        ).status_code
        == 404
    )
    assert (
        client.post(f"/v1/rujukan/{ruj_a_id}/kirim-ulang", headers=auth_headers(tok_b)).status_code
        == 404
    )


def test_bahan_dilarang_perluasan_turunan_gugur_batal_dan_peringatan_diambil(
    client: TestClient, engine: Engine
) -> None:
    tok = buat_sesi_api(client)["token"]
    # Pastikan ikan masuk ke rencana tanpa alergen ikan dibuang.
    rencana = buat_rencana_api(client, tok, alergen_dibuang=["TELUR"])
    snap_menunggu = buat_snapshot_api(client, tok, rencana["id"])
    snap_aktif = buat_snapshot_api(client, tok, rencana["id"])
    _, r_ok = setujui_pesanan_api(client, tok, snap_aktif)
    assert r_ok.status_code == 201

    daftar_pes = client.get("/v1/pesanan", headers=auth_headers(tok)).json()["pesanan"]
    # Ambil satu pesanan dan tandai DIAMBIL di DB untuk memverifikasi peringatan item_sudah_diambil.
    pes_diambil = daftar_pes[0]
    with engine.begin() as conn:
        conn.execute(
            update(pesanan)
            .where(pesanan.c.id == uuid.UUID(pes_diambil["id"]))
            .values(status="DIAMBIL")
        )
        conn.execute(
            update(pesanan_item)
            .where(pesanan_item.c.pesanan_id == uuid.UUID(pes_diambil["id"]))
            .values(status="DISANGGUPI", harga_akhir_rp=1000)
        )
    # Pilih satu bahan dari pesanan DIAMBIL agar masuk peringatan.
    bahan_diambil = pes_diambil["item"][0]["bahan"]

    r_lapor = client.post(
        "/v1/bahan-dilarang",
        headers=auth_headers(tok),
        json={"bahan": [bahan_diambil], "alergen": ["KRUSTASEA", "IKAN"]},
    )
    assert r_lapor.status_code == 200, r_lapor.text
    hasil = r_lapor.json()
    dilarang = set(hasil["bahan_dilarang"])
    assert {"udang", "terasi", "petis", "rebon", "kembung", "lele"}.issubset(dilarang)
    assert any(it["bahan"] == bahan_diambil for it in hasil["item_sudah_diambil"])
    assert snap_menunggu["id"] in hasil["snapshot_gugur"]
    # Pastikan snapshot lama benar-benar GUGUR
    with engine.connect() as conn:
        st_snap = conn.execute(
            select(snapshot.c.status).where(snapshot.c.id == uuid.UUID(snap_menunggu["id"]))
        ).scalar_one()
        assert st_snap == "GUGUR"

    # Sesi kedua: pesanan masih MENUNGGU_PEDAGANG harus ikut dibatalkan itemnya.
    tok2 = buat_sesi_api(client)["token"]
    rencana2 = buat_rencana_api(client, tok2, alergen_dibuang=["TELUR"])
    snap2 = buat_snapshot_api(client, tok2, rencana2["id"])
    assert setujui_pesanan_api(client, tok2, snap2)[1].status_code == 201
    daftar2 = client.get("/v1/pesanan", headers=auth_headers(tok2)).json()["pesanan"]
    bahan_aktif = daftar2[0]["item"][0]["bahan"]
    r_batal = client.post(
        "/v1/bahan-dilarang",
        headers=auth_headers(tok2),
        json={"bahan": [bahan_aktif], "alergen": ["IKAN"]},
    )
    assert r_batal.status_code == 200, r_batal.text
    hasil2 = r_batal.json()
    assert any(it["bahan"] == bahan_aktif for it in hasil2["item_dibatalkan"])
    assert len(hasil2["pesanan_terdampak"]) >= 1


def test_batal_pesanan_siap_ditolak_sudah_siap(client: TestClient) -> None:
    tok = buat_sesi_api(client)["token"]
    rencana = buat_rencana_api(client, tok)
    snap = buat_snapshot_api(client, tok, rencana["id"])
    assert setujui_pesanan_api(client, tok, snap)[1].status_code == 201
    pes = client.get("/v1/pesanan", headers=auth_headers(tok)).json()["pesanan"][0]
    mitra_token = pes["tautan_simulasi"].rsplit("/m/", 1)[1]

    versi = pes["versi"]
    for item in pes["item"]:
        r_s = client.post(
            f"/m/{mitra_token}/aksi",
            headers={"Accept": "application/json"},
            json={"aksi": "SANGGUP", "item_id": item["id"], "versi": versi},
        )
        assert r_s.status_code == 200
        versi = r_s.json()["versi"]
    r_siap = client.post(
        f"/m/{mitra_token}/aksi",
        headers={"Accept": "application/json"},
        json={"aksi": "SIAP", "versi": versi},
    )
    assert r_siap.status_code == 200
    assert r_siap.json()["status"] == "SIAP"

    r_batal = client.post(f"/v1/pesanan/{pes['id']}/batal", headers=auth_headers(tok))
    assert r_batal.status_code == 409
    assert r_batal.json()["kode"] == "SUDAH_SIAP"
