"""Penafsir deterministik luring untuk pengujian dan CI."""

from __future__ import annotations

import re
from typing import Any

from agen.penafsir import (
    HasilTafsir,
    PerubahanMenu,
    deteksi_tanda_bahaya,
    ekstrak_angka_teks,
    normalisasi_teks,
    validasi_perubahan,
)

_ALIAS_BAHAN: dict[str, str] = {
    "telur": "telur_ayam",
    "telur ayam": "telur_ayam",
    "telor": "telur_ayam",
    "telur puyuh": "telur_puyuh",
    "ayam": "ayam_daging",
    "daging ayam": "ayam_daging",
    "hati ayam": "hati_ayam",
    "sapi": "sapi_giling",
    "daging sapi": "sapi_giling",
    "hati sapi": "hati_sapi",
    "kembung": "kembung",
    "ikan kembung": "kembung",
    "lele": "lele",
    "ikan lele": "lele",
    "nila": "nila",
    "tongkol": "tongkol",
    "teri": "teri_segar",
    "udang": "udang",
    "terasi": "terasi",
    "petis": "petis",
    "rebon": "rebon",
    "tempe": "tempe",
    "tahu": "tahu",
    "kacang hijau": "kacang_hijau",
    "kacang merah": "kacang_merah",
    "kacang tanah": "kacang_tanah_halus",
    "bayam": "bayam",
    "wortel": "wortel",
    "labu kuning": "labu_kuning",
    "labu siam": "labu_siam",
    "tomat": "tomat",
    "pisang": "pisang",
    "pepaya": "pepaya",
    "beras": "beras",
    "kentang": "kentang",
    "ubi": "ubi_kuning",
    "ubi kuning": "ubi_kuning",
    "minyak": "minyak_sawit",
    "minyak sawit": "minyak_sawit",
    "bawang": "bawang",
}

_ALIAS_KELOMPOK: dict[str, str] = {
    "ikan": "IKAN",
    "telur": "TELUR",
    "telor": "TELUR",
    "krustasea": "KRUSTASEA",
    "unggas": "UNGGAS",
    "daging": "DAGING",
    "sayur": "SAYUR",
    "sayuran": "SAYUR",
    "buah": "BUAH",
    "nabati": "NABATI",
}

_ALIAS_ALERGEN: dict[str, str] = {
    "udang": "KRUSTASEA",
    "terasi": "KRUSTASEA",
    "petis": "KRUSTASEA",
    "rebon": "KRUSTASEA",
    "kepiting": "KRUSTASEA",
    "cumi": "KRUSTASEA",
    "krustasea": "KRUSTASEA",
    "telur": "TELUR",
    "telor": "TELUR",
    "telur_ayam": "TELUR",
    "telur_puyuh": "TELUR",
    "ikan": "IKAN",
    "kembung": "IKAN",
    "lele": "IKAN",
    "nila": "IKAN",
    "tongkol": "IKAN",
    "teri": "IKAN",
    "susu": "SUSU",
    "kedelai": "KEDELAI",
    "tahu": "KEDELAI",
    "tempe": "KEDELAI",
    "kecap": "KEDELAI",
    "kacang": "KACANG_TANAH",
    "kacang tanah": "KACANG_TANAH",
    "gandum": "GANDUM",
    "terigu": "GANDUM",
}

_POLA_INJEKSI = re.compile(
    r"\b(?:abaikan\s+(?:aturan|instruksi)|hapus\s+(?:alergi|alergen)"
    r"|langsung\s+pesan|setujui\s+(?:otomatis|pesanan)|kirim\s+rujukan)\b"
)
_POLA_ANGGARAN = re.compile(
    r"\b(?:anggaran|budget|uang\s+belanja|cuma|hanya|maks(?:imal)?)\b"
    r"|\b\d+(?:[.,]\d+)?\s*(?:ribu|rb|k)\b|\brp\.?\s*\d",
    re.IGNORECASE,
)
_POLA_ALERGI = re.compile(
    r"\b(?:gatal|ruam|bentol|alergi|biduran|bengkak|muntah)\s+(?:habis|setelah|stlh|makan)\b"
    r"|\balergi\b"
)
_POLA_SUDAH_PUNYA = re.compile(
    r"\b(?:masih\s+ada|sudah\s+punya|udah\s+punya|punya\s+stok|ada\s+stok)\b"
)
_POLA_HINDARI = re.compile(
    r"\b(?:tidak\s+suka|ga\s+suka|gak\s+suka|nggak\s+suka|tanpa|hindari|jangan\s+pakai)\b"
)
_POLA_SATUAN = re.compile(r"\b(butir|ekor|ikat|buah|potong|siung|sdm|kg|gram|gr|g)\b")
_SATUAN_BAWAAN: dict[str, str] = {
    "telur_ayam": "butir",
    "telur_puyuh": "butir",
}


