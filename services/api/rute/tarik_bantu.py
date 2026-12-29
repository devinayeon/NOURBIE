"""Pembantu transaksi untuk penarikan rujukan dan pesanan."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import insert, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.engine import Connection

from db.tabel import (
    kunci_ditarik,
    pengiriman,
    persetujuan,
    pesanan,
    pesanan_item,
    rujukan,
    snapshot,
    token_mitra,
)
from galat import GalatApi
from rute.hitl_bantu import catat_audit


def tarik_belum_sampai(
    conn: Connection,
    sesi_id: UUID,
    kunci_idempotensi: UUID,
) -> dict[str, Any]:
    """Catat kunci yang ditarik sebelum permintaan persetujuan sampai di server."""
    ditarik_lain = conn.execute(
        select(kunci_ditarik.c.sesi_id).where(
            kunci_ditarik.c.kunci_idempotensi == kunci_idempotensi
        )
    ).first()
    if ditarik_lain is not None and ditarik_lain[0] != sesi_id:
        raise GalatApi(404, "TIDAK_ADA", "Persetujuan tidak ditemukan.")
    conn.execute(
        pg_insert(kunci_ditarik)
        .values(kunci_idempotensi=kunci_idempotensi, sesi_id=sesi_id)
        .on_conflict_do_nothing(index_elements=[kunci_ditarik.c.kunci_idempotensi])
    )
    catat_audit(
        conn,
        sesi_id=sesi_id,
        pelaku="PENGASUH",
        kejadian="TARIK_KUNCI_BELUM_ADA",
        objek="PERSETUJUAN",
        objek_id=str(kunci_idempotensi),
    )
    return {"ditemukan": False, "sudah_dibuka": False, "pesanan_tidak_bisa_batal": []}


def tarik_rujukan_ada(
    conn: Connection,
    *,
    sesi_id: UUID,
    snap_id: UUID,
    persetujuan_id: UUID,
    sekarang: datetime,
) -> dict[str, Any]:
    """Tarik rujukan yang sudah tersimpan, kosongkan isi_teks, dan cabut token."""
    ruj_row = (
        conn.execute(
            select(rujukan).where(rujukan.c.persetujuan_id == persetujuan_id).with_for_update()
        )
        .mappings()
        .first()
    )
    if ruj_row is None:
        return {"ditemukan": True, "sudah_dibuka": False, "pesanan_tidak_bisa_batal": []}
    sudah_dibuka = ruj_row["dibuka_at"] is not None
    if ruj_row["status"] != "DITARIK":
        versi_baru = int(ruj_row["versi"]) + 1
        conn.execute(
            update(rujukan)
            .where(rujukan.c.id == ruj_row["id"])
            .values(status="DITARIK", versi=versi_baru)
        )
        conn.execute(update(snapshot).where(snapshot.c.id == snap_id).values(isi_teks=""))
        conn.execute(
            update(token_mitra)
            .where(token_mitra.c.rujukan_id == ruj_row["id"], token_mitra.c.dicabut_at.is_(None))
            .values(dicabut_at=sekarang)
        )
        conn.execute(
            update(pengiriman)
            .where(
                pengiriman.c.rujukan_id == ruj_row["id"],
                pengiriman.c.status.in_(("ANTRE", "MENGIRIM")),
            )
            .values(status="DIABAIKAN", sewa_sampai=None)
        )
        pernah_terkirim = conn.execute(
            select(pengiriman.c.id).where(
                pengiriman.c.rujukan_id == ruj_row["id"],
                pengiriman.c.jenis == "RUJUKAN_BARU",
                pengiriman.c.status == "TERKIRIM",
            )
        ).first()
        if pernah_terkirim is not None or sudah_dibuka:
            conn.execute(
                insert(pengiriman).values(
                    jenis="RUJUKAN_DITARIK",
                    versi_objek=versi_baru,
                    rujukan_id=ruj_row["id"],
                    payload={
                        "jenis": "RUJUKAN_DITARIK",
                        "kode": str(ruj_row["kode"]),
                        "versi": versi_baru,
                    },
                )
            )
        catat_audit(
            conn,
            sesi_id=sesi_id,
            pelaku="PENGASUH",
            kejadian="TARIK_RUJUKAN",
            objek="RUJUKAN",
            objek_id=str(ruj_row["id"]),
        )
    return {"ditemukan": True, "sudah_dibuka": sudah_dibuka, "pesanan_tidak_bisa_batal": []}


def tarik_pesanan_ada(
    conn: Connection,
    *,
    sesi_id: UUID,
    persetujuan_id: UUID,
    sekarang: datetime,
) -> dict[str, Any]:
    """Batalkan semua pesanan yang belum SIAP atau DIAMBIL pada satu persetujuan."""
    daftar_pes = (
        conn.execute(
            select(pesanan).where(pesanan.c.persetujuan_id == persetujuan_id).with_for_update()
        )
        .mappings()
        .all()
    )
    tidak_bisa: list[str] = []
    for pes in daftar_pes:
        st = str(pes["status"])
        if st in ("SIAP", "DIAMBIL"):
            tidak_bisa.append(str(pes["kode"]))
        elif st in ("MENUNGGU_PEDAGANG", "DISANGGUPI"):
            versi_baru = int(pes["versi"]) + 1
            pid = pes["id"]
            conn.execute(
                update(pesanan)
                .where(pesanan.c.id == pid)
                .values(status="DIBATALKAN", versi=versi_baru)
            )
            conn.execute(
                update(pesanan_item)
                .where(
                    pesanan_item.c.pesanan_id == pid,
                    pesanan_item.c.status.in_(("DIMINTA", "DISANGGUPI")),
                )
                .values(status="DIBATALKAN")
            )
            conn.execute(
                update(pengiriman)
                .where(
                    pengiriman.c.pesanan_id == pid,
                    pengiriman.c.jenis == "PESANAN_BARU",
                    pengiriman.c.status.in_(("ANTRE", "MENGIRIM")),
                )
                .values(status="DIABAIKAN", sewa_sampai=None)
            )
            conn.execute(
                insert(pengiriman).values(
                    jenis="PESANAN_BATAL",
                    versi_objek=versi_baru,
                    pesanan_id=pid,
                    payload={
                        "jenis": "PESANAN_BATAL",
                        "kode": str(pes["kode"]),
                        "versi": versi_baru,
                    },
                )
            )
            conn.execute(
                update(token_mitra)
                .where(token_mitra.c.pesanan_id == pid, token_mitra.c.dicabut_at.is_(None))
                .values(dicabut_at=sekarang)
            )
            catat_audit(
                conn,
                sesi_id=sesi_id,
                pelaku="PENGASUH",
                kejadian="TARIK_PESANAN",
                objek="PESANAN",
                objek_id=str(pid),
            )
    return {
        "ditemukan": True,
        "sudah_dibuka": False,
        "pesanan_tidak_bisa_batal": sorted(tidak_bisa),
    }


def jalankan_tarik(
    conn: Connection,
    *,
    sesi_id: UUID,
    kunci_idempotensi: UUID,
    sekarang: datetime,
) -> dict[str, Any]:
    """Disposisi penarikan menurut keberadaan persetujuan dan jenis snapshot."""
    pers_row = (
        conn.execute(
            select(persetujuan.c.id, persetujuan.c.snapshot_id).where(
                persetujuan.c.kunci_idempotensi == kunci_idempotensi
            )
        )
        .mappings()
        .first()
    )
    if pers_row is None:
        return tarik_belum_sampai(conn, sesi_id, kunci_idempotensi)
    snap_row = (
        conn.execute(
            select(snapshot.c.id, snapshot.c.sesi_id, snapshot.c.jenis)
            .where(snapshot.c.id == pers_row["snapshot_id"])
            .with_for_update()
        )
        .mappings()
        .one()
    )
    if snap_row["sesi_id"] != sesi_id:
        raise GalatApi(404, "TIDAK_ADA", "Persetujuan tidak ditemukan.")
    if snap_row["jenis"] == "RUJUKAN":
        return tarik_rujukan_ada(
            conn,
            sesi_id=sesi_id,
            snap_id=snap_row["id"],
            persetujuan_id=pers_row["id"],
            sekarang=sekarang,
        )
    return tarik_pesanan_ada(
        conn,
        sesi_id=sesi_id,
        persetujuan_id=pers_row["id"],
        sekarang=sekarang,
    )
