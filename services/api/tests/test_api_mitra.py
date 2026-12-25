"""Uji portal mitra GET /m/{token}, POST /m/{token}/aksi, DEMO vs PILOT, dan kirim-ulang."""

from __future__ import annotations

import uuid

from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.engine import Engine

from db.tabel import pengiriman, rujukan
from tests.bantu import (
    auth_headers,
    buat_rencana_api,
    buat_sesi_api,
    buat_snapshot_api,
    payload_rujukan_mentah,
    setujui_pesanan_api,
)


def _cek_header_privasi(resp) -> None:
    assert resp.headers.get("referrer-policy") == "no-referrer"
    assert resp.headers.get("cache-control") == "no-store"


def test_portal_pedagang_privasi_kata_terlarang_dan_seluruh_aksi(
    client: TestClient,
) -> None:
    tok = buat_sesi_api(client, mode="DEMO")["token"]
    rencana = buat_rencana_api(client, tok)
    snap = buat_snapshot_api(client, tok, rencana["id"])
    assert setujui_pesanan_api(client, tok, snap)[1].status_code == 201

    pes_list = client.get("/v1/pesanan", headers=auth_headers(tok)).json()["pesanan"]
    pes = pes_list[0]
    assert pes["tautan_simulasi"] is not None
    mitra_token = pes["tautan_simulasi"].rsplit("/m/", 1)[1]

    # HTML pedagang tidak boleh mengandung istilah anak/gizi/alergi.
    r_html = client.get(f"/m/{mitra_token}", headers={"Accept": "text/html"})
    assert r_html.status_code == 200
    _cek_header_privasi(r_html)
    teks_kecil = r_html.text.lower()
    for terlarang in ("mpasi", "gizi", "balita", "alergi"):
        assert terlarang not in teks_kecil, f"Ditemukan kata terlarang: {terlarang}"

    # Aksi pedagang: over-price 422, HARGA_NAIK + lewati, HABIS, SANGGUP, SIAP, DIAMBIL.
    item0 = pes["item"][0]
    harga_disetujui = int(
        next(
            it["harga_rp"]
            for bh in rencana["belanja"]
            for it in bh["item"]
            if it["bahan"] == item0["bahan"]
        )
    )
    r_over = client.post(
        f"/m/{mitra_token}/aksi",
        headers={"Accept": "application/json"},
        json={
            "aksi": "SANGGUP",
            "item_id": item0["id"],
            "harga_baru_rp": harga_disetujui + 500,
            "versi": pes["versi"],
        },
    )
    assert r_over.status_code == 422
    _cek_header_privasi(r_over)

    r_naik = client.post(
        f"/m/{mitra_token}/aksi",
        headers={"Accept": "application/json"},
        json={
            "aksi": "HARGA_NAIK",
            "item_id": item0["id"],
            "harga_baru_rp": harga_disetujui + 1000,
            "versi": pes["versi"],
        },
    )
    assert r_naik.status_code == 200
    versi = r_naik.json()["versi"]
    r_lewati = client.post(
        f"/v1/pesanan/{pes['id']}/item/{item0['id']}/lewati",
        headers=auth_headers(tok),
    )
    assert r_lewati.status_code == 200
    it_lewati = next(i for i in r_lewati.json()["item"] if i["id"] == item0["id"])
    assert it_lewati["status"] == "HARGA_NAIK"
    assert it_lewati["dilewati"] is True

    # Sisa item: minimal satu SANGGUP agar bisa lanjut ke SIAP -> DIAMBIL.
    sisa = pes["item"][1:]
    for idx, it in enumerate(sisa):
        aksi = "HABIS" if idx == 0 and len(sisa) > 1 else "SANGGUP"
        r_a = client.post(
            f"/m/{mitra_token}/aksi",
            headers={"Accept": "application/json"},
            json={"aksi": aksi, "item_id": it["id"], "versi": versi},
        )
        assert r_a.status_code == 200, r_a.text
        versi = r_a.json()["versi"]

    if len(sisa) == 0:
        assert r_naik.json()["status"] == "DITOLAK"
        return

    r_siap = client.post(
        f"/m/{mitra_token}/aksi",
        headers={"Accept": "application/json"},
        json={"aksi": "SIAP", "versi": versi},
    )
    assert r_siap.status_code == 200
    r_diambil = client.post(
        f"/m/{mitra_token}/aksi",
        headers={"Accept": "application/json"},
        json={"aksi": "DIAMBIL", "versi": r_siap.json()["versi"]},
    )
    assert r_diambil.status_code == 200
    assert r_diambil.json()["status"] == "DIAMBIL"


