-- GiziTumbuh AI: skema di HP (expo-sqlite). Dijelaskan di ../07-skema-data.md
PRAGMA foreign_keys = ON;   -- pasang lagi di setiap koneksi; lihat ../07-skema-data.md

CREATE TABLE anak (
  id              TEXT PRIMARY KEY,
  panggilan       TEXT NOT NULL,                       -- nama panggilan, bukan nama lengkap
  jenis_kelamin   TEXT NOT NULL CHECK (jenis_kelamin IN ('L','P')),
  tanggal_lahir   TEXT NOT NULL,
  lahir_prematur  TEXT NOT NULL CHECK (lahir_prematur IN ('YA','TIDAK','TIDAK_TAHU')),
  minggu_lahir    INTEGER CHECK (minggu_lahir BETWEEN 22 AND 36),   -- ditanya hanya bila prematur; NULL = tidak tahu
  data_contoh     INTEGER NOT NULL DEFAULT 0 CHECK (data_contoh IN (0,1)),
  dibuat_at       TEXT NOT NULL,
  CHECK (lahir_prematur = 'YA' OR minggu_lahir IS NULL)
);

CREATE TABLE pengukuran (
  id           TEXT PRIMARY KEY,
  anak_id      TEXT NOT NULL REFERENCES anak(id) ON DELETE CASCADE,
  jenis        TEXT NOT NULL CHECK (jenis IN ('BERAT','PANJANG','LILA')),
  nilai        INTEGER NOT NULL CHECK (nilai > 0),     -- gram untuk BERAT, milimeter untuk lainnya
  posisi       TEXT CHECK (posisi IN ('TELENTANG','BERDIRI')),
  diukur_pada  TEXT NOT NULL,
  keabsahan    TEXT NOT NULL DEFAULT 'WAJAR' CHECK (keabsahan IN ('WAJAR','DIULANG_SAMA','BELUM_SAH','BELUM_SAH_MERAH')),
               -- selain WAJAR menyalakan R4 sampai diukur lagi; BELUM_SAH* tidak dipakai menghitung.
               -- BELUM_SAH_MERAH: kedua ketikan sama-sama memenuhi R2, jadi R2 menyala sampai diukur lagi
  dibuat_at    TEXT NOT NULL,
  status_kms   TEXT CHECK (status_kms IN ('N','T','TIDAK_TAHU')),        -- milik penimbangan, bukan penapisan; NULL = S-19 belum dijawab
  sudah_dinilai INTEGER NOT NULL DEFAULT 0 CHECK (sudah_dinilai IN (0,1)), -- diisi trigger; 0 menahan menu baru
  CHECK (jenis = 'BERAT' OR status_kms IS NULL),
  UNIQUE (anak_id, jenis, diukur_pada),                -- koreksi di tanggal sama memakai ON CONFLICT DO UPDATE
  CHECK (jenis <> 'BERAT'   OR nilai BETWEEN 1000 AND 30000),
  CHECK (jenis <> 'PANJANG' OR nilai BETWEEN 400 AND 1200),
  CHECK (jenis <> 'LILA'    OR nilai BETWEEN 50 AND 300)   -- 11,2 cm yang diketik 112 ditolak di sini
);

