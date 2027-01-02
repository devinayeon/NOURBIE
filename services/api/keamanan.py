"""Utilitas kriptografi sesi, pembatas laju, dan middleware keamanan (T-08, T-09)."""

from __future__ import annotations

import hashlib
import json
import logging
import math
import re
import secrets
import threading
import time
from collections import defaultdict, deque
from typing import Any

from fastapi import Depends, FastAPI, Request
from sqlalchemy import func, select
from sqlalchemy.engine import Connection
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from db.mesin import ambil_koneksi
from db.tabel import sesi
from galat import GalatApi
from konfigurasi import ambil_pengaturan

logger = logging.getLogger("nourbie.api")
_POLA_TOKEN_MITRA = re.compile(r"(/m/)[^/?#]+")


def hash_sha256_teks(teks: str) -> str:
    """Hitung SHA-256 hex dari byte UTF-8 teks."""
    return hashlib.sha256(teks.encode("utf-8")).hexdigest()


def hash_sha256_bytes(data: bytes) -> str:
    """Hitung SHA-256 hex dari byte mentah."""
    return hashlib.sha256(data).hexdigest()


def json_kanonik(obj: Any) -> str:
    """Serialisasi JSON kanonik (kunci terurut, tanpa spasi, UTF-8 asli)."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def buat_token_sesi() -> str:
    """Buat token sesi anonim acak berawalan nb_."""
    return f"nb_{secrets.token_urlsafe(32)}"


def sensor_jalur_log(path: str) -> str:
    """Sensor token pada jalur halaman mitra agar tidak masuk log (T-08)."""
    return _POLA_TOKEN_MITRA.sub(r"\1[disensor]", path)


def _ambil_bearer_token(request: Request) -> str | None:
    auth = request.headers.get("authorization", "")
    bagian = auth.strip().split(" ", 1)
    if len(bagian) != 2 or bagian[0].lower() != "bearer":
        return None
    token = bagian[1].strip()
    return token or None


def ambil_sesi(
    request: Request,
    conn: Connection = Depends(ambil_koneksi),  # noqa: B008
) -> dict[str, Any]:
    """Dependency sinkron untuk memeriksa Bearer token dan mengembalikan baris sesi aktif."""
    token = _ambil_bearer_token(request)
    if not token:
        raise GalatApi(401, "SESI_HABIS", "Sesi tidak ditemukan atau sudah berakhir.")
    token_hash = hash_sha256_teks(token)
    baris = (
        conn.execute(
            select(
                sesi.c.id,
                sesi.c.mode,
                sesi.c.versi_izin_data,
                sesi.c.izin_data_pada,
                sesi.c.dibuat_at,
                sesi.c.bahan_dilarang,
                sesi.c.kedaluwarsa_at,
            ).where(sesi.c.token_hash == token_hash, sesi.c.kedaluwarsa_at > func.now())
        )
        .mappings()
        .first()
    )
    if baris is None:
        raise GalatApi(401, "SESI_HABIS", "Sesi tidak ditemukan atau sudah berakhir.")
    return dict(baris)


class PembatasLaju:
    """Pembatas laju jendela geser thread-safe di memori per (key, bucket)."""

    def __init__(self) -> None:
        self._kunci = threading.Lock()
        self._riwayat: dict[tuple[str, str], deque[float]] = defaultdict(deque)

    def periksa(
        self,
        key: str,
        bucket: str,
        batas: int,
        jendela_detik: int,
        sekarang: float | None = None,
    ) -> None:
        """Tolak permintaan dengan 429 bila melebihi batas pada jendela waktu."""
        waktu = time.monotonic() if sekarang is None else sekarang
        batas_awal = waktu - jendela_detik
        kunci_ember = (key, bucket)
        with self._kunci:
            antrean = self._riwayat[kunci_ember]
            while antrean and antrean[0] <= batas_awal:
                antrean.popleft()
            if len(antrean) >= batas:
                sisa = max(1, math.ceil(jendela_detik - (waktu - antrean[0])))
                raise GalatApi(
                    429,
                    "TERLALU_SERING",
                    "Permintaan terlalu sering. Coba beberapa saat lagi.",
                    rincian={"bucket": bucket, "retry_after_detik": sisa},
                    headers={"Retry-After": str(sisa)},
                )
            antrean.append(waktu)

    def reset(self) -> None:
        """Kosongkan seluruh pencatat batas laju untuk pengujian."""
        with self._kunci:
            self._riwayat.clear()


pembatas_laju = PembatasLaju()


def reset_pembatas_laju() -> None:
    """Reset singleton pembatas laju global."""
    pembatas_laju.reset()


class MiddlewareKeamanan:
    """Middleware ASGI untuk ID permintaan, batas ukuran body, dan log aman privasi."""

    def __init__(self, app: ASGIApp, max_body_bytes: int | None = None) -> None:
        self.app = app
        self._max_body_bytes = max_body_bytes

    async def _kirim_413(self, send: Send, id_permintaan: str, batas: int) -> None:
        isi = json_kanonik(
            {
                "kode": "ISI_TIDAK_SAH",
                "pesan": "Ukuran permintaan melebihi batas.",
                "id_permintaan": id_permintaan,
                "rincian": {"batas_byte": batas},
            }
        ).encode("utf-8")
        await send(
            {
                "type": "http.response.start",
                "status": 413,
                "headers": [
                    (b"content-type", b"application/json; charset=utf-8"),
                    (b"content-length", str(len(isi)).encode("ascii")),
                    (b"x-request-id", id_permintaan.encode("ascii")),
                    (b"x-content-type-options", b"nosniff"),
                ],
            }
        )
        await send({"type": "http.response.body", "body": isi})

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        batas = (
            self._max_body_bytes
            if self._max_body_bytes is not None
            else ambil_pengaturan().max_body_bytes
        )
        id_permintaan = f"req_{secrets.token_hex(6)}"
        scope.setdefault("state", {})["id_permintaan"] = id_permintaan
        mulai = time.perf_counter()
        status_akhir = 500
        metode = scope.get("method", "GET")
        jalur_log = sensor_jalur_log(scope.get("path", "/"))

        content_length = None
        for nama, nilai in scope.get("headers", []):
            if nama.lower() == b"content-length":
                content_length = nilai
                break
        if content_length is not None:
            try:
                if int(content_length) > batas:
                    status_akhir = 413
                    await self._kirim_413(send, id_permintaan, batas)
                    self._catat_log(id_permintaan, metode, jalur_log, status_akhir, mulai)
                    return
            except ValueError:
                pass

        terkirim = False
        perlu_buffer = metode not in ("GET", "HEAD", "OPTIONS")
        semua_badan = b""
        if perlu_buffer:
            potongan: list[bytes] = []
            total_byte = 0
            while True:
                pesan: Message = await receive()
                if pesan["type"] != "http.request":
                    break
                badan = pesan.get("body", b"")
                total_byte += len(badan)
                if total_byte > batas:
                    status_akhir = 413
                    await self._kirim_413(send, id_permintaan, batas)
                    self._catat_log(id_permintaan, metode, jalur_log, status_akhir, mulai)
                    return
                potongan.append(badan)
                if not pesan.get("more_body", False):
                    break
            semua_badan = b"".join(potongan)

        async def receive_ulang() -> Message:
            nonlocal terkirim
            if not terkirim:
                terkirim = True
                return {"type": "http.request", "body": semua_badan, "more_body": False}
            return await receive()

        penerima = receive_ulang if perlu_buffer else receive

        async def send_bungkus(pesan: Message) -> None:
            nonlocal status_akhir
            if pesan["type"] == "http.response.start":
                status_akhir = int(pesan["status"])
                headers = list(pesan.get("headers", []))
                headers.append((b"x-request-id", id_permintaan.encode("ascii")))
                headers.append((b"x-content-type-options", b"nosniff"))
                pesan = {**pesan, "headers": headers}
            await send(pesan)

        try:
            await self.app(scope, penerima, send_bungkus)
        finally:
            self._catat_log(id_permintaan, metode, jalur_log, status_akhir, mulai)

    def _catat_log(
        self,
        id_permintaan: str,
        metode: str,
        jalur_log: str,
        status: int,
        mulai: float,
    ) -> None:
        durasi_ms = (time.perf_counter() - mulai) * 1000.0
        logger.info(
            "permintaan id=%s metode=%s jalur=%s status=%d durasi_ms=%.1f",
            id_permintaan,
            metode,
            jalur_log,
            status,
            durasi_ms,
        )


def pasang_middleware_keamanan(app: FastAPI, max_body_bytes: int | None = None) -> None:
    """Pasang middleware keamanan pada aplikasi FastAPI."""
    app.add_middleware(MiddlewareKeamanan, max_body_bytes=max_body_bytes)
