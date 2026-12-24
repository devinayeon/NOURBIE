# 07. Skema Data

**Inti untuk tim non-teknis:** Data pribadi anak (nama, berat, panjang, hasil cek) disimpan di HP saja. Server hanya menyimpan katalog bahan, harga warung, menu tanpa nama, dan pesanan atau rujukan yang sudah disetujui pengasuh.

Struktur tabel lengkap (DDL): [skema/server.sql](skema/server.sql) dan [skema/hp.sql](skema/hp.sql). Keduanya sudah diuji jalan; skrip ujinya ada di [uji/](uji/README.md) dan hasilnya di [14-rencana-uji.md](14-rencana-uji.md#sudah-dijalankan).

## Dua penyimpanan

| Penyimpanan | Isi | Tidak berisi |
|---|---|---|
| SQLite di HP | Anak, pengukuran, penapisan, alergi, bahan curiga, preferensi, menu, sajian yang sudah dimasak, izin, antrean kirim, salinan status pesanan dan rujukan | Token (ada di SecureStore) |
| PostgreSQL | Katalog, harga, sesi, rencana, snapshot, persetujuan, pesanan, rujukan, pengiriman | Tanggal lahir. Nama, ukuran, dan hasil penapisan hanya ada di rujukan yang disetujui |

## ERD server

Peta hubungan antartabel di server (setiap garis menunjukkan tabel mana terhubung ke tabel mana):

```mermaid
erDiagram
  BAHAN ||--o{ BAHAN_GIZI : punya
  BAHAN ||--o{ BAHAN_ALERGEN : mengandung
  BAHAN ||--o{ RESEP_BAHAN : dipakai
  RESEP ||--|{ RESEP_BAHAN : terdiri
  PEDAGANG ||--o{ PENAWARAN : menjual
  BAHAN ||--o{ PENAWARAN : ditawarkan
  SESI ||--o{ RENCANA : menyusun
  RENCANA |o--o{ RENCANA : digantikan
  SESI ||--o{ SNAPSHOT : melihat
  SESI ||--o{ PESANAN : memiliki
  SESI ||--o{ RUJUKAN : memiliki
  SESI ||--o{ KUNCI_DITARIK : membatalkan
  RENCANA |o--o{ SNAPSHOT : dibekukan
  SNAPSHOT ||--o| PERSETUJUAN : diputuskan
  PERSETUJUAN ||--o{ PESANAN : menghasilkan
  PERSETUJUAN ||--o| RUJUKAN : menghasilkan
  PEDAGANG ||--o{ PESANAN : menerima
  PESANAN ||--|{ PESANAN_ITEM : memuat
  PENAWARAN ||--o{ PESANAN_ITEM : dirujuk
  PESANAN ||--o{ TOKEN_MITRA : dibuka
  RUJUKAN ||--o{ TOKEN_MITRA : dibuka
  PESANAN ||--o{ PENGIRIMAN : diberitahukan
  RUJUKAN ||--o{ PENGIRIMAN : diberitahukan
  VERSI_DATA {
    text jenis
    text versi
    bool aktif
  }
```

## ERD HP

Peta hubungan antartabel yang disimpan di HP:

```mermaid
erDiagram
  ANAK ||--o{ PENGUKURAN : ditimbang
  ANAK |o--o{ PENAPISAN : ditapis
  ANAK ||--o{ ALERGEN_ANAK : punya
  ANAK ||--o{ BAHAN_CURIGA : bereaksi
  ANAK ||--o| PREFERENSI : punya
  ANAK ||--o{ RENCANA : makan
  PENAPISAN ||--o{ RENCANA : mengizinkan
  PENAPISAN ||--o{ KIRIM_TUNDA : dirujuk
  RENCANA ||--o{ SAJIAN_DIMASAK : dimasak
  KIRIM_TUNDA {
    text kunci_idempotensi
    text status
  }
  PAKET_DATA {
    text jenis
    text versi
  }
  STATUS_SERVER {
    text jenis
    text kode
  }
  IZIN {
    text jenis
    text versi_naskah
  }
```

`PENAPISAN` boleh tanpa anak hanya bila tingkatnya MERAH, karena tanda bahaya ditanyakan sebelum data anak.

## Peta tabel ke fitur

| Fitur | Tabel server | Tabel HP |
|---|---|---|
| F-01 Izin data | `sesi` | `izin` |
| F-02 Profil dan timbang | | `anak`, `pengukuran` |
| F-03, F-04 Penapisan | | `penapisan` |
| F-05 Preferensi, F-08 reaksi | `sesi.bahan_dilarang` | `alergen_anak`, `bahan_curiga`, `preferensi` |
| F-06 Katalog dan harga | `bahan`, `bahan_gizi`, `bahan_alergen`, `resep`, `resep_bahan`, `pedagang`, `penawaran` | `paket_data` |
| F-07, F-08, F-09 Menu | `rencana` | `rencana`, `sajian_dimasak` |
| F-10 Persetujuan | `snapshot`, `persetujuan` | `kirim_tunda` |
| F-11, F-14 Pesanan | `pesanan`, `pesanan_item`, `kunci_ditarik` | `kirim_tunda`, `status_server` |
| F-12 Rujukan | `rujukan`, `kunci_ditarik` | `kirim_tunda`, `status_server` |
| F-13 Halaman mitra | `token_mitra` | |
| F-15 Webhook | `pengiriman`, `sim_masuk` | |
| F-16 Mode luring | | `paket_data`, `kirim_tunda` |
| F-17 Privasi | `sesi`, `audit` | semua tabel |
| F-18 Paket data | `versi_data` | `paket_data` |

Data contoh F-01 masuk ke tabel yang sama dengan penanda. `status_server` menyimpan kode ambil, isi, dan status terakhir, supaya terbaca di warung tanpa sinyal.

**Aturan teknis SQLite di HP (`expo-sqlite`):**
- Pasang `<SQLiteProvider onInit={...}>` dan jalankan `PRAGMA journal_mode = WAL; PRAGMA foreign_keys = ON;` **di luar** transaksi migrasi pada setiap koneksi baru.
- Pakai `withTransactionAsync`, bukan `withExclusiveTransactionAsync`, karena yang kedua membuka koneksi baru tanpa `PRAGMA foreign_keys` ([dokumentasi Expo SDK 58](https://docs.expo.dev/versions/v58.0.0/sdk/sqlite/)).
- Jangan tutup koneksi milik `<SQLiteProvider>` dari layar anak. Saat "Hapus semua data", lepas (`unmount`) provider dulu, panggil `deleteDatabaseAsync()` (hapus berkas utama, `-wal`, dan `-shm`), lalu pasang ulang dengan `key` baru.

**Sesi baru** dibuat bila token lama dijawab 401. Saat itu HP mengosongkan `rencana.server_id` semua menu karena rencana lama ikut terhapus bersama sesi lama. Menu tetap bisa dimasak; untuk memesan atau mengubahnya, HP meminta `POST /v1/rencana` dulu.

<a id="aturan-yang-ditegakkan-database"></a>
## Aturan yang dijaga otomatis oleh database

Aturan di bawah ini terkunci langsung di database, sehingga tetap aman walau ada kesalahan di kode layar atau server.

| Aturan | Mekanisme |
|---|---|
| Pesanan dan rujukan hanya lahir dari persetujuan SETUJU berjenis sama | Trigger `cek_asal_tindakan`, kolom NOT NULL |
| Hash persetujuan sama dengan snapshot, belum kedaluwarsa, masih menunggu | Trigger `cek_persetujuan` |
| Satu snapshot diputuskan sekali | UNIQUE pada `persetujuan.snapshot_id` |
| Ketuk ganda tidak membuat pesanan ganda | UNIQUE pada `kunci_idempotensi` dan `(persetujuan, pedagang, tanggal)` |
| Menyetujui menu baru saat pesanan lama masih hidup tidak menggandakan belanja | Trigger `cek_persetujuan` menolak dengan `PESANAN_MASIH_BERJALAN`; indeks unik parsial `pesanan_satu_hidup` menahan yang lolos bersamaan |
| Satu hasil penapisan menghasilkan paling banyak satu rujukan yang masih hidup; sesudah ditarik atau gagal, boleh dikirim lagi | Indeks unik `kirim_tunda_rujukan_sekali` pada `penapisan_id` di HP; `snapshot_rujukan_sekali` di server menahan isi yang persis sama |
| Rujukan atau pesanan yang ditarik sebelum sampai tidak bisa disetujui | Tabel `kunci_ditarik`, diperiksa trigger |
| Pesanan dan rujukan selalu milik sesi pembuat snapshot | Trigger mengisi `sesi_id` |
| Menu yang ditutup tidak bisa disimpan di server | CHECK `menu_diizinkan`; server tidak tahu tingkatnya |
| Menu yang ditutup tidak bisa disimpan atau dihidupkan lagi di HP, termasuk menu cadangan dan usulan yang selesai dihitung sesudah hasil MERAH | View `penapisan_terbuka`, trigger `rencana_cek_izin` dan `rencana_cek_izin_ubah` |
| Hasil MERAH atau ORANYE menghentikan menu aktif dan pesanan yang masih mengantre di HP | Trigger `penapisan_tutup_menu` |
| Hasil MERAH tidak tertimpa sebelum pertanyaan "Sudah diperiksa petugas?" dijawab | Trigger `penapisan_sesudah_merah` |
| Urutan hasil tidak bergantung pada jam HP | `penapisan.nomor` yang selalu naik |
| MERAH yang berhenti di S-02 tidak menganggap berat yang belum lengkap sudah dinilai | Trigger `penapisan_menilai` |
| Hasil kedaluwarsa, atau ukuran yang belum dinilai, menahan menu baru | View `penapisan_terbuka`, kolom `pengukuran.sudah_dinilai` |
| Jawaban "ada" atau "tidak yakin" tidak bisa disimpan bersama tingkat yang lebih ringan | CHECK pada `penapisan` |
| Kaki bengkak keduanya, tidak yakin, atau belum ditanya selalu MERAH | CHECK pada `penapisan` |
| Angka yang tidak mungkin ditolak, misalnya LiLA 112 cm | CHECK pada `pengukuran` |
| Notifikasi yang sama tidak mengantre dua kali | Indeks unik `pengiriman_sekali` |
| Tekstur resep sesuai kelompok usianya | CHECK pada `resep` |
| Total rencana tidak melewati anggaran 7 hari | CHECK pada `rencana.total_rp` |
| Harga akhir tidak melebihi harga yang disetujui | CHECK pada `pesanan_item` |
| Pedagang tidak bisa memegang tautan rujukan | CHECK pada `token_mitra` |
| Versi aturan yang ditarik tidak bisa aktif | CHECK pada `versi_data.ditarik_pada` |
| Hanya satu versi data aktif per jenis; yang bukan untuk demo harus punya pengesah | Indeks unik parsial, CHECK |
| Menghapus sesi menghapus semua turunannya | ON DELETE CASCADE |
| Alergi wajib dijawab | `preferensi.alergi_dijawab_pada` NOT NULL di HP |

## Mesin status

### Rencana (HP)

```mermaid
stateDiagram-v2
  [*] --> DIHITUNG
  DIHITUNG --> AKTIF: pengasuh memilih Pakai atau menyusun pertama kali
  DIHITUNG --> DIGANTI: usulan dibuang
  AKTIF --> DIGANTI: menu baru dipakai, ada reaksi, atau hasil MERAH dan ORANYE
  AKTIF --> SELESAI: hari ke-7 lewat
  SELESAI --> [*]
  DIGANTI --> [*]
```

### Snapshot

```mermaid
stateDiagram-v2
  [*] --> MENUNGGU
  MENUNGGU --> DISETUJUI: hash cocok dan harga tidak naik
  MENUNGGU --> DITOLAK: pengasuh menolak
  MENUNGGU --> KEDALUWARSA: lewat batas waktu
  MENUNGGU --> GUGUR: harga item naik atau kedaluwarsa, item habis, atau bahan jadi terlarang
```

Bila hasil MERAH atau ORANYE datang saat snapshot masih menunggu, HP tidak memberi tahu server alasannya. HP hanya mengirim `TARIK` bila persetujuannya sudah mengantre; snapshot itu lalu kedaluwarsa sendiri.

### Pesanan

```mermaid
stateDiagram-v2
  [*] --> MENUNGGU_PEDAGANG
  MENUNGGU_PEDAGANG --> DISANGGUPI
  MENUNGGU_PEDAGANG --> DITOLAK
  MENUNGGU_PEDAGANG --> HANGUS: tanpa jawaban sampai batas
  MENUNGGU_PEDAGANG --> DIBATALKAN
  DISANGGUPI --> SIAP
  DISANGGUPI --> DIBATALKAN
  DISANGGUPI --> TIDAK_DIAMBIL: tanggal ambil lewat
  SIAP --> DIAMBIL
  SIAP --> TIDAK_DIAMBIL
  SIAP --> DIBATALKAN: hanya karena alergi
```

Item punya status sendiri: `DIMINTA` → `DISANGGUPI`, `HABIS`, `HARGA_NAIK`, `TIDAK_DIJAWAB`, atau `DIBATALKAN`. `DIBATALKAN` selalu berasal dari pihak pengasuh: pesanan dibatalkan, atau bahannya dilaporkan terlarang. "Lanjut tanpa ini" hanya mengisi `dilewati_pada`; jawaban warung tidak ditimpa. Item yang masih `DIMINTA` pada batas jawab menjadi `TIDAK_DIJAWAB`.

Status pesanan ditentukan saat tidak ada lagi item `DIMINTA`. Pakai baris pertama yang cocok:

| Keadaan item | Status pesanan |
|---|---|
| Minimal satu `DISANGGUPI` | `DISANGGUPI` |
| Minimal satu `HABIS` atau `HARGA_NAIK` | `DITOLAK` |
| Minimal satu `TIDAK_DIJAWAB` | `HANGUS` |
| Semua `DIBATALKAN` | `DIBATALKAN` |

`total_rp` adalah total yang disetujui dan tidak berubah. Yang harus dibayar, `bayar_rp`, dihitung API dari item `DISANGGUPI`.

**Batas pesan** adalah `jam_batas_pesan` pada sehari sebelum tanggal ambil. `rencana.kedaluwarsa_at` adalah batas pesan paling awal di rencana itu, jadi rencana untuk besok berhenti bisa dipesan malam ini. `batas_jawab_at` = dua jam sesudah persetujuan (ASUMSI).

Tugas berkala setiap 30 detik (ASUMSI) menjalankan semua perpindahan karena waktu: snapshot, batas jawab, tanggal ambil, dan **penghapusan sesi yang kedaluwarsa** beserta turunannya.

### Rujukan

```mermaid
stateDiagram-v2
  [*] --> DISETUJUI
  DISETUJUI --> TERKIRIM
  DISETUJUI --> GAGAL_KIRIM: percobaan habis
  GAGAL_KIRIM --> DISETUJUI: kirim ulang
  GAGAL_KIRIM --> DIBUKA: petugas membuka tautan
  GAGAL_KIRIM --> DITARIK
  DISETUJUI --> DIBUKA: petugas membuka sebelum tanda terima
  TERKIRIM --> DIBUKA: petugas menekan Buka
  DIBUKA --> DITINDAKLANJUTI
  DITINDAKLANJUTI --> SELESAI
  DISETUJUI --> DITARIK
  TERKIRIM --> DITARIK
  DIBUKA --> DITARIK
  DITINDAKLANJUTI --> DITARIK
  SELESAI --> DITARIK
```

### Pengiriman

`ANTRE` → `MENGIRIM` → `TERKIRIM`, atau kembali ke `ANTRE` dengan jeda, atau `MATI` setelah percobaan habis. `DIABAIKAN` bila pesanan dibatalkan atau rujukan ditarik sebelum terkirim. Baris yang gagal di tengah jalan diambil lagi setelah sewanya habis, dengan `event_id` yang sama.

Setiap perubahan status memakai `UPDATE ... WHERE id = ? AND versi = ?`. Dua perubahan bersamaan berarti yang kedua menerima 409.

## Isi snapshot

Rupiah dan gram berupa bilangan bulat. `isi_teks` adalah JSON dengan kunci terurut dan tanpa spasi, disimpan sebagai TEXT. Snapshot PESANAN dibuat server sebelum disetujui. Snapshot RUJUKAN dibuat di HP dan baru masuk server dalam transaksi yang sama dengan persetujuannya.

**PESANAN**

| Kunci | Contoh |
|---|---|
| `versi_skema` | 1 |
| `rencana_id`, `versi_harga` | uuid, 12 |
| `dikecualikan` | `["KRUSTASEA"]` |
| `anggaran_7_hari_rp`, `total_rp` | 126000, 121800 |
| `kekurangan` | `["BESI_MG"]` |
| `belanja[]` | tanggal, pedagang, item (penawaran, kemasan, jumlah, harga) |
| `dibekukan_pada`, `berlaku_sampai` | waktu server |
| `cara_ambil`, `cara_bayar` | `AMBIL_SENDIRI`, `BAYAR_DI_WARUNG`. Titip kader dan cara cadangannya adalah P1, belum dirancang |

**RUJUKAN**

| Kunci | Catatan |
|---|---|
| `versi_skema`, `versi_aturan`, `versi_izin` | |
| `dibekukan_pada`, `berlaku_sampai` | waktu HP; server menolak bila sudah lewat menurut jam server |
| `tingkat`, `tanda_bahaya`, `edema`, `gejala` | jawaban apa adanya, termasuk "tidak yakin" dan "belum ditanya" |
| `anak` | panggilan, jenis kelamin, usia bulan; tanpa tanggal lahir. `null` bila MERAH sebelum data anak diisi |
| `ukuran[]` | jenis, nilai, tanggal; hanya yang `WAJAR` atau `DIULANG_SAMA` |
| `zscore`, `kecepatan`, `status_kms` | null bila tidak dihitung |
| `alasan[]` | ID aturan dan kalimat templat |
| `tujuan` | Puskesmas simulasi |

Di `kirim_tunda`, penarikan (`TARIK`) memakai kunci baru; `isi_teks`-nya memuat kunci rujukan atau pesanan yang ditarik. `versi_izin` diambil dari tabel `izin`.

## Satuan dan pembulatan

| Besaran | Simpan | Tampil |
|---|---|---|
| Berat | gram, bilangan bulat | kg, dua angka desimal, dan dibacakan |
| Panjang, LiLA | milimeter | cm, satu desimal |
| Uang | rupiah, bilangan bulat | `Rp121.800` |
| Waktu server | `timestamptz` UTC | WIB, WITA, atau WIT sesuai HP |
| Tanggal lahir dan timbang | tanggal tanpa jam | `21 Des 2026` |

Usia dihitung dari tanggal, bukan dari jam, supaya zona waktu tidak menggeser umur. Tanggal ambil dan batas pesan pedagang memakai zona `Asia/Jakarta` di MVP (ASUMSI), karena semua pedagang sintetis berada di satu kecamatan.

## Retensi (ASUMSI)

| Data | Lama |
|---|---|
| Sesi demo dan semua turunannya | 24 jam sejak dibuat. Setiap SETUJU memperpanjangnya sampai dua hari sesudah tanggal ambil terakhir, atau tujuh hari sesudah rujukan |
| Isi rujukan yang ditarik | `isi_teks` langsung dikosongkan; hash dan waktunya tetap |
| Snapshot yang tidak diputuskan | sampai kedaluwarsa, lalu dihapus bersama sesi |
| Log aplikasi | 14 hari, tanpa isi permintaan |
| Data pilot | Belum ditetapkan; menunggu penilaian dampak |
