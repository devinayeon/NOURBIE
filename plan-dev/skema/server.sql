-- GiziTumbuh AI: skema server (PostgreSQL 17+). Dijelaskan di ../07-skema-data.md
-- Prinsip: server tidak menyimpan riwayat timbang. Identitas, ukuran, dan hasil penapisan anak hanya ada di dalam snapshot rujukan yang disetujui.

-- ========== 1. Data rujukan berversi ==========
CREATE TABLE versi_data (
  id             int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  jenis          text NOT NULL CHECK (jenis IN ('KATALOG','HARGA','RESEP','ATURAN_KLINIS','ATLAS')),
  versi          text NOT NULL,
  sumber         text NOT NULL,
  isi            text NOT NULL,                        -- byte JSON yang diunduh HP
  sha256         char(64) NOT NULL,                    -- dihitung dari byte UTF-8 kolom isi
  versi_minimum  text,                                 -- versi aplikasi terendah yang boleh menyusun menu
  untuk_demo     boolean NOT NULL DEFAULT true,        -- true: boleh aktif tanpa pengesah, HP menulis "belum disahkan"
  disahkan_oleh  text,
  disahkan_pada  timestamptz,
  aktif          boolean NOT NULL DEFAULT false,
  ditarik_pada   timestamptz,                          -- versi yang salah: /v1/rencana menjawab ATURAN_DITARIK
  UNIQUE (jenis, versi),
  CHECK (jenis <> 'HARGA' OR versi ~ '^[0-9]+$'),      -- dibandingkan dengan penawaran.versi_harga lewat versi::int
  CHECK (NOT aktif OR ditarik_pada IS NULL),
  CHECK (NOT aktif OR untuk_demo OR disahkan_oleh IS NOT NULL)
);
CREATE UNIQUE INDEX versi_data_satu_aktif ON versi_data (jenis) WHERE aktif;

CREATE TABLE bahan (
  id                   smallint PRIMARY KEY,
  kode                 text NOT NULL UNIQUE,
  nama                 text NOT NULL,
  kelompok             text NOT NULL CHECK (kelompok IN ('POKOK','HEWANI','NABATI','SAYUR','BUAH','LEMAK','BUMBU')),
  jenis_hewani         text CHECK (jenis_hewani IN ('UNGGAS','TELUR','IKAN','DAGING','KRUSTASEA')),
  kode_tkpi            text,
  nama_satuan          text NOT NULL,                  -- butir, ikat, ekor, sdm
  gram_per_satuan      numeric(7,1) NOT NULL CHECK (gram_per_satuan > 0),   -- berat kotor; "3 telur" menjadi gram
  faktor_bdd           numeric(4,3) NOT NULL CHECK (faktor_bdd > 0 AND faktor_bdd <= 1),
  tahan_hari_ruang     smallint NOT NULL CHECK (tahan_hari_ruang >= 1),
  tahan_hari_kulkas    smallint NOT NULL,
  usia_min_bulan       smallint NOT NULL DEFAULT 6 CHECK (usia_min_bulan >= 6),
  maks_gram_per_hari   smallint NOT NULL CHECK (maks_gram_per_hari > 0),
  maks_kali_per_minggu smallint NOT NULL DEFAULT 7 CHECK (maks_kali_per_minggu BETWEEN 1 AND 21),
  CHECK (tahan_hari_kulkas >= tahan_hari_ruang),
  CHECK ((kelompok = 'HEWANI') = (jenis_hewani IS NOT NULL))
);

CREATE TABLE bahan_gizi (
  bahan_id  smallint NOT NULL REFERENCES bahan(id),
  nutrien   text NOT NULL CHECK (nutrien IN ('ENERGI_KKAL','PROTEIN_G','LEMAK_G','BESI_MG','SENG_MG','KALSIUM_MG','FOLAT_MCG','VIT_A_PRAFORM_MCG','VIT_C_MG')),
  per_100g  numeric(10,3) NOT NULL CHECK (per_100g >= 0),
  sumber    text NOT NULL,
  PRIMARY KEY (bahan_id, nutrien)
);

CREATE TABLE bahan_alergen (
  bahan_id  smallint NOT NULL REFERENCES bahan(id),
  alergen   text NOT NULL CHECK (alergen IN ('TELUR','IKAN','KRUSTASEA','SUSU','KEDELAI','KACANG_TANAH','GANDUM')),
  PRIMARY KEY (bahan_id, alergen)
);

