"""Tipe data tak berubah untuk mesin optimasi menu NOURBIE."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, datetime


@dataclass(frozen=True, slots=True)
class BahanInfo:
    id: int
    kode: str
    nama: str
    kelompok: str
    jenis_hewani: str | None
    faktor_bdd: float
    tahan_hari_ruang: int
    tahan_hari_kulkas: int
    usia_min_bulan: int
    maks_gram_per_hari: float
    maks_kali_per_minggu: int
    gizi_per_100g: Mapping[str, float] = field(default_factory=dict)
    alergen: frozenset[str] = field(default_factory=frozenset)


@dataclass(frozen=True, slots=True)
class ResepBahanInfo:
    bahan_id: int
    gram_bdd: float
    takaran_rt: str = ""


@dataclass(frozen=True, slots=True)
class ResepInfo:
    id: int
    kode: str
    nama: str
    slot: str
    kelompok_usia: str
    tekstur: str
    bahan: tuple[ResepBahanInfo, ...]


@dataclass(frozen=True, slots=True)
class PenawaranInfo:
    id: int
    pedagang_id: int
    pedagang_kode: str
    bahan_id: int
    nama_kemasan: str
    isi_gram: int
    harga_rp: int
    tersedia: bool
    diamati_pada: datetime
    berlaku_sampai: datetime
    versi_harga: int


@dataclass(frozen=True, slots=True)
class PermintaanMenu:
    kelompok_usia: str
    minum_asi: bool
    anggaran_harian_rp: int
    kas_per_belanja_rp: int
    punya_kulkas: bool
    alergen_dibuang: frozenset[str] = field(default_factory=frozenset)
    alergen_belum_pernah: frozenset[str] = field(default_factory=frozenset)
    bahan_dihindari: frozenset[str] = field(default_factory=frozenset)
    bahan_dilarang: frozenset[str] = field(default_factory=frozenset)
    stok_rumah: Mapping[str, float] = field(default_factory=dict)
    mulai: date = field(default_factory=date.today)


@dataclass(frozen=True, slots=True)
class SajianHari:
    slot: str
    resep: str
    porsi: float


@dataclass(frozen=True, slots=True)
class HariMenu:
    tanggal: date
    sajian: tuple[SajianHari, ...]


@dataclass(frozen=True, slots=True)
class ItemBelanja:
    penawaran_id: int
    bahan: str
    nama: str
    kemasan: str
    jumlah: int
    harga_rp: int


@dataclass(frozen=True, slots=True)
class BelanjaHari:
    tanggal: date
    pedagang: str
    subtotal_rp: int
    item: tuple[ItemBelanja, ...]


@dataclass(frozen=True, slots=True)
class KekuranganNutrien:
    nutrien: str
    tingkat: str


@dataclass(frozen=True, slots=True)
class HasilOptimasi:
    status_kelayakan: str
    total_rp: int
    batas_rp: int
    versi_harga: int
    harga_per: str
    kekurangan: tuple[KekuranganNutrien, ...]
    hari: tuple[HariMenu, ...]
    belanja: tuple[BelanjaHari, ...]
    anggaran_minimum_rp: int | None = None
    penyebab: str | None = None


@dataclass(frozen=True, slots=True)
class HasilVerifikasi:
    lulus: bool
    pelanggaran: tuple[str, ...]


class SolverLamaError(Exception):
    """Dilempar saat kelayakan belum terbukti atau verifikasi gagal."""

    def __init__(self, sebab: str, pesan: str) -> None:
        self.sebab = sebab
        self.pesan = pesan
        super().__init__(pesan)