def test_portal_tpg_tanpa_data_sebelum_buka_dan_selesai_cabut_token(
    client: TestClient,
) -> None:
    tok = buat_sesi_api(client, mode="DEMO")["token"]
    isi_raw, digest = payload_rujukan_mentah(panggilan="ZaraUnik99")
    r_ruj = client.post(
        "/v1/persetujuan",
        headers={**auth_headers(tok), "Idempotency-Key": str(uuid.uuid4())},
        json={"jenis": "RUJUKAN", "isi_teks": isi_raw, "hash": digest, "keputusan": "SETUJU"},
    )
    assert r_ruj.status_code == 201
    tpg_token = r_ruj.json()["rujukan"]["tautan_simulasi"].rsplit("/m/", 1)[1]

    # GET tidak boleh memuat data anak maupun mengubah status.
    r_get = client.get(f"/m/{tpg_token}", headers={"Accept": "text/html"})
    assert r_get.status_code == 200
    _cek_header_privasi(r_get)
    assert "ZaraUnik99" not in r_get.text
    assert "Kejang" not in r_get.text

    # POST BUKA idempoten
    r_buka1 = client.post(
        f"/m/{tpg_token}/aksi",
        headers={"Accept": "application/json"},
        json={"aksi": "BUKA", "versi": 1},
    )
    assert r_buka1.status_code == 200
    assert "ZaraUnik99" in r_buka1.json()["isi_teks"]
    versi = r_buka1.json()["versi"]

    r_buka2 = client.post(
        f"/m/{tpg_token}/aksi",
        headers={"Accept": "application/json"},
        json={"aksi": "BUKA", "versi": versi},
    )
    assert r_buka2.status_code == 200
    assert r_buka2.json()["versi"] == versi

    r_tl = client.post(
        f"/m/{tpg_token}/aksi",
        headers={"Accept": "application/json"},
        json={"aksi": "TINDAK_LANJUTI", "versi": versi},
    )
    assert r_tl.status_code == 200
    assert r_tl.json()["status"] == "DITINDAKLANJUTI"

    r_sel = client.post(
        f"/m/{tpg_token}/aksi",
        headers={"Accept": "application/json"},
        json={"aksi": "SELESAI", "versi": r_tl.json()["versi"]},
    )
    assert r_sel.status_code == 200
    assert r_sel.json()["status"] == "SELESAI"

    # Token dicabut -> 410 KEDALUWARSA.
    r_after = client.get(f"/m/{tpg_token}", headers={"Accept": "application/json"})
    assert r_after.status_code == 410
    _cek_header_privasi(r_after)


def test_demo_vs_pilot_tautan_simulasi_dan_kirim_ulang_event_id_sama(
    client: TestClient, engine: Engine
) -> None:
    tok_pilot = buat_sesi_api(client, mode="PILOT")["token"]
    rencana_p = buat_rencana_api(client, tok_pilot)
    snap_p = buat_snapshot_api(client, tok_pilot, rencana_p["id"])
    assert setujui_pesanan_api(client, tok_pilot, snap_p)[1].status_code == 201
    pes_p = client.get("/v1/pesanan", headers=auth_headers(tok_pilot)).json()["pesanan"][0]
    assert "tautan_simulasi" not in pes_p or pes_p["tautan_simulasi"] is None

    isi_p, dig_p = payload_rujukan_mentah(panggilan="PilotAnak")
    r_ruj_p = client.post(
        "/v1/persetujuan",
        headers={**auth_headers(tok_pilot), "Idempotency-Key": str(uuid.uuid4())},
        json={"jenis": "RUJUKAN", "isi_teks": isi_p, "hash": dig_p, "keputusan": "SETUJU"},
    )
    assert r_ruj_p.status_code == 201
    ruj_id = r_ruj_p.json()["rujukan"]["id"]
    assert r_ruj_p.json()["rujukan"].get("tautan_simulasi") is None

    # Simulasi gagal kirim -> kirim-ulang harus menjaga event_id identik.
    with engine.begin() as conn:
        event_awal = conn.execute(
            select(pengiriman.c.event_id).where(pengiriman.c.rujukan_id == uuid.UUID(ruj_id))
        ).scalar_one()
        conn.execute(
            update(pengiriman)
            .where(pengiriman.c.rujukan_id == uuid.UUID(ruj_id))
            .values(status="MATI", percobaan=5, galat="HTTP_500")
        )
        conn.execute(
            update(rujukan).where(rujukan.c.id == uuid.UUID(ruj_id)).values(status="GAGAL_KIRIM")
        )

    r_ulang = client.post(f"/v1/rujukan/{ruj_id}/kirim-ulang", headers=auth_headers(tok_pilot))
    assert r_ulang.status_code == 200
    assert r_ulang.json()["status"] == "DISETUJUI"

    with engine.connect() as conn:
        baris = (
            conn.execute(select(pengiriman).where(pengiriman.c.rujukan_id == uuid.UUID(ruj_id)))
            .mappings()
            .one()
        )
    assert baris["event_id"] == event_awal
    assert baris["status"] == "ANTRE"
    assert int(baris["percobaan"]) == 0
