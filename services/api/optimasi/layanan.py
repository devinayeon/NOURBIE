"""Orkestrasi penuh mesin optimasi: saring -> model -> jadwal -> verifikator."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import UTC, datetime, timedelta

from .jadwal import jadwalkan_blok
from .konstanta import (
    AMBANG_CUKUP_EP,
    AMBANG_CUKUP_MIKRO,
    AMBANG_LAYAK_EP,
    HARI_RENCANA,
    MAKAN_UTAMA_MIN,
    NUTRIEN_ENERGI,
    NUTRIEN_PENURUN_STATUS,
    NUTRIEN_PROTEIN,
    SLOT_MAKAN,
    URUTAN_NUTRIEN,
    ambil_target_harian,
)
from .model import selesaikan_model
from .saring import hitung_gram_sajian, saring_data
from .tipe import (
    BahanInfo,
    BelanjaHari,
    HariMenu,
    HasilOptimasi,
    ItemBelanja,
    KekuranganNutrien,
    PenawaranInfo,
    PermintaanMenu,
    ResepInfo,
    SolverLamaError,
)
from .verifikator import verifikasi_menu

_EPS = 1e-6


def _bangun_belanja(
    blok: Sequence[int],
    mulai,
    beli_per_blok: Sequence[Sequence[tuple[PenawaranInfo, int]]],
    bahan_by_id: Mapping[int, BahanInfo],
) -> tuple[BelanjaHari, ...]:
    hasil: list[BelanjaHari] = []
    offset = 0
    for b_idx, dur in enumerate(blok):
        tanggal = mulai + timedelta(days=offset)
        per_pedagang: dict[str, list[tuple[PenawaranInfo, int]]] = {}
        for offer, qty in beli_per_blok[b_idx]:
            if qty > 0:
                per_pedagang.setdefault(offer.pedagang_kode, []).append((offer, qty))
        for pedagang in sorted(per_pedagang):
            items: list[ItemBelanja] = []
            subtotal = 0
            for offer, qty in sorted(
                per_pedagang[pedagang],
                key=lambda x: (bahan_by_id[x[0].bahan_id].kode, x[0].nama_kemasan, x[0].id),
            ):
                bahan = bahan_by_id[offer.bahan_id]
                items.append(
                    ItemBelanja(
                        penawaran_id=offer.id,
                        bahan=bahan.kode,
                        nama=bahan.nama,
                        kemasan=offer.nama_kemasan,
                        jumlah=qty,
                        harga_rp=offer.harga_rp,
                    )
                )
                subtotal += offer.harga_rp * qty
            hasil.append(
                BelanjaHari(
                    tanggal=tanggal,
                    pedagang=pedagang,
                    subtotal_rp=subtotal,
                    item=tuple(items),
                )
            )
        offset += dur
    return tuple(hasil)


def _evaluasi_status(
    permintaan: PermintaanMenu,
    hari: Sequence[HariMenu],
    resep_by_kode: Mapping[str, ResepInfo],
    bahan_by_id: Mapping[int, BahanInfo],
) -> tuple[str, tuple[KekuranganNutrien, ...]]:
    target = ambil_target_harian(permintaan.kelompok_usia, permintaan.minum_asi)
    slot_u, _ = SLOT_MAKAN[(permintaan.kelompok_usia, permintaan.minum_asi)]
    min_u = MAKAN_UTAMA_MIN[permintaan.kelompok_usia]

    total_nut = {k: 0.0 for k in URUTAN_NUTRIEN}
    semua_hewani = True
    semua_utama_min = True

    for hm in hari:
        ada_hewani = False
        cnt_u = 0
        for s in hm.sajian:
            resep = resep_by_kode[s.resep]
            if s.slot == "UTAMA":
                cnt_u += 1
            grams = hitung_gram_sajian(resep, s.porsi, bahan_by_id, slot_u)
            for bid, g in grams.items():
                b = bahan_by_id[bid]
                if b.kelompok == "HEWANI":
                    ada_hewani = True
                for kn in URUTAN_NUTRIEN:
                    total_nut[kn] += float(b.gizi_per_100g.get(kn, 0.0)) * g / 100.0
        if not ada_hewani:
            semua_hewani = False
        if cnt_u < min_u:
            semua_utama_min = False

    kekurangan: list[KekuranganNutrien] = []
    penurun_kurang = False
    for kn in URUTAN_NUTRIEN:
        batas = target[kn] * HARI_RENCANA
        ambang = AMBANG_CUKUP_EP if kn in (NUTRIEN_ENERGI, NUTRIEN_PROTEIN) else AMBANG_CUKUP_MIKRO
        if total_nut[kn] < ambang * batas - _EPS:
            kekurangan.append(KekuranganNutrien(nutrien=kn, tingkat="BELUM_CUKUP"))
            if kn in NUTRIEN_PENURUN_STATUS:
                penurun_kurang = True

    energi_ok = (
        total_nut[NUTRIEN_ENERGI] >= AMBANG_LAYAK_EP * target[NUTRIEN_ENERGI] * HARI_RENCANA - _EPS
    )
    protein_ok = (
        total_nut[NUTRIEN_PROTEIN]
        >= AMBANG_LAYAK_EP * target[NUTRIEN_PROTEIN] * HARI_RENCANA - _EPS
    )
    if not (energi_ok and protein_ok):
        raise SolverLamaError(
            "VERIFIKASI",
            "Energi atau protein hasil akhir jatuh di bawah 80% target.",
        )

    if not penurun_kurang and semua_hewani and semua_utama_min:
        status = "CUKUP"
    else:
        status = "SEBAGIAN"
    return status, tuple(kekurangan)


def susun_menu(
    permintaan: PermintaanMenu,
    bahan_list: Sequence[BahanInfo],
    resep_list: Sequence[ResepInfo],
    penawaran_list: Sequence[PenawaranInfo],
    versi_harga: int,
    harga_per: str,
    sekarang: datetime | None = None,
) -> HasilOptimasi:
    """Susun menu 7 hari, jadwalkan, verifikasi ulang, dan tentukan status kelayakan."""
    acuan = datetime.now(UTC) if sekarang is None else sekarang
    batas_rp = permintaan.anggaran_harian_rp * HARI_RENCANA

    saring = saring_data(permintaan, bahan_list, resep_list, penawaran_list, versi_harga, acuan)
    solusi = selesaikan_model(permintaan, saring)

    if solusi.status == "KATALOG_KURANG":
        return HasilOptimasi(
            status_kelayakan="KATALOG_KURANG",
            total_rp=0,
            batas_rp=batas_rp,
            versi_harga=versi_harga,
            harga_per=harga_per,
            kekurangan=(),
            hari=(),
            belanja=(),
            anggaran_minimum_rp=None,
            penyebab=solusi.penyebab,
        )
    if solusi.status == "TIDAK_LAYAK":
        return HasilOptimasi(
            status_kelayakan="TIDAK_LAYAK",
            total_rp=0,
            batas_rp=batas_rp,
            versi_harga=versi_harga,
            harga_per=harga_per,
            kekurangan=(),
            hari=(),
            belanja=(),
            anggaran_minimum_rp=solusi.anggaran_minimum_rp,
            penyebab=solusi.penyebab,
        )

    hari = jadwalkan_blok(
        saring.blok,
        permintaan.mulai,
        solusi.sajian_per_blok,
        saring.bahan_by_id,
        permintaan.kelompok_usia,
        permintaan.minum_asi,
        permintaan.punya_kulkas,
    )
    belanja = _bangun_belanja(
        saring.blok, permintaan.mulai, solusi.beli_per_blok, saring.bahan_by_id
    )
    total_rp = sum(bh.subtotal_rp for bh in belanja)

    cek = verifikasi_menu(
        permintaan,
        bahan_list,
        resep_list,
        penawaran_list,
        hari,
        belanja,
        versi_harga,
        acuan,
    )
    if not cek.lulus:
        raise SolverLamaError("VERIFIKASI", "; ".join(cek.pelanggaran))

    resep_by_kode = {r.kode: r for r in resep_list}
    status, kekurangan = _evaluasi_status(permintaan, hari, resep_by_kode, saring.bahan_by_id)
    return HasilOptimasi(
        status_kelayakan=status,
        total_rp=total_rp,
        batas_rp=batas_rp,
        versi_harga=versi_harga,
        harga_per=harga_per,
        kekurangan=kekurangan,
        hari=hari,
        belanja=belanja,
        anggaran_minimum_rp=None,
        penyebab=None,
    )
