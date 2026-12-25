"""Fungsi murni penerapan perubahan kendala dan perbandingan dua rencana menu."""

from __future__ import annotations

import copy
from collections.abc import Mapping, Sequence
from typing import Any

from agen.penafsir import PerubahanMenu

_SATUAN_GRAM = frozenset({"g", "gram", "gr"})
_SATUAN_KG = frozenset({"kg", "kilogram"})


def _tambah_unik(daftar: list[str], item: str) -> None:
    if item not in daftar:
        daftar.append(item)


def _norm_item(item: PerubahanMenu | Mapping[str, Any]) -> dict[str, Any]:
    if isinstance(item, PerubahanMenu):
        return item.ke_dict()
    return dict(item)


def _hitung_gram(
    bahan: str,
    jumlah: int | float,
    satuan: str | None,
    gram_per_satuan: dict[str, float] | None,
) -> tuple[int, str | None]:
    sat = satuan.strip().lower() if isinstance(satuan, str) else ""
    if sat in _SATUAN_GRAM:
        return int(round(float(jumlah))), None
    if sat in _SATUAN_KG:
        return int(round(float(jumlah) * 1000.0)), None
    if gram_per_satuan and bahan in gram_per_satuan:
        return int(round(float(jumlah) * float(gram_per_satuan[bahan]))), None
    return int(round(float(jumlah) * 100.0)), (
        f"Satuan untuk {bahan} tidak memiliki rasio gram; memakai perkiraan 100 g per satuan."
    )


def terapkan_perubahan(
    kendala_lama: dict[str, Any],
    perubahan: Sequence[dict[str, Any] | PerubahanMenu],
    anggaran_awal_rp: int,
    peta_alergen_bahan: dict[str, list[str]],
    gram_per_satuan: dict[str, float] | None = None,
) -> tuple[dict[str, Any], int, list[str]]:
    """Terapkan perubahan secara monoton (tidak pernah menghapus alergen/larangan)."""
    kendala_baru: dict[str, Any] = copy.deepcopy(kendala_lama)
    alergen_lama = [str(a).upper() for a in kendala_lama.get("alergen_dibuang", [])]
    hindari_lama = [str(b).lower() for b in kendala_lama.get("bahan_dihindari", [])]
    dilarang_lama = [str(b).lower() for b in kendala_lama.get("bahan_dilarang", [])]

    alergen_dibuang: list[str] = list(dict.fromkeys(alergen_lama))
    bahan_dihindari: list[str] = list(dict.fromkeys(hindari_lama))
    bahan_dilarang: list[str] = list(dict.fromkeys(dilarang_lama))
    stok_rumah: list[dict[str, Any]] = [
        dict(entri) for entri in kendala_baru.get("stok_rumah", []) if isinstance(entri, Mapping)
    ]

    peta_atas = {k.upper(): [str(b).lower() for b in v] for k, v in peta_alergen_bahan.items()}
    anggaran_baru = int(anggaran_awal_rp)
    peringatan: list[str] = []

    for mentah in perubahan:
        item = _norm_item(mentah)
        jenis = item.get("jenis")
        if jenis == "HINDARI_BAHAN":
            bahan = item.get("bahan") or item.get("nilai")
            if isinstance(bahan, str) and bahan.strip():
                _tambah_unik(bahan_dihindari, bahan.strip().lower())
        elif jenis == "HINDARI_BAHAN_KELOMPOK":
            kelompok = item.get("nilai")
            if isinstance(kelompok, str) and kelompok.strip():
                kode_kel = kelompok.strip().upper()
                terkait = peta_atas.get(kode_kel, [])
                for bahan in terkait:
                    _tambah_unik(bahan_dihindari, bahan)
                if not terkait:
                    peringatan.append(
                        f"Kelompok {kode_kel} belum memiliki daftar bahan di peta referensi."
                    )
        elif jenis == "SUDAH_PUNYA":
            bahan = item.get("bahan")
            jumlah = item.get("jumlah")
            if (
                isinstance(bahan, str)
                and bahan.strip()
                and isinstance(jumlah, (int, float))
                and not isinstance(jumlah, bool)
                and jumlah > 0
            ):
                kode_b = bahan.strip().lower()
                gram, cat = _hitung_gram(kode_b, jumlah, item.get("satuan"), gram_per_satuan)
                if cat:
                    peringatan.append(cat)
                ditemukan = False
                for entri in stok_rumah:
                    if str(entri.get("bahan", "")).lower() == kode_b:
                        entri["bahan"] = kode_b
                        entri["gram"] = gram
                        ditemukan = True
                        break
                if not ditemukan:
                    stok_rumah.append({"bahan": kode_b, "gram": gram})
        elif jenis == "UBAH_ANGGARAN":
            nilai = item.get("nilai")
            if isinstance(nilai, (int, float)) and not isinstance(nilai, bool) and nilai > 0:
                anggaran_baru = int(round(float(nilai)))
            else:
                peringatan.append(f"Anggaran diabaikan karena tidak sah: {nilai}")
        elif jenis == "TAMBAH_ALERGEN":
            nilai = item.get("nilai")
            bahan = item.get("bahan")
            if isinstance(nilai, str) and nilai.strip():
                alergen = nilai.strip().upper()
                _tambah_unik(alergen_dibuang, alergen)
                for b in peta_atas.get(alergen, []):
                    _tambah_unik(bahan_dilarang, b)
                peringatan.append(f"Alergen {alergen} ditambahkan; buka pertanyaan reaksi anak.")
            if isinstance(bahan, str) and bahan.strip():
                kode_b = bahan.strip().lower()
                _tambah_unik(bahan_dilarang, kode_b)
                peringatan.append(
                    f"Bahan {kode_b} ditambahkan ke daftar dilarang; buka pertanyaan reaksi anak."
                )
        elif jenis == "TANDA_BAHAYA":
            peringatan.append(
                "Tanda bahaya terdeteksi; hentikan perubahan menu dan buka layar tanda bahaya."
            )
        else:
            peringatan.append(f"Perubahan tidak diizinkan dan diabaikan: {jenis}")

    for a in alergen_lama:
        _tambah_unik(alergen_dibuang, a)
    for b in hindari_lama:
        _tambah_unik(bahan_dihindari, b)
    for b in dilarang_lama:
        _tambah_unik(bahan_dilarang, b)

    kendala_baru["alergen_dibuang"] = alergen_dibuang
    kendala_baru["bahan_dihindari"] = bahan_dihindari
    kendala_baru["bahan_dilarang"] = bahan_dilarang
    kendala_baru["stok_rumah"] = stok_rumah
    return kendala_baru, anggaran_baru, peringatan


