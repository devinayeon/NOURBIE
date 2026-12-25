"""Rute penambahan bahan dilarang monoton serta pembatalan dampak (F-08, F-11)."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import insert, select, update
from sqlalchemy.engine import Connection

from agen.penafsir import ALERGEN_SAH
from db.mesin import ambil_koneksi
from db.tabel import (
    audit,
    bahan,
    bahan_alergen,
    penawaran,
    pengiriman,
    pesanan,
    pesanan_item,
    rencana,
    sesi,
    snapshot,
    token_mitra,
)
from galat import GalatApi
from keamanan import ambil_sesi
from kirim.pekerja import tentukan_status_pesanan
from rute.hitl_bantu import ambil_bahan_dari_resep, kumpulkan_kode_resep_hari
from skema.galat import respons_galat
from skema.rencana_asisten import BahanDilarangRequest, BahanDilarangResponse, ItemDampak

router = APIRouter(prefix="/v1", tags=["bahan-dilarang"])

_STATUS_PESANAN_AKTIF = ("MENUNGGU_PEDAGANG", "DISANGGUPI", "SIAP")
_STATUS_ITEM_BISA_BATAL = ("DIMINTA", "DISANGGUPI")


def _urai_objek_json(nilai: Any) -> dict[str, Any]:
    if isinstance(nilai, dict):
        return nilai
    if isinstance(nilai, str):
        try:
            data = json.loads(nilai)
        except json.JSONDecodeError:
            return {}
        return data if isinstance(data, dict) else {}
    return {}


def _snapshot_memuat_dilarang(
    isi_teks: str,
    semua_dilarang: set[str],
    peta_penawaran_kode: dict[int, str],
    hasil_rencana: dict[str, Any] | None = None,
    peta_resep_bahan: dict[str, set[str]] | None = None,
) -> bool:
    data = _urai_objek_json(isi_teks)
    for kelompok in data.get("belanja", []):
        if not isinstance(kelompok, dict):
            continue
        for item in kelompok.get("item", []):
            if not isinstance(item, dict):
                continue
            kode = item.get("bahan")
            if isinstance(kode, str) and kode.strip().lower() in semua_dilarang:
                return True
            pen_id = item.get("penawaran_id")
            if isinstance(pen_id, int) and peta_penawaran_kode.get(pen_id) in semua_dilarang:
                return True
    if hasil_rencana and peta_resep_bahan:
        for kode_resep in kumpulkan_kode_resep_hari(hasil_rencana):
            if peta_resep_bahan.get(kode_resep, set()) & semua_dilarang:
                return True
    return False


@router.post(
    "/bahan-dilarang",
    response_model=BahanDilarangResponse,
    responses=respons_galat(401, 409, 422),
)
def tambah_bahan_dilarang(
    payload: BahanDilarangRequest,
    sesi_aktif: dict[str, Any] = Depends(ambil_sesi),  # noqa: B008
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> BahanDilarangResponse:
    """Tambahkan bahan atau alergen dilarang secara monoton, gugurkan snapshot, batalkan item."""
    bahan_diminta = sorted({b.strip().lower() for b in payload.bahan if b.strip()})
    alergen_diminta = sorted({a.strip().upper() for a in payload.alergen if a.strip()})
    if not bahan_diminta and not alergen_diminta:
        raise GalatApi(422, "ISI_TIDAK_SAH", "Isi minimal satu bahan atau alergen.")

    alergen_asing = [a for a in alergen_diminta if a not in ALERGEN_SAH]
    if alergen_asing:
        raise GalatApi(
            422,
            "ISI_TIDAK_SAH",
            "Kode alergen tidak dikenal.",
            rincian={"alergen_tidak_sah": alergen_asing},
        )

    sesi_id: UUID = sesi_aktif["id"]
    if conn.in_transaction():
        conn.rollback()

    with conn.begin():
        baris_sesi = (
            conn.execute(
                select(sesi.c.id, sesi.c.bahan_dilarang)
                .where(sesi.c.id == sesi_id)
                .with_for_update()
            )
            .mappings()
            .first()
        )
        if baris_sesi is None:
            raise GalatApi(401, "SESI_HABIS", "Sesi tidak ditemukan atau sudah berakhir.")

        katalog_rows = conn.execute(select(bahan.c.id, bahan.c.kode)).mappings().all()
        kode_valid = {str(r["kode"]).lower() for r in katalog_rows}
        kode_asing = [b for b in bahan_diminta if b not in kode_valid]
        if kode_asing:
            raise GalatApi(
                422,
                "ISI_TIDAK_SAH",
                "Kode bahan tidak dikenal di katalog.",
                rincian={"bahan_tidak_sah": kode_asing},
            )

        diperluas: set[str] = set(bahan_diminta)
        if alergen_diminta:
            rows_alg = (
                conn.execute(
                    select(bahan.c.kode)
                    .select_from(bahan_alergen.join(bahan, bahan_alergen.c.bahan_id == bahan.c.id))
                    .where(bahan_alergen.c.alergen.in_(alergen_diminta))
                )
                .scalars()
                .all()
            )
            diperluas.update(str(k).lower() for k in rows_alg)

        lama_list = [
            str(b).strip().lower() for b in (baris_sesi["bahan_dilarang"] or []) if str(b).strip()
        ]
        daftar_baru = list(lama_list)
        for kode in sorted(diperluas):
            if kode not in daftar_baru:
                daftar_baru.append(kode)
        semua_dilarang = set(daftar_baru)

        conn.execute(update(sesi).where(sesi.c.id == sesi_id).values(bahan_dilarang=daftar_baru))

        peta_pen_kode = {
            int(r["id"]): str(r["kode"]).lower()
            for r in conn.execute(
                select(penawaran.c.id, bahan.c.kode).select_from(
                    penawaran.join(bahan, penawaran.c.bahan_id == bahan.c.id)
                )
            ).mappings()
        }

        snap_rows = (
            conn.execute(
                select(snapshot.c.id, snapshot.c.isi_teks, rencana.c.hasil.label("hasil_rencana"))
                .select_from(snapshot.outerjoin(rencana, snapshot.c.rencana_id == rencana.c.id))
                .where(
                    snapshot.c.sesi_id == sesi_id,
                    snapshot.c.status == "MENUNGGU",
                    snapshot.c.jenis == "PESANAN",
                )
                .with_for_update(of=snapshot)
            )
            .mappings()
            .all()
        )
        hasil_per_snap = {r["id"]: _urai_objek_json(r["hasil_rencana"]) for r in snap_rows}
        semua_kode_resep: set[str] = set()
        for h_dict in hasil_per_snap.values():
            semua_kode_resep.update(kumpulkan_kode_resep_hari(h_dict))
        peta_resep_bahan = ambil_bahan_dari_resep(conn, semua_kode_resep)

        snapshot_gugur_ids = [
            r["id"]
            for r in snap_rows
            if _snapshot_memuat_dilarang(
                str(r["isi_teks"]),
                semua_dilarang,
                peta_pen_kode,
                hasil_rencana=hasil_per_snap[r["id"]],
                peta_resep_bahan=peta_resep_bahan,
            )
        ]
        if snapshot_gugur_ids:
            conn.execute(
                update(snapshot)
                .where(snapshot.c.id.in_(snapshot_gugur_ids), snapshot.c.status == "MENUNGGU")
                .values(status="GUGUR")
            )

        status_diperiksa = (*_STATUS_PESANAN_AKTIF, "DIAMBIL")
        order_rows = (
            conn.execute(
                select(
                    pesanan.c.id.label("pesanan_id"),
                    pesanan.c.kode.label("kode_pesanan"),
                    pesanan.c.status.label("status_pesanan"),
                    pesanan.c.versi.label("versi_pesanan"),
                    pesanan_item.c.id.label("item_id"),
                    pesanan_item.c.status.label("status_item"),
                    bahan.c.kode.label("kode_bahan"),
                )
                .select_from(
                    pesanan.join(pesanan_item, pesanan.c.id == pesanan_item.c.pesanan_id)
                    .join(penawaran, pesanan_item.c.penawaran_id == penawaran.c.id)
                    .join(bahan, penawaran.c.bahan_id == bahan.c.id)
                )
                .where(
                    pesanan.c.sesi_id == sesi_id,
                    pesanan.c.status.in_(status_diperiksa),
                    bahan.c.kode.in_(semua_dilarang),
                )
                .order_by(pesanan.c.id, pesanan_item.c.id)
                .with_for_update(of=pesanan)
            )
            .mappings()
            .all()
        )

        item_dibatalkan: list[ItemDampak] = []
        item_sudah_diambil: list[ItemDampak] = []
        batal_per_pesanan: dict[UUID, list[int]] = {}
        info_pesanan: dict[UUID, tuple[str, str, int]] = {}

        for row in order_rows:
            pid: UUID = row["pesanan_id"]
            p_kode = str(row["kode_pesanan"])
            p_status = str(row["status_pesanan"])
            p_versi = int(row["versi_pesanan"])
            item_id = int(row["item_id"])
            i_status = str(row["status_item"])
            b_kode = str(row["kode_bahan"]).lower()
            dampak = ItemDampak(item_id=item_id, pesanan_id=pid, kode_pesanan=p_kode, bahan=b_kode)
            if p_status == "DIAMBIL" and i_status == "DISANGGUPI":
                item_sudah_diambil.append(dampak)
            elif p_status != "DIAMBIL" and i_status in _STATUS_ITEM_BISA_BATAL:
                item_dibatalkan.append(dampak)
                batal_per_pesanan.setdefault(pid, []).append(item_id)
                info_pesanan[pid] = (p_kode, p_status, p_versi)

        sekarang = datetime.now(UTC)
        pesanan_terdampak: list[UUID] = []
        for pid, item_ids in batal_per_pesanan.items():
            p_kode, p_status, p_versi = info_pesanan[pid]
            conn.execute(
                update(pesanan_item)
                .where(
                    pesanan_item.c.id.in_(item_ids),
                    pesanan_item.c.status.in_(_STATUS_ITEM_BISA_BATAL),
                )
                .values(status="DIBATALKAN")
            )
            semua_status = [
                str(s)
                for s in conn.execute(
                    select(pesanan_item.c.status).where(pesanan_item.c.pesanan_id == pid)
                )
                .scalars()
                .all()
            ]
            hitung = tentukan_status_pesanan(semua_status)
            if hitung is None:
                status_baru = p_status
            elif p_status == "SIAP" and hitung == "DISANGGUPI":
                status_baru = "SIAP"
            else:
                status_baru = hitung

            versi_baru = conn.execute(
                update(pesanan)
                .where(pesanan.c.id == pid, pesanan.c.versi == p_versi)
                .values(status=status_baru, versi=p_versi + 1)
                .returning(pesanan.c.versi)
            ).scalar_one_or_none()
            if versi_baru is None:
                raise GalatApi(
                    409,
                    "VERSI_BERUBAH",
                    "Status pesanan berubah bersamaan. Muat ulang dan coba lagi.",
                )

            if status_baru == "DIBATALKAN":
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
                    update(token_mitra)
                    .where(
                        token_mitra.c.pesanan_id == pid,
                        token_mitra.c.dicabut_at.is_(None),
                    )
                    .values(dicabut_at=sekarang)
                )

            jenis_kirim = "PESANAN_BATAL" if status_baru == "DIBATALKAN" else "ITEM_BATAL"
            payload_kirim: dict[str, Any] = {
                "jenis": jenis_kirim,
                "kode": p_kode,
                "versi": int(versi_baru),
            }
            if jenis_kirim == "ITEM_BATAL":
                payload_kirim["item_batal"] = item_ids

            conn.execute(
                insert(pengiriman).values(
                    jenis=jenis_kirim,
                    versi_objek=int(versi_baru),
                    pesanan_id=pid,
                    rujukan_id=None,
                    payload=payload_kirim,
                    status="ANTRE",
                )
            )
            pesanan_terdampak.append(pid)

        conn.execute(
            insert(audit).values(
                sesi_id=sesi_id,
                pelaku="PENGASUH",
                kejadian="LAPOR_BAHAN_DILARANG",
                objek="SESI",
                objek_id=str(sesi_id),
            )
        )

    return BahanDilarangResponse(
        bahan_dilarang=daftar_baru,
        snapshot_gugur=snapshot_gugur_ids,
        item_dibatalkan=item_dibatalkan,
        item_sudah_diambil=item_sudah_diambil,
        pesanan_terdampak=pesanan_terdampak,
    )
