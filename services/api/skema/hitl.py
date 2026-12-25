"""Skema Pydantic v2 untuk alur HITL, pesanan, rujukan, dan portal mitra."""

from __future__ import annotations

from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SnapshotReq(BaseModel):
    """Permintaan pembuatan salinan beku pesanan."""

    model_config = ConfigDict(extra="forbid")

    jenis: Literal["PESANAN"]
    rencana_id: UUID
    cara_ambil: Literal["AMBIL_SENDIRI"] = "AMBIL_SENDIRI"
    cara_bayar: Literal["BAYAR_DI_WARUNG"] = "BAYAR_DI_WARUNG"


class SnapshotRes(BaseModel):
    """Respons salinan beku pesanan yang siap ditinjau pengasuh."""

    id: UUID
    isi_teks: str
    hash: str
    kedaluwarsa_at: datetime


class PersetujuanPesananReq(BaseModel):
    """Persetujuan atau penolakan atas snapshot pesanan yang sudah dibuat server."""

    model_config = ConfigDict(extra="forbid")

    snapshot_id: UUID
    hash: str = Field(min_length=64, max_length=64, pattern=r"^[0-9a-f]{64}$")
    keputusan: Literal["SETUJU", "TOLAK"]


class PersetujuanRujukanReq(BaseModel):
    """Persetujuan pengiriman rujukan beserta isi beku mentah dari perangkat."""

    model_config = ConfigDict(extra="forbid")

    jenis: Literal["RUJUKAN"]
    isi_teks: str = Field(min_length=2)
    hash: str = Field(min_length=64, max_length=64, pattern=r"^[0-9a-f]{64}$")
    keputusan: Literal["SETUJU", "TOLAK"]


PersetujuanReq = Annotated[
    PersetujuanPesananReq | PersetujuanRujukanReq,
    Field(union_mode="smart"),
]


class PesananRingkasRes(BaseModel):
    """Ringkasan pesanan hasil persetujuan."""

    id: UUID
    kode: str
    pedagang: str
    status: str


class RujukanRes(BaseModel):
    """Representasi rujukan pada daftar, kirim ulang, dan hasil persetujuan."""

    id: UUID
    kode: str
    status: str
    dibuka_at: datetime | None
    dibuat_at: datetime
    tautan_simulasi: str | None = None


class PersetujuanRes(BaseModel):
    """Respons POST /v1/persetujuan untuk pesanan maupun rujukan."""

    keputusan: Literal["SETUJU", "TOLAK"] | None = None
    pesanan: list[PesananRingkasRes] | None = None
    rujukan: RujukanRes | None = None


class TarikRes(BaseModel):
    """Respons penarikan persetujuan pesanan atau rujukan."""

    ditemukan: bool
    sudah_dibuka: bool
    pesanan_tidak_bisa_batal: list[str]


class WarungRes(BaseModel):
    """Identitas warung tempat pengambilan pesanan."""

    nama: str
    alamat: str


class PesananItemRes(BaseModel):
    """Rincian satu baris barang dalam pesanan."""

    id: int
    bahan: str
    nama: str
    kemasan: str
    jumlah: int
    status: str
    harga_akhir_rp: int | None
    dilewati: bool


class PesananRes(BaseModel):
    """Representasi lengkap satu pesanan untuk S-15."""

    id: UUID
    kode: str
    status: str
    versi: int
    warung: WarungRes
    tanggal_ambil: date
    batas_jawab_at: datetime
    total_rp: int
    bayar_rp: int
    item: list[PesananItemRes]
    pesan_sampai: bool
    tautan_simulasi: str | None = None


class DaftarPesananRes(BaseModel):
    """Pembungkus daftar pesanan milik sesi."""

    pesanan: list[PesananRes]


class DaftarRujukanRes(BaseModel):
    """Pembungkus daftar rujukan milik sesi."""

    rujukan: list[RujukanRes]


class AksiMitraReq(BaseModel):
    """Permintaan tindakan pedagang atau TPG pada halaman mitra."""

    model_config = ConfigDict(extra="forbid")

    aksi: Literal[
        "SANGGUP",
        "HABIS",
        "HARGA_NAIK",
        "SIAP",
        "DIAMBIL",
        "BUKA",
        "TINDAK_LANJUTI",
        "SELESAI",
    ]
    item_id: int | None = Field(default=None, ge=1, le=9_000_000_000_000_000_000)
    harga_baru_rp: int | None = Field(default=None, ge=1, le=100_000_000)
    versi: int = Field(ge=1, le=1_000_000)

    @field_validator("item_id", "harga_baru_rp", "versi", mode="before")
    @classmethod
    def _tolak_bool(cls, nilai: object) -> object:
        if isinstance(nilai, bool):
            raise ValueError("harus bilangan bulat, bukan boolean")
        return nilai
