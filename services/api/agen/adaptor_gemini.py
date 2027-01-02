"""Adaptor penafsir Gemini (google-genai) dengan JSON terstruktur ketat dan batas 8 detik."""

from __future__ import annotations

import asyncio
import json
import os
import time
from typing import Any

from google import genai
from google.genai import errors, types

from agen.penafsir import (
    ALERGEN_SAH,
    INSTRUKSI_SISTEM,
    JENIS_PERUBAHAN_SAH,
    KELOMPOK_BAHAN_SAH,
    AiTidakTersediaError,
    HasilTafsir,
    PerubahanMenu,
    deteksi_tanda_bahaya,
    validasi_perubahan,
)

MODEL_BAWAAN = "gemini-3.5-flash-lite"
THINKING_LEVEL_BAWAAN = "low"
BATAS_WAKTU_TOTAL_DETIK = 8.0
BATAS_DEADLINE_SERVER_MIN_MS = 10_000
MAKS_TOKEN_KELUARAN = 1024

_PETA_THINKING: dict[str, types.ThinkingLevel] = {
    "minimal": types.ThinkingLevel.MINIMAL,
    "low": types.ThinkingLevel.LOW,
    "medium": types.ThinkingLevel.MEDIUM,
    "high": types.ThinkingLevel.HIGH,
    "xhigh": types.ThinkingLevel.XHIGH,
}


def _resolusi_thinking_level(level: str) -> types.ThinkingLevel:
    kunci = level.strip().lower()
    if kunci not in _PETA_THINKING:
        raise ValueError(
            f"AI_THINKING_LEVEL tidak sah: {level!r} (pilihan: {sorted(_PETA_THINKING)})"
        )
    return _PETA_THINKING[kunci]


def _bangun_skema_json(daftar_kode_bahan: list[str]) -> dict[str, Any]:
    """Skema JSON ketat kompatibel Gemini Developer API (tanpa additionalProperties)."""
    kode_bersih = sorted({k.strip().lower() for k in daftar_kode_bahan if k.strip()})
    skema_bahan: dict[str, Any] = {"type": ["string", "null"]}
    if kode_bersih:
        skema_bahan["enum"] = [*kode_bersih, None]
    kode_teks_sah = sorted(ALERGEN_SAH | KELOMPOK_BAHAN_SAH)
    return {
        "type": "object",
        "required": ["dipahami", "tidak_dipahami", "tanda_bahaya"],
        "properties": {
            "dipahami": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": [
                        "jenis",
                        "nilai_teks",
                        "nilai_anggaran",
                        "bahan",
                        "jumlah",
                        "satuan",
                    ],
                    "properties": {
                        "jenis": {"type": "string", "enum": sorted(JENIS_PERUBAHAN_SAH)},
                        "nilai_teks": {
                            "type": ["string", "null"],
                            "enum": [*kode_teks_sah, None],
                            "description": (
                                "Diisi untuk HINDARI_BAHAN_KELOMPOK atau TAMBAH_ALERGEN."
                            ),
                        },
                        "nilai_anggaran": {
                            "type": ["integer", "null"],
                            "description": "Diisi anggaran rupiah bulat untuk UBAH_ANGGARAN.",
                        },
                        "bahan": skema_bahan,
                        "jumlah": {"type": ["number", "null"]},
                        "satuan": {"type": ["string", "null"]},
                    },
                },
            },
            "tidak_dipahami": {"type": "array", "items": {"type": "string"}},
            "tanda_bahaya": {"type": "boolean"},
        },
    }


def _ekstrak_json_respons(respons: Any) -> dict[str, Any] | None:
    teks = getattr(respons, "text", None)
    if not isinstance(teks, str) or not teks.strip():
        return None
    bersih = teks.strip()
    if bersih.startswith("```"):
        baris = bersih.splitlines()
        if len(baris) >= 3 and baris[-1].strip() == "```":
            bersih = "\n".join(baris[1:-1]).strip()
    try:
        data = json.loads(bersih)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def _bersihkan_item_json(mentah: Any) -> dict[str, Any] | None:
    if not isinstance(mentah, dict):
        return None
    jenis = mentah.get("jenis")
    hasil: dict[str, Any] = {}
    if jenis is not None:
        hasil["jenis"] = jenis
    nilai_teks = mentah.get("nilai_teks")
    nilai_anggaran = mentah.get("nilai_anggaran")
    nilai_langsung = mentah.get("nilai")
    if jenis == "UBAH_ANGGARAN":
        if nilai_anggaran is not None:
            hasil["nilai"] = nilai_anggaran
        elif nilai_langsung is not None:
            hasil["nilai"] = nilai_langsung
    elif nilai_teks is not None:
        hasil["nilai"] = nilai_teks
    elif nilai_langsung is not None:
        hasil["nilai"] = nilai_langsung
    elif nilai_anggaran is not None:
        hasil["nilai"] = nilai_anggaran
    for kunci in ("bahan", "jumlah", "satuan"):
        if mentah.get(kunci) is not None:
            hasil[kunci] = mentah[kunci]
    return hasil