def _kumpul_bahan(rencana: Mapping[str, Any]) -> set[str]:
    hasil: set[str] = set()
    for kelompok in rencana.get("belanja", []):
        if isinstance(kelompok, Mapping):
            for item in kelompok.get("item", []):
                if isinstance(item, Mapping) and item.get("bahan"):
                    hasil.add(str(item["bahan"]).lower())
    return hasil


def _hitung_hari_hewani(rencana: Mapping[str, Any]) -> int:
    nilai = rencana.get("hari_hewani")
    if isinstance(nilai, int) and not isinstance(nilai, bool):
        return nilai

    hari_list = rencana.get("hari", [])
    if isinstance(hari_list, Sequence) and not isinstance(hari_list, (str, bytes)):
        jumlah = 0
        ada_penanda = False
        for hari in hari_list:
            if not isinstance(hari, Mapping):
                continue
            if "hewani" in hari:
                ada_penanda = True
                if hari["hewani"]:
                    jumlah += 1
                continue
            sajian_list = hari.get("sajian", [])
            if isinstance(sajian_list, Sequence):
                for s in sajian_list:
                    if isinstance(s, Mapping) and ("hewani" in s or "mengandung_hewani" in s):
                        ada_penanda = True
                if any(
                    isinstance(s, Mapping) and (s.get("hewani") or s.get("mengandung_hewani"))
                    for s in sajian_list
                ):
                    jumlah += 1
        if ada_penanda:
            return jumlah

    tanggal_hewani: set[str] = set()
    for kelompok in rencana.get("belanja", []):
        if not isinstance(kelompok, Mapping):
            continue
        tgl = str(kelompok.get("tanggal", ""))
        for item in kelompok.get("item", []):
            if isinstance(item, Mapping) and (
                item.get("kelompok") == "HEWANI" or item.get("jenis_hewani")
            ):
                if tgl:
                    tanggal_hewani.add(tgl)
    return len(tanggal_hewani)


def bandingkan_rencana(lama: dict[str, Any], baru: dict[str, Any]) -> dict[str, Any]:
    """Bandingkan biaya, hari hewani, serta bahan masuk dan keluar dua rencana."""
    bahan_lama = _kumpul_bahan(lama)
    bahan_baru = _kumpul_bahan(baru)
    return {
        "selisih_rp": int(baru.get("total_rp", 0)) - int(lama.get("total_rp", 0)),
        "hari_hewani": [_hitung_hari_hewani(lama), _hitung_hari_hewani(baru)],
        "bahan_keluar": sorted(bahan_lama - bahan_baru),
        "bahan_masuk": sorted(bahan_baru - bahan_lama),
    }
