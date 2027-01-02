"""Uji kesiapan deploy Heroku dan integrasi frontend (URL DB, CORS, AI_MODE, portal mitra)."""

from __future__ import annotations

import threading
import uuid

import pytest
from fastapi.testclient import TestClient

import main as modul_main
from konfigurasi import Pengaturan, normalisasi_url_db, reset_pengaturan
from tests.bantu import (
    auth_headers,
    buat_rencana_api,
    buat_sesi_api,
    buat_snapshot_api,
    payload_rujukan_mentah,
    setujui_pesanan_api,
    waktu_iso_utc,
)


def test_normalisasi_url_database_heroku() -> None:
    assert (
        normalisasi_url_db("postgres://user:pass@ec2.compute-1.amazonaws.com:5432/db1")
        == "postgresql+psycopg://user:pass@ec2.compute-1.amazonaws.com:5432/db1"
    )
    assert (
        normalisasi_url_db("postgresql://user:pass@host:5432/db2")
        == "postgresql+psycopg://user:pass@host:5432/db2"
    )
    assert (
        normalisasi_url_db("postgresql+psycopg://user:pass@host:5432/db3")
        == "postgresql+psycopg://user:pass@host:5432/db3"
    )
    cfg = Pengaturan(
        _env_file=None,
        database_url="postgres://u:p@heroku.example.com:5432/nourbie",
    )
    assert cfg.database_url == "postgresql+psycopg://u:p@heroku.example.com:5432/nourbie"


def test_cors_preflight_dan_origin_eksplisit(
    engine: object, monkeypatch: pytest.MonkeyPatch
) -> None:
    del engine
    monkeypatch.setenv("CORS_ALLOW_ORIGINS", "https://nourbie-web.example.com")
    reset_pengaturan()
    with TestClient(modul_main.buat_aplikasi()) as tc:
        r_pre = tc.options(
            "/v1/sesi",
            headers={
                "Origin": "http://localhost:8081",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "authorization,content-type,idempotency-key",
            },
        )
        assert r_pre.status_code == 200
        assert r_pre.headers.get("access-control-allow-origin") == "http://localhost:8081"
        allowed = (r_pre.headers.get("access-control-allow-headers") or "").lower()
        assert "authorization" in allowed
        assert "idempotency-key" in allowed

        r_ok = tc.get("/sehat", headers={"Origin": "https://nourbie-web.example.com"})
        assert r_ok.status_code == 200
        assert r_ok.headers.get("access-control-allow-origin") == "https://nourbie-web.example.com"
        exposed = (r_ok.headers.get("access-control-expose-headers") or "").lower()
        assert "x-request-id" in exposed
        assert "etag" in exposed

        r_tolak = tc.get("/sehat", headers={"Origin": "https://asing.example.net"})
        assert r_tolak.status_code == 200
        assert "access-control-allow-origin" not in r_tolak.headers


def test_sakelar_ai_mode_palsu_dan_tidak_sah(
    engine: object, monkeypatch: pytest.MonkeyPatch
) -> None:
    del engine
    monkeypatch.setenv("AI_MODE", "palsu")
    monkeypatch.setenv("GEMINI_API_KEY", "")
    reset_pengaturan()
    with TestClient(modul_main.buat_aplikasi()) as tc:
        tok = buat_sesi_api(tc)["token"]
        rencana = buat_rencana_api(tc, tok)
        r_palsu = tc.post(
            "/v1/asisten/tafsir",
            headers=auth_headers(tok),
            json={
                "rencana_id": rencana["id"],
                "triase_berlaku_sampai": waktu_iso_utc(60 * 24),
                "teks": "tidak suka ikan",
            },
        )
        assert r_palsu.status_code == 200, r_palsu.text
        data = r_palsu.json()
        assert data["sumber_tafsir"] == "PALSU"
        assert any(p["jenis"] == "HINDARI_BAHAN_KELOMPOK" for p in data["dipahami"])

        monkeypatch.setenv("AI_MODE", "tidak_dikenal")
        reset_pengaturan()
        r_err = tc.post(
            "/v1/asisten/tafsir",
            headers=auth_headers(tok),
            json={
                "rencana_id": rencana["id"],
                "triase_berlaku_sampai": waktu_iso_utc(60 * 24),
                "teks": "tidak suka ikan",
            },
        )
        assert r_err.status_code == 503
        assert r_err.json()["kode"] == "AI_TIDAK_TERSEDIA"


def test_aset_statis_dan_desain_portal_mitra(client: TestClient) -> None:
    r_css = client.get("/static/mitra/mitra.css")
    assert r_css.status_code == 200
    assert "--mint: #e2f4e3" in r_css.text

    r_js = client.get("/static/mitra/mitra.js")
    assert r_js.status_code == 200

    r_svg = client.get("/static/mitra/assets/atap-warung.svg")
    assert r_svg.status_code == 200

    tok = buat_sesi_api(client, mode="DEMO")["token"]
    rencana = buat_rencana_api(client, tok)
    snap = buat_snapshot_api(client, tok, rencana["id"])
    assert setujui_pesanan_api(client, tok, snap)[1].status_code == 201
    pes = client.get("/v1/pesanan", headers=auth_headers(tok)).json()["pesanan"][0]
    mitra_tok = pes["tautan_simulasi"].rsplit("/m/", 1)[1]

    r_ped = client.get(f"/m/{mitra_tok}", headers={"Accept": "text/html"})
    assert r_ped.status_code == 200
    assert 'data-theme="merchant"' in r_ped.text
    assert "/static/mitra/mitra.css" in r_ped.text
    assert "/static/mitra/assets/atap-warung.svg" in r_ped.text
    assert 'id="confirm-dialog"' in r_ped.text

    isi_raw, dig = payload_rujukan_mentah(panggilan="RahasiaBudi")
    r_ruj = client.post(
        "/v1/persetujuan",
        headers={**auth_headers(tok), "Idempotency-Key": str(uuid.uuid4())},
        json={"jenis": "RUJUKAN", "isi_teks": isi_raw, "hash": dig, "keputusan": "SETUJU"},
    )
    tpg_tok = r_ruj.json()["rujukan"]["tautan_simulasi"].rsplit("/m/", 1)[1]
    r_tpg = client.get(f"/m/{tpg_tok}", headers={"Accept": "text/html"})
    assert r_tpg.status_code == 200
    assert 'data-theme="officer"' in r_tpg.text
    assert "/static/mitra/assets/surat-tertutup.svg" in r_tpg.text
    assert "RahasiaBudi" not in r_tpg.text


def test_lifespan_embedded_worker_nyala_dan_berhenti_bersih(
    engine: object, monkeypatch: pytest.MonkeyPatch
) -> None:
    del engine
    mulai_ev = threading.Event()
    berhenti_terlihat = threading.Event()

    def _pekerja_palsu(*, stop_event: threading.Event | None = None, **_kw: object) -> None:
        mulai_ev.set()
        if stop_event is not None:
            stop_event.wait(timeout=5.0)
            berhenti_terlihat.set()

    monkeypatch.setenv("ENABLE_EMBEDDED_WORKER", "true")
    monkeypatch.setattr(modul_main, "jalankan_pekerja", _pekerja_palsu)
    reset_pengaturan()

    with TestClient(modul_main.buat_aplikasi()) as tc:
        assert mulai_ev.wait(timeout=2.0)
        assert tc.get("/sehat").status_code == 200
    assert berhenti_terlihat.wait(timeout=2.0)