CREATE TABLE resep (
  id             int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  kode           text NOT NULL UNIQUE,
  nama           text NOT NULL,
  slot           text NOT NULL CHECK (slot IN ('UTAMA','SELINGAN')),
  kelompok_usia  text NOT NULL CHECK (kelompok_usia IN ('6-8','9-11','12-23')),
  tekstur        text NOT NULL CHECK (tekstur IN ('LUMAT','CINCANG','KELUARGA')),
  langkah        text NOT NULL,
  disahkan_oleh  text,
  CHECK ((kelompok_usia, tekstur) IN (('6-8','LUMAT'),('9-11','CINCANG'),('12-23','KELUARGA')))
);

CREATE TABLE resep_bahan (
  resep_id  int NOT NULL REFERENCES resep(id) ON DELETE CASCADE,
  bahan_id  smallint NOT NULL REFERENCES bahan(id),
  gram_bdd  numeric(6,1) NOT NULL CHECK (gram_bdd > 0),   -- untuk porsi 1,0, yaitu satu sajian anak ASI
  takaran_rt text NOT NULL,                              -- takaran rumah tangga: "1 sdm", "1/2 butir"
  PRIMARY KEY (resep_id, bahan_id)
);

CREATE TABLE pedagang (
  id               smallint PRIMARY KEY,
  kode             text NOT NULL UNIQUE,
  nama             text NOT NULL,
  alamat           text NOT NULL,           -- tampil bila pesanan gagal terkirim
  jenis            text NOT NULL CHECK (jenis IN ('SAYUR','IKAN','TELUR','SEMBAKO','DAGING','BUAH')),
  sintetis         boolean NOT NULL DEFAULT true,
  jam_batas_pesan  time NOT NULL,
  url_webhook      text NOT NULL,
  rahasia_ref      text NOT NULL            -- nama secret di server, bukan nilainya
);

CREATE TABLE penawaran (
  id              int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  pedagang_id     smallint NOT NULL REFERENCES pedagang(id),
  bahan_id        smallint NOT NULL REFERENCES bahan(id),
  nama_kemasan    text NOT NULL,
  isi_gram        int NOT NULL CHECK (isi_gram > 0),   -- berat kotor
  harga_rp        int NOT NULL CHECK (harga_rp > 0),
  tersedia        boolean NOT NULL DEFAULT true,
  diamati_pada    timestamptz NOT NULL,
  berlaku_sampai  timestamptz NOT NULL,
  versi_harga     int NOT NULL,
  CHECK (berlaku_sampai > diamati_pada),
  UNIQUE (pedagang_id, bahan_id, nama_kemasan, versi_harga)
);
CREATE INDEX penawaran_cari ON penawaran (bahan_id, berlaku_sampai) WHERE tersedia;

-- ========== 2. Sesi dan rencana ==========
CREATE TABLE sesi (
  id               uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  token_hash       char(64) NOT NULL UNIQUE,
  mode             text NOT NULL CHECK (mode IN ('DEMO','PILOT')),
  versi_izin_data  text NOT NULL,                      -- 'CONTOH' bila pengguna hanya menekan "Coba contoh"
  izin_data_pada   timestamptz NOT NULL,               -- dikirim HP; izin bisa diberikan sebelum ada sinyal
  dibuat_at        timestamptz NOT NULL DEFAULT now(),
  bahan_dilarang   jsonb NOT NULL DEFAULT '[]',        -- daftar kode bahan; kelompok alergen diluaskan lewat bahan_alergen sebelum disimpan
  kedaluwarsa_at   timestamptz NOT NULL                -- 24 jam, diperpanjang oleh setiap persetujuan SETUJU
);
CREATE INDEX sesi_kedaluwarsa ON sesi (kedaluwarsa_at);