CREATE TABLE penapisan (
  nomor           INTEGER PRIMARY KEY AUTOINCREMENT,   -- urutan sebenarnya; jam HP bisa mundur, jadi "terakhir" = nomor terbesar
  id              TEXT NOT NULL UNIQUE,
  anak_id         TEXT REFERENCES anak(id) ON DELETE CASCADE,          -- NULL hanya untuk MERAH sebelum data anak diisi
  tanda_bahaya    TEXT NOT NULL,                       -- JSON tanda: YA (tandanya ada), TIDAK, TIDAK_YAKIN, BELUM_DITANYA
  gejala          TEXT NOT NULL,                       -- JSON demam, diare, batuk, kontak TB, dan lainnya, dengan nilai yang sama; '{}' bila belum ditanya
  reaksi          TEXT NOT NULL DEFAULT 'TIDAK' CHECK (reaksi IN ('TIDAK','RINGAN','BERAT')),   -- dari S-23
  edema           TEXT NOT NULL CHECK (edema IN ('TIDAK','SATU_KAKI','DUA_KAKI','TIDAK_YAKIN','BELUM_DITANYA')),   -- S-02 berhenti pada tanda pertama
  status_kms      TEXT NOT NULL CHECK (status_kms IN ('N','T','TIDAK_TAHU','BELUM_DITANYA')),   -- salinan dari penimbangan yang dinilai
  tingkat         TEXT NOT NULL CHECK (tingkat IN ('MERAH','ORANYE','KUNING','ABU','HIJAU')),
  izin_menu       TEXT NOT NULL CHECK (izin_menu IN ('TIDAK','TAHAN','DAMPING','YA')),
  aturan_menyala  TEXT NOT NULL,                       -- JSON daftar ID aturan
  zscore          TEXT NOT NULL,                       -- JSON waz, laz, wlz (null bila tidak dihitung)
  kecepatan       TEXT NOT NULL CHECK (kecepatan IN ('DI_BAWAH_P5','P5_P15','P15_KE_ATAS','TIDAK_DAPAT_DINILAI')),
  data_kurang     TEXT NOT NULL DEFAULT '[]',          -- JSON; dipakai tombol "Lengkapi data"
  sesudah_merah   TEXT CHECK (sesudah_merah IN ('SUDAH_DIPERIKSA','SALAH_TEKAN')),   -- jawaban halaman pembuka S-02 bila hasil sebelumnya MERAH
  versi_aturan    TEXT NOT NULL,
  dihitung_pada   TEXT NOT NULL,                       -- ISO 8601 UTC, untuk ditampilkan; jangan dipakai mengurutkan
  berlaku_sampai  TEXT NOT NULL,
  CHECK (anak_id IS NOT NULL OR tingkat = 'MERAH'),
  CHECK (edema NOT IN ('DUA_KAKI','TIDAK_YAKIN','BELUM_DITANYA') OR tingkat = 'MERAH'),
  CHECK (status_kms <> 'BELUM_DITANYA' OR tingkat = 'MERAH'),
  CHECK (tingkat <> 'MERAH' OR izin_menu = 'TIDAK'),
  CHECK (tingkat <> 'ORANYE' OR izin_menu IN ('TAHAN','TIDAK')),
  -- Jawaban dan tingkat tidak boleh bertentangan, apa pun kesalahan di kode aturan
  CHECK (tingkat = 'MERAH' OR (reaksi <> 'BERAT' AND tanda_bahaya NOT LIKE '%"YA"%' AND tanda_bahaya NOT LIKE '%"TIDAK_YAKIN"%')),
  CHECK (tingkat IN ('MERAH','ORANYE') OR (edema <> 'SATU_KAKI' AND gejala NOT LIKE '%"YA"%' AND gejala NOT LIKE '%"TIDAK_YAKIN"%')),
  CHECK (reaksi = 'TIDAK' OR tingkat <> 'HIJAU'),
  CHECK (izin_menu <> 'YA' OR tingkat = 'HIJAU')
);

-- Hasil MERAH tidak hilang karena orang lain menjawab ulang di HP yang sama.
CREATE TRIGGER penapisan_sesudah_merah BEFORE INSERT ON penapisan WHEN NEW.tingkat <> 'MERAH' AND NEW.sesudah_merah IS NULL BEGIN
  SELECT RAISE(ABORT, 'MERAH_BELUM_DITANYA') WHERE (SELECT tingkat FROM penapisan
    WHERE anak_id = NEW.anak_id OR anak_id IS NULL ORDER BY nomor DESC LIMIT 1) = 'MERAH';
END;
-- Penapisan menilai semua ukuran yang ada; ukuran yang diubah sesudahnya harus dinilai lagi.
-- MERAH yang berhenti di S-02 (KMS BELUM_DITANYA) tidak menilai ukuran, jadi berat yang belum lengkap tetap tertahan.
CREATE TRIGGER penapisan_menilai AFTER INSERT ON penapisan WHEN NEW.anak_id IS NOT NULL AND NEW.status_kms <> 'BELUM_DITANYA' BEGIN
  UPDATE pengukuran SET sudah_dinilai = 1 WHERE anak_id = NEW.anak_id;
END;
CREATE TRIGGER pengukuran_ubah AFTER UPDATE OF nilai, posisi, status_kms, keabsahan ON pengukuran BEGIN
  UPDATE pengukuran SET sudah_dinilai = 0 WHERE id = NEW.id;
END;

CREATE TABLE alergen_anak (
  anak_id  TEXT NOT NULL REFERENCES anak(id) ON DELETE CASCADE,
  alergen  TEXT NOT NULL CHECK (alergen IN ('TELUR','IKAN','KRUSTASEA','SUSU','KEDELAI','KACANG_TANAH','GANDUM')),
  status   TEXT NOT NULL CHECK (status IN ('PERNAH_AMAN','BELUM_PERNAH','CURIGA','TERDIAGNOSIS')),
  PRIMARY KEY (anak_id, alergen)
);

