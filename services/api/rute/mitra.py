"""Halaman portal mitra GET /m/{token} dan POST /m/{token}/aksi (T-06, T-11)."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.engine import Connection

from db.mesin import ambil_koneksi
from db.tabel import bahan, pedagang, penawaran, pesanan, pesanan_item, rujukan, token_mitra
from galat import GalatApi
from kirim.tanda import hash_token_mitra
from konfigurasi import ambil_pengaturan
from rute.hitl_bantu import format_rp, pastikan_utc
from rute.mitra_aksi import HEADER_MITRA, proses_aksi_pedagang, proses_aksi_tpg
from skema.galat import respons_galat
from skema.hitl import AksiMitraReq

router = APIRouter(tags=["mitra"])
_templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))
_templates.env.filters["rp"] = format_rp


def _ikon_bahan(nama: str) -> str | None:
    kecil = nama.lower()
    if "bayam" in kecil:
        return "bayam.svg"
    if "wortel" in kecil:
        return "wortel.svg"
    if "labu" in kecil:
        return "labu.svg"
    return None


_templates.env.filters["ikon_bahan"] = _ikon_bahan


def _ingin_json(request: Request, paksa_json: bool = False) -> bool:
    if paksa_json:
        return True
    accept = request.headers.get("accept", "").lower()
    return "application/json" in accept and "text/html" not in accept


async def _baca_input_aksi(request: Request) -> tuple[dict[str, Any] | None, bool]:
    ctype = request.headers.get("content-type", "").lower()
    if "application/json" in ctype:
        try:
            data = await request.json()
        except ValueError:
            return None, True
        return (data if isinstance(data, dict) else None), True
    if "application/x-www-form-urlencoded" in ctype or "multipart/form-data" in ctype:
        form = await request.form()
        data = {str(k): (None if str(v).strip() == "" else str(v).strip()) for k, v in form.items()}
        return data, False
    mentah = await request.body()
    if not mentah:
        return None, _ingin_json(request)
    try:
        data = json.loads(mentah.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, True
    return (data if isinstance(data, dict) else None), True


def _muat_token_aktif(conn: Connection, token: str) -> dict[str, Any] | None:
    baris = (
        conn.execute(
            select(token_mitra).where(
                token_mitra.c.token_hash == hash_token_mitra(token),
                token_mitra.c.dicabut_at.is_(None),
                token_mitra.c.kedaluwarsa_at > func.now(),
            )
        )
        .mappings()
        .first()
    )
    return dict(baris) if baris is not None else None


def _render_mitra(request: Request, status_http: int, konteks: dict[str, Any]) -> HTMLResponse:
    return _templates.TemplateResponse(
        request=request,
        name="mitra.html",
        context=konteks,
        status_code=status_http,
        headers=HEADER_MITRA,
    )


def _muat_konteks_pedagang(conn: Connection, pesanan_id: Any, token: str) -> dict[str, Any]:
    zona = ZoneInfo(ambil_pengaturan().zona_waktu)
    pes = (
        conn.execute(
            select(pesanan, pedagang.c.nama.label("warung_nama"))
            .join(pedagang, pedagang.c.id == pesanan.c.pedagang_id)
            .where(pesanan.c.id == pesanan_id)
        )
        .mappings()
        .one()
    )
    items = (
        conn.execute(
            select(
                pesanan_item.c.id,
                bahan.c.nama,
                penawaran.c.nama_kemasan.label("kemasan"),
                pesanan_item.c.jumlah_kemasan.label("jumlah"),
                pesanan_item.c.harga_disetujui_rp,
                pesanan_item.c.harga_akhir_rp,
                pesanan_item.c.status,
            )
            .join(penawaran, penawaran.c.id == pesanan_item.c.penawaran_id)
            .join(bahan, bahan.c.id == penawaran.c.bahan_id)
            .where(pesanan_item.c.pesanan_id == pesanan_id)
            .order_by(pesanan_item.c.id.asc())
        )
        .mappings()
        .all()
    )
    batas = pastikan_utc(pes["batas_jawab_at"]).astimezone(zona).strftime("%d-%m-%Y %H:%M")
    return {
        "peran": "PEDAGANG",
        "token": token,
        "kode": str(pes["kode"]),
        "warung_nama": str(pes["warung_nama"]),
        "status": str(pes["status"]),
        "versi": int(pes["versi"]),
        "tanggal_ambil": str(pes["tanggal_ambil"]),
        "batas_jawab_lokal": batas,
        "total_rp": int(pes["total_rp"]),
        "item": [dict(r) for r in items],
        "kedaluwarsa": False,
        "pesan_galat": None,
    }


def _muat_konteks_tpg_ringkas(conn: Connection, rujukan_id: Any, token: str) -> dict[str, Any]:
    ruj = conn.execute(select(rujukan).where(rujukan.c.id == rujukan_id)).mappings().one()
    return {
        "peran": "TPG",
        "token": token,
        "kode": str(ruj["kode"]),
        "status": str(ruj["status"]),
        "versi": int(ruj["versi"]),
        "isi_rujukan": None,
        "kedaluwarsa": False,
        "pesan_galat": None,
    }


def _muat_konteks(conn: Connection, tok_row: dict[str, Any], token: str) -> dict[str, Any]:
    if tok_row["peran"] == "TPG":
        return _muat_konteks_tpg_ringkas(conn, tok_row["rujukan_id"], token)
    return _muat_konteks_pedagang(conn, tok_row["pesanan_id"], token)


def _respons_kedaluwarsa(request: Request, paksa_json: bool = False) -> Any:
    if _ingin_json(request, paksa_json):
        raise GalatApi(
            410,
            "KEDALUWARSA",
            "Tautan mitra sudah kedaluwarsa atau dicabut.",
            headers=HEADER_MITRA,
        )
    return _render_mitra(request, 410, {"peran": None, "kode": "", "kedaluwarsa": True})


_RESPONS_MITRA_LIHAT = {
    kode: {**spec, "content": {"text/html": {"schema": {"type": "string"}}}}
    for kode, spec in respons_galat(410).items()
}
_RESPONS_MITRA_AKSI = {
    kode: {**spec, "content": {"text/html": {"schema": {"type": "string"}}}}
    for kode, spec in respons_galat(404, 409, 410, 422).items()
}


@router.get("/m/{token}", responses=_RESPONS_MITRA_LIHAT)
def lihat_halaman_mitra(
    token: str,
    request: Request,
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> Any:
    """Tampilkan halaman mitra tanpa mengubah state atau membocorkan data anak."""
    tok_row = _muat_token_aktif(conn, token)
    if tok_row is None:
        return _respons_kedaluwarsa(request)
    konteks = _muat_konteks(conn, tok_row, token)
    if not _ingin_json(request):
        return _render_mitra(request, 200, konteks)
    if tok_row["peran"] == "TPG":
        return JSONResponse(
            content={
                "peran": "TPG",
                "kode": konteks["kode"],
                "status": konteks["status"],
                "versi": konteks["versi"],
                "simulasi": True,
            },
            headers=HEADER_MITRA,
        )
    return JSONResponse(
        content={
            "peran": "PEDAGANG",
            "kode": konteks["kode"],
            "warung": konteks["warung_nama"],
            "status": konteks["status"],
            "versi": konteks["versi"],
            "tanggal_ambil": konteks["tanggal_ambil"],
            "batas_jawab": konteks["batas_jawab_lokal"],
            "total_rp": konteks["total_rp"],
            "item": konteks["item"],
            "simulasi": True,
        },
        headers=HEADER_MITRA,
    )


@router.post("/m/{token}/aksi", responses=_RESPONS_MITRA_AKSI)
def aksi_halaman_mitra(
    token: str,
    request: Request,
    input_data: tuple[dict[str, Any] | None, bool] = Depends(_baca_input_aksi),  # noqa: B008
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> Any:
    """Proses tindakan pedagang atau TPG via JSON maupun form HTML."""
    mentah, dari_json = input_data
    pakai_json = _ingin_json(request, dari_json)
    if conn.in_transaction():
        conn.rollback()

    sekarang = datetime.now(UTC)
    tok_row = _muat_token_aktif(conn, token)
    if tok_row is None:
        return _respons_kedaluwarsa(request, paksa_json=pakai_json)

    req: AksiMitraReq | None = None
    if mentah is not None:
        try:
            req = AksiMitraReq.model_validate(mentah)
        except ValidationError:
            req = None
    if req is None:
        if pakai_json:
            raise GalatApi(422, "ISI_TIDAK_SAH", "Isian aksi tidak sah.", headers=HEADER_MITRA)
        konteks = _muat_konteks(conn, tok_row, token)
        konteks["pesan_galat"] = "Isian aksi tidak sah."
        return _render_mitra(request, 422, konteks)

    if conn.in_transaction():
        conn.rollback()
    try:
        with conn.begin():
            tok_row = _muat_token_aktif(conn, token)
            if tok_row is None:
                return _respons_kedaluwarsa(request, paksa_json=pakai_json)
            if tok_row["peran"] == "TPG":
                payload_json, konteks = proses_aksi_tpg(conn, tok_row, req, sekarang)
                konteks["token"] = token
                if pakai_json:
                    return JSONResponse(content=payload_json, headers=HEADER_MITRA)
                return _render_mitra(request, 200, konteks)

            pes_baru = proses_aksi_pedagang(conn, tok_row, req)
            konteks = _muat_konteks_pedagang(conn, tok_row["pesanan_id"], token)
            if pakai_json:
                return JSONResponse(
                    content={
                        "kode": str(pes_baru["kode"]),
                        "status": str(pes_baru["status"]),
                        "versi": int(pes_baru["versi"]),
                        "item": konteks["item"],
                    },
                    headers=HEADER_MITRA,
                )
            return _render_mitra(request, 200, konteks)
    except GalatApi as exc:
        if pakai_json:
            raise
        if exc.status_http == 410:
            return _render_mitra(request, 410, {"peran": None, "kode": "", "kedaluwarsa": True})
        konteks = _muat_konteks(conn, tok_row, token)
        konteks["pesan_galat"] = exc.pesan
        return _render_mitra(request, exc.status_http, konteks)