CREATE TABLE rencana (
  id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  sesi_id             uuid NOT NULL REFERENCES sesi(id) ON DELETE CASCADE,
  kelompok_usia       text NOT NULL CHECK (kelompok_usia IN ('6-8','9-11','12-23')),
  minum_asi           boolean NOT NULL,
  menu_diizinkan      boolean NOT NULL CHECK (menu_diizinkan),               -- hanya true yang bisa disimpan; tingkat triase tidak dikirim
  triase_berlaku_sampai timestamptz NOT NULL,
  anggaran_harian_rp  int NOT NULL CHECK (anggaran_harian_rp >= 0),
  kas_per_belanja_rp  int NOT NULL CHECK (kas_per_belanja_rp >= 0),
  kendala             jsonb NOT NULL,        -- alergen dan bahan terlarang, stok rumah, simpan; tanpa identitas anak
  status_kelayakan    text NOT NULL CHECK (status_kelayakan IN ('CUKUP','SEBAGIAN','TIDAK_LAYAK','KATALOG_KURANG')),
  hasil               jsonb NOT NULL,
  total_rp            int NOT NULL CHECK (total_rp >= 0),
  versi_harga         int NOT NULL,
  versi_aturan        text NOT NULL,
  induk_id            uuid REFERENCES rencana(id) ON DELETE SET NULL,        -- rencana sebelum "Ubah menu"
  dibuat_at           timestamptz NOT NULL DEFAULT now(),
  kedaluwarsa_at      timestamptz NOT NULL,                                  -- batas pesan warung yang paling awal di rencana ini
  CHECK (total_rp <= anggaran_harian_rp * 7)
);
CREATE INDEX rencana_sesi ON rencana (sesi_id, dibuat_at DESC);

-- ========== 3. Gerbang persetujuan (HITL) ==========
CREATE TABLE snapshot (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  sesi_id         uuid NOT NULL REFERENCES sesi(id) ON DELETE CASCADE,
  jenis           text NOT NULL CHECK (jenis IN ('PESANAN','RUJUKAN')),
  rencana_id      uuid REFERENCES rencana(id) ON DELETE CASCADE,
  isi_teks        text NOT NULL,             -- JSON kanonik; TEXT agar urutan kunci tidak berubah
  hash            char(64) NOT NULL,         -- SHA-256 dari isi_teks
  status          text NOT NULL DEFAULT 'MENUNGGU' CHECK (status IN ('MENUNGGU','DISETUJUI','DITOLAK','KEDALUWARSA','GUGUR')),
  dibuat_at       timestamptz NOT NULL DEFAULT now(),
  kedaluwarsa_at  timestamptz NOT NULL,
  CHECK ((jenis = 'PESANAN') = (rencana_id IS NOT NULL))
);
CREATE UNIQUE INDEX snapshot_rujukan_sekali ON snapshot (sesi_id, hash) WHERE jenis = 'RUJUKAN' AND isi_teks <> '';   -- "Kirim" ditekan dua kali; yang ditarik isinya kosong

CREATE TABLE persetujuan (
  id                 uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  snapshot_id        uuid NOT NULL UNIQUE REFERENCES snapshot(id) ON DELETE CASCADE,
  hash               char(64) NOT NULL,
  keputusan          text NOT NULL CHECK (keputusan IN ('SETUJU','TOLAK')),
  kunci_idempotensi  uuid NOT NULL UNIQUE,
  dibuat_at          timestamptz NOT NULL DEFAULT now()
);

-- Pengasuh menarik rujukan atau pesanan sebelum permintaannya sampai: kunci dicatat supaya yang datang terlambat ditolak.
CREATE TABLE kunci_ditarik (
  kunci_idempotensi  uuid PRIMARY KEY,
  sesi_id            uuid NOT NULL REFERENCES sesi(id) ON DELETE CASCADE,
  pada               timestamptz NOT NULL DEFAULT now()
);

CREATE FUNCTION cek_persetujuan() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE s snapshot%ROWTYPE;
BEGIN
  SELECT * INTO s FROM snapshot WHERE id = NEW.snapshot_id FOR UPDATE;
  IF EXISTS (SELECT 1 FROM kunci_ditarik WHERE kunci_idempotensi = NEW.kunci_idempotensi) THEN RAISE EXCEPTION 'PERSETUJUAN_DITARIK'; END IF;
  IF s.hash <> NEW.hash THEN RAISE EXCEPTION 'HASH_BERBEDA'; END IF;
  IF s.status = 'GUGUR' THEN RAISE EXCEPTION 'SNAPSHOT_GUGUR'; END IF;
  IF s.status IN ('DISETUJUI','DITOLAK') THEN RAISE EXCEPTION 'SNAPSHOT_TIDAK_MENUNGGU'; END IF;
  IF s.status = 'KEDALUWARSA' OR s.kedaluwarsa_at <= now() THEN RAISE EXCEPTION 'SNAPSHOT_KEDALUWARSA'; END IF;
  IF NEW.keputusan = 'SETUJU' AND s.jenis = 'PESANAN' AND EXISTS (SELECT 1 FROM pesanan WHERE sesi_id = s.sesi_id
     AND status IN ('MENUNGGU_PEDAGANG','DISANGGUPI','SIAP')) THEN RAISE EXCEPTION 'PESANAN_MASIH_BERJALAN'; END IF;
  UPDATE snapshot SET status = CASE NEW.keputusan WHEN 'SETUJU' THEN 'DISETUJUI' ELSE 'DITOLAK' END WHERE id = s.id;
  RETURN NEW;