-- Bahan di sajian yang diikuti reaksi. Terpisah dari "tidak suka", dan tidak bisa dihapus agen atau tombol cepat.
CREATE TABLE bahan_curiga (
  anak_id       TEXT NOT NULL REFERENCES anak(id) ON DELETE CASCADE,
  kode_bahan    TEXT NOT NULL,
  reaksi        TEXT NOT NULL CHECK (reaksi IN ('RINGAN','BERAT')),
  dicatat_pada  TEXT NOT NULL,
  PRIMARY KEY (anak_id, kode_bahan)
);

CREATE TABLE preferensi (
  anak_id             TEXT PRIMARY KEY REFERENCES anak(id) ON DELETE CASCADE,
  minum_asi           INTEGER NOT NULL CHECK (minum_asi IN (0,1)),
  anggaran_harian_rp  INTEGER NOT NULL CHECK (anggaran_harian_rp >= 0),
  kas_per_belanja_rp  INTEGER NOT NULL CHECK (kas_per_belanja_rp >= 0),
  punya_kulkas        INTEGER NOT NULL CHECK (punya_kulkas IN (0,1)),
  bahan_dihindari     TEXT NOT NULL DEFAULT '[]',
  stok_rumah          TEXT NOT NULL DEFAULT '[]',
  alergi_dijawab_pada TEXT NOT NULL                    -- wajib: gagal tertutup bila belum dijawab
);

CREATE TABLE rencana (
  id               TEXT PRIMARY KEY,
  anak_id          TEXT NOT NULL REFERENCES anak(id) ON DELETE CASCADE,
  penapisan_id     TEXT NOT NULL REFERENCES penapisan(id) ON DELETE CASCADE,
  server_id        TEXT,                               -- id di server; NULL untuk atlas, dan dikosongkan saat sesi baru dibuat: tidak bisa dipesan
  sumber           TEXT NOT NULL CHECK (sumber IN ('LANGSUNG','TERSIMPAN','ATLAS')),
  status           TEXT NOT NULL CHECK (status IN ('DIHITUNG','AKTIF','SELESAI','DIGANTI')),
  status_kelayakan TEXT NOT NULL CHECK (status_kelayakan IN ('CUKUP','SEBAGIAN','TIDAK_LAYAK','KATALOG_KURANG')),
  isi              TEXT NOT NULL,
  versi_harga      INTEGER NOT NULL,
  harga_per        TEXT NOT NULL,
  kedaluwarsa_at   TEXT,                               -- batas memesan; menunya sendiri tetap bisa dimasak
  dibuat_at        TEXT NOT NULL,
  CHECK (sumber <> 'ATLAS' OR server_id IS NULL)
);
CREATE UNIQUE INDEX rencana_satu_aktif ON rencana (anak_id) WHERE status = 'AKTIF';

-- Lapis ketiga setelah layar dan API: menu cadangan pun tidak bisa disimpan untuk anak yang menunya ditutup.
-- Hasil MERAH bisa datang saat solver masih bekerja, jadi hasil yang lebih baru juga diperiksa.
-- Ukuran yang belum dinilai (aplikasi mati antara S-04 dan hasil) juga menahan menu baru.
CREATE VIEW penapisan_terbuka AS
  SELECT p.id, p.anak_id FROM penapisan p WHERE p.izin_menu IN ('YA','DAMPING')
    AND p.berlaku_sampai > strftime('%Y-%m-%dT%H:%M:%fZ','now') AND NOT EXISTS (
    SELECT 1 FROM penapisan q WHERE (q.anak_id = p.anak_id OR q.anak_id IS NULL)
      AND q.nomor > p.nomor AND q.izin_menu IN ('TIDAK','TAHAN'))
    AND NOT EXISTS (SELECT 1 FROM pengukuran u WHERE u.anak_id = p.anak_id AND u.sudah_dinilai = 0);
CREATE TRIGGER rencana_cek_izin BEFORE INSERT ON rencana BEGIN
  SELECT RAISE(ABORT, 'MENU_TIDAK_DIIZINKAN') WHERE NOT EXISTS (
    SELECT 1 FROM penapisan_terbuka t WHERE t.id = NEW.penapisan_id AND t.anak_id = NEW.anak_id);
END;
CREATE TRIGGER rencana_cek_izin_ubah BEFORE UPDATE OF status ON rencana WHEN NEW.status IN ('AKTIF','DIHITUNG') BEGIN
  SELECT RAISE(ABORT, 'MENU_TIDAK_DIIZINKAN') WHERE NOT EXISTS (
    SELECT 1 FROM penapisan_terbuka t WHERE t.id = NEW.penapisan_id AND t.anak_id = NEW.anak_id);
