"""Pemrosesan aksi TPG dan pedagang pada portal mitra (optimistic locking)."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from sqlalchemy import func, select, update
from sqlalchemy.engine import Connection

from db.tabel import persetujuan, pesanan, pesanan_item, rujukan, snapshot, token_mitra
from galat import GalatApi
from kirim.pekerja import tentukan_status_pesanan
from rute.hitl_bantu import catat_audit, pastikan_utc
from skema.hitl import AksiMitraReq

HEADER_MITRA = {
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}
_AKSI_TPG = frozenset({"BUKA", "TINDAK_LANJUTI", "SELESAI"})
_AKSI_PEDAGANG = frozenset({"SANGGUP", "HABIS", "HARGA_NAIK", "SIAP", "DIAMBIL"})


def proses_aksi_tpg(
    conn: Connection,
    tok_row: dict[str, Any],
    req: AksiMitraReq,
    sekarang: datetime,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Proses aksi BUKA (idempoten), TINDAK_LANJUTI, atau SELESAI untuk TPG."""
    if req.aksi not in _AKSI_TPG:
        raise GalatApi(
            422, "ISI_TIDAK_SAH", "Aksi tidak berlaku untuk petugas.", headers=HEADER_MITRA
        )
    rid = tok_row["rujukan_id"]
    ruj_row = conn.execute(select(rujukan).where(rujukan.c.id == rid)).mappings().one()
    status_awal = str(ruj_row["status"])
    if status_awal == "DITARIK":
        raise GalatApi(410, "KEDALUWARSA", "Rujukan sudah ditarik.", headers=HEADER_MITRA)

    isi_teks = ""
    isi_parsed: dict[str, Any] | None = None
    if req.aksi == "BUKA":
        if status_awal in ("DISETUJUI", "TERKIRIM", "GAGAL_KIRIM"):
            diubah = (
                conn.execute(
                    update(rujukan)
                    .where(rujukan.c.id == rid, rujukan.c.versi == req.versi)
                    .values(
                        status="DIBUKA",
                        dibuka_at=func.coalesce(rujukan.c.dibuka_at, sekarang),
                        versi=rujukan.c.versi + 1,
                    )
                    .returning(rujukan)
                )
                .mappings()
                .first()
            )
            if diubah is None:
                raise GalatApi(
                    409, "VERSI_BERUBAH", "Status rujukan berubah.", headers=HEADER_MITRA
                )
            ruj_row = diubah
            catat_audit(
                conn,
                sesi_id=ruj_row["sesi_id"],
                pelaku="TPG",
                kejadian="BUKA_RUJUKAN",
                objek="RUJUKAN",
                objek_id=str(rid),
            )
        elif status_awal not in ("DIBUKA", "DITINDAKLANJUTI"):
            raise GalatApi(
                409, "VERSI_BERUBAH", "Rujukan tidak dapat dibuka.", headers=HEADER_MITRA
            )

        snap_row = conn.execute(
            select(snapshot.c.isi_teks)
            .join(persetujuan, persetujuan.c.snapshot_id == snapshot.c.id)
            .where(persetujuan.c.id == ruj_row["persetujuan_id"])
        ).first()
        isi_teks = str(snap_row[0]) if snap_row is not None else ""
        if isi_teks:
            isi_parsed = json.loads(isi_teks)
    elif req.aksi == "TINDAK_LANJUTI":
        diubah = (
            conn.execute(
                update(rujukan)
                .where(
                    rujukan.c.id == rid, rujukan.c.versi == req.versi, rujukan.c.status == "DIBUKA"
                )
                .values(status="DITINDAKLANJUTI", versi=rujukan.c.versi + 1)
                .returning(rujukan)
            )
            .mappings()
            .first()
        )
        if diubah is None:
            raise GalatApi(409, "VERSI_BERUBAH", "Status rujukan berubah.", headers=HEADER_MITRA)
        ruj_row = diubah
        catat_audit(
            conn,
            sesi_id=ruj_row["sesi_id"],
            pelaku="TPG",
            kejadian="TINDAK_LANJUTI_RUJUKAN",
            objek="RUJUKAN",
            objek_id=str(rid),
        )
    else:
        diubah = (
            conn.execute(
                update(rujukan)
                .where(
                    rujukan.c.id == rid,
                    rujukan.c.versi == req.versi,
                    rujukan.c.status.in_(("DIBUKA", "DITINDAKLANJUTI")),
                )
                .values(status="SELESAI", versi=rujukan.c.versi + 1)
                .returning(rujukan)
            )
            .mappings()
            .first()
        )
        if diubah is None:
            raise GalatApi(409, "VERSI_BERUBAH", "Status rujukan berubah.", headers=HEADER_MITRA)
        ruj_row = diubah
        conn.execute(
            update(token_mitra).where(token_mitra.c.id == tok_row["id"]).values(dicabut_at=sekarang)
        )
        catat_audit(
            conn,
            sesi_id=ruj_row["sesi_id"],
            pelaku="TPG",
            kejadian="SELESAI_RUJUKAN",
            objek="RUJUKAN",
            objek_id=str(rid),
        )

    payload_json: dict[str, Any] = {
        "kode": str(ruj_row["kode"]),
        "status": str(ruj_row["status"]),
        "versi": int(ruj_row["versi"]),
        "dibuka_at": pastikan_utc(ruj_row["dibuka_at"]).isoformat()
        if ruj_row["dibuka_at"]
        else None,
    }
    if req.aksi == "BUKA":
        payload_json["isi_teks"] = isi_teks
        payload_json["isi"] = isi_parsed
    konteks = {
        "peran": "TPG",
        "kode": str(ruj_row["kode"]),
        "status": str(ruj_row["status"]),
        "versi": int(ruj_row["versi"]),
        "isi_rujukan": isi_parsed,
        "kedaluwarsa": False,
        "pesan_galat": None,
    }
    return payload_json, konteks