END $$;
CREATE TRIGGER persetujuan_cek BEFORE INSERT ON persetujuan FOR EACH ROW EXECUTE FUNCTION cek_persetujuan();

-- ========== 4. Pesanan dan rujukan ==========
CREATE TABLE pesanan (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  kode            text NOT NULL UNIQUE,
  sesi_id         uuid NOT NULL REFERENCES sesi(id) ON DELETE CASCADE,       -- diisi trigger dari snapshot, bukan dari pemanggil
  persetujuan_id  uuid NOT NULL REFERENCES persetujuan(id) ON DELETE CASCADE,
  pedagang_id     smallint NOT NULL REFERENCES pedagang(id),
  tanggal_ambil   date NOT NULL,
  cara_ambil      text NOT NULL CHECK (cara_ambil IN ('AMBIL_SENDIRI','TITIP_KADER')),
  cara_bayar      text NOT NULL CHECK (cara_bayar IN ('BAYAR_DI_WARUNG','TITIP_UANG_KADER')),
  status          text NOT NULL DEFAULT 'MENUNGGU_PEDAGANG' CHECK (status IN
                  ('MENUNGGU_PEDAGANG','DISANGGUPI','DITOLAK','HANGUS','DIBATALKAN','SIAP','DIAMBIL','TIDAK_DIAMBIL')),
  total_rp        int NOT NULL CHECK (total_rp > 0),
  batas_jawab_at  timestamptz NOT NULL,
  versi           int NOT NULL DEFAULT 1,
  dibuat_at       timestamptz NOT NULL DEFAULT now(),
  UNIQUE (persetujuan_id, pedagang_id, tanggal_ambil),
  CHECK (cara_bayar <> 'TITIP_UANG_KADER' OR cara_ambil = 'TITIP_KADER')
);
CREATE UNIQUE INDEX pesanan_satu_hidup ON pesanan (sesi_id, pedagang_id, tanggal_ambil)
  WHERE status IN ('MENUNGGU_PEDAGANG','DISANGGUPI','SIAP');   -- penahan terakhir bila dua persetujuan lolos bersamaan

CREATE TABLE pesanan_item (
  id                  bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  pesanan_id          uuid NOT NULL REFERENCES pesanan(id) ON DELETE CASCADE,
  penawaran_id        int NOT NULL REFERENCES penawaran(id),
  jumlah_kemasan      int NOT NULL CHECK (jumlah_kemasan > 0),
  harga_disetujui_rp  int NOT NULL CHECK (harga_disetujui_rp > 0),
  harga_akhir_rp      int CHECK (harga_akhir_rp > 0),
  status              text NOT NULL DEFAULT 'DIMINTA' CHECK (status IN
                      ('DIMINTA','DISANGGUPI','HABIS','HARGA_NAIK','TIDAK_DIJAWAB','DIBATALKAN')),   -- DIBATALKAN selalu dari pihak pengasuh
  dilewati_pada       timestamptz,            -- "Lanjut tanpa ini"; jawaban warung tidak ditimpa
  UNIQUE (pesanan_id, penawaran_id),
  CHECK (dilewati_pada IS NULL OR status IN ('HABIS','HARGA_NAIK')),
  CHECK (status <> 'DISANGGUPI' OR (harga_akhir_rp IS NOT NULL AND harga_akhir_rp <= harga_disetujui_rp))
);

