"""Uji /sehat, /v1/sesi, /v1/paket, ATURAN_DITARIK, T-08, 413, sensor log, dan 429."""

from __future__ import annotations

import logging
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import insert, select, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import OperationalError

from db.mesin import atur_mesin_untuk_uji
from db.tabel import audit, sesi, versi_data
from keamanan import hash_sha256_teks
from tests.bantu import (
    auth_headers,
    buat_rencana_api,
    buat_sesi_api,
    payload_rencana_dasar,
    waktu_iso_utc,
)


def test_sehat_ok_dan_503_saat_db_gagal(client: TestClient, engine: Engine) -> None:
    r = client.get("/sehat")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}
    assert r.headers.get("x-content-type-options") == "nosniff"
    assert r.headers.get("x-request-id", "").startswith("req_")

    class _MesinRusak:
        def connect(self):
            raise OperationalError("SELECT 1", {}, Exception("DB mati simulasi"))

    try:
        atur_mesin_untuk_uji(_MesinRusak())  # type: ignore[arg-type]
        r_gagal = client.get("/sehat")
        assert r_gagal.status_code == 503
        assert r_gagal.json()["kode"] == "LAYANAN_TIDAK_TERSEDIA"
    finally:
        atur_mesin_untuk_uji(engine)


def test_sesi_simpan_hash_dan_delete_cascade_audit_null(client: TestClient, engine: Engine) -> None:
    s = buat_sesi_api(client, mode="DEMO", versi_izin_data="2026-12-01")
    tok = s["token"]
    tok_hash = hash_sha256_teks(tok)

    with engine.connect() as conn:
        baris = conn.execute(select(sesi).where(sesi.c.token_hash == tok_hash)).mappings().one()
        sesi_id = baris["id"]
        assert baris["mode"] == "DEMO"
        assert baris["token_hash"] != tok
        selisih = baris["kedaluwarsa_at"] - baris["dibuat_at"]
        assert timedelta(hours=23, minutes=50) <= selisih <= timedelta(hours=24, minutes=10)

    rencana = buat_rencana_api(client, tok)
    assert client.get(f"/v1/rencana/{rencana['id']}", headers=auth_headers(tok)).status_code == 200

    with engine.connect() as conn:
        audit_sebelum = (
            conn.execute(select(audit.c.id).where(audit.c.sesi_id == sesi_id)).scalars().all()
        )
        assert len(audit_sebelum) >= 1

    # Hapus sesi
    r_del = client.delete("/v1/sesi", headers=auth_headers(tok))
    assert r_del.status_code == 204
    assert client.get(f"/v1/rencana/{rencana['id']}", headers=auth_headers(tok)).status_code == 401

    with engine.connect() as conn:
        assert conn.execute(select(sesi).where(sesi.c.id == sesi_id)).first() is None
        jml_r = conn.execute(
            text("SELECT count(*) FROM rencana WHERE sesi_id = :sid"), {"sid": sesi_id}
        ).scalar_one()
        assert jml_r == 0
        baris_audit = (
            conn.execute(select(audit).where(audit.c.id.in_(audit_sebelum))).mappings().all()
        )
        assert len(baris_audit) == len(audit_sebelum)
        assert all(a["sesi_id"] is None for a in baris_audit)


def test_paket_daftar_dan_etag_sha256(client: TestClient) -> None:
    r_list = client.get("/v1/paket")
    assert r_list.status_code == 200
    daftar = r_list.json()["paket"]
    jenis_map = {item["jenis"]: item for item in daftar}
    assert set(jenis_map.keys()) == {"KATALOG", "HARGA", "RESEP", "ATURAN_KLINIS"}

    for jenis, meta in jenis_map.items():
        r_isi = client.get(f"/v1/paket/{jenis}/{meta['versi']}")
        assert r_isi.status_code == 200
        sha_aktual = hash_sha256_teks(r_isi.text)
        assert sha_aktual == meta["sha256"]
        assert r_isi.headers["etag"] == f'"{meta["sha256"]}"'

    r_404 = client.get("/v1/paket/ATURAN_KLINIS/tidak-ada")
    assert r_404.status_code == 404
    assert r_404.json()["kode"] == "TIDAK_ADA"


