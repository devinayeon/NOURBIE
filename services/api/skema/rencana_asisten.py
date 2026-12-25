"""Skema Pydantic v2 untuk rencana menu, asisten ubah menu, dan bahan dilarang."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

KelompokUsia = Literal["6-8", "9-11", "12-23"]
StatusKelayakan = Literal["CUKUP", "SEBAGIAN", "TIDAK_LAYAK", "KATALOG_KURANG"]
SumberRencana = Literal["LANGSUNG", "TERSIMPAN"]
SumberTafsir = Literal["AI", "PALSU", "TOMBOL"]


class StokRumahItem(BaseModel):
    """Satu bahan yang sudah tersedia di rumah beserta takaran gram."""

    model_config = ConfigDict(extra="forbid")

    bahan: str = Field(min_length=1, max_length=64)
    gram: int = Field(ge=0, le=50_000)


class BuatRencanaRequest(BaseModel):
    """Permintaan penyusunan menu 7 hari tanpa identitas anak."""

    model_config = ConfigDict(extra="forbid")

    kelompok_usia: KelompokUsia
    minum_asi: bool
    menu_diizinkan: bool
    triase_berlaku_sampai: datetime
    versi_aturan: str = Field(min_length=1, max_length=64)
    anggaran_harian_rp: int = Field(ge=0, le=1_000_000)
    kas_per_belanja_rp: int = Field(ge=0, le=7_000_000)
    punya_kulkas: bool
    alergen_dibuang: list[str] = Field(default_factory=list, max_length=20)
    alergen_belum_pernah: list[str] = Field(default_factory=list, max_length=20)
    bahan_dihindari: list[str] = Field(default_factory=list, max_length=50)
    stok_rumah: list[StokRumahItem] = Field(default_factory=list, max_length=50)
    mulai: date | None = None


class KekuranganItem(BaseModel):
    """Satu kekurangan zat gizi pada rencana menu."""

    nutrien: str
    tingkat: str


class SajianItem(BaseModel):
    """Satu sajian resep dalam satu hari menu."""

    slot: Literal["UTAMA", "SELINGAN"]
    resep: str
    porsi: float


class HariMenuItem(BaseModel):
    """Daftar sajian untuk satu tanggal."""

    tanggal: date
    sajian: list[SajianItem]


class ItemBelanjaResponse(BaseModel):
    """Satu baris kemasan bahan pada daftar belanja."""

    penawaran_id: int
    bahan: str
    nama: str
    kemasan: str
    jumlah: int
    harga_rp: int


class BelanjaHariResponse(BaseModel):
    """Kelompok belanja per tanggal dan pedagang."""

    tanggal: date
    pedagang: str
    subtotal_rp: int
    item: list[ItemBelanjaResponse]


class RencanaResponse(BaseModel):
    """Respons penyusunan atau pembacaan rencana menu."""

    id: UUID
    status_kelayakan: StatusKelayakan
    sumber: SumberRencana
    total_rp: int
    batas_rp: int
    versi_harga: int
    harga_per: str
    kekurangan: list[KekuranganItem]
    hari: list[HariMenuItem]
    belanja: list[BelanjaHariResponse]
    anggaran_minimum_rp: int | None = None
    penyebab: str | None = None
    kedaluwarsa_at: datetime


class AsistenTafsirRequest(BaseModel):
    """Permintaan ubah menu lewat teks bebas atau daftar perubahan tombol cepat."""

    model_config = ConfigDict(extra="forbid")

    rencana_id: UUID
    triase_berlaku_sampai: datetime
    teks: str | None = Field(default=None, max_length=300)
    perubahan: list[dict[str, Any]] | None = Field(default=None, max_length=20)


class BandingRencana(BaseModel):
    """Perbandingan deterministik antara rencana induk dan rencana usulan."""

    selisih_rp: int
    hari_hewani: list[int]
    bahan_keluar: list[str]
    bahan_masuk: list[str]


class UsulanRencana(BaseModel):
    """Ringkasan rencana anak yang dihasilkan dari perubahan kendala."""

    rencana_id: UUID
    status_kelayakan: StatusKelayakan
    banding: BandingRencana


class AsistenTafsirResponse(BaseModel):
    """Respons penafsiran perubahan menu."""

    dipahami: list[dict[str, Any]]
    tidak_dipahami: list[str]
    tanda_bahaya: bool
    usulan: UsulanRencana | None = None
    sumber_tafsir: SumberTafsir


class BahanDilarangRequest(BaseModel):
    """Laporan bahan dan/atau kelompok alergen yang memicu reaksi anak."""

    model_config = ConfigDict(extra="forbid")

    bahan: list[str] = Field(default_factory=list, max_length=50)
    alergen: list[str] = Field(default_factory=list, max_length=20)


class ItemDampak(BaseModel):
    """Rincian item pesanan yang terdampak laporan bahan dilarang."""

    item_id: int
    pesanan_id: UUID
    kode_pesanan: str
    bahan: str


class BahanDilarangResponse(BaseModel):
    """Respons setelah penambahan bahan dilarang monoton pada sesi."""

    bahan_dilarang: list[str]
    snapshot_gugur: list[UUID]
    item_dibatalkan: list[ItemDampak]
    item_sudah_diambil: list[ItemDampak]
    pesanan_terdampak: list[UUID]
