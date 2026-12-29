"""Endpoint POST /v1/persetujuan dan POST /v1/persetujuan/{kunci}/tarik."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Header
from sqlalchemy import insert, select, update
from sqlalchemy.engine import Connection
from sqlalchemy.exc import SQLAlchemyError

from db.mesin import ambil_koneksi
from db.tabel import persetujuan, snapshot
from galat import GalatApi, petakan_galat_db
from keamanan import ambil_sesi
from konfigurasi import ambil_pengaturan
from rute.hitl_bantu import (
    ada_pesanan_hidup,
    buat_snapshot_rujukan_valid,
    catat_audit,
    pastikan_utc,
    verifikasi_harga_dan_stok,
)
from rute.persetujuan_bantu import (
    buat_pesanan_dari_snapshot,
    buat_rujukan_dari_snapshot,
    cek_idempotensi_dan_tarik,
    kunci_sesi,
)
from rute.tarik_bantu import jalankan_tarik
from skema.galat import respons_galat
from skema.hitl import PersetujuanPesananReq, PersetujuanReq, PersetujuanRes, TarikRes

router = APIRouter(prefix="/v1", tags=["hitl"])


class _SinyalSnapshotGugur(Exception):
    """Sinyal internal agar tx1 di-rollback sebelum tx2 menandai snapshot GUGUR."""


@router.post(
    "/persetujuan",
    response_model=PersetujuanRes,
    response_model_exclude_unset=True,
    status_code=201,
    responses=respons_galat(401, 404, 409, 410, 422),
)
def catat_persetujuan(
    req: PersetujuanReq,
    idempotency_key: UUID = Header(..., alias="Idempotency-Key"),  # noqa: B008
    sesi_aktif: dict[str, Any] = Depends(ambil_sesi),  # noqa: B008
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> dict[str, Any]:
    """Catat persetujuan pesanan atau rujukan dengan urutan pemeriksaan 5 langkah."""
    cfg = ambil_pengaturan()
    sekarang = datetime.now(UTC)
    if conn.in_transaction():
        conn.rollback()

    gugur_id: UUID | None = None
    gugur_rincian: dict[str, Any] = {}
    try:
        with conn.begin():
            sesi_row = kunci_sesi(conn, sesi_aktif["id"])
            replay = cek_idempotensi_dan_tarik(
                conn,
                sesi_row=sesi_row,
                kunci_idempotensi=idempotency_key,
                req=req,
                base_url=cfg.base_url,
                hmac_secret=cfg.hmac_secret,
            )
            if replay is not None:
                return replay

            if isinstance(req, PersetujuanPesananReq):
                snap = (
                    conn.execute(
                        select(snapshot)
                        .where(
                            snapshot.c.id == req.snapshot_id, snapshot.c.sesi_id == sesi_row["id"]
                        )
                        .with_for_update()
                    )
                    .mappings()
                    .first()
                )
                if snap is None:
                    raise GalatApi(404, "TIDAK_ADA", "Salinan beku tidak ditemukan.")
                if snap["jenis"] != "PESANAN":
                    raise GalatApi(422, "ISI_TIDAK_SAH", "Salinan beku bukan jenis pesanan.")
                if str(snap["hash"]) != req.hash:
                    raise GalatApi(409, "HASH_BERBEDA", "Isi yang disetujui berbeda.")
                if snap["status"] == "GUGUR":
                    raise GalatApi(
                        409, "SNAPSHOT_GUGUR", "Harga berubah. Periksa lagi sebelum memesan."
                    )
                if snap["status"] in ("DISETUJUI", "DITOLAK"):
                    raise GalatApi(409, "SNAPSHOT_TIDAK_MENUNGGU", "Salinan sudah diputuskan.")
                if (
                    snap["status"] == "KEDALUWARSA"
                    or pastikan_utc(snap["kedaluwarsa_at"]) <= sekarang
                ):
                    raise GalatApi(410, "KEDALUWARSA", "Salinan sudah kedaluwarsa.")

                isi_snap = json.loads(str(snap["isi_teks"]))
                if req.keputusan == "SETUJU":
                    if ada_pesanan_hidup(conn, sesi_row["id"]):
                        raise GalatApi(409, "PESANAN_MASIH_BERJALAN", "Masih ada pesanan berjalan.")
                    ok, selisih_rp, alasan = verifikasi_harga_dan_stok(
                        conn, isi_snap, sesi_row.get("bahan_dilarang"), sekarang
                    )
                    if not ok:
                        gugur_id = snap["id"]
                        gugur_rincian = {"selisih_rp": selisih_rp, "alasan": alasan}
                        raise _SinyalSnapshotGugur()

                pers_id = conn.execute(
                    insert(persetujuan)
                    .values(
                        snapshot_id=snap["id"],
                        hash=req.hash,
                        keputusan=req.keputusan,
                        kunci_idempotensi=idempotency_key,
                    )
                    .returning(persetujuan.c.id)
                ).scalar_one()
                if req.keputusan == "TOLAK":
                    catat_audit(
                        conn,
                        sesi_id=sesi_row["id"],
                        pelaku="PENGASUH",
                        kejadian="TOLAK_PESANAN",
                        objek="SNAPSHOT",
                        objek_id=str(snap["id"]),
                    )
                    return {"keputusan": "TOLAK", "pesanan": []}
                daftar_pesanan = buat_pesanan_dari_snapshot(
                    conn,
                    sesi_row=sesi_row,
                    persetujuan_id=pers_id,
                    isi_snap=isi_snap,
                    sekarang=sekarang,
                    hmac_secret=cfg.hmac_secret,
                    zona_waktu=cfg.zona_waktu,
                )
                return {"keputusan": "SETUJU", "pesanan": daftar_pesanan}

            data_rujukan, berlaku_sampai = buat_snapshot_rujukan_valid(
                req.isi_teks, req.hash, sekarang
            )
            snap_id = conn.execute(
                insert(snapshot)
                .values(
                    sesi_id=sesi_row["id"],
                    jenis="RUJUKAN",
                    rencana_id=None,
                    isi_teks=req.isi_teks,
                    hash=req.hash,
                    status="MENUNGGU",
                    kedaluwarsa_at=berlaku_sampai,
                )
                .returning(snapshot.c.id)
            ).scalar_one()
            pers_id = conn.execute(
                insert(persetujuan)
                .values(
                    snapshot_id=snap_id,
                    hash=req.hash,
                    keputusan=req.keputusan,
                    kunci_idempotensi=idempotency_key,
                )
                .returning(persetujuan.c.id)
            ).scalar_one()
            if req.keputusan == "TOLAK":
                catat_audit(
                    conn,
                    sesi_id=sesi_row["id"],
                    pelaku="PENGASUH",
                    kejadian="TOLAK_RUJUKAN",
                    objek="SNAPSHOT",
                    objek_id=str(snap_id),
                )
                return {"keputusan": "TOLAK"}
            hasil_rujukan = buat_rujukan_dari_snapshot(
                conn,
                sesi_row=sesi_row,
                persetujuan_id=pers_id,
                data_rujukan=data_rujukan,
                sekarang=sekarang,
                base_url=cfg.base_url,
                hmac_secret=cfg.hmac_secret,
            )
            return {"keputusan": "SETUJU", "rujukan": hasil_rujukan}

    except _SinyalSnapshotGugur:
        with conn.begin():
            conn.execute(
                update(snapshot)
                .where(snapshot.c.id == gugur_id, snapshot.c.status == "MENUNGGU")
                .values(status="GUGUR")
            )
        raise GalatApi(
            409,
            "SNAPSHOT_GUGUR",
            "Harga berubah. Periksa lagi sebelum memesan.",
            rincian=gugur_rincian,
        ) from None
    except SQLAlchemyError as exc:
        dipetakan = petakan_galat_db(exc)
        if dipetakan is not None:
            raise dipetakan from None
        raise


@router.post(
    "/persetujuan/{kunci_idempotensi}/tarik",
    response_model=TarikRes,
    responses=respons_galat(401, 404),
)
def tarik_persetujuan(
    kunci_idempotensi: UUID,
    sesi_aktif: dict[str, Any] = Depends(ambil_sesi),  # noqa: B008
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> dict[str, Any]:
    """Tarik rujukan atau pesanan berdasarkan kunci idempotensi."""
    sekarang = datetime.now(UTC)
    if conn.in_transaction():
        conn.rollback()
    with conn.begin():
        sesi_row = kunci_sesi(conn, sesi_aktif["id"])
        return jalankan_tarik(
            conn,
            sesi_id=sesi_row["id"],
            kunci_idempotensi=kunci_idempotensi,
            sekarang=sekarang,
        )