def test_aturan_ditarik_dan_menu_tidak_diizinkan(client: TestClient, engine: Engine) -> None:
    tok = buat_sesi_api(client)["token"]
    versi_uji = f"tarik-{uuid.uuid4().hex[:8]}"
    with engine.begin() as conn:
        conn.execute(
            insert(versi_data).values(
                jenis="ATURAN_KLINIS",
                versi=versi_uji,
                sumber="uji",
                isi="{}",
                sha256=hash_sha256_teks("{}"),
                untuk_demo=True,
                aktif=False,
                ditarik_pada=datetime.now(UTC),
            )
        )
    try:
        r_tarik = client.post(
            "/v1/rencana",
            headers=auth_headers(tok),
            json=payload_rencana_dasar(versi_aturan=versi_uji),
        )
        assert r_tarik.status_code == 422
        assert r_tarik.json()["kode"] == "ATURAN_DITARIK"

        r_asing = client.post(
            "/v1/rencana",
            headers=auth_headers(tok),
            json=payload_rencana_dasar(versi_aturan="tidak-dikenal-999"),
        )
        assert r_asing.status_code == 422
        assert r_asing.json()["kode"] == "ATURAN_DITARIK"

        r_no_izin = client.post(
            "/v1/rencana",
            headers=auth_headers(tok),
            json=payload_rencana_dasar(menu_diizinkan=False),
        )
        assert r_no_izin.status_code == 422
        assert r_no_izin.json()["kode"] == "MENU_TIDAK_DIIZINKAN"

        r_basi = client.post(
            "/v1/rencana",
            headers=auth_headers(tok),
            json=payload_rencana_dasar(triase_berlaku_sampai=waktu_iso_utc(-5)),
        )
        assert r_basi.status_code == 422
        assert r_basi.json()["kode"] == "MENU_TIDAK_DIIZINKAN"
    finally:
        with engine.begin() as conn:
            conn.execute(
                text("DELETE FROM versi_data WHERE jenis = 'ATURAN_KLINIS' AND versi = :v"),
                {"v": versi_uji},
            )


def test_t08_validasi_422_buang_input_mentah_dan_log_aman(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    rahasia_anak = "NAMA_ANAK_RAHASIA_XYZ987"
    caplog.set_level(logging.INFO, logger="nourbie.api")
    r = client.post(
        "/v1/sesi",
        json={
            "mode": rahasia_anak,
            "versi_izin_data": "2026-12-01",
            "izin_data_pada": waktu_iso_utc(0),
            "kolom_liar": rahasia_anak,
        },
    )
    assert r.status_code == 422
    badan = r.json()
    assert badan["kode"] == "ISI_TIDAK_SAH"
    assert rahasia_anak not in r.text
    for entri in badan["rincian"]["kolom"]:
        assert "input" not in entri
    assert rahasia_anak not in caplog.text


def test_batas_ukuran_body_32kb_dan_sensor_token_mitra(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    token_rahasia = "TOKEN_MITRA_RAHASIA_ABC123"
    # Alembic fileConfig() menonaktifkan logger yang sudah ada (disable_existing_loggers=True).
    api_logger = logging.getLogger("nourbie.api")
    api_logger.disabled = False
    caplog.set_level(logging.INFO, logger="nourbie.api")
    r_mitra = client.get(f"/m/{token_rahasia}")
    assert r_mitra.status_code == 410
    assert token_rahasia not in caplog.text
    assert "/m/[disensor]" in caplog.text

    payload_besar = b'{"x":"' + (b"a" * 33000) + b'"}'
    r_413 = client.post(
        "/v1/sesi",
        content=payload_besar,
        headers={"Content-Type": "application/json"},
    )
    assert r_413.status_code == 413
    assert r_413.json()["kode"] == "ISI_TIDAK_SAH"
    assert r_413.headers.get("x-content-type-options") == "nosniff"
    assert r_413.headers.get("x-request-id", "").startswith("req_")


def test_batas_laju_429_dan_retry_after(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    from konfigurasi import reset_pengaturan

    monkeypatch.setenv("RATE_LIMIT_RENCANA_PER_MIN", "2")
    reset_pengaturan()

    tok = buat_sesi_api(client)["token"]
    payload = payload_rencana_dasar()
    assert client.post("/v1/rencana", headers=auth_headers(tok), json=payload).status_code == 200
    assert client.post("/v1/rencana", headers=auth_headers(tok), json=payload).status_code == 200
    r_429 = client.post("/v1/rencana", headers=auth_headers(tok), json=payload)
    assert r_429.status_code == 429
    assert r_429.json()["kode"] == "TERLALU_SERING"
    assert int(r_429.headers["retry-after"]) >= 1
