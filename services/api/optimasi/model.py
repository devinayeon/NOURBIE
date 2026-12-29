"""Solver MILP 4 tahap leksikografis berbasis SciPy HiGHS (resep x blok belanja)."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from ._formulasi import IDX_E, IDX_P, KonteksModel, MatriksKendala, bangun_konteks
from .konstanta import (
    AMBANG_LAYAK_EP,
    HARI_RENCANA,
    MIP_REL_GAP_BIAYA_MIN,
    MIP_REL_GAP_TAHAP,
    NODE_LIMIT_BIAYA_MIN,
    NODE_LIMIT_CEK_KATALOG,
    NODE_LIMIT_TAHAP1,
    NODE_LIMIT_TAHAP2_4,
    PEMBULATAN_ANGGARAN_RP,
    TIME_LIMIT_BIAYA_MIN,
    TIME_LIMIT_CEK_KATALOG,
    TIME_LIMIT_TAHAP1,
    TIME_LIMIT_TAHAP2_4,
    TOLERANSI_TAHAP,
)
from .saring import HasilSaring
from .tipe import PenawaranInfo, PermintaanMenu, ResepInfo, SolverLamaError

_STATUS_INFEASIBLE = 2


@dataclass(frozen=True, slots=True)
class HasilSolver:
    status: str  # MENU | TIDAK_LAYAK | KATALOG_KURANG
    sajian_per_blok: tuple[tuple[tuple[ResepInfo, float], ...], ...] = ()
    beli_per_blok: tuple[tuple[tuple[PenawaranInfo, int], ...], ...] = ()
    anggaran_minimum_rp: int | None = None
    penyebab: str | None = None


def _panggil_milp(
    obj: np.ndarray,
    ctx: KonteksModel,
    mat: MatriksKendala,
    node_limit: int,
    time_limit: float,
    gap: float,
):
    """Panggil HiGHS dengan kamus options baru di tiap panggilan dan tanpa threads."""
    a_mat, lo, hi = mat.csr()
    opsi = {
        "node_limit": int(node_limit),
        "time_limit": float(time_limit),
        "mip_rel_gap": float(gap),
    }
    return milp(
        obj,
        constraints=LinearConstraint(a_mat, lo, hi),
        bounds=Bounds(np.zeros(ctx.n_var), ctx.ub),
        integrality=ctx.integ,
        options=opsi,
    )


def _tambah_kas(mat: MatriksKendala, ctx: KonteksModel, kas_rp: int) -> None:
    n_k = len(ctx.penawaran)
    for b in range(len(ctx.blok)):
        pairs = [(ctx.idx_p + b * n_k + k, float(p.harga_rp)) for k, p in enumerate(ctx.penawaran)]
        mat.add(pairs, 0.0, float(kas_rp))


def _tambah_ep_min(mat: MatriksKendala, ctx: KonteksModel) -> None:
    n_b = len(ctx.blok)
    for k in (IDX_E, IDX_P):
        batas = (1.0 - AMBANG_LAYAK_EP) * ctx.target[k] * HARI_RENCANA + 1e-6
        mat.add([(ctx.idx_d + k * n_b + b, 1.0) for b in range(n_b)], 0.0, batas)


def _cukup_ep(ctx: KonteksModel, x: np.ndarray) -> bool:
    n_v, n_b = len(ctx.varian), len(ctx.blok)
    for k in (IDX_E, IDX_P):
        batas = ctx.target[k] * HARI_RENCANA
        if batas <= 0:
            continue
        got = sum(
            v.nutrien[k] * round(float(x[b * n_v + vi]))
            for b in range(n_b)
            for vi, v in enumerate(ctx.varian)
        )
        if got < AMBANG_LAYAK_EP * batas - 1e-6:
            return False
    return True


def _ekstrak(ctx: KonteksModel, x: np.ndarray) -> HasilSolver:
    n_v, n_k = len(ctx.varian), len(ctx.penawaran)
    sajian_blok: list[tuple[tuple[ResepInfo, float], ...]] = []
    beli_blok: list[tuple[tuple[PenawaranInfo, int], ...]] = []
    for b in range(len(ctx.blok)):
        sajian_blok.append(
            tuple(
                (v.resep, v.porsi)
                for vi, v in enumerate(ctx.varian)
                for _ in range(int(round(float(x[b * n_v + vi]))))
            )
        )
        beli_blok.append(
            tuple(
                (p, qty)
                for ki, p in enumerate(ctx.penawaran)
                if (qty := int(round(float(x[ctx.idx_p + b * n_k + ki])))) > 0
            )
        )
    return HasilSolver(
        status="MENU", sajian_per_blok=tuple(sajian_blok), beli_per_blok=tuple(beli_blok)
    )


def selesaikan_model(
    permintaan: PermintaanMenu,
    saring: HasilSaring,
    node_limit_tahap1: int = NODE_LIMIT_TAHAP1,
    node_limit_tahap2_4: int = NODE_LIMIT_TAHAP2_4,
    node_limit_cek_katalog: int = NODE_LIMIT_CEK_KATALOG,
    node_limit_biaya_min: int = NODE_LIMIT_BIAYA_MIN,
    time_limit_tahap1: float = TIME_LIMIT_TAHAP1,
    time_limit_tahap2_4: float = TIME_LIMIT_TAHAP2_4,
    time_limit_cek_katalog: float = TIME_LIMIT_CEK_KATALOG,
    time_limit_biaya_min: float = TIME_LIMIT_BIAYA_MIN,
) -> HasilSolver:
    """Jalankan urutan keputusan dan 4 tahap optimasi leksikografis."""
    if not saring.resep_valid:
        return HasilSolver(status="KATALOG_KURANG", penyebab=saring.penyebab_kosong)

    ctx = bangun_konteks(permintaan, saring)
    anggaran_7h = permintaan.anggaran_harian_rp * HARI_RENCANA
    m_tahap = ctx.base.copy()
    _tambah_kas(m_tahap, ctx, permintaan.kas_per_belanja_rp)
    m_tahap.add_vec(ctx.cost, 0.0, float(anggaran_7h))

    r1 = _panggil_milp(
        ctx.obj_ep, ctx, m_tahap, node_limit_tahap1, time_limit_tahap1, MIP_REL_GAP_TAHAP
    )
    if r1.x is not None and _cukup_ep(ctx, r1.x):
        x = r1.x
        m_tahap.add_vec(ctx.obj_ep, -np.inf, float(ctx.obj_ep @ x) + TOLERANSI_TAHAP[0] + 1e-6)
        tahap = (
            (ctx.obj_kual, TOLERANSI_TAHAP[1]),
            (ctx.obj_mikro, TOLERANSI_TAHAP[2]),
            (ctx.cost, TOLERANSI_TAHAP[3]),
        )
        for obj, tol in tahap:
            rj = _panggil_milp(
                obj, ctx, m_tahap, node_limit_tahap2_4, time_limit_tahap2_4, MIP_REL_GAP_TAHAP
            )
            if rj.x is None:
                break
            x = rj.x
            m_tahap.add_vec(obj, -np.inf, float(obj @ x) + tol + 1e-6)
        return _ekstrak(ctx, x)

    # Langkah 2: cek katalog tanpa batas uang dan tanpa batas kas per belanja.
    m_kat = ctx.base.copy()
    _tambah_ep_min(m_kat, ctx)
    r_kat = _panggil_milp(
        ctx.obj_ep, ctx, m_kat, node_limit_cek_katalog, time_limit_cek_katalog, MIP_REL_GAP_TAHAP
    )
    if r_kat.status == _STATUS_INFEASIBLE:
        return HasilSolver(
            status="KATALOG_KURANG",
            penyebab="Bahan dan resep yang cocok belum cukup untuk energi dan protein minimum.",
        )

    # Langkah 3: cari biaya minimum >= 80% E&P dengan kas per belanja tetap berlaku.
    m_min = ctx.base.copy()
    _tambah_kas(m_min, ctx, permintaan.kas_per_belanja_rp)
    _tambah_ep_min(m_min, ctx)
    r_min = _panggil_milp(
        ctx.cost, ctx, m_min, node_limit_biaya_min, time_limit_biaya_min, MIP_REL_GAP_BIAYA_MIN
    )
    if r_min.x is not None:
        biaya_rp = int(round(float(ctx.cost @ np.round(r_min.x))))
        if biaya_rp <= anggaran_7h:
            return _ekstrak(ctx, r_min.x)
        if r_min.mip_dual_bound is not None and float(r_min.mip_dual_bound) > anggaran_7h + 1e-6:
            min_rp = (
                int(math.ceil(biaya_rp / HARI_RENCANA / PEMBULATAN_ANGGARAN_RP))
                * PEMBULATAN_ANGGARAN_RP
            )
            return HasilSolver(
                status="TIDAK_LAYAK",
                anggaran_minimum_rp=min_rp,
                penyebab="Uang belanja belum cukup untuk energi dan protein minimum.",
            )
    if r_min.status == _STATUS_INFEASIBLE:
        return HasilSolver(
            status="TIDAK_LAYAK",
            anggaran_minimum_rp=None,
            penyebab="Uang per belanja belum cukup untuk energi dan protein minimum.",
        )
    if r_min.mip_dual_bound is not None and float(r_min.mip_dual_bound) > anggaran_7h + 1e-6:
        return HasilSolver(
            status="TIDAK_LAYAK",
            anggaran_minimum_rp=None,
            penyebab="Uang belanja belum cukup untuk energi dan protein minimum.",
        )
    raise SolverLamaError(
        "BATAS_WAKTU",
        "Batas langkah atau waktu tercapai sebelum kelayakan menu terbukti.",
    )
