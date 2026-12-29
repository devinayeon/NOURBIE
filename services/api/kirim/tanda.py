"""Penandatanganan webhook HMAC-SHA256 dan pembuatan token tautan mitra."""

from __future__ import annotations

import base64
import hashlib
import hmac
import time


def buat_tanda_webhook(
    rahasia: str,
    waktu_epoch: int,
    event_id: str,
    body_bytes: bytes,
) -> str:
    """Hitung tanda tangan HMAC-SHA256 hex atas `{waktu}.{event_id}.{body}`."""
    pesan = f"{waktu_epoch}.{event_id}.".encode() + body_bytes
    return hmac.new(rahasia.encode(), pesan, hashlib.sha256).hexdigest()


def verifikasi_tanda_webhook(
    rahasia: str,
    waktu_str: str,
    event_id: str,
    body_bytes: bytes,
    tanda: str,
    sekarang: float | None = None,
    maks_selisih_detik: int = 300,
) -> bool:
    """Verifikasi tanda tangan HMAC secara constant-time dan jendela waktu."""
    if not rahasia or not waktu_str or not event_id or not tanda:
        return False
    if not waktu_str.isascii() or not waktu_str.isdigit():
        return False
    waktu_epoch = int(waktu_str)
    waktu_kini = time.time() if sekarang is None else float(sekarang)
    if abs(waktu_kini - waktu_epoch) > maks_selisih_detik:
        return False
    diharapkan = buat_tanda_webhook(rahasia, waktu_epoch, event_id, body_bytes)
    return hmac.compare_digest(diharapkan, tanda)


def buat_token_mitra(rahasia_server: str, event_id: str) -> str:
    """Buat token tautan mitra 256-bit URL-safe yang deterministik per event_id."""
    digest = hmac.new(
        rahasia_server.encode("utf-8"),
        event_id.encode("utf-8"),
        hashlib.sha256,
    ).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def hash_token_mitra(token: str) -> str:
    """Hitung SHA-256 hex token mitra untuk penyimpanan di database."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
