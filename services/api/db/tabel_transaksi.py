"""Definisi tabel persetujuan, pesanan, rujukan, mitra, pengiriman, dan audit."""

from __future__ import annotations

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    SmallInteger,
    Table,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import CHAR, JSONB, UUID

from db.tabel_katalog import metadata

snapshot = Table(
    "snapshot",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")),
    Column(
        "sesi_id", UUID(as_uuid=True), ForeignKey("sesi.id", ondelete="CASCADE"), nullable=False
    ),
    Column("jenis", Text, nullable=False),
    Column("rencana_id", UUID(as_uuid=True), ForeignKey("rencana.id", ondelete="CASCADE")),
    Column("isi_teks", Text, nullable=False),
    Column("hash", CHAR(64), nullable=False),
    Column("status", Text, nullable=False, server_default=text("'MENUNGGU'")),
    Column("dibuat_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("kedaluwarsa_at", DateTime(timezone=True), nullable=False),
    CheckConstraint("jenis IN ('PESANAN','RUJUKAN')"),
    CheckConstraint("status IN ('MENUNGGU','DISETUJUI','DITOLAK','KEDALUWARSA','GUGUR')"),
    CheckConstraint("(jenis = 'PESANAN') = (rencana_id IS NOT NULL)"),
)
Index(
    "snapshot_rujukan_sekali",
    snapshot.c.sesi_id,
    snapshot.c.hash,
    unique=True,
    postgresql_where=text("jenis = 'RUJUKAN' AND isi_teks <> ''"),
)

persetujuan = Table(
    "persetujuan",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")),
    Column(
        "snapshot_id",
        UUID(as_uuid=True),
        ForeignKey("snapshot.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    ),
    Column("hash", CHAR(64), nullable=False),
    Column("keputusan", Text, nullable=False),
    Column("kunci_idempotensi", UUID(as_uuid=True), nullable=False, unique=True),
    Column("dibuat_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    CheckConstraint("keputusan IN ('SETUJU','TOLAK')"),
)

kunci_ditarik = Table(
    "kunci_ditarik",
    metadata,
    Column("kunci_idempotensi", UUID(as_uuid=True), primary_key=True),
    Column(
        "sesi_id", UUID(as_uuid=True), ForeignKey("sesi.id", ondelete="CASCADE"), nullable=False
    ),
    Column("pada", DateTime(timezone=True), nullable=False, server_default=func.now()),
)

pesanan = Table(
    "pesanan",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")),
    Column("kode", Text, nullable=False, unique=True),
    Column(
        "sesi_id", UUID(as_uuid=True), ForeignKey("sesi.id", ondelete="CASCADE"), nullable=False
    ),
    Column(
        "persetujuan_id",
        UUID(as_uuid=True),
        ForeignKey("persetujuan.id", ondelete="CASCADE"),
        nullable=False,
    ),
    Column("pedagang_id", SmallInteger, ForeignKey("pedagang.id"), nullable=False),
    Column("tanggal_ambil", Date, nullable=False),
    Column("cara_ambil", Text, nullable=False),
    Column("cara_bayar", Text, nullable=False),
    Column("status", Text, nullable=False, server_default=text("'MENUNGGU_PEDAGANG'")),
    Column("total_rp", Integer, nullable=False),
    Column("batas_jawab_at", DateTime(timezone=True), nullable=False),
    Column("versi", Integer, nullable=False, server_default=text("1")),
    Column("dibuat_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    UniqueConstraint("persetujuan_id", "pedagang_id", "tanggal_ambil"),
    CheckConstraint("cara_ambil IN ('AMBIL_SENDIRI','TITIP_KADER')"),
    CheckConstraint("cara_bayar IN ('BAYAR_DI_WARUNG','TITIP_UANG_KADER')"),
    CheckConstraint(
        "status IN ('MENUNGGU_PEDAGANG','DISANGGUPI','DITOLAK','HANGUS',"
        "'DIBATALKAN','SIAP','DIAMBIL','TIDAK_DIAMBIL')"
    ),
    CheckConstraint("total_rp > 0"),
    CheckConstraint("cara_bayar <> 'TITIP_UANG_KADER' OR cara_ambil = 'TITIP_KADER'"),
)
Index(
    "pesanan_satu_hidup",
    pesanan.c.sesi_id,
    pesanan.c.pedagang_id,
    pesanan.c.tanggal_ambil,
    unique=True,
    postgresql_where=text("status IN ('MENUNGGU_PEDAGANG','DISANGGUPI','SIAP')"),
)

pesanan_item = Table(
    "pesanan_item",
    metadata,
    Column("id", BigInteger, Identity(always=True), primary_key=True),
    Column(
        "pesanan_id",
        UUID(as_uuid=True),
        ForeignKey("pesanan.id", ondelete="CASCADE"),
        nullable=False,
    ),
    Column("penawaran_id", Integer, ForeignKey("penawaran.id"), nullable=False),
    Column("jumlah_kemasan", Integer, nullable=False),
    Column("harga_disetujui_rp", Integer, nullable=False),
    Column("harga_akhir_rp", Integer),
    Column("status", Text, nullable=False, server_default=text("'DIMINTA'")),
    Column("dilewati_pada", DateTime(timezone=True)),
    UniqueConstraint("pesanan_id", "penawaran_id"),
    CheckConstraint("jumlah_kemasan > 0"),
    CheckConstraint("harga_disetujui_rp > 0"),
    CheckConstraint("harga_akhir_rp > 0"),
    CheckConstraint(
        "status IN ('DIMINTA','DISANGGUPI','HABIS','HARGA_NAIK','TIDAK_DIJAWAB','DIBATALKAN')"
    ),
    CheckConstraint("dilewati_pada IS NULL OR status IN ('HABIS','HARGA_NAIK')"),
    CheckConstraint(
        "status <> 'DISANGGUPI' OR "
        "(harga_akhir_rp IS NOT NULL AND harga_akhir_rp <= harga_disetujui_rp)"
    ),
)

rujukan = Table(
    "rujukan",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")),
    Column("kode", Text, nullable=False, unique=True),
    Column(
        "sesi_id", UUID(as_uuid=True), ForeignKey("sesi.id", ondelete="CASCADE"), nullable=False
    ),
    Column(
        "persetujuan_id",
        UUID(as_uuid=True),
        ForeignKey("persetujuan.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    ),
    Column("tujuan", Text, nullable=False),
    Column("status", Text, nullable=False, server_default=text("'DISETUJUI'")),
    Column("dibuka_at", DateTime(timezone=True)),
    Column("versi", Integer, nullable=False, server_default=text("1")),
    Column("dibuat_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    CheckConstraint(
        "status IN ('DISETUJUI','TERKIRIM','DIBUKA','DITINDAKLANJUTI',"
        "'SELESAI','GAGAL_KIRIM','DITARIK')"
    ),
)

token_mitra = Table(
    "token_mitra",
    metadata,
    Column("id", BigInteger, Identity(always=True), primary_key=True),
    Column("token_hash", CHAR(64), nullable=False, unique=True),
    Column("peran", Text, nullable=False),
    Column("pesanan_id", UUID(as_uuid=True), ForeignKey("pesanan.id", ondelete="CASCADE")),
    Column("rujukan_id", UUID(as_uuid=True), ForeignKey("rujukan.id", ondelete="CASCADE")),
    Column("kedaluwarsa_at", DateTime(timezone=True), nullable=False),
    Column("dicabut_at", DateTime(timezone=True)),
    CheckConstraint("peran IN ('PEDAGANG','KADER','TPG')"),
    CheckConstraint("(peran = 'TPG') = (rujukan_id IS NOT NULL)"),
    CheckConstraint("(peran IN ('PEDAGANG','KADER')) = (pesanan_id IS NOT NULL)"),
)

pengiriman = Table(
    "pengiriman",
    metadata,
    Column("id", BigInteger, Identity(always=True), primary_key=True),
    Column(
        "event_id",
        UUID(as_uuid=True),
        nullable=False,
        unique=True,
        server_default=text("gen_random_uuid()"),
    ),
    Column("jenis", Text, nullable=False),
    Column("versi_objek", Integer, nullable=False),
    Column("pesanan_id", UUID(as_uuid=True), ForeignKey("pesanan.id", ondelete="CASCADE")),
    Column("rujukan_id", UUID(as_uuid=True), ForeignKey("rujukan.id", ondelete="CASCADE")),
    Column("payload", JSONB, nullable=False),
    Column("status", Text, nullable=False, server_default=text("'ANTRE'")),
    Column("percobaan", SmallInteger, nullable=False, server_default=text("0")),
    Column("coba_lagi_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("sewa_sampai", DateTime(timezone=True)),
    Column("galat", Text),
    CheckConstraint(
        "jenis IN ('PESANAN_BARU','ITEM_BATAL','PESANAN_BATAL','RUJUKAN_BARU','RUJUKAN_DITARIK')"
    ),
    CheckConstraint("status IN ('ANTRE','MENGIRIM','TERKIRIM','MATI','DIABAIKAN')"),
    CheckConstraint("num_nonnulls(pesanan_id, rujukan_id) = 1"),
)
Index(
    "pengiriman_sekali",
    func.coalesce(pengiriman.c.pesanan_id, pengiriman.c.rujukan_id),
    pengiriman.c.jenis,
    pengiriman.c.versi_objek,
    unique=True,
)
Index(
    "pengiriman_antre",
    pengiriman.c.coba_lagi_at,
    postgresql_where=text("status IN ('ANTRE','MENGIRIM')"),
)

sim_masuk = Table(
    "sim_masuk",
    metadata,
    Column("event_id", UUID(as_uuid=True), primary_key=True),
    Column("diterima_pada", DateTime(timezone=True), nullable=False, server_default=func.now()),
)

audit = Table(
    "audit",
    metadata,
    Column("id", BigInteger, Identity(always=True), primary_key=True),
    Column("sesi_id", UUID(as_uuid=True), ForeignKey("sesi.id", ondelete="SET NULL")),
    Column("pelaku", Text, nullable=False),
    Column("kejadian", Text, nullable=False),
    Column("objek", Text, nullable=False),
    Column("objek_id", Text),
    Column("pada", DateTime(timezone=True), nullable=False, server_default=func.now()),
    CheckConstraint("pelaku IN ('PENGASUH','PEDAGANG','KADER','TPG','SISTEM')"),
)
