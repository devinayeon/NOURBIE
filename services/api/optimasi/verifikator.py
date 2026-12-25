"""Verifikator independen INV-01..INV-13. Dilarang mengimpor model.py."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime, timedelta

from .konstanta import (
    BAHAN_HATI,
    BAHAN_MINYAK,
    ENERGI_MAKS_RASIO,
    HARI_RENCANA,
    HATI_MAKS_G,
    HATI_MAKS_PER_MINGGU,
    MINYAK_MAKS_G,
    NUTRIEN_ENERGI,
    NUTRIEN_SENG,
    NUTRIEN_VIT_A,
    PORSI_PILIHAN,
    SENG_MAKS_MG,
    SLOT_MAKAN,
    TEKSTUR_USIA,
    ULANG_RESEP_MAKS,
    USIA_MIN_KELOMPOK,
    VIT_A_MINYAK_MCG_PER_G,
    VIT_A_PRAFORM_MAKS_MCG,
    ambil_target_harian,
    tentukan_blok_belanja,
)
from .tipe import (
    BahanInfo,
    BelanjaHari,
    HariMenu,
    HasilVerifikasi,
    PenawaranInfo,
    PermintaanMenu,
    ResepInfo,
)

_EPS = 1e-6


def _ke_utc(waktu: datetime) -> datetime:
    if waktu.tzinfo is None:
        return waktu.replace(tzinfo=UTC)
    return waktu.astimezone(UTC)


def _daya_simpan(bahan: BahanInfo, punya_kulkas: bool) -> int:
    return bahan.tahan_hari_kulkas if punya_kulkas else bahan.tahan_hari_ruang


def _vit_a_100g(bahan: BahanInfo) -> float:
    val = float(bahan.gizi_per_100g.get(NUTRIEN_VIT_A, 0.0))
    if bahan.kode in BAHAN_MINYAK:
        return max(val, VIT_A_MINYAK_MCG_PER_G * 100.0)
    return val


def _telur_boleh_independen(
    permintaan: PermintaanMenu,
    bahan_by_id: dict[int, BahanInfo],
    penawaran_list: Sequence[PenawaranInfo],
    versi_harga: int,
    acuan: datetime | None,
) -> bool:
    alergen_dibuang = set(permintaan.alergen_dibuang)
    if "TELUR" in alergen_dibuang:
        return False
    kode_dilarang = set(permintaan.bahan_dihindari) | set(permintaan.bahan_dilarang)
    usia_min = USIA_MIN_KELOMPOK[permintaan.kelompok_usia]
    tersedia = {
        p.bahan_id
        for p in penawaran_list
        if p.versi_harga == versi_harga
        and p.tersedia
        and p.isi_gram > 0
        and p.harga_rp > 0
        and (acuan is None or _ke_utc(p.berlaku_sampai) > acuan)
    }
    for b in bahan_by_id.values():
        if float(permintaan.stok_rumah.get(b.kode, 0.0)) > 0:
            tersedia.add(b.id)
    return any(
        "TELUR" in bahan_by_id[bid].alergen
        and bahan_by_id[bid].kode not in kode_dilarang
        and not (bahan_by_id[bid].alergen & alergen_dibuang)
        and bahan_by_id[bid].usia_min_bulan <= usia_min
        for bid in tersedia
        if bid in bahan_by_id
    )


def _cek_belanja(
    permintaan: PermintaanMenu,
    bahan_by_id: dict[int, BahanInfo],
    penawaran_by_id: dict[int, PenawaranInfo],
    belanja: Sequence[BelanjaHari],
    blok: tuple[int, ...],
    hari_blok_map: dict,
    versi_harga: int,
    acuan: datetime | None,
    alergen_dibuang: set[str],
    kode_dilarang: set[str],
    usia_min: int,
    pelanggaran: list[str],
) -> tuple[dict[int, dict[int, float]], set[str]]:
    beli_per_blok: dict[int, dict[int, float]] = {i: {} for i in range(len(blok))}
    belanja_per_blok: dict[int, int] = {i: 0 for i in range(len(blok))}
    alergen_terpakai: set[str] = set()
    total_rp = 0

    for bh in belanja:
        if bh.tanggal not in hari_blok_map:
            pelanggaran.append(f"INV-02: tanggal belanja di luar hari belanja blok: {bh.tanggal}")
            continue
        b_idx = hari_blok_map[bh.tanggal]
        subtotal_hitung = 0
        for item in bh.item:
            if (
                not isinstance(item.jumlah, int)
                or isinstance(item.jumlah, bool)
                or item.jumlah <= 0
            ):
                pelanggaran.append(
                    f"INV-05: jumlah kemasan tidak bulat positif: {item.penawaran_id}"
                )
                continue
            offer = penawaran_by_id.get(item.penawaran_id)
            if offer is None:
                pelanggaran.append(f"INV-02: penawaran tidak ditemukan: {item.penawaran_id}")
                continue
            if offer.versi_harga != versi_harga or not offer.tersedia:
                pelanggaran.append(f"INV-02: penawaran tidak berlaku: {offer.id}")
            if acuan is not None and _ke_utc(offer.berlaku_sampai) <= acuan:
                pelanggaran.append(f"INV-02: penawaran kedaluwarsa: {offer.id}")
            if offer.pedagang_kode != bh.pedagang:
                pelanggaran.append(f"INV-02: pedagang tidak cocok pada penawaran {offer.id}")
            if item.kemasan != offer.nama_kemasan:
                pelanggaran.append(f"INV-02: kemasan tidak cocok pada penawaran {offer.id}")
            if item.harga_rp != offer.harga_rp:
                pelanggaran.append(f"INV-02: harga berubah pada penawaran {offer.id}")
            bahan = bahan_by_id.get(offer.bahan_id)
            if bahan is None or bahan.kode != item.bahan:
                pelanggaran.append(f"INV-01: bahan belanja tidak cocok pada penawaran {offer.id}")
                continue
            if bahan.kode in kode_dilarang or (bahan.alergen & alergen_dibuang):
                pelanggaran.append(f"INV-01: bahan terlarang dibeli: {bahan.kode}")
            if bahan.usia_min_bulan > usia_min:
                pelanggaran.append(f"INV-01: bahan di bawah usia minimum dibeli: {bahan.kode}")
            alergen_terpakai |= bahan.alergen
            subtotal_hitung += offer.harga_rp * item.jumlah
            beli_per_blok[b_idx][bahan.id] = beli_per_blok[b_idx].get(bahan.id, 0.0) + float(
                offer.isi_gram * item.jumlah
            )
        if bh.subtotal_rp != subtotal_hitung:
            pelanggaran.append(f"INV-02: subtotal pedagang tidak cocok pada {bh.tanggal}")
        belanja_per_blok[b_idx] += subtotal_hitung
        total_rp += subtotal_hitung

    batas_7h = permintaan.anggaran_harian_rp * HARI_RENCANA
    if total_rp > batas_7h:
        pelanggaran.append(f"INV-02: total belanja Rp{total_rp} > anggaran 7 hari Rp{batas_7h}")
    for b_idx, nominal in belanja_per_blok.items():
        if nominal > permintaan.kas_per_belanja_rp:
            kas = permintaan.kas_per_belanja_rp
            pelanggaran.append(f"INV-02: belanja blok {b_idx + 1} Rp{nominal} > kas Rp{kas}")
    return beli_per_blok, alergen_terpakai


def verifikasi_menu(
    permintaan: PermintaanMenu,
    bahan_list: Sequence[BahanInfo],
    resep_list: Sequence[ResepInfo],
    penawaran_list: Sequence[PenawaranInfo],
    hari: Sequence[HariMenu],
    belanja: Sequence[BelanjaHari],
    versi_harga: int,
    sekarang: datetime | None = None,
) -> HasilVerifikasi:
    """Periksa ulang INV-01..INV-13 dari masukan mentah dan keluaran jadwal/belanja."""
    pelanggaran: list[str] = []
    acuan = _ke_utc(sekarang) if sekarang is not None else None
    bahan_by_id = {b.id: b for b in bahan_list}
    resep_by_kode = {r.kode: r for r in resep_list}
    penawaran_by_id = {p.id: p for p in penawaran_list}
    alergen_dibuang = set(permintaan.alergen_dibuang)
    kode_dilarang = set(permintaan.bahan_dihindari) | set(permintaan.bahan_dilarang)
    usia_min = USIA_MIN_KELOMPOK[permintaan.kelompok_usia]
    tekstur = TEKSTUR_USIA[permintaan.kelompok_usia]
    slot_u, slot_s = SLOT_MAKAN[(permintaan.kelompok_usia, permintaan.minum_asi)]
    porsi_sah = set(PORSI_PILIHAN[permintaan.minum_asi])
    ul_seng = SENG_MAKS_MG[permintaan.kelompok_usia]

    telur_boleh = _telur_boleh_independen(
        permintaan, bahan_by_id, penawaran_list, versi_harga, acuan
    )
    blok = tentukan_blok_belanja(telur_boleh, permintaan.punya_kulkas)
    hari_ke_blok: list[tuple[int, int]] = []
    hari_belanja_map = {}
    off = 0
    for b_idx, dur in enumerate(blok):
        hari_belanja_map[permintaan.mulai + timedelta(days=off)] = b_idx
        for t in range(1, dur + 1):
            hari_ke_blok.append((b_idx, t))
        off += dur

    if len(hari) != HARI_RENCANA:
        pelanggaran.append(f"INV-12: jumlah hari harus {HARI_RENCANA}, dapat {len(hari)}")

    beli_per_blok, alergen_terpakai = _cek_belanja(
        permintaan,
        bahan_by_id,
        penawaran_by_id,
        belanja,
        blok,
        hari_belanja_map,
        versi_harga,
        acuan,
        alergen_dibuang,
        kode_dilarang,
        usia_min,
        pelanggaran,
    )

    pakai_per_blok: dict[int, dict[int, float]] = {i: {} for i in range(len(blok))}
    ulang_resep: dict[str, int] = {}
    hati_minggu = 0
    energi_minggu = 0.0

    for d_idx, hm in enumerate(hari):
        if d_idx < HARI_RENCANA and hm.tanggal != permintaan.mulai + timedelta(days=d_idx):
            pelanggaran.append(f"INV-12: urutan tanggal tidak sesuai pada hari {d_idx + 1}")
        b_idx, t_blok = hari_ke_blok[d_idx] if d_idx < len(hari_ke_blok) else (0, 1)
        cnt_u = 0
        cnt_s = 0
        vit_a_hari = 0.0
        seng_hari = 0.0
        minyak_hari = 0.0

        for s in hm.sajian:
            resep = resep_by_kode.get(s.resep)
            if resep is None:
                pelanggaran.append(f"INV-12: resep tidak dikenal: {s.resep}")
                continue
            if resep.kelompok_usia != permintaan.kelompok_usia or resep.tekstur != tekstur:
                pelanggaran.append(f"INV-12: usia/tekstur resep tidak cocok: {resep.kode}")
            if s.slot != resep.slot:
                pelanggaran.append(f"INV-12: slot resep tidak cocok: {resep.kode}")
            if s.porsi not in porsi_sah:
                pelanggaran.append(f"INV-12: porsi tidak sah {s.porsi} pada {resep.kode}")
            if s.slot == "UTAMA":
                cnt_u += 1
            elif s.slot == "SELINGAN":
                cnt_s += 1
            else:
                pelanggaran.append(f"INV-12: slot tidak dikenal: {s.slot}")
            ulang_resep[resep.kode] = ulang_resep.get(resep.kode, 0) + 1

            ada_hati = False
            batas_minyak = MINYAK_MAKS_G / slot_u if resep.slot == "UTAMA" else 0.0
            for rb in resep.bahan:
                bahan = bahan_by_id.get(rb.bahan_id)
                if bahan is None:
                    pelanggaran.append(f"INV-01: bahan resep tidak dikenal: {rb.bahan_id}")
                    continue
                if bahan.kode in kode_dilarang or (bahan.alergen & alergen_dibuang):
                    pelanggaran.append(
                        f"INV-01: bahan terlarang di resep {resep.kode}: {bahan.kode}"
                    )
                if bahan.usia_min_bulan > usia_min:
                    pelanggaran.append(
                        f"INV-01: bahan di bawah usia min di {resep.kode}: {bahan.kode}"
                    )
                if bahan.kode in BAHAN_HATI:
                    gram = min(float(rb.gram_bdd), HATI_MAKS_G)
                    ada_hati = True
                else:
                    gram = float(rb.gram_bdd) * s.porsi
                if bahan.kode in BAHAN_MINYAK:
                    gram = min(gram, batas_minyak)
                    minyak_hari += gram
                if gram <= 0:
                    continue
                if _daya_simpan(bahan, permintaan.punya_kulkas) < t_blok:
                    pelanggaran.append(
                        f"INV-04: {bahan.kode} lewat daya simpan pada hari {d_idx + 1}"
                    )
                alergen_terpakai |= bahan.alergen
                pakai_per_blok[b_idx][bahan.id] = (
                    pakai_per_blok[b_idx].get(bahan.id, 0.0) + gram / bahan.faktor_bdd
                )
                vit_a_hari += _vit_a_100g(bahan) * gram / 100.0
                seng_hari += float(bahan.gizi_per_100g.get(NUTRIEN_SENG, 0.0)) * gram / 100.0
                energi_minggu += float(bahan.gizi_per_100g.get(NUTRIEN_ENERGI, 0.0)) * gram / 100.0
            if ada_hati:
                hati_minggu += 1

        if cnt_u > slot_u:
            pelanggaran.append(
                f"INV-12: slot utama hari {d_idx + 1} melebihi batas ({cnt_u}>{slot_u})"
            )
        if cnt_s > slot_s:
            pelanggaran.append(
                f"INV-12: slot selingan hari {d_idx + 1} melebihi batas ({cnt_s}>{slot_s})"
            )
        if vit_a_hari > VIT_A_PRAFORM_MAKS_MCG + _EPS:
            pelanggaran.append(f"INV-03: vit A praform hari {d_idx + 1} = {vit_a_hari:.1f} mcg")
        if seng_hari > ul_seng + _EPS:
            pelanggaran.append(f"INV-03: seng hari {d_idx + 1} = {seng_hari:.2f} mg")
        if minyak_hari > MINYAK_MAKS_G + _EPS:
            pelanggaran.append(f"INV-13: minyak hari {d_idx + 1} = {minyak_hari:.2f} g")

    for kode, jml in ulang_resep.items():
        if jml > ULANG_RESEP_MAKS:
            pelanggaran.append(f"INV-12: resep {kode} diulang {jml}x (> {ULANG_RESEP_MAKS}x)")
    if hati_minggu > HATI_MAKS_PER_MINGGU:
        pelanggaran.append(f"INV-13: hati dipakai {hati_minggu}x (> {HATI_MAKS_PER_MINGGU}x)")

    baru_dipakai = sorted(
        alergen_terpakai & (set(permintaan.alergen_belum_pernah) - alergen_dibuang)
    )
    if len(baru_dipakai) > 1:
        pelanggaran.append(f"INV-11: alergen BELUM_PERNAH lebih dari satu: {baru_dipakai}")

    target = ambil_target_harian(permintaan.kelompok_usia, permintaan.minum_asi)
    if energi_minggu > ENERGI_MAKS_RASIO * target[NUTRIEN_ENERGI] * HARI_RENCANA + _EPS:
        pelanggaran.append("INV-03: energi mingguan melebihi 1,2x target")

    # INV-04: saldo bahan kotor per blok (hanya bahan tahan >= 7 hari boleh sisa antar blok).
    sisa = {
        b.id: float(permintaan.stok_rumah.get(b.kode, 0.0))
        for b in bahan_list
        if float(permintaan.stok_rumah.get(b.kode, 0.0)) > 0
    }
    for b_idx in range(len(blok)):
        for bid, qty in beli_per_blok[b_idx].items():
            sisa[bid] = sisa.get(bid, 0.0) + qty
        for bid, pakai in pakai_per_blok[b_idx].items():
            tersedia = sisa.get(bid, 0.0)
            if pakai > tersedia + _EPS:
                pelanggaran.append(
                    f"INV-04: pemakaian {bahan_by_id[bid].kode} blok {b_idx + 1} melebihi stok"
                )
            sisa[bid] = max(0.0, tersedia - pakai)
        for bid in list(sisa):
            if _daya_simpan(bahan_by_id[bid], permintaan.punya_kulkas) < HARI_RENCANA:
                sisa[bid] = 0.0

    return HasilVerifikasi(lulus=not pelanggaran, pelanggaran=tuple(pelanggaran))
