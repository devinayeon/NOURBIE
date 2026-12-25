"""Penyaringan deterministik bahan, penawaran, dan resep."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime

from .konstanta import (
    BAHAN_HATI,
    BAHAN_MINYAK,
    HATI_MAKS_G,
    MINYAK_MAKS_G,
    NUTRIEN_VIT_A,
    TEKSTUR_USIA,
    USIA_MIN_KELOMPOK,
    VIT_A_MINYAK_MCG_PER_G,
    tentukan_blok_belanja,
)
from .tipe import BahanInfo, PenawaranInfo, PermintaanMenu, ResepInfo


@dataclass(frozen=True, slots=True)
class HasilSaring:
    bahan_by_id: Mapping[int, BahanInfo]
    bahan_tersedia_ids: frozenset[int]
    penawaran_terpilih: tuple[PenawaranInfo, ...]
    resep_valid: tuple[ResepInfo, ...]
    stok_by_id: Mapping[int, float]
    telur_boleh: bool
    blok: tuple[int, ...]
    penyebab_kosong: str | None


def ke_utc(waktu: datetime) -> datetime:
    """Normalisasi datetime ke UTC agar perbandingan aman."""
    if waktu.tzinfo is None:
        return waktu.replace(tzinfo=UTC)
    return waktu.astimezone(UTC)


def daya_simpan_bahan(bahan: BahanInfo, punya_kulkas: bool) -> int:
    """Daya simpan bahan dalam hari sesuai ketersediaan kulkas."""
    return bahan.tahan_hari_kulkas if punya_kulkas else bahan.tahan_hari_ruang


def daya_simpan_resep(
    resep: ResepInfo,
    bahan_by_id: Mapping[int, BahanInfo],
    punya_kulkas: bool,
) -> int:
    """Daya simpan resep ditentukan oleh bahan paling cepat rusak."""
    return min(daya_simpan_bahan(bahan_by_id[rb.bahan_id], punya_kulkas) for rb in resep.bahan)


def nilai_vit_a_per_100g(bahan: BahanInfo) -> float:
    """Kadar vitamin A praform per 100 g, termasuk minyak sawit terfortifikasi."""
    nilai = float(bahan.gizi_per_100g.get(NUTRIEN_VIT_A, 0.0))
    if bahan.kode in BAHAN_MINYAK:
        return max(nilai, VIT_A_MINYAK_MCG_PER_G * 100.0)
    return nilai


def hitung_gram_sajian(
    resep: ResepInfo,
    porsi: float,
    bahan_by_id: Mapping[int, BahanInfo],
    slot_utama: int,
) -> dict[int, float]:
    """Hitung gram BDD tiap bahan untuk satu sajian (hati tetap, minyak dibatasi)."""
    hasil: dict[int, float] = {}
    batas_minyak = MINYAK_MAKS_G / slot_utama if resep.slot == "UTAMA" else 0.0
    for rb in resep.bahan:
        bahan = bahan_by_id[rb.bahan_id]
        if bahan.kode in BAHAN_HATI:
            gram = min(float(rb.gram_bdd), HATI_MAKS_G)
        else:
            gram = float(rb.gram_bdd) * porsi
        if bahan.kode in BAHAN_MINYAK:
            gram = min(gram, batas_minyak)
        if gram > 0:
            hasil[rb.bahan_id] = hasil.get(rb.bahan_id, 0.0) + gram
    return hasil


def _tentukan_penyebab_kosong(
    kandidat_usia: list[ResepInfo],
    lolos_bahan: list[ResepInfo],
) -> str:
    if not kandidat_usia:
        return "Belum ada resep untuk kelompok usia dan tekstur ini."
    if not lolos_bahan:
        return "Bahan yang cocok belum tersedia setelah menyaring alergen dan pantangan."
    return "Penawaran bahan yang berlaku belum tersedia untuk resep yang cocok."


def saring_data(
    permintaan: PermintaanMenu,
    bahan_list: Sequence[BahanInfo],
    resep_list: Sequence[ResepInfo],
    penawaran_list: Sequence[PenawaranInfo],
    versi_harga: int,
    sekarang: datetime,
) -> HasilSaring:
    """Saring bahan, pilih penawaran termurah per kemasan, dan saring resep secara pasti."""
    acuan = ke_utc(sekarang)
    bahan_by_id = {b.id: b for b in sorted(bahan_list, key=lambda x: x.id)}
    alergen_dibuang = set(permintaan.alergen_dibuang)
    kode_dilarang = set(permintaan.bahan_dihindari) | set(permintaan.bahan_dilarang)
    usia_min = USIA_MIN_KELOMPOK[permintaan.kelompok_usia]

    bahan_tersedia_ids = frozenset(
        b.id
        for b in bahan_by_id.values()
        if b.kode not in kode_dilarang
        and not (b.alergen & alergen_dibuang)
        and b.usia_min_bulan <= usia_min
    )

    stok_by_id: dict[int, float] = {}
    for b in bahan_by_id.values():
        if b.id not in bahan_tersedia_ids:
            continue
        gram_stok = float(permintaan.stok_rumah.get(b.kode, 0.0))
        if gram_stok > 0:
            stok_by_id[b.id] = gram_stok

    terbaik: dict[tuple[int, str], PenawaranInfo] = {}
    for p in penawaran_list:
        if (
            p.versi_harga != versi_harga
            or not p.tersedia
            or ke_utc(p.berlaku_sampai) <= acuan
            or p.bahan_id not in bahan_tersedia_ids
            or p.isi_gram <= 0
            or p.harga_rp <= 0
        ):
            continue
        kunci = (p.bahan_id, p.nama_kemasan)
        lama = terbaik.get(kunci)
        if lama is None or (p.harga_rp, p.pedagang_kode, p.id) < (
            lama.harga_rp,
            lama.pedagang_kode,
            lama.id,
        ):
            terbaik[kunci] = p

    penawaran_terpilih = tuple(
        sorted(
            terbaik.values(),
            key=lambda p: (bahan_by_id[p.bahan_id].kode, p.nama_kemasan, p.id),
        )
    )
    bahan_berpenawaran = {p.bahan_id for p in penawaran_terpilih}
    bahan_bisa_pakai = bahan_berpenawaran | set(stok_by_id)

    tekstur = TEKSTUR_USIA[permintaan.kelompok_usia]
    kandidat_usia = [
        r
        for r in resep_list
        if r.kelompok_usia == permintaan.kelompok_usia and r.tekstur == tekstur
    ]
    lolos_bahan = [
        r
        for r in kandidat_usia
        if r.bahan and all(rb.bahan_id in bahan_tersedia_ids for rb in r.bahan)
    ]
    resep_valid = tuple(
        sorted(
            (r for r in lolos_bahan if all(rb.bahan_id in bahan_bisa_pakai for rb in r.bahan)),
            key=lambda r: r.kode,
        )
    )

    telur_boleh = ("TELUR" not in alergen_dibuang) and any(
        "TELUR" in bahan_by_id[bid].alergen for bid in bahan_bisa_pakai
    )
    blok = tentukan_blok_belanja(telur_boleh, permintaan.punya_kulkas)
    penyebab_kosong = None if resep_valid else _tentukan_penyebab_kosong(kandidat_usia, lolos_bahan)

    return HasilSaring(
        bahan_by_id=bahan_by_id,
        bahan_tersedia_ids=bahan_tersedia_ids,
        penawaran_terpilih=penawaran_terpilih,
        resep_valid=resep_valid,
        stok_by_id=stok_by_id,
        telur_boleh=telur_boleh,
        blok=blok,
        penyebab_kosong=penyebab_kosong,
    )
