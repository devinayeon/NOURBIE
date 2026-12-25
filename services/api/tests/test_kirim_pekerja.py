"""Uji pekerja antrean webhook (retry, sewa, MATI, DIABAIKAN) dan penyapu kedaluwarsa."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import httpx
from fastapi.testclient import TestClient
from sqlalchemy import insert, select, text, update
from sqlalchemy.engine import Engine

from db.tabel import pedagang, pengiriman, persetujuan, pesanan, rujukan, sesi, snapshot
from keamanan import hash_sha256_teks
from kirim.pekerja import (
    JEDA_COBA_ULANG_DETIK,
    proses_satu_pengiriman,
    sapu_kedaluwarsa_sekali,
    tentukan_status_pesanan,
)
from tests.bantu import auth_headers, buat_sesi_api, payload_rujukan_mentah


def test_proses_satu_pengiriman_retry_mati_sewa_dan_rujukan_gagal(
    client: TestClient, engine: Engine
) -> None:
    tok = buat_sesi_api(client)["token"]
    isi_raw, dig = payload_rujukan_mentah()
    r_ruj = client.post(
        "/v1/persetujuan",
        headers={**auth_headers(tok), "Idempotency-Key": str(uuid.uuid4())},
        json={"jenis": "RUJUKAN", "isi_teks": isi_raw, "hash": dig, "keputusan": "SETUJU"},
    )
    assert r_ruj.status_code == 201
    ruj_id = uuid.UUID(r_ruj.json()["rujukan"]["id"])

    with engine.begin() as conn:
        kirim_id = conn.execute(
            select(pengiriman.c.id).where(pengiriman.c.rujukan_id == ruj_id)
        ).scalar_one()
        conn.execute(
            update(pengiriman)
            .where(pengiriman.c.id != kirim_id, pengiriman.c.status == "ANTRE")
            .values(status="DIABAIKAN")
        )
        conn.execute(
            update(pengiriman)
            .where(pengiriman.c.id == kirim_id)
            .values(status="MENGIRIM", sewa_sampai=datetime(2026, 12, 24, 2, 0, tzinfo=UTC))
        )

    base_waktu = datetime(2026, 12, 24, 3, 0, tzinfo=UTC)
    transport_500 = httpx.MockTransport(lambda req: httpx.Response(500))
    secrets = {"TPG": "test-tpg-secret", "PEDAGANG": "test-pedagang-secret"}

    with engine.connect() as conn, httpx.Client(transport=transport_500) as hc:
        waktu_skrg = base_waktu
        for idx, jeda in enumerate(JEDA_COBA_ULANG_DETIK):
            assert proses_satu_pengiriman(
                conn,
                base_url="http://testserver",
                hmac_secret="test-hmac",
                webhook_secrets=secrets,
                http_client=hc,
                sekarang=waktu_skrg,
            )
            row = (
                conn.execute(select(pengiriman).where(pengiriman.c.id == kirim_id)).mappings().one()
            )
            assert row["status"] == "ANTRE"
            assert int(row["percobaan"]) == idx + 1
            assert row["coba_lagi_at"] == waktu_skrg + timedelta(seconds=jeda)
            assert "tautan" not in (row["payload"] or {})
            waktu_skrg = waktu_skrg + timedelta(seconds=jeda)

        assert proses_satu_pengiriman(
            conn,
            base_url="http://testserver",
            hmac_secret="test-hmac",
            webhook_secrets=secrets,
            http_client=hc,
            sekarang=waktu_skrg,
        )
        row_mati = (
            conn.execute(select(pengiriman).where(pengiriman.c.id == kirim_id)).mappings().one()
        )
        st_ruj = conn.execute(select(rujukan.c.status).where(rujukan.c.id == ruj_id)).scalar_one()
        assert row_mati["status"] == "MATI"
        assert st_ruj == "GAGAL_KIRIM"


def test_proses_pengiriman_http400_mati_dan_ditarik_diabaikan(
    client: TestClient, engine: Engine
) -> None:
    tok = buat_sesi_api(client)["token"]
    isi_raw, dig = payload_rujukan_mentah()
    r1 = client.post(
        "/v1/persetujuan",
        headers={**auth_headers(tok), "Idempotency-Key": str(uuid.uuid4())},
        json={"jenis": "RUJUKAN", "isi_teks": isi_raw, "hash": dig, "keputusan": "SETUJU"},
    )
    assert r1.status_code == 201
    ruj_id1 = uuid.UUID(r1.json()["rujukan"]["id"])

    isi_raw2, dig2 = payload_rujukan_mentah(panggilan="DitarikCepat")
    r2 = client.post(
        "/v1/persetujuan",
        headers={**auth_headers(tok), "Idempotency-Key": str(uuid.uuid4())},
        json={"jenis": "RUJUKAN", "isi_teks": isi_raw2, "hash": dig2, "keputusan": "SETUJU"},
    )
    assert r2.status_code == 201
    ruj_id2 = uuid.UUID(r2.json()["rujukan"]["id"])

    with engine.begin() as conn:
        k1 = conn.execute(
            select(pengiriman.c.id).where(pengiriman.c.rujukan_id == ruj_id1)
        ).scalar_one()
        k2 = conn.execute(
            select(pengiriman.c.id).where(pengiriman.c.rujukan_id == ruj_id2)
        ).scalar_one()
        conn.execute(
            update(pengiriman)
            .where(pengiriman.c.id.notin_([k1, k2]), pengiriman.c.status == "ANTRE")
            .values(status="DIABAIKAN")
        )
        conn.execute(update(rujukan).where(rujukan.c.id == ruj_id2).values(status="DITARIK"))

    waktu = datetime.now(UTC) + timedelta(seconds=5)
    transport_400 = httpx.MockTransport(lambda req: httpx.Response(400))
    secrets = {"TPG": "test-tpg-secret", "PEDAGANG": "test-pedagang-secret"}
    with engine.connect() as conn, httpx.Client(transport=transport_400) as hc:
        assert proses_satu_pengiriman(
            conn,
            base_url="http://testserver",
            hmac_secret="test-hmac",
            webhook_secrets=secrets,
            http_client=hc,
            sekarang=waktu,
        )
        assert proses_satu_pengiriman(
            conn,
            base_url="http://testserver",
            hmac_secret="test-hmac",
            webhook_secrets=secrets,
            http_client=hc,
            sekarang=waktu,
        )
        st1 = conn.execute(select(pengiriman.c.status).where(pengiriman.c.id == k1)).scalar_one()
        st2 = conn.execute(select(pengiriman.c.status).where(pengiriman.c.id == k2)).scalar_one()
        assert st1 == "MATI"
        assert st2 == "DIABAIKAN"


def test_sapu_kedaluwarsa_prioritas_status_dan_batas_wib(engine: Engine) -> None:
    assert tentukan_status_pesanan(["DISANGGUPI", "HABIS"]) == "DISANGGUPI"
    assert tentukan_status_pesanan(["HABIS", "TIDAK_DIJAWAB"]) == "DITOLAK"
    assert tentukan_status_pesanan(["TIDAK_DIJAWAB"]) == "HANGUS"
    assert tentukan_status_pesanan(["DIBATALKAN"]) == "DIBATALKAN"

    dasar_masa_depan = (datetime.now(UTC) + timedelta(days=2)).replace(
        hour=16, minute=30, second=0, microsecond=0
    )
    waktu_1630 = dasar_masa_depan  # 23:30 WIB (tanggal WIB masih hari sama)
    waktu_1730 = dasar_masa_depan + timedelta(hours=1)  # 00:30 WIB (hari berikutnya)
    tgl_wib = waktu_1630.astimezone(ZoneInfo("Asia/Jakarta")).date()

    with engine.begin() as conn:
        ped_id = conn.execute(select(pedagang.c.id).limit(1)).scalar_one()
        sid_hidup = conn.execute(
            insert(sesi)
            .values(
                token_hash=hash_sha256_teks(str(uuid.uuid4())),
                mode="DEMO",
                versi_izin_data="v1",
                izin_data_pada=waktu_1630,
                kedaluwarsa_at=waktu_1630 + timedelta(days=5),
            )
            .returning(sesi.c.id)
        ).scalar_one()
        sid_basi = conn.execute(
            insert(sesi)
            .values(
                token_hash=hash_sha256_teks(str(uuid.uuid4())),
                mode="DEMO",
                versi_izin_data="v1",
                izin_data_pada=waktu_1630,
                kedaluwarsa_at=waktu_1630 - timedelta(minutes=1),
            )
            .returning(sesi.c.id)
        ).scalar_one()
        snap_exp = conn.execute(
            insert(snapshot)
            .values(
                sesi_id=sid_hidup,
                jenis="RUJUKAN",
                isi_teks="{}",
                hash=hash_sha256_teks("{}"),
                kedaluwarsa_at=waktu_1630 - timedelta(minutes=1),
            )
            .returning(snapshot.c.id)
        ).scalar_one()
        rid = conn.execute(
            text(
                "INSERT INTO rencana (sesi_id, kelompok_usia, minum_asi, menu_diizinkan, "
                "triase_berlaku_sampai, anggaran_harian_rp, kas_per_belanja_rp, kendala, "
                "status_kelayakan, hasil, total_rp, versi_harga, versi_aturan, kedaluwarsa_at) "
                "VALUES (:s, '9-11', true, true, :t, 20000, 100000, '{}'::jsonb, "
                "'SEBAGIAN', '{}'::jsonb, 10000, 1, 'klinis-1.0.0', :t) RETURNING id"
            ),
            {"s": sid_hidup, "t": waktu_1630 + timedelta(days=2)},
        ).scalar_one()
        sn_p = conn.execute(
            insert(snapshot)
            .values(
                sesi_id=sid_hidup,
                jenis="PESANAN",
                rencana_id=rid,
                isi_teks="{}",
                hash=hash_sha256_teks("{}"),
                kedaluwarsa_at=waktu_1630 + timedelta(hours=1),
            )
            .returning(snapshot.c.id)
        ).scalar_one()
        pers_p = conn.execute(
            insert(persetujuan)
            .values(
                snapshot_id=sn_p,
                hash=hash_sha256_teks("{}"),
                keputusan="SETUJU",
                kunci_idempotensi=uuid.uuid4(),
            )
            .returning(persetujuan.c.id)
        ).scalar_one()
        pid = conn.execute(
            insert(pesanan)
            .values(
                kode=f"NB-{uuid.uuid4().hex[:4].upper()}",
                persetujuan_id=pers_p,
                pedagang_id=ped_id,
                tanggal_ambil=tgl_wib,
                cara_ambil="AMBIL_SENDIRI",
                cara_bayar="BAYAR_DI_WARUNG",
                status="SIAP",
                total_rp=10000,
                batas_jawab_at=waktu_1630 + timedelta(hours=1),
            )
            .returning(pesanan.c.id)
        ).scalar_one()

    with engine.connect() as conn:
        h1 = sapu_kedaluwarsa_sekali(conn, zona_waktu="Asia/Jakarta", sekarang=waktu_1630)
        assert h1["snapshot_kedaluwarsa"] >= 1
        assert h1["sesi_dihapus"] >= 1
        assert h1["pesanan_tidak_diambil"] == 0
        st_snap = conn.execute(
            select(snapshot.c.status).where(snapshot.c.id == snap_exp)
        ).scalar_one()
        assert st_snap == "KEDALUWARSA"
        assert conn.execute(select(sesi.c.id).where(sesi.c.id == sid_basi)).first() is None
        assert (
            conn.execute(select(pesanan.c.status).where(pesanan.c.id == pid)).scalar_one() == "SIAP"
        )

        h2 = sapu_kedaluwarsa_sekali(conn, zona_waktu="Asia/Jakarta", sekarang=waktu_1730)
        assert h2["pesanan_tidak_diambil"] >= 1
        st_pes = conn.execute(select(pesanan.c.status).where(pesanan.c.id == pid)).scalar_one()
        assert st_pes == "TIDAK_DIAMBIL"
