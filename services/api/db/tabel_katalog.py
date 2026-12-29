"""Definisi tabel katalog, pedagang, sesi, dan rencana SQLAlchemy Core."""

from __future__ import annotations

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    MetaData,
    Numeric,
    SmallInteger,
    Table,
    Text,
    Time,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import CHAR, JSONB, UUID

metadata = MetaData()

versi_data = Table(
    "versi_data",
    metadata,
    Column("id", Integer, Identity(always=True), primary_key=True),
    Column("jenis", Text, nullable=False),
    Column("versi", Text, nullable=False),
    Column("sumber", Text, nullable=False),
    Column("isi", Text, nullable=False),
    Column("sha256", CHAR(64), nullable=False),
    Column("versi_minimum", Text),
    Column("untuk_demo", Boolean, nullable=False, server_default=text("true")),
    Column("disahkan_oleh", Text),
    Column("disahkan_pada", DateTime(timezone=True)),
    Column("aktif", Boolean, nullable=False, server_default=text("false")),
    Column("ditarik_pada", DateTime(timezone=True)),
    UniqueConstraint("jenis", "versi"),
    CheckConstraint("jenis IN ('KATALOG','HARGA','RESEP','ATURAN_KLINIS','ATLAS')"),
    CheckConstraint("jenis <> 'HARGA' OR versi ~ '^[0-9]+$'"),
    CheckConstraint("NOT aktif OR ditarik_pada IS NULL"),
    CheckConstraint("NOT aktif OR untuk_demo OR disahkan_oleh IS NOT NULL"),
)
Index("versi_data_satu_aktif", versi_data.c.jenis, unique=True, postgresql_where=text("aktif"))

bahan = Table(
    "bahan",
    metadata,
    Column("id", SmallInteger, primary_key=True),
    Column("kode", Text, nullable=False, unique=True),
    Column("nama", Text, nullable=False),
    Column("kelompok", Text, nullable=False),
    Column("jenis_hewani", Text),
    Column("kode_tkpi", Text),
    Column("nama_satuan", Text, nullable=False),
    Column("gram_per_satuan", Numeric(7, 1), nullable=False),
    Column("faktor_bdd", Numeric(4, 3), nullable=False),
    Column("tahan_hari_ruang", SmallInteger, nullable=False),
    Column("tahan_hari_kulkas", SmallInteger, nullable=False),
    Column("usia_min_bulan", SmallInteger, nullable=False, server_default=text("6")),
    Column("maks_gram_per_hari", SmallInteger, nullable=False),
    Column("maks_kali_per_minggu", SmallInteger, nullable=False, server_default=text("7")),
    CheckConstraint("kelompok IN ('POKOK','HEWANI','NABATI','SAYUR','BUAH','LEMAK','BUMBU')"),
    CheckConstraint("jenis_hewani IN ('UNGGAS','TELUR','IKAN','DAGING','KRUSTASEA')"),
    CheckConstraint("gram_per_satuan > 0"),
    CheckConstraint("faktor_bdd > 0 AND faktor_bdd <= 1"),
    CheckConstraint("tahan_hari_ruang >= 1"),
    CheckConstraint("usia_min_bulan >= 6"),
    CheckConstraint("maks_gram_per_hari > 0"),
    CheckConstraint("maks_kali_per_minggu BETWEEN 1 AND 21"),
    CheckConstraint("tahan_hari_kulkas >= tahan_hari_ruang"),
    CheckConstraint("(kelompok = 'HEWANI') = (jenis_hewani IS NOT NULL)"),
)

bahan_gizi = Table(
    "bahan_gizi",
    metadata,
    Column("bahan_id", SmallInteger, ForeignKey("bahan.id"), primary_key=True),
    Column("nutrien", Text, primary_key=True),
    Column("per_100g", Numeric(10, 3), nullable=False),
    Column("sumber", Text, nullable=False),
    CheckConstraint(
        "nutrien IN ('ENERGI_KKAL','PROTEIN_G','LEMAK_G','BESI_MG','SENG_MG',"
        "'KALSIUM_MG','FOLAT_MCG','VIT_A_PRAFORM_MCG','VIT_C_MG')"
    ),
    CheckConstraint("per_100g >= 0"),
)

bahan_alergen = Table(
    "bahan_alergen",
    metadata,
    Column("bahan_id", SmallInteger, ForeignKey("bahan.id"), primary_key=True),
    Column("alergen", Text, primary_key=True),
    CheckConstraint(
        "alergen IN ('TELUR','IKAN','KRUSTASEA','SUSU','KEDELAI','KACANG_TANAH','GANDUM')"
    ),
)

resep = Table(
    "resep",
    metadata,
    Column("id", Integer, Identity(always=True), primary_key=True),
    Column("kode", Text, nullable=False, unique=True),
    Column("nama", Text, nullable=False),
    Column("slot", Text, nullable=False),
    Column("kelompok_usia", Text, nullable=False),
    Column("tekstur", Text, nullable=False),
    Column("langkah", Text, nullable=False),
    Column("disahkan_oleh", Text),
    CheckConstraint("slot IN ('UTAMA','SELINGAN')"),
    CheckConstraint("kelompok_usia IN ('6-8','9-11','12-23')"),
    CheckConstraint("tekstur IN ('LUMAT','CINCANG','KELUARGA')"),
    CheckConstraint(
        "(kelompok_usia, tekstur) IN (('6-8','LUMAT'),('9-11','CINCANG'),('12-23','KELUARGA'))"
    ),
)

