"""Pembangunan matriks kendala jarang untuk model MILP resep x blok belanja."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.sparse import coo_matrix, csr_matrix

from .konstanta import (
    BAHAN_HATI,
    ENERGI_MAKS_BLOK_PENDEK_RASIO,
    ENERGI_MAKS_RASIO,
    HARI_RENCANA,
    HATI_MAKS_PER_MINGGU,
    JENIS_HEWANI_VARIASI,
    MAKAN_UTAMA_MIN,
    MIN_JENIS_HEWANI,
    NUTRIEN_ENERGI,
    NUTRIEN_PROTEIN,
    NUTRIEN_SENG,
    PORSI_PILIHAN,
    SENG_MAKS_MG,
    SENG_PENJAGA_JADWAL_RASIO,
    SLOT_MAKAN,
    ULANG_RESEP_MAKS,
    URUTAN_NUTRIEN,
    VIT_A_PRAFORM_MAKS_MCG,
    ambil_target_harian,
    bobot_tahap3,
)
from .saring import (
    HasilSaring,
    daya_simpan_bahan,
    daya_simpan_resep,
    hitung_gram_sajian,
    nilai_vit_a_per_100g,
)
from .tipe import PenawaranInfo, PermintaanMenu, ResepInfo

NK = len(URUTAN_NUTRIEN)
IDX_E = URUTAN_NUTRIEN.index(NUTRIEN_ENERGI)
IDX_P = URUTAN_NUTRIEN.index(NUTRIEN_PROTEIN)
IDX_ZN = URUTAN_NUTRIEN.index(NUTRIEN_SENG)


@dataclass(frozen=True, slots=True)
class VarianResep:
    resep: ResepInfo
    porsi: float
    gram_bdd: dict[int, float]
    nutrien: np.ndarray
    vit_a: float
    tahan: int
    utama: bool
    hewani: bool
    hati: bool
    grup_hewani: frozenset[str]
    alergen: frozenset[str]


class MatriksKendala:
    """Pembangun kendala jarang berbasis triplet COO."""

    def __init__(self, n_var: int) -> None:
        self.n_var = n_var
        self.ri: list[int] = []
        self.ci: list[int] = []
        self.va: list[float] = []
        self.lo: list[float] = []
        self.hi: list[float] = []

    def add(self, pairs: list[tuple[int, float]], lo: float, hi: float) -> None:
        row = len(self.lo)
        for col, val in pairs:
            if val != 0.0:
                self.ri.append(row)
                self.ci.append(col)
                self.va.append(float(val))
        self.lo.append(float(lo))
        self.hi.append(float(hi))

    def add_vec(self, vec: np.ndarray, lo: float, hi: float) -> None:
        nz = np.flatnonzero(vec)
        self.add([(int(c), float(vec[c])) for c in nz], lo, hi)

    def copy(self) -> MatriksKendala:
        salin = MatriksKendala(self.n_var)
        salin.ri = list(self.ri)
        salin.ci = list(self.ci)
        salin.va = list(self.va)
        salin.lo = list(self.lo)
        salin.hi = list(self.hi)
        return salin

    def csr(self) -> tuple[csr_matrix, np.ndarray, np.ndarray]:
        mat = coo_matrix(
            (self.va, (self.ri, self.ci)),
            shape=(len(self.lo), self.n_var),
            dtype=float,
        ).tocsr()
        return mat, np.asarray(self.lo, dtype=float), np.asarray(self.hi, dtype=float)


@dataclass(slots=True)
class KonteksModel:
    varian: list[VarianResep]
    penawaran: list[PenawaranInfo]
    blok: tuple[int, ...]
    target: np.ndarray
    n_var: int
    ub: np.ndarray
    integ: np.ndarray
    base: MatriksKendala
    cost: np.ndarray
    obj_ep: np.ndarray
    obj_kual: np.ndarray
    obj_mikro: np.ndarray
    idx_p: int
    idx_d: int


def bangun_varian(permintaan: PermintaanMenu, saring: HasilSaring) -> list[VarianResep]:
    slot_u, _ = SLOT_MAKAN[(permintaan.kelompok_usia, permintaan.minum_asi)]
    porsi_opsi = PORSI_PILIHAN[permintaan.minum_asi]
    by_id = saring.bahan_by_id
    out: list[VarianResep] = []
    for r in saring.resep_valid:
        tahan = daya_simpan_resep(r, by_id, permintaan.punya_kulkas)
        for porsi in porsi_opsi:
            grams = hitung_gram_sajian(r, porsi, by_id, slot_u)
            nut = np.zeros(NK, dtype=float)
            vit_a = 0.0
            grup: set[str] = set()
            alergen: set[str] = set()
            hewani = False
            hati = False
            for bid, g in grams.items():
                b = by_id[bid]
                for k, kn in enumerate(URUTAN_NUTRIEN):
                    nut[k] += float(b.gizi_per_100g.get(kn, 0.0)) * g / 100.0
                vit_a += nilai_vit_a_per_100g(b) * g / 100.0
                if b.kelompok == "HEWANI":
                    hewani = True
                    if b.jenis_hewani:
                        grup.add(b.jenis_hewani)
                hati = hati or b.kode in BAHAN_HATI
                alergen |= b.alergen
            out.append(
                VarianResep(
                    r,
                    porsi,
                    grams,
                    nut,
                    vit_a,
                    tahan,
                    r.slot == "UTAMA",
                    hewani,
                    hati,
                    frozenset(grup),
                    frozenset(alergen),
                )
            )
    return out


def _tambah_kendala_blok(
    mat: MatriksKendala,
    varian: list[VarianResep],
    bahan_ids: list[int],
    penawaran: list[PenawaranInfo],
    saring: HasilSaring,
    blok: tuple[int, ...],
    target: np.ndarray,
    permintaan: PermintaanMenu,
    idx_p: int,
    idx_c: int,
    idx_d: int,
    idx_h: int,
    idx_m: int,
    idx_u: int,
) -> None:
    n_b, n_v, n_i, n_k = len(blok), len(varian), len(bahan_ids), len(penawaran)
    slot_u, slot_s = SLOT_MAKAN[(permintaan.kelompok_usia, permintaan.minum_asi)]
    min_u = MAKAN_UTAMA_MIN[permintaan.kelompok_usia]
    ul_zn = SENG_MAKS_MG[permintaan.kelompok_usia]
    k_by_bahan: dict[int, list[int]] = {bid: [] for bid in bahan_ids}
    for ki, p in enumerate(penawaran):
        k_by_bahan[p.bahan_id].append(ki)

    for b, dur in enumerate(blok):
        yo = b * n_v
        yu = [(yo + i, 1.0) for i, v in enumerate(varian) if v.utama]
        ys = [(yo + i, 1.0) for i, v in enumerate(varian) if not v.utama]
        mat.add(yu, 0.0, slot_u * dur)
        mat.add(ys, 0.0, slot_s * dur)
        mat.add(yu + [(idx_m + b, 1.0)], min_u * dur, np.inf)
        mat.add([(idx_u + b, 1.0), (idx_h + b, 1.0)], float(dur), float(dur))
        for t in range(1, dur):
            pd = [(yo + i, 1.0) for i, v in enumerate(varian) if v.utama and v.tahan <= t]
            ps = [(yo + i, 1.0) for i, v in enumerate(varian) if not v.utama and v.tahan <= t]
            pe = [(yo + i, float(v.nutrien[IDX_E])) for i, v in enumerate(varian) if v.tahan <= t]
            pz = [(yo + i, float(v.nutrien[IDX_ZN])) for i, v in enumerate(varian) if v.tahan <= t]
            pv = [(yo + i, v.vit_a) for i, v in enumerate(varian) if v.tahan <= t]
            mat.add(pd, 0.0, slot_u * t)
            mat.add(ps, 0.0, slot_s * t)
            mat.add(pe, 0.0, ENERGI_MAKS_BLOK_PENDEK_RASIO * target[IDX_E] * t)
            mat.add(pz, 0.0, SENG_PENJAGA_JADWAL_RASIO * ul_zn * t)
            mat.add(pv, 0.0, VIT_A_PRAFORM_MAKS_MCG * t)
        for t in range(dur):
            ya = [(yo + i, 1.0) for i, v in enumerate(varian) if v.hewani and v.tahan > t]
            mat.add(ya + [(idx_h + b, 1.0)], float(dur - t), np.inf)
        for n in range(NK):
            yn = [(yo + i, float(v.nutrien[n])) for i, v in enumerate(varian)]
            mat.add(yn + [(idx_d + n * n_b + b, 1.0)], target[n] * dur, np.inf)
        mat.add(
            [(yo + i, float(v.nutrien[IDX_E])) for i, v in enumerate(varian)],
            0.0,
            ENERGI_MAKS_RASIO * target[IDX_E] * dur,
        )
        mat.add(
            [(yo + i, float(v.nutrien[IDX_ZN])) for i, v in enumerate(varian)],
            0.0,
            SENG_PENJAGA_JADWAL_RASIO * ul_zn * dur,
        )
        mat.add(
            [(yo + i, v.vit_a) for i, v in enumerate(varian)],
            0.0,
            VIT_A_PRAFORM_MAKS_MCG * dur,
        )
        for ii, bid in enumerate(bahan_ids):
            bdd = saring.bahan_by_id[bid].faktor_bdd
            pr = [
                (yo + vi, -v.gram_bdd[bid] / bdd)
                for vi, v in enumerate(varian)
                if bid in v.gram_bdd
            ]
            pr += [(idx_p + b * n_k + ki, float(penawaran[ki].isi_gram)) for ki in k_by_bahan[bid]]
            pr.append((idx_c + b * n_i + ii, -1.0))
            if b > 0:
                pr.append((idx_c + (b - 1) * n_i + ii, 1.0))
            stok = saring.stok_by_id.get(bid, 0.0) if b == 0 else 0.0
            mat.add(pr, -stok, np.inf)


def bangun_konteks(permintaan: PermintaanMenu, saring: HasilSaring) -> KonteksModel:
    varian = bangun_varian(permintaan, saring)
    bahan_set = {bid for v in varian for bid in v.gram_bdd}
    bahan_ids = sorted(bahan_set, key=lambda bid: saring.bahan_by_id[bid].kode)
    penawaran = [p for p in saring.penawaran_terpilih if p.bahan_id in bahan_set]
    blok = saring.blok
    n_b, n_v, n_i, n_k = len(blok), len(varian), len(bahan_ids), len(penawaran)
    n_g = len(JENIS_HEWANI_VARIASI)

    t_map = ambil_target_harian(permintaan.kelompok_usia, permintaan.minum_asi)
    target = np.asarray([t_map[k] for k in URUTAN_NUTRIEN], dtype=float)
    bobot3 = bobot_tahap3(permintaan.kelompok_usia)
    baru_raw = set(permintaan.alergen_belum_pernah) - set(permintaan.alergen_dibuang)
    baru = sorted(a for a in baru_raw if any(a in v.alergen for v in varian))

    # Tata letak variabel: y, p, c, d, h, m, u, q, v, w
    idx_p = n_b * n_v
    idx_c = idx_p + n_b * n_k
    idx_d = idx_c + n_b * n_i
    idx_h = idx_d + NK * n_b
    idx_m, idx_u, idx_q = idx_h + n_b, idx_h + 2 * n_b, idx_h + 3 * n_b
    idx_var, idx_w = idx_q + n_g, idx_q + n_g + 1
    n_var = idx_w + len(baru)
    mat = MatriksKendala(n_var)

    _tambah_kendala_blok(
        mat,
        varian,
        bahan_ids,
        penawaran,
        saring,
        blok,
        target,
        permintaan,
        idx_p,
        idx_c,
        idx_d,
        idx_h,
        idx_m,
        idx_u,
    )

    per_resep: dict[int, list[int]] = {}
    for vi, v in enumerate(varian):
        per_resep.setdefault(v.resep.id, []).append(vi)
    for idxs in per_resep.values():
        mat.add(
            [(b * n_v + vi, 1.0) for b in range(n_b) for vi in idxs], 0.0, float(ULANG_RESEP_MAKS)
        )
    hati_cols = [(b * n_v + vi, 1.0) for b in range(n_b) for vi, v in enumerate(varian) if v.hati]
    mat.add(hati_cols, 0.0, float(HATI_MAKS_PER_MINGGU))
    for gi, gn in enumerate(JENIS_HEWANI_VARIASI):
        mg = [
            (b * n_v + vi, -1.0)
            for b in range(n_b)
            for vi, v in enumerate(varian)
            if gn in v.grup_hewani
        ]
        mat.add(mg + [(idx_q + gi, 1.0)], -np.inf, 0.0)
    mat.add(
        [(idx_q + gi, 1.0) for gi in range(n_g)] + [(idx_var, 1.0)], float(MIN_JENIS_HEWANI), np.inf
    )
    for ai, al in enumerate(baru):
        ada = [vi for vi, v in enumerate(varian) if al in v.alergen]
        big_m = float(max(1, ULANG_RESEP_MAKS * len(ada)))
        mat.add(
            [(b * n_v + vi, 1.0) for b in range(n_b) for vi in ada] + [(idx_w + ai, -big_m)],
            -np.inf,
            0.0,
        )
    if baru:
        mat.add([(idx_w + ai, 1.0) for ai in range(len(baru))], 0.0, 1.0)

    ub = np.full(n_var, np.inf, dtype=float)
    ub[:idx_p] = float(ULANG_RESEP_MAKS)
    maks_kotor = {bid: 0.0 for bid in bahan_ids}
    for idxs in per_resep.values():
        rm: dict[int, float] = {}
        for vi in idxs:
            for bid, g in varian[vi].gram_bdd.items():
                rm[bid] = max(rm.get(bid, 0.0), g / saring.bahan_by_id[bid].faktor_bdd)
        for bid, val in rm.items():
            maks_kotor[bid] += ULANG_RESEP_MAKS * val
    min_u = MAKAN_UTAMA_MIN[permintaan.kelompok_usia]
    for b in range(n_b):
        for ki, p in enumerate(penawaran):
            ub[idx_p + b * n_k + ki] = float(max(1, math.ceil(maks_kotor[p.bahan_id] / p.isi_gram)))
        for ii, bid in enumerate(bahan_ids):
            tahan = daya_simpan_bahan(saring.bahan_by_id[bid], permintaan.punya_kulkas)
            if b == n_b - 1 or tahan < HARI_RENCANA:
                ub[idx_c + b * n_i + ii] = 0.0  # Hanya tahan >= 7 hari boleh sisa lintas blok.
        ub[idx_h + b], ub[idx_m + b], ub[idx_u + b] = (
            float(blok[b]),
            float(min_u * blok[b]),
            float(blok[b]),
        )
    ub[idx_q : idx_q + n_g] = 1.0
    ub[idx_var] = float(MIN_JENIS_HEWANI)
    if baru:
        ub[idx_w:n_var] = 1.0

    integ = np.zeros(n_var, dtype=int)
    integ[:idx_c] = 1
    integ[idx_u:n_var] = 1
    cost, obj_ep, obj_kual, obj_mikro = (np.zeros(n_var, dtype=float) for _ in range(4))
    harga = np.asarray([p.harga_rp for p in penawaran], dtype=float)
    for b in range(n_b):
        cost[idx_p + b * n_k : idx_p + (b + 1) * n_k] = harga
    for k in (IDX_E, IDX_P):
        if target[k] > 0:
            obj_ep[idx_d + k * n_b : idx_d + (k + 1) * n_b] = 1.0 / (target[k] * HARI_RENCANA)
    obj_kual[idx_h:idx_m], obj_kual[idx_var], obj_kual[idx_m:idx_u] = 1.0, 1.0, 0.5
    for k in range(2, NK):
        bw = bobot3[URUTAN_NUTRIEN[k]]
        if bw > 0 and target[k] > 0:
            obj_mikro[idx_d + k * n_b : idx_d + (k + 1) * n_b] = bw / (target[k] * HARI_RENCANA)

    return KonteksModel(
        varian,
        penawaran,
        blok,
        target,
        n_var,
        ub,
        integ,
        mat,
        cost,
        obj_ep,
        obj_kual,
        obj_mikro,
        idx_p,
        idx_d,
    )