def proses_aksi_pedagang(
    conn: Connection,
    tok_row: dict[str, Any],
    req: AksiMitraReq,
) -> dict[str, Any]:
    """Proses aksi item atau pesanan pedagang dengan penguncian versi optimistik."""
    if req.aksi not in _AKSI_PEDAGANG:
        raise GalatApi(
            422, "ISI_TIDAK_SAH", "Aksi tidak berlaku untuk pedagang.", headers=HEADER_MITRA
        )
    pid = tok_row["pesanan_id"]
    if req.aksi in ("SIAP", "DIAMBIL"):
        syarat = "DISANGGUPI" if req.aksi == "SIAP" else "SIAP"
        diubah = (
            conn.execute(
                update(pesanan)
                .where(
                    pesanan.c.id == pid, pesanan.c.versi == req.versi, pesanan.c.status == syarat
                )
                .values(status=req.aksi, versi=pesanan.c.versi + 1)
                .returning(pesanan)
            )
            .mappings()
            .first()
        )
        if diubah is None:
            raise GalatApi(409, "VERSI_BERUBAH", "Status pesanan berubah.", headers=HEADER_MITRA)
        catat_audit(
            conn,
            sesi_id=diubah["sesi_id"],
            pelaku="PEDAGANG",
            kejadian=f"AKSI_{req.aksi}",
            objek="PESANAN",
            objek_id=str(pid),
        )
        return dict(diubah)

    if req.item_id is None:
        raise GalatApi(422, "ISI_TIDAK_SAH", "item_id wajib diisi.", headers=HEADER_MITRA)
    diubah = (
        conn.execute(
            update(pesanan)
            .where(
                pesanan.c.id == pid,
                pesanan.c.versi == req.versi,
                pesanan.c.status == "MENUNGGU_PEDAGANG",
            )
            .values(versi=pesanan.c.versi + 1)
            .returning(pesanan)
        )
        .mappings()
        .first()
    )
    if diubah is None:
        raise GalatApi(409, "VERSI_BERUBAH", "Status pesanan berubah.", headers=HEADER_MITRA)

    it_row = (
        conn.execute(
            select(pesanan_item)
            .where(pesanan_item.c.id == req.item_id, pesanan_item.c.pesanan_id == pid)
            .with_for_update()
        )
        .mappings()
        .first()
    )
    if it_row is None:
        raise GalatApi(404, "TIDAK_ADA", "Barang tidak ditemukan.", headers=HEADER_MITRA)
    if str(it_row["status"]) != "DIMINTA":
        raise GalatApi(409, "VERSI_BERUBAH", "Status barang berubah.", headers=HEADER_MITRA)

    harga_setuju = int(it_row["harga_disetujui_rp"])
    if req.aksi == "SANGGUP":
        harga_akhir = harga_setuju if req.harga_baru_rp is None else int(req.harga_baru_rp)
        if harga_akhir > harga_setuju:
            raise GalatApi(
                422,
                "ISI_TIDAK_SAH",
                "Harga sanggup tidak boleh lebih tinggi dari harga yang disetujui.",
                headers=HEADER_MITRA,
            )
        conn.execute(
            update(pesanan_item)
            .where(pesanan_item.c.id == req.item_id)
            .values(status="DISANGGUPI", harga_akhir_rp=harga_akhir)
        )
    elif req.aksi == "HABIS":
        conn.execute(
            update(pesanan_item)
            .where(pesanan_item.c.id == req.item_id)
            .values(status="HABIS", harga_akhir_rp=None)
        )
    else:
        if req.harga_baru_rp is None or int(req.harga_baru_rp) <= harga_setuju:
            raise GalatApi(
                422,
                "ISI_TIDAK_SAH",
                "Harga baru harus lebih tinggi dari harga yang disetujui.",
                headers=HEADER_MITRA,
            )
        conn.execute(
            update(pesanan_item)
            .where(pesanan_item.c.id == req.item_id)
            .values(status="HARGA_NAIK", harga_akhir_rp=int(req.harga_baru_rp))
        )

    semua = [
        str(r[0])
        for r in conn.execute(
            select(pesanan_item.c.status).where(pesanan_item.c.pesanan_id == pid)
        ).all()
    ]
    status_baru = tentukan_status_pesanan(semua)
    if status_baru is not None:
        diubah = (
            conn.execute(
                update(pesanan)
                .where(pesanan.c.id == pid)
                .values(status=status_baru)
                .returning(pesanan)
            )
            .mappings()
            .one()
        )
    catat_audit(
        conn,
        sesi_id=diubah["sesi_id"],
        pelaku="PEDAGANG",
        kejadian=f"AKSI_{req.aksi}",
        objek="PESANAN_ITEM",
        objek_id=str(req.item_id),
    )
    return dict(diubah)