resep_bahan = Table(
    "resep_bahan",
    metadata,
    Column("resep_id", Integer, ForeignKey("resep.id", ondelete="CASCADE"), primary_key=True),
    Column("bahan_id", SmallInteger, ForeignKey("bahan.id"), primary_key=True),
    Column("gram_bdd", Numeric(6, 1), nullable=False),
    Column("takaran_rt", Text, nullable=False),
    CheckConstraint("gram_bdd > 0"),
)

pedagang = Table(
    "pedagang",
    metadata,
    Column("id", SmallInteger, primary_key=True),
    Column("kode", Text, nullable=False, unique=True),
    Column("nama", Text, nullable=False),
    Column("alamat", Text, nullable=False),
    Column("jenis", Text, nullable=False),
    Column("sintetis", Boolean, nullable=False, server_default=text("true")),
    Column("jam_batas_pesan", Time, nullable=False),
    Column("url_webhook", Text, nullable=False),
    Column("rahasia_ref", Text, nullable=False),
    CheckConstraint("jenis IN ('SAYUR','IKAN','TELUR','SEMBAKO','DAGING','BUAH')"),
)

penawaran = Table(
    "penawaran",
    metadata,
    Column("id", Integer, Identity(always=True), primary_key=True),
    Column("pedagang_id", SmallInteger, ForeignKey("pedagang.id"), nullable=False),
    Column("bahan_id", SmallInteger, ForeignKey("bahan.id"), nullable=False),
    Column("nama_kemasan", Text, nullable=False),
    Column("isi_gram", Integer, nullable=False),
    Column("harga_rp", Integer, nullable=False),
    Column("tersedia", Boolean, nullable=False, server_default=text("true")),
    Column("diamati_pada", DateTime(timezone=True), nullable=False),
    Column("berlaku_sampai", DateTime(timezone=True), nullable=False),
    Column("versi_harga", Integer, nullable=False),
    CheckConstraint("isi_gram > 0"),
    CheckConstraint("harga_rp > 0"),
    CheckConstraint("berlaku_sampai > diamati_pada"),
    UniqueConstraint("pedagang_id", "bahan_id", "nama_kemasan", "versi_harga"),
)
Index(
    "penawaran_cari",
    penawaran.c.bahan_id,
    penawaran.c.berlaku_sampai,
    postgresql_where=text("tersedia"),
)

sesi = Table(
    "sesi",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")),
    Column("token_hash", CHAR(64), nullable=False, unique=True),
    Column("mode", Text, nullable=False),
    Column("versi_izin_data", Text, nullable=False),
    Column("izin_data_pada", DateTime(timezone=True), nullable=False),
    Column("dibuat_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("bahan_dilarang", JSONB, nullable=False, server_default=text("'[]'")),
    Column("kedaluwarsa_at", DateTime(timezone=True), nullable=False),
    CheckConstraint("mode IN ('DEMO','PILOT')"),
)
Index("sesi_kedaluwarsa", sesi.c.kedaluwarsa_at)

rencana = Table(
    "rencana",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")),
    Column(
        "sesi_id", UUID(as_uuid=True), ForeignKey("sesi.id", ondelete="CASCADE"), nullable=False
    ),
    Column("kelompok_usia", Text, nullable=False),
    Column("minum_asi", Boolean, nullable=False),
    Column("menu_diizinkan", Boolean, nullable=False),
    Column("triase_berlaku_sampai", DateTime(timezone=True), nullable=False),
    Column("anggaran_harian_rp", Integer, nullable=False),
    Column("kas_per_belanja_rp", Integer, nullable=False),
    Column("kendala", JSONB, nullable=False),
    Column("status_kelayakan", Text, nullable=False),
    Column("hasil", JSONB, nullable=False),
    Column("total_rp", Integer, nullable=False),
    Column("versi_harga", Integer, nullable=False),
    Column("versi_aturan", Text, nullable=False),
    Column("induk_id", UUID(as_uuid=True), ForeignKey("rencana.id", ondelete="SET NULL")),
    Column("dibuat_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("kedaluwarsa_at", DateTime(timezone=True), nullable=False),
    CheckConstraint("kelompok_usia IN ('6-8','9-11','12-23')"),
    CheckConstraint("menu_diizinkan"),
    CheckConstraint("anggaran_harian_rp >= 0"),
    CheckConstraint("kas_per_belanja_rp >= 0"),
    CheckConstraint("status_kelayakan IN ('CUKUP','SEBAGIAN','TIDAK_LAYAK','KATALOG_KURANG')"),
    CheckConstraint("total_rp >= 0"),
    CheckConstraint("total_rp <= anggaran_harian_rp * 7"),
)
Index("rencana_sesi", rencana.c.sesi_id, rencana.c.dibuat_at.desc())