class AdaptorGemini:
    """Penafsir berbasis Google GenAI SDK; hanya mengirim teks, usia, dan katalog."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str = MODEL_BAWAAN,
        thinking_level: str = THINKING_LEVEL_BAWAAN,
        batas_waktu_detik: float = BATAS_WAKTU_TOTAL_DETIK,
        client: genai.Client | None = None,
    ) -> None:
        self._api_key = api_key if api_key is not None else os.environ.get("GEMINI_API_KEY", "")
        self._model = model
        self._thinking_level = _resolusi_thinking_level(thinking_level)
        self._batas_waktu_detik = float(batas_waktu_detik)
        self._client = client

    def _ambil_client(self) -> genai.Client:
        if self._client is not None:
            return self._client
        if not self._api_key:
            raise AiTidakTersediaError("Kunci API Gemini tidak tersedia.")
        self._client = genai.Client(
            api_key=self._api_key,
            http_options=types.HttpOptions(
                timeout=max(BATAS_DEADLINE_SERVER_MIN_MS, int(self._batas_waktu_detik * 1000)),
                retry_options=types.HttpRetryOptions(attempts=1),
            ),
        )
        return self._client

    async def tafsir(
        self,
        teks: str,
        kelompok_usia: str,
        daftar_kode_bahan: list[str],
    ) -> HasilTafsir:
        if deteksi_tanda_bahaya(teks):
            return HasilTafsir(
                dipahami=(PerubahanMenu(jenis="TANDA_BAHAYA"),),
                tidak_dipahami=(),
                tanda_bahaya=True,
                sumber_tafsir="SARINGAN",
            )

        client = self._ambil_client()
        kode_bersih = sorted({k.strip().lower() for k in daftar_kode_bahan if k.strip()})
        skema = _bangun_skema_json(kode_bersih)
        pesan_pengguna = (
            f"kelompok_usia: {kelompok_usia}\n"
            f"daftar_kode_bahan: {', '.join(kode_bersih)}\n"
            f"teks_pengasuh: {teks}"
        )

        mulai = time.monotonic()
        tenggat = mulai + self._batas_waktu_detik
        catatan_ulang = ""
        tidak_dipahami_akhir: list[str] = []

        try:
            async with asyncio.timeout(self._batas_waktu_detik):
                for percobaan in range(2):
                    if tenggat - time.monotonic() <= 0.1:
                        raise TimeoutError("Batas waktu AI habis.")
                    konten_pesan = (
                        pesan_pengguna
                        if not catatan_ulang
                        else f"{pesan_pengguna}\nperbaiki_skema: {catatan_ulang}"
                    )
                    konfig = types.GenerateContentConfig(
                        system_instruction=INSTRUKSI_SISTEM,
                        response_mime_type="application/json",
                        response_json_schema=skema,
                        temperature=0.0,
                        max_output_tokens=MAKS_TOKEN_KELUARAN,
                        thinking_config=types.ThinkingConfig(
                            thinking_level=self._thinking_level,
                        ),
                    )
                    respons = await client.aio.models.generate_content(
                        model=self._model,
                        contents=konten_pesan,
                        config=konfig,
                    )
                    masukan = _ekstrak_json_respons(respons)
                    if masukan is None:
                        catatan_ulang = "Wajib keluarkan objek JSON sesuai skema."
                        continue

                    raw_dipahami = masukan.get("dipahami")
                    raw_tidak = masukan.get("tidak_dipahami")
                    tanda_bahaya_llm = masukan.get("tanda_bahaya")
                    if (
                        not isinstance(raw_dipahami, list)
                        or not isinstance(raw_tidak, list)
                        or not isinstance(tanda_bahaya_llm, bool)
                    ):
                        catatan_ulang = "Tipe keluaran tidak sesuai skema."
                        continue

                    tidak_dipahami = [str(x).strip() for x in raw_tidak if str(x).strip()]
                    kandidat: list[dict[str, Any]] = []
                    skema_item_rusak = False
                    for item in raw_dipahami:
                        bersih = _bersihkan_item_json(item)
                        if bersih is None:
                            skema_item_rusak = True
                            break
                        kandidat.append(bersih)
                    if skema_item_rusak:
                        catatan_ulang = "Setiap item dipahami harus berupa objek sah."
                        continue

                    sah, ditolak = validasi_perubahan(kandidat, teks, kode_bersih)
                    if ditolak and percobaan == 0:
                        catatan_ulang = "; ".join(ditolak)[:240]
                        tidak_dipahami_akhir = tidak_dipahami + ditolak
                        continue

                    tanda_bahaya = tanda_bahaya_llm or any(p.jenis == "TANDA_BAHAYA" for p in sah)
                    if tanda_bahaya:
                        return HasilTafsir(
                            dipahami=(PerubahanMenu(jenis="TANDA_BAHAYA"),),
                            tidak_dipahami=(),
                            tanda_bahaya=True,
                            sumber_tafsir="AI",
                        )

                    return HasilTafsir(
                        dipahami=tuple(sah),
                        tidak_dipahami=tuple(tidak_dipahami + ditolak),
                        tanda_bahaya=False,
                        sumber_tafsir="AI",
                    )
        except TimeoutError as exc:
            raise AiTidakTersediaError("Permintaan AI melebihi batas waktu.") from exc
        except errors.APIError as exc:
            kode_err = getattr(exc, "code", None)
            label = f"{type(exc).__name__}({kode_err})" if kode_err else type(exc).__name__
            raise AiTidakTersediaError(f"Galat penyedia AI: {label}") from exc

        raise AiTidakTersediaError(
            "Keluaran AI tidak sesuai skema setelah percobaan ulang."
            + (f" ({len(tidak_dipahami_akhir)} catatan)" if tidak_dipahami_akhir else "")
        )
