"""Penjadwal deterministik resep dalam blok belanja ke hari 1..7."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta

from .konstanta import (
    BAHAN_MINYAK,
    HARI_RENCANA,
    MAKAN_UTAMA_MIN,
    MINYAK_MAKS_G,
    NUTRIEN_ENERGI,
    NUTRIEN_SENG,
    SENG_MAKS_MG,
    SLOT_MAKAN,
    VIT_A_PRAFORM_MAKS_MCG,
)
from .saring import daya_simpan_resep, hitung_gram_sajian, nilai_vit_a_per_100g
from .tipe import BahanInfo, HariMenu, ResepInfo, SajianHari, SolverLamaError

_EPS = 1e-6


@dataclass(frozen=True, slots=True)
class _ItemJadwal:
    resep: ResepInfo
    porsi: float
    tahan: int
    hewani: bool
    energi: float
    seng: float
    vit_a: float
    minyak: float


def _info_sajian(
    resep: ResepInfo,
    porsi: float,
    bahan_by_id: Mapping[int, BahanInfo],
    slot_utama: int,
    punya_kulkas: bool,
) -> _ItemJadwal:
    grams = hitung_gram_sajian(resep, porsi, bahan_by_id, slot_utama)
    tahan = daya_simpan_resep(resep, bahan_by_id, punya_kulkas)
    hewani = any(bahan_by_id[bid].kelompok == "HEWANI" for bid in grams)
    energi = 0.0
    seng = 0.0
    vit_a = 0.0
    minyak = 0.0
    for bid, g in grams.items():
        bahan = bahan_by_id[bid]
        energi += float(bahan.gizi_per_100g.get(NUTRIEN_ENERGI, 0.0)) * g / 100.0
        seng += float(bahan.gizi_per_100g.get(NUTRIEN_SENG, 0.0)) * g / 100.0
        vit_a += nilai_vit_a_per_100g(bahan) * g / 100.0
        if bahan.kode in BAHAN_MINYAK:
            minyak += g
    return _ItemJadwal(
        resep=resep,
        porsi=porsi,
        tahan=tahan,
        hewani=hewani,
        energi=energi,
        seng=seng,
        vit_a=vit_a,
        minyak=minyak,
    )


def _melebihi_ul(seng: float, vit_a: float, minyak: float, ul_zn: float) -> bool:
    return (
        seng > ul_zn + _EPS
        or vit_a > VIT_A_PRAFORM_MAKS_MCG + _EPS
        or minyak > MINYAK_MAKS_G + _EPS
    )


def _luapan_ul(seng: float, vit_a: float, minyak: float, ul_zn: float) -> float:
    return (
        max(0.0, seng - ul_zn) / ul_zn
        + max(0.0, vit_a - VIT_A_PRAFORM_MAKS_MCG) / VIT_A_PRAFORM_MAKS_MCG
        + max(0.0, minyak - MINYAK_MAKS_G) / MINYAK_MAKS_G
    )


def _perbaiki_ul_blok(
    slot_items: list[list[_ItemJadwal]],
    seng_hari: list[float],
    vit_a_hari: list[float],
    minyak_hari: list[float],
    energi_hari: list[float],
    offset: int,
    dur: int,
    ul_zn: float,
) -> None:
    """Perbaikan 1-swap deterministik dalam satu blok untuk menekan luapan UL harian."""
    akhir = offset + dur
    for _ in range(100):
        hari_luap = [
            d
            for d in range(offset, akhir)
            if _melebihi_ul(seng_hari[d], vit_a_hari[d], minyak_hari[d], ul_zn)
        ]
        if not hari_luap:
            return
        berubah = False
        for d1 in hari_luap:
            for i1, it1 in enumerate(slot_items[d1]):
                for d2 in range(offset, akhir):
                    if d2 == d1 or d2 >= offset + min(dur, it1.tahan):
                        continue
                    for i2, it2 in enumerate(slot_items[d2]):
                        if it1.resep.slot != it2.resep.slot:
                            continue
                        if d1 >= offset + min(dur, it2.tahan):
                            continue
                        lama = _luapan_ul(
                            seng_hari[d1], vit_a_hari[d1], minyak_hari[d1], ul_zn
                        ) + _luapan_ul(seng_hari[d2], vit_a_hari[d2], minyak_hari[d2], ul_zn)
                        zn1 = seng_hari[d1] - it1.seng + it2.seng
                        va1 = vit_a_hari[d1] - it1.vit_a + it2.vit_a
                        my1 = minyak_hari[d1] - it1.minyak + it2.minyak
                        zn2 = seng_hari[d2] - it2.seng + it1.seng
                        va2 = vit_a_hari[d2] - it2.vit_a + it1.vit_a
                        my2 = minyak_hari[d2] - it2.minyak + it1.minyak
                        baru = _luapan_ul(zn1, va1, my1, ul_zn) + _luapan_ul(zn2, va2, my2, ul_zn)
                        if baru < lama - 1e-9:
                            slot_items[d1][i1], slot_items[d2][i2] = it2, it1
                            seng_hari[d1], seng_hari[d2] = zn1, zn2
                            vit_a_hari[d1], vit_a_hari[d2] = va1, va2
                            minyak_hari[d1], minyak_hari[d2] = my1, my2
                            energi_hari[d1] += it2.energi - it1.energi
                            energi_hari[d2] += it1.energi - it2.energi
                            berubah = True
                            break
                    if berubah:
                        break
                if berubah:
                    break
            if berubah:
                break
        if not berubah:
            return


def jadwalkan_blok(
    blok: Sequence[int],
    mulai: date,
    sajian_per_blok: Sequence[Sequence[tuple[ResepInfo, float]]],
    bahan_by_id: Mapping[int, BahanInfo],
    kelompok_usia: str,
    minum_asi: bool,
    punya_kulkas: bool,
) -> tuple[HariMenu, ...]:
    """Sebar sajian tiap blok ke hari sambil menjaga daya simpan dan batas UL harian."""
    slot_u, slot_s = SLOT_MAKAN[(kelompok_usia, minum_asi)]
    min_u = MAKAN_UTAMA_MIN[kelompok_usia]
    ul_zn = SENG_MAKS_MG[kelompok_usia]

    slot_items: list[list[_ItemJadwal]] = [[] for _ in range(HARI_RENCANA)]
    energi_hari = [0.0] * HARI_RENCANA
    seng_hari = [0.0] * HARI_RENCANA
    vit_a_hari = [0.0] * HARI_RENCANA
    minyak_hari = [0.0] * HARI_RENCANA
    ada_hewani = [False] * HARI_RENCANA
    hitung_utama = [0] * HARI_RENCANA
    hitung_selingan = [0] * HARI_RENCANA

    offset = 0
    for b_idx, dur in enumerate(blok):
        antrean = [
            _info_sajian(resep, porsi, bahan_by_id, slot_u, punya_kulkas)
            for resep, porsi in sajian_per_blok[b_idx]
        ]
        antrean.sort(
            key=lambda x: (
                x.tahan >= dur,
                x.tahan,
                x.resep.slot != "UTAMA",
                not x.hewani,
                -x.energi,
                x.resep.kode,
                -x.porsi,
            )
        )

        for item in antrean:
            is_utama = item.resep.slot == "UTAMA"
            cap = slot_u if is_utama else slot_s
            batas_hari = offset + min(dur, item.tahan)
            kandidat = [
                d
                for d in range(offset, batas_hari)
                if (hitung_utama[d] if is_utama else hitung_selingan[d]) < cap
            ]
            if not kandidat:
                raise SolverLamaError(
                    "VERIFIKASI",
                    f"Slot makan tidak cukup saat menjadwalkan resep {item.resep.kode}.",
                )
            d = min(
                kandidat,
                key=lambda hari: (
                    1
                    if _melebihi_ul(
                        seng_hari[hari] + item.seng,
                        vit_a_hari[hari] + item.vit_a,
                        minyak_hari[hari] + item.minyak,
                        ul_zn,
                    )
                    else 0,
                    item.hewani and ada_hewani[hari],
                    is_utama and hitung_utama[hari] >= min_u,
                    energi_hari[hari],
                    seng_hari[hari],
                    hari,
                ),
            )
            slot_items[d].append(item)
            energi_hari[d] += item.energi
            seng_hari[d] += item.seng
            vit_a_hari[d] += item.vit_a
            minyak_hari[d] += item.minyak
            if item.hewani:
                ada_hewani[d] = True
            if is_utama:
                hitung_utama[d] += 1
            else:
                hitung_selingan[d] += 1

        _perbaiki_ul_blok(
            slot_items, seng_hari, vit_a_hari, minyak_hari, energi_hari, offset, dur, ul_zn
        )
        offset += dur

    hasil: list[HariMenu] = []
    for d in range(HARI_RENCANA):
        urut = tuple(
            sorted(
                (
                    SajianHari(slot=it.resep.slot, resep=it.resep.kode, porsi=it.porsi)
                    for it in slot_items[d]
                ),
                key=lambda s: (s.slot != "UTAMA", s.resep, -s.porsi),
            )
        )
        hasil.append(HariMenu(tanggal=mulai + timedelta(days=d), sajian=urut))
    return tuple(hasil)