CREATE TABLE rujukan (
  id                 uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  kode               text NOT NULL UNIQUE,
  sesi_id            uuid NOT NULL REFERENCES sesi(id) ON DELETE CASCADE,
  persetujuan_id     uuid NOT NULL UNIQUE REFERENCES persetujuan(id) ON DELETE CASCADE,
  tujuan             text NOT NULL,
  status             text NOT NULL DEFAULT 'DISETUJUI' CHECK (status IN
                     ('DISETUJUI','TERKIRIM','DIBUKA','DITINDAKLANJUTI','SELESAI','GAGAL_KIRIM','DITARIK')),
  dibuka_at          timestamptz,            -- tetap terisi sesudah ditarik, supaya jawaban `tarik` sama saat diulang
  versi              int NOT NULL DEFAULT 1,
  dibuat_at          timestamptz NOT NULL DEFAULT now()
);

CREATE FUNCTION cek_asal_tindakan() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE k text; j text; ss uuid;
BEGIN
  SELECT p.keputusan, s.jenis, s.sesi_id INTO k, j, ss FROM persetujuan p JOIN snapshot s ON s.id = p.snapshot_id WHERE p.id = NEW.persetujuan_id;
  IF k IS DISTINCT FROM 'SETUJU' OR j IS DISTINCT FROM upper(TG_TABLE_NAME) THEN RAISE EXCEPTION 'TANPA_PERSETUJUAN_YANG_SESUAI'; END IF;
  NEW.sesi_id := ss;
  RETURN NEW;
END $$;
CREATE TRIGGER pesanan_asal BEFORE INSERT ON pesanan FOR EACH ROW EXECUTE FUNCTION cek_asal_tindakan();
CREATE TRIGGER rujukan_asal BEFORE INSERT ON rujukan FOR EACH ROW EXECUTE FUNCTION cek_asal_tindakan();

-- ========== 5. Mitra dan pengiriman ==========
CREATE TABLE token_mitra (
  id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  token_hash      char(64) NOT NULL UNIQUE,
  peran           text NOT NULL CHECK (peran IN ('PEDAGANG','KADER','TPG')),
  pesanan_id      uuid REFERENCES pesanan(id) ON DELETE CASCADE,
  rujukan_id      uuid REFERENCES rujukan(id) ON DELETE CASCADE,
  kedaluwarsa_at  timestamptz NOT NULL,
  dicabut_at      timestamptz,
  CHECK ((peran = 'TPG') = (rujukan_id IS NOT NULL)),
  CHECK ((peran IN ('PEDAGANG','KADER')) = (pesanan_id IS NOT NULL))
);

CREATE TABLE pengiriman (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  event_id      uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
  jenis         text NOT NULL CHECK (jenis IN ('PESANAN_BARU','ITEM_BATAL','PESANAN_BATAL','RUJUKAN_BARU','RUJUKAN_DITARIK')),
  versi_objek   int NOT NULL,
  pesanan_id    uuid REFERENCES pesanan(id) ON DELETE CASCADE,
  rujukan_id    uuid REFERENCES rujukan(id) ON DELETE CASCADE,
  payload       jsonb NOT NULL,              -- tipis: jenis, kode, versi; tanpa data anak dan tanpa token mitra
  status        text NOT NULL DEFAULT 'ANTRE' CHECK (status IN ('ANTRE','MENGIRIM','TERKIRIM','MATI','DIABAIKAN')),
  percobaan     smallint NOT NULL DEFAULT 0,
  coba_lagi_at  timestamptz NOT NULL DEFAULT now(),
  sewa_sampai   timestamptz,
  galat         text,
  CHECK (num_nonnulls(pesanan_id, rujukan_id) = 1)
);
CREATE UNIQUE INDEX pengiriman_sekali ON pengiriman (COALESCE(pesanan_id, rujukan_id), jenis, versi_objek);
CREATE INDEX pengiriman_antre ON pengiriman (coba_lagi_at) WHERE status IN ('ANTRE','MENGIRIM');

CREATE TABLE sim_masuk (                       -- penerima simulasi: event_id yang sudah diproses
  event_id       uuid PRIMARY KEY,
  diterima_pada  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE audit (
  id        bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  sesi_id   uuid REFERENCES sesi(id) ON DELETE SET NULL,
  pelaku    text NOT NULL CHECK (pelaku IN ('PENGASUH','PEDAGANG','KADER','TPG','SISTEM')),
  kejadian  text NOT NULL,
  objek     text NOT NULL,
  objek_id  text,                                      -- uuid, atau nomor item
  pada      timestamptz NOT NULL DEFAULT now()
);
