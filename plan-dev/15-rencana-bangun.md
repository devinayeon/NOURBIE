# 15. Rencana Bangun

**Inti untuk tim non-teknis:** Dokumen ini adalah peta kerja 4 orang sampai 1 Desember 2027, lengkap dengan urutan tugas, skenario demo panggung, dan rencana bila waktu menipis. Untuk mulai bekerja, langsung ke [papan tugas](#papan-tugas).

## Urutan

```mermaid
flowchart LR
  F1[1 Fondasi dan data] --> F2[2 Mesin klinis]
  F1 --> F3[3 Mesin optimasi]
  F1 --> F5A[5a Persetujuan di server]
  F2 --> F4[4 Alur utama HP]
  F3 --> F4
  F4 --> F5B[5b Persetujuan di HP]
  F5A --> F5B
  F3 --> F6[6 Agen Ubah menu]
  F4 --> F6
  F5B --> F7[7 Pengerasan dan rilis]
  F6 --> F7
```

| # | Fase | Ukuran | Selesai bila |
|---|---|---|---|
| 1 | Fondasi dan data | L | CI hijau (`expo lint`, `ruff`); kontrak `@hey-api/openapi-ts` (TS + Zod v4); WHO ber-checksum; 20 bahan TKPI + 12 resep/usia; `/v1/sesi` & `/v1/paket`; Expo SDK 58 (React) + `SQLiteProvider`; 1 rencana contoh; APK kosong jalan di HP |
| 2 | Mesin klinis | M | V1–V35 lulus; HP membaca paket bawaan tanpa sinyal; `periksaRencana` lulus pada rencana contoh; aturan dibaca ahli gizi |
| 3 | Mesin optimasi | L | US-19, kecuali penolakan persetujuan (di 5a); INV-01 sampai INV-13 lulus dengan 40 bahan dan 21 resep per kelompok usia; waktu terukur di server demo; atlas terbentuk |
| 4 | Alur utama HP | L | US-01 sampai US-05, US-07 sampai US-09, dan US-18 lulus dalam mode pesawat dan daring, kecuali soal pesanan (di 5b) |
| 5a | Persetujuan di server | L | US-20 lulus memakai rencana contoh; 27 kasus database lulus di PostgreSQL asli; persetujuan dengan harga lama ditolak; uji silang dua sesi lulus |
| 5b | Persetujuan di HP | M | US-06, US-11, US-12, US-13, US-15, dan US-16 lulus |
| 6 | Agen "Ubah menu" | M | US-10; kumpulan emas melewati ambang; tombol cepat berfungsi saat LLM mati |
| 7 | Pengerasan dan rilis | M | US-17 dan US-21; S-01 sampai S-23 dan M-01 diperiksa di HP nyata; skrip demo berjalan tiga kali berturut tanpa galat, termasuk mode pesawat |

**Jalur kritis adalah data di fase 1, bukan kode.** Nilai TKPI, resep per usia, dan pengesahan ahli gizi butuh kerja manusia dan tidak bisa dipercepat dengan menambah pengembang. US-14 (titip kader) adalah P1, di luar fase ini.

**Syarat kurasi resep yang mudah terlewat (tugas 3.4):** sediakan resep utama bebas telur, ikan, sapi, dan kedelai minimal **7 resep** untuk 6–8 bulan dan **11 resep** untuk 9–23 bulan (anak ASI; non-ASI butuh 11 dan 14). Tanpa itu, anak dengan empat alergi hanya mendapat `KATALOG_KURANG` ([alasannya](10-mesin-optimasi.md#hasil-spike)).

## Pembagian peran yang disarankan

| Orang | Peran | Tanggung jawab |
|---|---|---|
| 1 | Frontend | Mesin klinis di HP dan layar utama |
| 2 | Backend | Server, solver, persetujuan, agen LLM |
| 3 | Data dan gizi | Tabel WHO, TKPI, resep, harga, ahli gizi, uji pemahaman, video, berkas lomba |
| 4 | Desain, uji, dan ketua tim | Gambar layar, layar pendukung, halaman mitra, pengujian, proposal |

Ini pembagian awal. Tukar menurut keahlian masing-masing, asal urutan "Butuh" tetap diikuti. Orang 2 paling padat dari Maret sampai Agustus; jangan menambah tugasnya. Orang 3 paling longgar setelah Mei, jadi uji pemahaman, video, dan berkas lomba ada padanya.

## Jadwal

Tanggal target adalah hari Minggu di akhir pekan kerja. Tanggal ini ASUMSI: belum memperhitungkan kalender ujian dan kecepatan kerja tim. Papan disusun dengan anggapan satu tugas selesai dalam satu sampai empat akhir pekan. Sesuaikan sekali setelah fase 1 selesai, karena saat itu kecepatan tim sudah terlihat.

| Tahap | Selesai paling lambat | Periksa |
|---|---|---|
| Fase 1 | 7 Mar 2027 | 20 bahan dan 12 resep per kelompok usia sudah ada |
| Jeda Lebaran | 8–14 Mar 2027 | Tidak ada target |
| Fase 2 | 4 Apr 2027 | V1–V35 lulus |
| Fase 3 | 23 Mei 2027 | Menu keluar dari server demo |
| Fase 4 | 4 Jul 2027 | Alur utama jalan di HP nyata |
| Fase 5a dan 5b | 22 Ags 2027 | Pesanan dan rujukan jalan ujung ke ujung |
| Fase 6 | 19 Sep 2027 | "Ubah menu" jalan |
| Fase 7 | 17 Okt 2027 | Skrip demo tiga kali tanpa galat |
| Fitur dibekukan | 24 Okt 2027 | Sesudah ini hanya perbaikan kesalahan |
| APK final dan video | 7 Nov 2027 | Terpasang di HP yang belum pernah memakainya |
| Berkas lomba dikirim | 24 Nov 2027 | Satu pekan sebelum tenggat |

Bila satu fase terlambat lebih dari dua pekan, potong menurut [daftar potong](#yang-dipotong-lebih-dulu-bila-waktu-habis). Jangan memakai waktu cadangan November untuk fitur baru.

## Papan tugas

Nomor di kolom "Orang" mengikuti [pembagian peran](#pembagian-peran-yang-disarankan). Mulai tugas setelah kolom "Butuh"-nya selesai. Tugas tanpa "Butuh" bisa dimulai sejak awal. Bila target sebuah tugas lebih awal daripada kemampuan nyata, geser targetnya dan semua yang membutuhkannya, jangan melewati "Butuh". Semua target jatuh pada tahun 2027, hari Minggu, kecuali 7.10.

### Fase 1: fondasi dan data

| No | Tugas | Orang | Butuh | Target | Acuan | Selesai bila |
|---|---|---|---|---|---|---|
| 0.1 | Perbaiki draf proposal | 4 | | 17 Jan | [00](00-temuan-draf.md) | Baris 1 sampai 3 di [README](README.md#yang-wajib-diselesaikan-sebelum-mengirim-proposal) masuk ke draf |
| 0.2 | Dapatkan panduan dan kriteria lomba | 4 | | 10 Jan | [01](01-prd.md#pertanyaan-terbuka) | Kriteria nilai, bentuk berkas, dan cara juri mencoba aplikasi tertulis di 01 |
| 1.1 | Repo (`Node 22.18+/24.3+`, `Python 3.12+`, `pnpm` `nodeLinker: hoisted`), CI (`expo lint`, `ruff`), `docker compose` | 2 | | 10 Jan | [06](06-arsitektur.md#struktur-repo) | CI hijau pada repo kosong |
| 1.2 | Kerangka Expo SDK 58 (React), empat tab, SQLite (`SQLiteProvider`), dan paket inti di [06](06-arsitektur.md#frontend-react) | 1 | 1.1 | 7 Feb | [05](05-user-flow.md#rute-expo-router), [hp.sql](skema/hp.sql), [uji/](uji/README.md) | APK kosong terpasang di HP nyata; 22 uji di `uji_hp.py` lulus di repo |
| 1.3 | PostgreSQL (`psycopg[binary]` v3), SQLAlchemy Core sinkron (`create_engine`), dan migrasi Alembic | 2 | 1.1 | 31 Jan | [server.sql](skema/server.sql), [06](06-arsitektur.md#keputusan-arsitektur), [07](07-skema-data.md), [uji/](uji/README.md) | 27 uji `uji_server.mjs` lulus di pytest; pola rute `def` sinkron + `async def` khusus solver/AI (`ADR-11`) aktif |
| 1.4 | Endpoint sesi (buat dan hapus) dan paket, kontrak `@hey-api/openapi-ts` | 2 | 1.3 | 28 Feb | [08](08-kontrak-api.md) | Tipe TS dan skema Zod v4 terbentuk otomatis dari OpenAPI 3.1; `DELETE /v1/sesi` menghapus semua turunannya |
| 1.5 | Impor tabel WHO | 3 | | 17 Jan | [09](09-mesin-klinis.md#perhitungan), [uji/](uji/README.md#tabel-who) | 20 baris acak cocok dengan berkas asli |
| 1.6 | Nilai gizi [20 bahan pertama](10-mesin-optimasi.md#katalog-40-bahan) dari TKPI dan sumber kedua | 3 | | 31 Jan | [10](10-mesin-optimasi.md#katalog-40-bahan) | Tiap angka punya sumber; folat terisi; izin memuat nilai TKPI di repo publik sudah ditanyakan |
| 1.7 | 12 resep per kelompok usia: 8 utama, 4 selingan | 3 | 1.6 | 28 Feb | [10](10-mesin-optimasi.md#satu-porsi), [09](09-mesin-klinis.md#gerbang-pangan-menurut-usia) | Takaran sendok dan gram terisi; tanpa gula dan garam tambahan; resep 6–8 bulan minimal 75 kkal |
| 1.8 | Harga sintetis enam warung | 3 | 1.6 | 14 Feb | [10](10-mesin-optimasi.md#enam-pedagang-sintetis) | Tiap bahan punya minimal satu kemasan |
| 1.9 | Cari ahli gizi pendamping | 3 | | 31 Jan | [Pertanyaan untuk ahli](09-mesin-klinis.md#pertanyaan-untuk-ahli) | Ada nama dan jadwal |
| 1.10 | Token warna (`StyleSheet`), `expo-image` SVG, dan komponen dasar | 4 | 1.2 | 28 Feb | [12](12-desain-ui.md) | Terbaca pada huruf 200%; uji komponen pakai `jest-expo` + RNTL v14 + `test-renderer` |
| 1.12 | Gambar layar utama S-01 sampai S-15, S-18 sampai S-21, S-23 | 4 | | 31 Jan | [05](05-user-flow.md#naskah-layar), [12](12-desain-ui.md) | Seluruh tim menyepakati gambarnya. S-16, S-17, S-22, dan M-01 menyusul sebelum tugasnya |
| 1.11 | Satu rencana contoh dalam JSON | 3 | 1.7, 1.8 | 7 Mar | [08](08-kontrak-api.md#post-v1rencana) | Dipakai uji fase 2 dan 5a |
| 1.13 | Pemuat data dan pembentuk paket | 2 | 1.3, 1.6, 1.7, 1.8 | 7 Mar | [07](07-skema-data.md), [08](08-kontrak-api.md) | Bahan, resep, dan harga dari `data/` masuk ke database; bahan tanpa nilai gizi bersumber ditolak (US-19); empat paket selain atlas terbentuk dengan SHA-256 |

### Fase 2: mesin klinis

| No | Tugas | Orang | Butuh | Target | Acuan | Selesai bila |
|---|---|---|---|---|---|---|
| 2.1 | Usia, z-score, batas ketik ulang | 1 | 1.5 | 21 Feb | [09](09-mesin-klinis.md#perhitungan) | Z-score V1 cocok |
| 2.2 | Kecepatan tumbuh | 1 | 1.5 | 7 Mar | [09](09-mesin-klinis.md#kecepatan-tumbuh) | Kolom "Kecepatan" V1 sampai V10 cocok |
| 2.3 | Aturan R1 sampai R15 dan KBM | 1 | 2.1, 2.2 | 28 Mar | [09](09-mesin-klinis.md#aturan-triase), [uji/](uji/README.md) | V1 sampai V35 lulus, dan hasilnya sama dengan mesin acuan pada anak acak |
| 2.4 | `periksaRencana` | 4 | 1.11 | 28 Mar | [10](10-mesin-optimasi.md#invarian) | Rencana contoh lolos. Untuk INV-01 sampai INV-05 dan INV-11 sampai INV-13, satu versi rusak masing-masing ditolak |
| 2.5 | Aturan dan 12 resep pertama dibaca ahli gizi | 3 | 1.7, 1.9 | 4 Apr | [09](09-mesin-klinis.md#pertanyaan-untuk-ahli) | Jawaban tertulis untuk tiap pertanyaan; resep yang disetujui diberi tanda |
| 2.6 | Pemuat paket bawaan di HP | 1 | 1.2, 1.13 | 21 Mar | [06](06-arsitektur.md#tech-stack), [04](04-fitur-dan-alur.md#f-18-paket-data-berversi-dan-rilis-apk) | Paket di aset APK terbaca saat aplikasi pertama dibuka tanpa sinyal |

### Fase 3: mesin optimasi

| No | Tugas | Orang | Butuh | Target | Acuan | Selesai bila |
|---|---|---|---|---|---|---|
| 3.1 | Penyaringan dan model MILP | 2 | 1.7, 1.8, 1.13 | 28 Mar | [10](10-mesin-optimasi.md#formulasi), [model.py](uji/solver/model.py) | Menu keluar untuk anak contoh A |
| 3.2 | Penjadwalan dan verifikator | 2 | 3.1 | 25 Apr | [10](10-mesin-optimasi.md#invarian) | INV-01 sampai INV-08, INV-11, dan INV-13 lulus; INV-12 untuk resep dan tekstur |
| 3.3 | Status kelayakan, utas terbatas solver (`ADR-11`), dan `POST /v1/rencana` | 2 | 3.2, 1.4, 3.7 | 9 Mei | [10](10-mesin-optimasi.md#status-kelayakan-ambang-asumsi), [06](06-arsitektur.md#keputusan-arsitektur) | INV-09, INV-10, dan syarat `CUKUP` (INV-12) lulus; rute web tetap responsif saat solver jalan; `node_limit` semua tahap terkalibrasi di server demo; harga basi ditolak (US-19) |
| 3.4 | Genapi 40 bahan dan 21 resep per kelompok usia | 3 | 1.7, 1.8 | 9 Mei | [10](10-mesin-optimasi.md#katalog-40-bahan) | 20 bahan baru punya nilai bersumber dan minimal satu kemasan berharga; 14 resep utama dan 7 selingan; syarat resep bebas empat alergen terpenuhi |
| 3.5 | Atlas menu cadangan beserta paketnya, dan ukur ulang solver dengan 40 bahan | 2 | 3.3, 3.4 | 23 Mei | [06](06-arsitektur.md#atlas-menu-cadangan-di-apk) | Paket atlas ada di APK; INV lulus lagi dengan 40 bahan; p95 di bawah 5 detik |
| 3.6 | `tools/ubah_harga.py` | 3 | 1.13, 3.3 | 23 Mei | [10](10-mesin-optimasi.md#enam-pedagang-sintetis) | Menu baru memakai harga baru |
| 3.7 | Server demo | 2 | 1.4 | 11 Apr | [06](06-arsitektur.md) | `GET /v1/paket` terbuka lewat HTTPS dari HP di jaringan seluler |

### Fase 4: alur utama di HP

| No | Tugas | Orang | Butuh | Target | Acuan | Selesai bila |
|---|---|---|---|---|---|---|
| 4.1 | Mulai dan contoh: S-01, S-22 | 4 | 1.10, 1.4 | 11 Apr | [05](05-user-flow.md#naskah-layar) | Ketiga data contoh masuk ke SQLite tanpa sinyal; "Keluar" menghapus berkasnya |
| 4.2 | Tanda bahaya: S-02, S-20, S-06, S-21 | 1 | 1.10, 2.3 | 25 Apr | [05](05-user-flow.md#alur-2-darurat) | US-04, dalam mode pesawat |
| 4.3 | Data anak dan timbang: S-03, S-04, S-19 | 1 | 1.10, 2.1 | 11 Apr | [05](05-user-flow.md#naskah-layar) | US-02 |
| 4.4 | Hasil dan riwayat: S-05, S-16 | 1 | 2.3, 4.2, 4.3 | 9 Mei | [05](05-user-flow.md#hasil-per-tingkat-s-05) | US-03 dan US-05 |
| 4.5 | Makanan, uang, proses: S-07, S-08, S-09 | 4 | 1.10, 3.3 | 6 Jun | [04](04-fitur-dan-alur.md#f-07-penyusun-menu) | US-07 dan US-08 |
| 4.6 | Menu dan resep: S-10, S-11, S-18 | 1 | 1.10, 3.3 | 6 Jun | [04](04-fitur-dan-alur.md#f-08-menu-7-hari-dan-resep) | US-08, dan US-09 kecuali reaksi |
| 4.7 | Reaksi: S-23 | 1 | 4.2, 4.6 | 13 Jun | [05](05-user-flow.md#alur-6-reaksi-setelah-makan) | US-09; semua bahan di sajian itu tidak muncul lagi |
| 4.8 | Pencarian atlas tanpa sinyal | 1 | 2.4, 2.6, 3.5, 4.1, 4.4, 4.5, 4.6 | 27 Jun | [06](06-arsitektur.md#atlas-menu-cadangan-di-apk) | US-18 kecuali soal pesanan; US-01, dengan ketiga contoh berjalan sampai menu cadangan |
| 4.9 | Periksa layar fase 4 di HP nyata | 4 | 4.7, 4.8 | 4 Jul | [12](12-desain-ui.md#gerbang-desain-di-fase-4) | Temuan serius selesai. Periksa tiap layar begitu jadi, jangan menunggu semuanya |

### Fase 5a: persetujuan di server

| No | Tugas | Orang | Butuh | Target | Acuan | Selesai bila |
|---|---|---|---|---|---|---|
| 5a.1 | Snapshot dan persetujuan | 2 | 1.4, 1.11, 1.13 | 13 Jun | [08](08-kontrak-api.md#post-v1persetujuan) | Ketuk dua kali menghasilkan satu pesanan; persetujuan dengan harga lama ditolak (US-19) |
| 5a.2 | Pesanan, batal, lanjut tanpa item | 2 | 5a.1 | 27 Jun | [07](07-skema-data.md#pesanan) | US-13 di sisi server |
| 5a.3 | Rujukan dan penarikan | 2 | 5a.1 | 11 Jul | [07](07-skema-data.md#rujukan) | US-12 di sisi server |
| 5a.4 | Pekerja webhook, penerima simulasi, dan pekerjaan berkala | 2 | 5a.2, 5a.3 | 1 Ags | [11](11-agen-dan-hitl.md#pengiriman-webhook), [07](07-skema-data.md#pesanan) | US-20; sesi kedaluwarsa terhapus sendiri |
| 5a.5 | Halaman mitra M-01 | 4 | 5a.4 | 15 Ags | [04](04-fitur-dan-alur.md#f-13-halaman-mitra), [05](05-user-flow.md#naskah-layar) | US-15 dan US-16 |
| 5a.6 | Laporan bahan terlarang, batas laju, sensor log | 2 | 5a.2 | 8 Ags | [08](08-kontrak-api.md#post-v1bahan-dilarang), [13](13-keamanan-privasi.md#model-ancaman) | Item terkait batal; T-08 dan T-09 punya uji |
| 5a.7 | Uji dua sesi dan permintaan bersamaan | 4 | 5a.3 | 25 Jul | [13](13-keamanan-privasi.md#model-ancaman), [14](14-rencana-uji.md#belum-diuji) | Sesi A tidak bisa membaca sesi B; dua persetujuan pada saat yang sama menghasilkan satu pesanan di PostgreSQL asli |

### Fase 5b sampai 7

| No | Tugas | Orang | Butuh | Target | Acuan | Selesai bila |
|---|---|---|---|---|---|---|
| 5b.1 | Kirim rujukan: S-13, antrean tanpa sinyal | 1 | 4.4, 5a.3 | 25 Jul | [11](11-agen-dan-hitl.md#gerbang-persetujuan) | US-06 |
| 5b.2 | Pesanan: S-14 | 1 | 4.6, 5a.2 | 8 Ags | [11](11-agen-dan-hitl.md#gerbang-persetujuan) | US-11, dan butir pesanan di US-18 |
| 5b.3 | Status: S-15 | 1 | 5b.1, 5b.2, 5a.4, 5a.6 | 22 Ags | [05](05-user-flow.md#naskah-layar) | US-12 dan US-13 |
| 6.1 | Penafsir LLM dan alatnya | 2 | 3.3, 4.6, 6.2 | 5 Sep | [11](11-agen-dan-hitl.md#agen-ubah-menu-f-09) | Ambang rilis di [11](11-agen-dan-hitl.md#evaluasi) tercapai; tidak bisa menghapus alergen atau memesan |
| 6.2 | 60 kalimat uji beserta jawaban benarnya | 3 | | 6 Jun | [11](11-agen-dan-hitl.md#evaluasi) | Dibaca orang kedua |
| 6.3 | Ubah menu: S-12 | 1 | 4.6, 6.1 | 19 Sep | [05](05-user-flow.md#naskah-layar) | US-10; tombol cepat jalan tanpa AI |
| 7.1 | Privasi dan hapus data: S-17 | 4 | 5b.3 | 5 Sep | [13](13-keamanan-privasi.md#hapus-data) | US-17, termasuk aplikasi dimatikan di tengah penghapusan |
| 7.2 | Keystore, akun pengembang Android, `expo-build-properties`, dan APK bertanda tangan di GitHub Release | 1 | 1.2 | 5 Sep | [13](13-keamanan-privasi.md#rilis-apk) | Nama paket terdaftar; keystore cadangan luring; `allowBackup: false`, `dataExtractionRules` (SQLite + `SecureStore`), R8, HTTPS saja, dan ABI aktif; bebas rahasia; pasang bersih & perbarui sukses di HP luar tim |
| 7.5 | Pembaruan paket dan penarikan aturan | 4 | 1.13, 4.5 | 19 Sep | [04](04-fitur-dan-alur.md#f-18-paket-data-berversi-dan-rilis-apk) | US-21 |
| 7.6 | Tanyakan izin etik dan rekrut lima pengasuh | 3 | 0.2 | 25 Jul | [14](14-rencana-uji.md#uji-pemahaman) | Lima nama bersedia; jawaban soal izin etik tertulis |
| 7.3 | Uji pemahaman lima pengasuh | 3 | 5b.3, 7.6 | 3 Okt | [14](14-rencana-uji.md#uji-pemahaman) | Empat dari lima paham |
| 7.4 | Gladi demo | Semua | 3.6, 4.9, 6.3, 7.2, 7.5, 7.8 | 17 Okt | [Skrip demo](#skrip-demo) | Tiga kali berturut tanpa galat |
| 7.7 | Petunjuk pasang, APK final, dan video | 3 | 0.2, 7.3, 7.4 | 7 Nov | [13](13-keamanan-privasi.md#rilis-apk) | APK final terpasang di HP yang belum pernah memakainya, hanya dengan petunjuk itu |
| 7.8 | Periksa layar sisa dan TalkBack | 4 | 5a.5, 5b.3, 6.3, 7.1 | 26 Sep | [12](12-desain-ui.md#gerbang-desain-di-fase-4) | S-12 sampai S-15, S-17, dan M-01 tanpa temuan serius |
| 7.9 | Resep tambahan dibaca ahli gizi | 3 | 2.5, 3.4 | 20 Jun | [10](10-mesin-optimasi.md#satu-porsi) | Tiap resep disetujui atau dibuang; bila ada yang dibuang, atlas dibentuk ulang |
| 7.10 | Kirim berkas lomba | 3 | 7.7 | 24 Nov | [01](01-prd.md) | Berkas terkirim dan bukti kirimnya disimpan |

## Yang dipotong lebih dulu bila waktu habis

1. Sepuluh bahan yang [boleh ditinggalkan](10-mesin-optimasi.md#katalog-40-bahan); demo cukup dengan 30.
2. Grafik di S-16; daftar timbang tetap ada.
3. Alat `bandingkan`; tampilkan menu usulan saja.
4. Peran TPG di layar kedua saat demo; cukup status di S-15.

PIN dan titip lewat kader (P1) memang tidak ada di papan ini.

**Tidak boleh dipotong:** tanda bahaya, gerbang persetujuan, verifikator, atlas, label simulasi.

## Skrip demo

| Skenario | Data | Yang ditunjukkan |
|---|---|---|
| A | Perempuan 10 bulan, 7,60 → 7,68 kg dalam 30 hari, KMS T, alergi udang, Rp18.000 | Alur lengkap. T menyala walau kenaikannya di atas p15 WHO |
| B | Sama, tetapi 7,60 → 7,50 kg, KMS T | Berat turun dan di bawah p5; alasan bertambah |
| C | Kaki bengkak keduanya | MERAH, tanpa menu, dalam mode pesawat |

**Urutan panggung:**
1. Mode pesawat menyala. Jalankan C, lalu A: setujui rujukan (tampil "Belum terkirim"), lanjut sampai menu cadangan tampil. Tunjukkan label tanggal harga.
2. Matikan mode pesawat. Rujukan terkirim sendiri. Tekan "Perbarui menu dan harga".
3. Ketik "anak tidak suka ikan, di rumah masih ada 3 telur". Tunjukkan yang dipahami, lalu bandingkan menu.
4. Buka halaman TPG di layar kedua. Rujukan dari langkah 1 sudah ada di sana, tetapi hanya kodenya. Tekan "Buka" untuk menampilkan isinya.
5. Buka layar persetujuan pesanan, lalu **naikkan** harga satu bahan yang ada di pesanan itu dengan `tools/ubah_harga.py`. Harga yang turun tidak menggugurkan pesanan. Tekan "Pesan bahan". Tunjukkan pesanan ditolak dan selisihnya.
6. Tekan "Perbarui harga". Menu disusun ulang, lalu setujui pesanan dengan harga baru. Dari halaman warung, tandai satu bahan habis. Tunjukkan bahan lain tetap berjalan.

Harga diubah **sebelum** pesanan pertama disetujui. Bila dibalik, pesanan kedua ditolak karena pesanan pertama masih hidup, bukan karena harga. Penjawab otomatis dimatikan di panggung.

Tanggal pada data contoh dihitung mundur dari hari pemakaian. Tanggal tetap akan membuat hasil penapisan kedaluwarsa setelah tujuh hari.

**Cadangan:** server di laptop lewat hotspot, dua HP terpasang, dan video rekaman. Jangan menampilkan jawaban AI rekaman seolah langsung.

## Risiko

| Risiko | Kemungkinan | Dampak | Tindakan | Tanda awal |
|---|---|---|---|---|
| Data gizi dan resep terlambat | Tinggi | Menu tidak bisa dipakai | Mulai hari pertama; targetkan 20 bahan dulu, lalu 40 | Fase 1 selesai tanpa resep |
| Ahli gizi tidak tersedia | Sedang | Aturan tetap ASUMSI | Hubungi dosen gizi IPB lebih awal; tulis status pengesahan di aplikasi | Belum ada nama penanggung jawab |
| Solver lambat di server kecil | Sedang | Menu cadangan terlalu sering | Ukur di server demo pada fase 3; kurangi resep per permintaan | p95 > 5 detik, atau 504 lebih dari 15% |
| Penilai mempertanyakan angka klinis | Sedang | Kredibilitas | Tunjukkan [temuan draf](00-temuan-draf.md) dan tautan tabel WHO | |
| Panduan lomba membatasi hosting atau bentuk berkas | Tidak diketahui | Ubah hosting atau cara rilis | Baca panduan sebelum fase 1. Teknologi Google tidak diwajibkan | |
| Satu orang berhalangan lama | Sedang | Satu bagian berhenti | Tiap pull request dibaca orang kedua; Orang 1 dan 4 saling menggantikan, begitu juga Orang 2 dan 3 untuk data solver | Tugas lewat target dua pekan |
| Kuota atau layanan LLM habis | Sedang | Satu fitur hilang | Tombol cepat; batas belanja | 429 saat gladi |
| HP juri menolak APK, karena berasal dari luar toko atau pengembangnya tidak terdaftar | Sedang | Tidak bisa dicoba | [Daftarkan akun pengembang](13-keamanan-privasi.md#verifikasi-pengembang-android); petunjuk pasang bergambar; HP tim yang sudah terpasang dibawa ke lokasi | Pemasangan di HP orang lain gagal pada tugas 7.2 |
| PP 33/2026 berlaku 16 Jan 2027 | Pasti | Uji dengan data keluarga nyata lebih berat syaratnya | Uji pemahaman memakai data anak fiktif, bukan data anak peserta | |

## Langkah berikutnya

1. Rapat singkat: tentukan siapa Orang 1 sampai 4, dan cocokkan [jadwal](#jadwal) dengan kalender ujian.
2. Mulai tugas yang tidak menunggu apa pun: 0.1, 0.2, 1.1, 1.5, 1.6, 1.9, 1.12, dan 6.2.
3. Jawab sisa pertanyaan terbuka di [01-prd.md](01-prd.md#pertanyaan-terbuka).