END;
-- MERAH dan ORANYE langsung menghentikan menu yang sedang berjalan dan persetujuan pesanan yang masih mengantre.
-- TAHAN karena data kurang (ABU, KUNING) hanya menahan menu baru: anak sehat tidak kehilangan menunya karena timbangannya lewat 31 hari.
-- Aplikasi lalu mengantre TARIK untuk kunci itu, karena permintaannya mungkin sudah sampai.
CREATE TRIGGER penapisan_tutup_menu AFTER INSERT ON penapisan WHEN NEW.tingkat IN ('MERAH','ORANYE') BEGIN
  UPDATE rencana SET status = 'DIGANTI' WHERE status IN ('AKTIF','DIHITUNG') AND (NEW.anak_id IS NULL OR anak_id = NEW.anak_id);
  UPDATE kirim_tunda SET status = 'DITARIK' WHERE jenis = 'PESANAN' AND status = 'BELUM_TERKIRIM';
END;

-- Dibutuhkan aturan alergen baru: yang sudah dimasak dalam 7 hari terakhir memakai jatah rencana berikutnya.
CREATE TABLE sajian_dimasak (
  rencana_id    TEXT NOT NULL REFERENCES rencana(id) ON DELETE CASCADE,
  tanggal       TEXT NOT NULL,
  urutan        INTEGER NOT NULL,                      -- urutan sajian pada hari itu, dari rencana.isi
  kode_resep    TEXT NOT NULL,
  alergen       TEXT NOT NULL DEFAULT '[]',            -- kelompok alergen pada sajian itu
  dimasak_pada  TEXT NOT NULL,
  PRIMARY KEY (rencana_id, tanggal, urutan)
);

CREATE TABLE kirim_tunda (
  kunci_idempotensi TEXT PRIMARY KEY,                  -- dibuat sebelum permintaan pertama
  snapshot_id       TEXT UNIQUE,                       -- dari server untuk PESANAN; NULL untuk jenis lain
  jenis             TEXT NOT NULL CHECK (jenis IN ('PESANAN','RUJUKAN','TARIK','BAHAN_DILARANG')),   -- TARIK berlaku untuk rujukan dan pesanan
  penapisan_id      TEXT REFERENCES penapisan(id) ON DELETE CASCADE,   -- asal rujukan
  hash              TEXT NOT NULL,
  isi_teks          TEXT NOT NULL,
  status            TEXT NOT NULL CHECK (status IN ('BELUM_TERKIRIM','TERKIRIM','GAGAL','KEDALUWARSA','DITARIK')),
  kedaluwarsa_at    TEXT NOT NULL,
  dibuat_at         TEXT NOT NULL,
  CHECK ((jenis = 'PESANAN') = (snapshot_id IS NOT NULL)),
  CHECK ((jenis = 'RUJUKAN') = (penapisan_id IS NOT NULL))
);
-- Satu hasil penapisan, satu rujukan. Hash tidak cukup: waktu pembekuan ikut di-hash, jadi isinya selalu berbeda.
CREATE UNIQUE INDEX kirim_tunda_rujukan_sekali ON kirim_tunda (penapisan_id) WHERE jenis = 'RUJUKAN' AND status IN ('BELUM_TERKIRIM','TERKIRIM');

-- Salinan status terakhir dari server, supaya kode ambil dan isi pesanan terbaca di warung tanpa sinyal.
CREATE TABLE status_server (
  jenis           TEXT NOT NULL CHECK (jenis IN ('PESANAN','RUJUKAN')),
  server_id       TEXT NOT NULL,
  kode            TEXT NOT NULL,
  isi             TEXT NOT NULL,                       -- JSON jawaban GET, termasuk kode bahan tiap item
  diperbarui_pada TEXT NOT NULL,
  PRIMARY KEY (jenis, server_id)
);

CREATE TABLE izin (
  jenis          TEXT NOT NULL CHECK (jenis IN ('DATA','AI')),
  versi_naskah   TEXT NOT NULL,
  disetujui_pada TEXT NOT NULL,
  PRIMARY KEY (jenis, versi_naskah)
);

CREATE TABLE paket_data (
  jenis     TEXT PRIMARY KEY CHECK (jenis IN ('KATALOG','HARGA','RESEP','ATURAN_KLINIS','ATLAS')),
  versi     TEXT NOT NULL,
  isi       TEXT NOT NULL,
  sha256    TEXT NOT NULL,
  versi_minimum TEXT,
  disahkan_oleh TEXT,                                  -- NULL: aplikasi menulis "aturan belum disahkan"
  diambil_at TEXT NOT NULL
);
