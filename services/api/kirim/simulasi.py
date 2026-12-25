"""Penerima webhook simulasi dengan verifikasi HMAC dan idempotensi event_id."""

from __future__ import annotations

import json
import uuid
from typing import Any

from sqlalchemy import text
from sqlalchemy.engine import Connection

from kirim.tanda import verifikasi_tanda_webhook


def _ambil_header(headers: dict[str, str], nama: str) -> str:
    target = nama.lower()
    nilai = [v for k, v in headers.items() if k.lower() == target]
    if not nilai:
        return ""
    if len(set(nilai)) > 1:
        return ""
    return nilai[0]


def _cari_rahasia_peran(webhook_secrets: dict[str, str], peran: str) -> str | None:
    for kandidat in (peran, peran.lower(), peran.upper()):
        if kandidat in webhook_secrets and webhook_secrets[kandidat]:
            return webhook_secrets[kandidat]
    return None


def terima_webhook_simulasi(
    conn: Connection,
    *,
    peran: str,
    headers: dict[str, str],
    body_bytes: bytes,
    webhook_secrets: dict[str, str],
    sim_skenario: str = "sanggup",
    sim_jeda_detik: int = 60,
    sekarang: float | None = None,
) -> tuple[int, dict[str, Any]]:
    """Verifikasi HMAC + jendela 5 menit dan catat event_id secara idempoten."""
    rahasia = _cari_rahasia_peran(webhook_secrets, peran)
    if not rahasia:
        return 403, {"diterima": False, "kode": "PERAN_TIDAK_DIKENAL"}

    waktu_str = _ambil_header(headers, "X-NB-Waktu")
    tanda = _ambil_header(headers, "X-NB-Tanda")
    if not waktu_str or not tanda:
        return 401, {"diterima": False, "kode": "TANDA_TIDAK_ADA"}

    try:
        payload = json.loads(body_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return 400, {"diterima": False, "kode": "ISI_TIDAK_SAH"}

    if not isinstance(payload, dict) or not isinstance(payload.get("event_id"), str):
        return 400, {"diterima": False, "kode": "ISI_TIDAK_SAH"}

    event_id_str = payload["event_id"]
    try:
        event_uuid = uuid.UUID(event_id_str)
    except ValueError:
        return 400, {"diterima": False, "kode": "ISI_TIDAK_SAH"}

    if not verifikasi_tanda_webhook(
        rahasia,
        waktu_str,
        event_id_str,
        body_bytes,
        tanda,
        sekarang=sekarang,
        maks_selisih_detik=300,
    ):
        return 401, {"diterima": False, "kode": "TANDA_TIDAK_SAH"}

    baris = conn.execute(
        text(
            """
            INSERT INTO sim_masuk (event_id)
            VALUES (:event_id)
            ON CONFLICT (event_id) DO NOTHING
            RETURNING event_id
            """
        ),
        {"event_id": event_uuid},
    ).first()
    conn.commit()

    if baris is None:
        return 200, {
            "diterima": True,
            "duplikat": True,
            "event_id": event_id_str,
            "peran": peran,
        }

    return 200, {
        "diterima": True,
        "duplikat": False,
        "event_id": event_id_str,
        "peran": peran,
        "skenario": sim_skenario,
        "jeda_detik": sim_jeda_detik,
    }
