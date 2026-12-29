"""Adaptor penafsir Anthropic (AsyncAnthropic) dengan alat ketat dan batas 8 detik."""

from __future__ import annotations

import asyncio
import os
import time
from typing import Any

import anthropic
from anthropic import AsyncAnthropic
from anthropic.types import ToolChoiceToolParam, ToolParam

from agen.penafsir import (
    ALERGEN_SAH,
    INSTRUKSI_SISTEM,
    JENIS_PERUBAHAN_SAH,
    AiTidakTersediaError,
    HasilTafsir,
    PerubahanMenu,
    deteksi_tanda_bahaya,
    validasi_perubahan,
)

MODEL_BAWAAN = "claude-haiku-5-5"
BATAS_WAKTU_TOTAL_DETIK = 8.0
MAKS_TOKEN_KELUARAN = 512
NAMA_ALAT = "ubah_kendala"


def _bangun_skema_alat(daftar_kode_bahan: list[str]) -> ToolParam:
    kode_bersih = sorted({k.strip().lower() for k in daftar_kode_bahan if k.strip()})
    skema_bahan: dict[str, Any] = {"type": ["string", "null"]}
    if kode_bersih:
        skema_bahan["enum"] = [*kode_bersih, None]

    return {
        "name": NAMA_ALAT,
        "description": (
            "Ubah permintaan pengasuh menjadi daftar perubahan kendala terstruktur. "
            "Tidak boleh menghapus alergen, memesan, menyetujui, atau mengirim rujukan."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["dipahami", "tidak_dipahami", "tanda_bahaya"],
            "properties": {
                "dipahami": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "additionalProperties": False,
                        "required": ["jenis", "nilai", "bahan", "jumlah", "satuan"],
                        "properties": {
                            "jenis": {
                                "type": "string",
                                "enum": sorted(JENIS_PERUBAHAN_SAH),
                            },
                            "nilai": {
                                "type": ["string", "integer", "null"],
                                "description": (
                                    "Kode kelompok/alergen "
                                    f"({', '.join(sorted(ALERGEN_SAH))}) atau anggaran bulat."
                                ),
                            },
                            "bahan": skema_bahan,
                            "jumlah": {"type": ["number", "null"]},
                            "satuan": {"type": ["string", "null"]},
                        },
                    },
                },
                "tidak_dipahami": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "tanda_bahaya": {"type": "boolean"},
            },
        },
    }


def _ekstrak_masukan_alat(respons: Any) -> dict[str, Any] | None:
    blok_list = getattr(respons, "content", None) or []
    for blok in blok_list:
        if getattr(blok, "type", None) == "tool_use" and getattr(blok, "name", None) == NAMA_ALAT:
            masukan = getattr(blok, "input", None)
            if isinstance(masukan, dict):
                return masukan
    return None


def _bersihkan_item_alat(mentah: Any) -> dict[str, Any] | None:
    if not isinstance(mentah, dict):
        return None
    return {k: v for k, v in mentah.items() if v is not None}


class AdaptorAnthropic:
    """Penafsir berbasis Anthropic AsyncAnthropic; hanya mengirim teks, usia, dan katalog."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str = MODEL_BAWAAN,
        batas_waktu_detik: float = BATAS_WAKTU_TOTAL_DETIK,
        client: AsyncAnthropic | None = None,
    ) -> None:
        self._api_key = api_key if api_key is not None else os.environ.get("ANTHROPIC_API_KEY", "")
        self._model = model
        self._batas_waktu_detik = float(batas_waktu_detik)
        self._client = client

    def _ambil_client(self) -> AsyncAnthropic:
        if self._client is not None:
            return self._client
        if not self._api_key:
            raise AiTidakTersediaError("Kunci API Anthropic tidak tersedia.")
        self._client = AsyncAnthropic(api_key=self._api_key, max_retries=0)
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
        alat = _bangun_skema_alat(kode_bersih)
        pilihan_alat: ToolChoiceToolParam = {
            "type": "tool",
            "name": NAMA_ALAT,
            "disable_parallel_tool_use": True,
        }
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
                    sisa = max(0.1, tenggat - time.monotonic())
                    konten_pesan = (
                        pesan_pengguna
                        if not catatan_ulang
                        else (f"{pesan_pengguna}\nperbaiki_skema: {catatan_ulang}")
                    )
                    respons = await client.messages.create(
                        model=self._model,
                        max_tokens=MAKS_TOKEN_KELUARAN,
                        system=INSTRUKSI_SISTEM,
                        tools=[alat],
                        tool_choice=pilihan_alat,
                        messages=[{"role": "user", "content": konten_pesan}],
                        timeout=sisa,
                    )
                    masukan = _ekstrak_masukan_alat(respons)
                    if masukan is None:
                        catatan_ulang = "Wajib panggil alat ubah_kendala."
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
                        bersih = _bersihkan_item_alat(item)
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
        except anthropic.APIError as exc:
            raise AiTidakTersediaError(f"Galat penyedia AI: {type(exc).__name__}") from exc

        raise AiTidakTersediaError(
            "Keluaran AI tidak sesuai skema setelah percobaan ulang."
            + (f" ({len(tidak_dipahami_akhir)} catatan)" if tidak_dipahami_akhir else "")
        )