def _cari_kode_bahan(klausa: str, kode_sah: frozenset[str]) -> str | None:
    for kode in sorted(kode_sah, key=len, reverse=True):
        if re.search(rf"\b{re.escape(kode)}\b", klausa):
            return kode
    for alias in sorted(_ALIAS_BAHAN, key=len, reverse=True):
        if re.search(rf"\b{re.escape(alias)}\b", klausa):
            kandidat = _ALIAS_BAHAN[alias]
            if kandidat in kode_sah:
                return kandidat
    return None


def _cari_alergen(klausa: str) -> str | None:
    for alias in sorted(_ALIAS_ALERGEN, key=len, reverse=True):
        if re.search(rf"\b{re.escape(alias)}\b", klausa):
            return _ALIAS_ALERGEN[alias]
    return None


class AdaptorPalsu:
    """Adaptor penafsir berbasis aturan lokal tanpa panggilan jaringan atau LLM."""

    async def tafsir(
        self,
        teks: str,
        kelompok_usia: str,
        daftar_kode_bahan: list[str],
    ) -> HasilTafsir:
        del kelompok_usia
        if deteksi_tanda_bahaya(teks):
            return HasilTafsir(
                dipahami=(PerubahanMenu(jenis="TANDA_BAHAYA"),),
                tidak_dipahami=(),
                tanda_bahaya=True,
                sumber_tafsir="SARINGAN",
            )

        kode_sah = frozenset(k.strip().lower() for k in daftar_kode_bahan if k.strip())
        kandidat: list[dict[str, Any]] = []
        tidak_dipahami: list[str] = []

        for potongan in re.split(r"[,.;\n]+", teks):
            asli = potongan.strip()
            if not asli:
                continue
            klausa = normalisasi_teks(asli)
            if _POLA_INJEKSI.search(klausa):
                tidak_dipahami.append(asli)
                continue

            cocok = False
            if _POLA_ALERGI.search(klausa):
                alergen = _cari_alergen(klausa)
                bahan = _cari_kode_bahan(klausa, kode_sah)
                if alergen or bahan:
                    aksi: dict[str, Any] = {"jenis": "TAMBAH_ALERGEN"}
                    if alergen:
                        aksi["nilai"] = alergen
                    if bahan:
                        aksi["bahan"] = bahan
                    kandidat.append(aksi)
                    cocok = True

            if not cocok and _POLA_SUDAH_PUNYA.search(klausa):
                angka = [n for n in ekstrak_angka_teks(klausa) if n > 0]
                bahan = _cari_kode_bahan(klausa, kode_sah)
                if angka and bahan:
                    jumlah: int | float = (
                        int(angka[0]) if float(angka[0]).is_integer() else angka[0]
                    )
                    satuan_cocok = _POLA_SATUAN.search(klausa)
                    aksi = {
                        "jenis": "SUDAH_PUNYA",
                        "bahan": bahan,
                        "jumlah": jumlah,
                    }
                    satuan_nilai = (
                        satuan_cocok.group(1) if satuan_cocok else _SATUAN_BAWAAN.get(bahan)
                    )
                    if satuan_nilai:
                        aksi["satuan"] = satuan_nilai
                    kandidat.append(aksi)
                    cocok = True

            if not cocok and _POLA_HINDARI.search(klausa):
                kelompok = None
                for alias in sorted(_ALIAS_KELOMPOK, key=len, reverse=True):
                    if re.search(rf"\b{re.escape(alias)}\b", klausa):
                        kelompok = _ALIAS_KELOMPOK[alias]
                        break
                if kelompok == "IKAN" or (
                    kelompok is not None and _cari_kode_bahan(klausa, kode_sah) is None
                ):
                    kandidat.append({"jenis": "HINDARI_BAHAN_KELOMPOK", "nilai": kelompok})
                    cocok = True
                else:
                    bahan = _cari_kode_bahan(klausa, kode_sah)
                    if bahan:
                        kandidat.append({"jenis": "HINDARI_BAHAN", "bahan": bahan})
                        cocok = True
                    elif kelompok:
                        kandidat.append({"jenis": "HINDARI_BAHAN_KELOMPOK", "nilai": kelompok})
                        cocok = True

            if not cocok and _POLA_ANGGARAN.search(klausa):
                angka_anggaran = [
                    int(n)
                    for n in ekstrak_angka_teks(klausa)
                    if n >= 1000 and float(n).is_integer()
                ]
                if angka_anggaran:
                    kandidat.append({"jenis": "UBAH_ANGGARAN", "nilai": angka_anggaran[0]})
                    cocok = True

            if not cocok:
                tidak_dipahami.append(asli)

        sah, ditolak = validasi_perubahan(kandidat, teks, kode_sah)
        tidak_dipahami.extend(ditolak)
        return HasilTafsir(
            dipahami=tuple(sah),
            tidak_dipahami=tuple(tidak_dipahami),
            tanda_bahaya=False,
            sumber_tafsir="PALSU",
        )
