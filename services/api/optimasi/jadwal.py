"""Penjadwal deterministik resep dalam blok belanja ke hari 1..7."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date, timedelta

from .konstanta import HARI_RENCANA, MAKAN_UTAMA_MIN, NUTRIEN_ENERGI, SLOT_MAKAN
from .saring import daya_simpan_resep, hitung_gram_sajian
from .tipe import BahanInfo, HariMenu, ResepInfo, SajianHari, SolverLamaError


def _info_sajian(
    resep: ResepInfo,
    porsi: float,
    bahan_by_id: Mapping[int, BahanInfo],
    slot_utama: int,
    punya_kulkas: bool,
) -> tuple[int, bool, float]:
    grams = hitung_gram_sajian(resep, porsi, bahan_by_id, slot_utama)
    tahan = daya_simpan_resep(resep, bahan_by_id, punya_kulkas)
    hewani = any(bahan_by_id[bid].kelompok == "HEWANI" for bid in grams)
    energi = sum(
        float(bahan_by_id[bid].gizi_per_100g.get(NUTRIEN_ENERGI, 0.0)) * g / 100.0
        for bid, g in grams.items()
    )
    return tahan, hewani, energi


def jadwalkan_blok(
    blok: Sequence[int],
    mulai: date,
    sajian_per_blok: Sequence[Sequence[tuple[ResepInfo, float]]],
    bahan_by_id: Mapping[int, BahanInfo],
    kelompok_usia: str,
    minum_asi: bool,
    punya_kulkas: bool,
) -> tuple[HariMenu, ...]:
    """Sebar sajian tiap blok ke hari: paling cepat rusak, utama, hewani, energi tertinggi, kode."""
    slot_u, slot_s = SLOT_MAKAN[(kelompok_usia, minum_asi)]
    min_u = MAKAN_UTAMA_MIN[kelompok_usia]

    slot_hari: list[list[SajianHari]] = [[] for _ in range(HARI_RENCANA)]
    energi_hari = [0.0] * HARI_RENCANA
    ada_hewani = [False] * HARI_RENCANA
    hitung_utama = [0] * HARI_RENCANA
    hitung_selingan = [0] * HARI_RENCANA

    offset = 0
    for b_idx, dur in enumerate(blok):
        antrean: list[tuple[ResepInfo, float, int, bool, float]] = []
        for resep, porsi in sajian_per_blok[b_idx]:
            tahan, hewani, energi = _info_sajian(resep, porsi, bahan_by_id, slot_u, punya_kulkas)
            antrean.append((resep, porsi, tahan, hewani, energi))

        antrean.sort(
            key=lambda x: (
                x[2] >= dur,
                x[2],
                x[0].slot != "UTAMA",
                not x[3],
                -x[4],
                x[0].kode,
                -x[1],
            )
        )

        for resep, porsi, tahan, hewani, energi in antrean:
            is_utama = resep.slot == "UTAMA"
            cap = slot_u if is_utama else slot_s
            batas_hari = offset + min(dur, tahan)
            kandidat = [
                d
                for d in range(offset, batas_hari)
                if (hitung_utama[d] if is_utama else hitung_selingan[d]) < cap
            ]
            if not kandidat:
                raise SolverLamaError(
                    "VERIFIKASI",
                    f"Slot makan tidak cukup saat menjadwalkan resep {resep.kode}.",
                )
            d = min(
                kandidat,
                key=lambda hari: (
                    hewani and ada_hewani[hari],
                    is_utama and hitung_utama[hari] >= min_u,
                    energi_hari[hari],
                    hari,
                ),
            )
            slot_hari[d].append(SajianHari(slot=resep.slot, resep=resep.kode, porsi=porsi))
            energi_hari[d] += energi
            if hewani:
                ada_hewani[d] = True
            if is_utama:
                hitung_utama[d] += 1
            else:
                hitung_selingan[d] += 1

        offset += dur

    hasil: list[HariMenu] = []
    for d in range(HARI_RENCANA):
        urut = tuple(
            sorted(
                slot_hari[d],
                key=lambda s: (s.slot != "UTAMA", s.resep, -s.porsi),
            )
        )
        hasil.append(HariMenu(tanggal=mulai + timedelta(days=d), sajian=urut))
    return tuple(hasil)
