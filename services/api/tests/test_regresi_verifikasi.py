"""Uji regresi verifikasi untuk temuan #1-#4, #6, dan #7."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime, timedelta

import httpx
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.engine import Engine

from agen.penafsir import validasi_perubahan
from db.tabel import bahan, pengiriman, pesanan, pesanan_item, snapshot, token_mitra
from db.tabel_katalog import resep, resep_bahan
from kirim.pekerja import proses_satu_pengiriman
from tests.bantu import (
    auth_headers,
    buat_rencana_api,
    buat_sesi_api,
    buat_snapshot_api,
    payload_rujukan_mentah,
    setujui_pesanan_api,
    waktu_iso_utc,
)


def _kode_bahan_di_hari(engine: Engine, hasil_rencana: dict) -> set[str]:
    kode_resep = {
        str(s["resep"])
        for h in hasil_rencana.get("hari", [])
        for s in h.get("sajian", [])
        if s.get("resep")
    }
    if not kode_resep:
        return set()
    with engine.connect() as conn:
        rows = conn.execute(
            select(bahan.c.kode)
            .select_from(
                resep.join(resep_bahan, resep.c.id == resep_bahan.c.resep_id).join(
                    bahan, resep_bahan.c.bahan_id == bahan.c.id
                )
            )
            .where(resep.c.kode.in_(sorted(kode_resep)))
        ).scalars()
        return {str(k).lower() for k in rows}


def _cari_rencana_telur_stok_rumah(client: TestClient, engine: Engine, tok: str) -> dict:
    # Verifikasi temuan #1: bahan dari stok_rumah tidak muncul di belanja tetapi dipakai di hari.
    rencana = buat_rencana_api(client, tok, stok_rumah=[{"bahan": "telur_ayam", "gram": 1000}])
    bahan_belanja = {str(it["bahan"]).lower() for bh in rencana["belanja"] for it in bh["item"]}
    bahan_hari = _kode_bahan_di_hari(engine, rencana)
    assert "telur_ayam" in bahan_hari, "Skenario stok_rumah wajib memakai telur_ayam di hari"
    assert "telur_ayam" not in bahan_belanja, "telur_ayam tidak boleh ada di belanja"
    return rencana


def test_regresi_1_snapshot_dan_gugur_tolak_bahan_stok_rumah(
    client: TestClient, engine: Engine
) -> None:
    tok = buat_sesi_api(client)["token"]
    rencana = _cari_rencana_telur_stok_rumah(client, engine, tok)
    snap_awal = buat_snapshot_api(client, tok, rencana["id"])

    r_ban = client.post(
        "/v1/bahan-dilarang",
        headers=auth_headers(tok),
        json={"alergen": ["TELUR"]},
    )
    assert r_ban.status_code == 200, r_ban.text
    assert snap_awal["id"] in r_ban.json()["snapshot_gugur"]
    with engine.connect() as conn:
        st_snap = conn.execute(
            select(snapshot.c.status).where(snapshot.c.id == uuid.UUID(snap_awal["id"]))
        ).scalar_one()
    assert st_snap == "GUGUR"

    r_snap = client.post(
        "/v1/snapshot",
        headers=auth_headers(tok),
        json={"jenis": "PESANAN", "rencana_id": rencana["id"]},
    )
    assert r_snap.status_code == 422, r_snap.text
    assert r_snap.json()["kode"] == "BAHAN_DILARANG"
    assert "telur_ayam" in r_snap.json()["rincian"]["bahan"]


def test_regresi_2_webhook_tautan_item_batal_dan_omit_batal_tarik(
    client: TestClient, engine: Engine
) -> None:
    # Verifikasi temuan #2: ITEM_BATAL memakai tautan PESANAN_BARU; batal/tarik tanpa tautan.
    tok = buat_sesi_api(client)["token"]
    rencana = buat_rencana_api(client, tok)
    snap = buat_snapshot_api(client, tok, rencana["id"])
    assert setujui_pesanan_api(client, tok, snap)[1].status_code == 201

    pes_list = client.get("/v1/pesanan", headers=auth_headers(tok)).json()["pesanan"]
    pes_multi = next(p for p in pes_list if len(p["item"]) >= 2)
    pes_single = next((p for p in pes_list if len(p["item"]) == 1), None)
    bahan_satu = pes_multi["item"][0]["bahan"]

    r_batal_item = client.post(
        "/v1/bahan-dilarang",
        headers=auth_headers(tok),
        json={"bahan": [bahan_satu]},
    )
    assert r_batal_item.status_code == 200, r_batal_item.text

    # Pastikan pesanan multi masih aktif dan hasilkan ITEM_BATAL.
    with engine.connect() as conn:
        row_item_batal = (
            conn.execute(
                select(pengiriman.c.id).where(
                    pengiriman.c.pesanan_id == uuid.UUID(pes_multi["id"]),
                    pengiriman.c.jenis == "ITEM_BATAL",
                )
            )
            .scalars()
            .first()
        )
    assert row_item_batal is not None

    # Buat satu pembatalan penuh pesanan dan satu penarikan rujukan terkirim.
    target_batal_id = (
        pes_single["id"]
        if pes_single
        else next(p["id"] for p in pes_list if p["id"] != pes_multi["id"])
    )
    r_batal_penuh = client.post(f"/v1/pesanan/{target_batal_id}/batal", headers=auth_headers(tok))
    assert r_batal_penuh.status_code == 200

    kunci_ruj = str(uuid.uuid4())
    isi_raw, dig = payload_rujukan_mentah(panggilan="TarikWebhook")
    r_ruj = client.post(
        "/v1/persetujuan",
        headers={**auth_headers(tok), "Idempotency-Key": kunci_ruj},
        json={"jenis": "RUJUKAN", "isi_teks": isi_raw, "hash": dig, "keputusan": "SETUJU"},
    )
    assert r_ruj.status_code == 201
    ruj_id = uuid.UUID(r_ruj.json()["rujukan"]["id"])
    with engine.begin() as conn:
        conn.execute(
            update(pengiriman)
            .where(pengiriman.c.rujukan_id == ruj_id, pengiriman.c.jenis == "RUJUKAN_BARU")
            .values(status="TERKIRIM")
        )
    assert (
        client.post(f"/v1/persetujuan/{kunci_ruj}/tarik", headers=auth_headers(tok)).status_code
        == 200
    )

    with engine.begin() as conn:
        row_pes_batal = conn.execute(
            select(pengiriman.c.id).where(
                pengiriman.c.pesanan_id == uuid.UUID(target_batal_id),
                pengiriman.c.jenis == "PESANAN_BATAL",
            )
        ).scalar_one()
        row_ruj_tarik = conn.execute(
            select(pengiriman.c.id).where(
                pengiriman.c.rujukan_id == ruj_id,
                pengiriman.c.jenis == "RUJUKAN_DITARIK",
            )
        ).scalar_one()
        conn.execute(
            update(pengiriman)
            .where(
                pengiriman.c.id.notin_([row_item_batal, row_pes_batal, row_ruj_tarik]),
                pengiriman.c.status == "ANTRE",
            )
            .values(status="DIABAIKAN")
        )

    tertangkap: dict[str, dict] = {}

    def _tangkap(req: httpx.Request) -> httpx.Response:
        body = json.loads(req.content.decode("utf-8"))
        tertangkap[body["jenis"]] = body
        return httpx.Response(200)

    secrets = {"PEDAGANG": "test-pedagang-secret", "TPG": "test-tpg-secret"}
    waktu = datetime.now(UTC) + timedelta(seconds=5)
    with engine.connect() as conn, httpx.Client(transport=httpx.MockTransport(_tangkap)) as hc:
        for _ in range(3):
            assert proses_satu_pengiriman(
                conn,
                base_url="http://testserver",
                hmac_secret="test-hmac-secret-deterministik-32-byte",
                webhook_secrets=secrets,
                http_client=hc,
                sekarang=waktu,
            )

    tautan_item_batal = tertangkap["ITEM_BATAL"].get("tautan")
    assert tautan_item_batal is not None
    token_path = tautan_item_batal.split("http://testserver", 1)[1]
    assert client.get(token_path, headers={"Accept": "application/json"}).status_code == 200
    assert "tautan" not in tertangkap["PESANAN_BATAL"]
    assert "tautan" not in tertangkap["RUJUKAN_DITARIK"]


def test_regresi_3_batal_penuh_bahan_dilarang_cabut_token_dan_abaikan_antre(
    client: TestClient, engine: Engine
) -> None:
    # Verifikasi temuan #3: batal penuh lewat /v1/bahan-dilarang mencabut token & abaikan antre.
    tok = buat_sesi_api(client)["token"]
    rencana = buat_rencana_api(client, tok)
    snap = buat_snapshot_api(client, tok, rencana["id"])
    assert setujui_pesanan_api(client, tok, snap)[1].status_code == 201

    pes_list = client.get("/v1/pesanan", headers=auth_headers(tok)).json()["pesanan"]
    pes_target = min(pes_list, key=lambda p: len(p["item"]))
    bahan_semua = sorted({it["bahan"] for it in pes_target["item"]})
    mitra_token = pes_target["tautan_simulasi"].rsplit("/m/", 1)[1]

    r_ban = client.post(
        "/v1/bahan-dilarang",
        headers=auth_headers(tok),
        json={"bahan": bahan_semua},
    )
    assert r_ban.status_code == 200, r_ban.text

    pid = uuid.UUID(pes_target["id"])
    with engine.connect() as conn:
        st_pes = conn.execute(select(pesanan.c.status).where(pesanan.c.id == pid)).scalar_one()
        dicabut = conn.execute(
            select(token_mitra.c.dicabut_at).where(token_mitra.c.pesanan_id == pid)
        ).scalar_one()
        st_kirim_awal = conn.execute(
            select(pengiriman.c.status).where(
                pengiriman.c.pesanan_id == pid, pengiriman.c.jenis == "PESANAN_BARU"
            )
        ).scalar_one()
    assert st_pes == "DIBATALKAN"
    assert dicabut is not None
    assert st_kirim_awal == "DIABAIKAN"
    assert (
        client.get(f"/m/{mitra_token}", headers={"Accept": "application/json"}).status_code == 410
    )


def test_regresi_4_batas_int4_asisten_dan_mitra_422(client: TestClient) -> None:
    # Verifikasi temuan #4: nilai melebihi batas wajib dijawab 422, bukan 500 PG overflow.
    tok = buat_sesi_api(client)["token"]
    induk = buat_rencana_api(client, tok)
    for nilai in (0, 400_000_000):
        r_ang = client.post(
            "/v1/asisten/tafsir",
            headers=auth_headers(tok),
            json={
                "rencana_id": induk["id"],
                "triase_berlaku_sampai": waktu_iso_utc(60 * 24),
                "perubahan": [{"jenis": "UBAH_ANGGARAN", "nilai": nilai}],
            },
        )
        assert r_ang.status_code == 422, r_ang.text
        assert r_ang.json()["kode"] == "ISI_TIDAK_SAH"

    sah, ditolak = validasi_perubahan(
        [{"jenis": "UBAH_ANGGARAN", "nilai": 400_000_000}],
        "anggaran 400000000",
        ["telur_ayam"],
    )
    assert sah == []
    assert len(ditolak) == 1

    snap = buat_snapshot_api(client, tok, induk["id"])
    assert setujui_pesanan_api(client, tok, snap)[1].status_code == 201
    pes = client.get("/v1/pesanan", headers=auth_headers(tok)).json()["pesanan"][0]
    mitra_token = pes["tautan_simulasi"].rsplit("/m/", 1)[1]
    item_id = pes["item"][0]["id"]

    r_harga_json = client.post(
        f"/m/{mitra_token}/aksi",
        headers={"Accept": "application/json"},
        json={
            "aksi": "HARGA_NAIK",
            "item_id": item_id,
            "harga_baru_rp": 3_000_000_000,
            "versi": pes["versi"],
        },
    )
    assert r_harga_json.status_code == 422, r_harga_json.text
    assert r_harga_json.json()["kode"] == "ISI_TIDAK_SAH"

    r_harga_form = client.post(
        f"/m/{mitra_token}/aksi",
        data={
            "aksi": "HARGA_NAIK",
            "item_id": str(item_id),
            "harga_baru_rp": "3000000000",
            "versi": str(pes["versi"]),
        },
    )
    assert r_harga_form.status_code == 422, r_harga_form.text

    r_versi = client.post(
        f"/m/{mitra_token}/aksi",
        headers={"Accept": "application/json"},
        json={"aksi": "SIAP", "versi": 3_000_000_000},
    )
    assert r_versi.status_code == 422, r_versi.text

    r_item = client.post(
        f"/m/{mitra_token}/aksi",
        headers={"Accept": "application/json"},
        json={"aksi": "HABIS", "item_id": 9_999_999_999_999_999_999, "versi": pes["versi"]},
    )
    assert r_item.status_code == 422, r_item.text


def test_regresi_6_diambil_hanya_laporkan_disanggupi(client: TestClient, engine: Engine) -> None:
    # Verifikasi temuan #6: item HABIS/HARGA_NAIK/DIBATALKAN tidak masuk item_sudah_diambil.
    tok = buat_sesi_api(client)["token"]
    rencana = buat_rencana_api(client, tok)
    snap = buat_snapshot_api(client, tok, rencana["id"])
    assert setujui_pesanan_api(client, tok, snap)[1].status_code == 201
    pes_list = client.get("/v1/pesanan", headers=auth_headers(tok)).json()["pesanan"]
    pes = next(p for p in pes_list if len(p["item"]) >= 2)
    it_sanggup, it_habis = pes["item"][0], pes["item"][1]
    pid = uuid.UUID(pes["id"])

    with engine.begin() as conn:
        conn.execute(update(pesanan).where(pesanan.c.id == pid).values(status="DIAMBIL"))
        conn.execute(
            update(pesanan_item)
            .where(pesanan_item.c.id == it_sanggup["id"])
            .values(status="DISANGGUPI", harga_akhir_rp=1000)
        )
        conn.execute(
            update(pesanan_item)
            .where(pesanan_item.c.id == it_habis["id"])
            .values(status="HABIS", harga_akhir_rp=None)
        )

    r_ban = client.post(
        "/v1/bahan-dilarang",
        headers=auth_headers(tok),
        json={"bahan": [it_sanggup["bahan"], it_habis["bahan"]]},
    )
    assert r_ban.status_code == 200, r_ban.text
    ids_dilaporkan = {it["item_id"] for it in r_ban.json()["item_sudah_diambil"]}
    assert it_sanggup["id"] in ids_dilaporkan
    assert it_habis["id"] not in ids_dilaporkan


def test_regresi_7_harga_naik_wajib_lebih_tinggi(client: TestClient) -> None:
    # Verifikasi temuan #7: HARGA_NAIK dengan harga_baru_rp <= harga_disetujui_rp wajib 422.
    tok = buat_sesi_api(client)["token"]
    rencana = buat_rencana_api(client, tok)
    snap = buat_snapshot_api(client, tok, rencana["id"])
    assert setujui_pesanan_api(client, tok, snap)[1].status_code == 201
    pes = client.get("/v1/pesanan", headers=auth_headers(tok)).json()["pesanan"][0]
    mitra_token = pes["tautan_simulasi"].rsplit("/m/", 1)[1]
    item0 = pes["item"][0]
    harga_setuju = int(
        next(
            it["harga_rp"]
            for bh in rencana["belanja"]
            for it in bh["item"]
            if it["bahan"] == item0["bahan"]
        )
    )

    for harga_salah in (harga_setuju, max(1, harga_setuju - 500)):
        resp = client.post(
            f"/m/{mitra_token}/aksi",
            headers={"Accept": "application/json"},
            json={
                "aksi": "HARGA_NAIK",
                "item_id": item0["id"],
                "harga_baru_rp": harga_salah,
                "versi": pes["versi"],
            },
        )
        assert resp.status_code == 422, resp.text
        assert resp.json()["kode"] == "ISI_TIDAK_SAH"
        assert "lebih tinggi" in resp.json()["pesan"].lower()
