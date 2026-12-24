# 06. Arsitektur dan Tech Stack

Dokumen ini menjelaskan cara kerja sistem dan pilihan teknologinya. Acuan tampilan aplikasi tetap memakai **React**.

**Inti untuk tim non-teknis:**
- Cek bahaya dan pertumbuhan berjalan langsung di HP, tanpa sinyal. Data anak tidak keluar kecuali pengasuh menekan "Kirim" pada rujukan.
- Server bertugas menghitung menu 7 hari, mengunci harga warung, dan meneruskan pesanan atau rujukan.
- AI hanya menerjemahkan kalimat bebas di "Ubah menu". Semua angka gizi, harga, dan status klinis datang dari hitungan pasti, bukan AI.

## Gambaran sistem

```mermaid
flowchart TB
  subgraph HP[HP pengasuh, React Native + Expo]
    UI[Layar Expo Router]
    KLINIS[packages/klinis: penapisan dan periksaRencana]
    ATLAS[Atlas menu cadangan]
    SQLITE[(SQLite: riwayat anak)]
    TUNDA[Antrean kirim tunda]
  end
  subgraph SRV[Server, satu kontainer FastAPI]
    API[API v1]
    OPT[Mesin menu SciPy HiGHS, maks 2 bersamaan]
    AGEN[Agen Ubah menu]
    MITRA[Halaman mitra HTML]
    KERJA[Pekerja pengiriman]
    SIM[Penerima simulasi]
  end
  PG[(PostgreSQL)]
  LLM[Penyedia AI]
  UI --> KLINIS
  UI --> ATLAS
  KLINIS --> SQLITE
  UI --> TUNDA
  TUNDA -->|HTTPS| API
  API --> OPT
  API --> AGEN
  AGEN -->|teks, kelompok usia, kode bahan| LLM
  AGEN --> OPT
  API --> PG
  KERJA --> PG
  KERJA -->|HTTP bertanda tangan| SIM
  MITRA --> PG
```

## Apa berjalan di mana

| Kemampuan | HP | Server | Alasan singkat |
|---|---|---|---|
| Cek bahaya dan pertumbuhan | Ya | Tidak | Darurat tidak boleh menunggu sinyal; data anak tetap di HP |
| Susun menu 7 hari | Cadangan (atlas) | Utama | Hitungan menu butuh Python dan harga warung terbaru |
| Periksa ulang menu | Ya | Ya | Dua lapis pemeriksa menjaga menu cadangan maupun server |
| Ubah menu dengan AI | Tombol cepat | Ya | Kunci AI tidak boleh disimpan di dalam APK |
| Persetujuan pesanan dan rujukan | Tampil dan tekan | Simpan dan kunci | Harga dan isi beku diperiksa dalam satu langkah |
| Riwayat timbang | Ya | Tidak | Kurangi data anak yang keluar dari HP |

## Tech stack

Semua versi dan aturan paket diperiksa lewat dokumentasi resmi, Context7, npm, dan PyPI pada **24 Desember 2026**. Tampilan aplikasi tetap memakai **React** lewat React Native dan Expo SDK 58 stabil (SDK 59 masih beta hingga awal 2027). Pasang paket Expo memakai `npx expo install` agar cocok dengan SDK.

**Prasyarat mesin bangun:** Node.js `22.18+` (atau `24.3+` LTS) untuk frontend dan alat kontrak, serta Python `3.12+` untuk backend (wajib untuk SciPy `1.18.1`).

### Frontend (React)

| Kebutuhan | Pilihan | Versi | Kegunaan singkat |
|---|---|---|---|
| Kerangka | React + React Native + Expo SDK | React 19.3.0, RN 0.88.2, Expo 58.1.5 | Tetap memakai React; langsung menjadi APK Android ringan |
| Bahasa | TypeScript (strict) | ~6.0.3 | Ikuti bawaan Expo 58; belum naik ke TS 7 |
| Pindah layar | expo-router | ~58.1.2 | Atur layar dari folder dan tombol kembali Android |
| Gaya tampilan | StyleSheet + token desain | bawaan RN | Ringan di HP murah; tanpa pustaka gaya tambahan |
| Data dari server | @tanstack/react-query | 5.108.9 | Simpan sementara, coba ulang, segarkan tab Status |
| Cek sinyal | expo-network | ~58.0.6 | Sambung ke `onlineManager` React Query saat sinyal balik |
| Database di HP | expo-sqlite | ~58.0.20 | Simpan riwayat anak dan antrean kirim di HP |
| Simpan token aman | expo-secure-store | ~58.0.4 | Simpan token sesi terenkripsi di luar SQLite |
| Formulir & cek isi | react-hook-form + @hookform/resolvers + zod | 7.94.0, 7.0.27, 4.6.7 | Validasi isian dengan aturan Zod v4 yang sama seperti server |
| Ilustrasi diam | expo-image | ~58.0.19 | Tampilkan 92 file SVG Figma dengan ringan di Android |
| Grafik dinamis | react-native-svg | 15.16.0 | Gambar busur, dacin, dan grafik yang berubah ikut angka |
| Huruf | expo-font | ~58.0.12 | Tanam Plus Jakarta Sans saat bangun APK (plugin `app.json`) |
| Daftar panjang | @shopify/flash-list | ~2.3.2 | Gulir lancar di HP murah (v2, tanpa `estimatedItemSize`) |
| Pengunci isi (hash) | expo-crypto | ~58.0.9 | Hitung SHA-256 untuk kunci persetujuan dan paket data |
| Privasi layar | expo-screen-capture | ~58.0.6 | Tutup layar di daftar aplikasi terakhir saat mode data asli |
| Setelan bangun APK | expo-build-properties | ~58.0.12 | Atur jenis prosesor Android (ABI), pengecil APK (R8), dan HTTPS saja |

- Lima paket data (katalog, harga, resep, aturan klinis, atlas) ikut di dalam APK lewat aset bawaan (`expo-asset`, sudah sepaket dengan `expo`), sehingga pakai pertama tanpa sinyal tetap jalan.
- Tidak memakai pustaka state global tambahan. Data server ada di React Query, data anak di SQLite, dan isian formulir di `react-hook-form`.
- Tidak ada notifikasi dorong di MVP. Tab Status menyegarkan diri tiap 15 detik saat terbuka, dan `focusManager` React Query ikut `AppState` agar segar saat aplikasi kembali dibuka.

<a id="backend"></a>
### Backend (Python 3.12+)

| Kebutuhan | Pilihan | Versi | Kegunaan singkat |
|---|---|---|---|
| API server | FastAPI + Pydantic | 0.168.4, 2.14.4 | Rute database memakai `def` biasa (jalan di *threadpool* FastAPI); hanya `/v1/rencana` dan `/v1/asisten/tafsir` memakai `async def`; cetak OpenAPI 3.1 dan buang nilai masukan pada galat 422 |
| Mesin menu (solver) | SciPy `milp` (HiGHS) | 1.18.1 | Pilih resep dan kemasan sesuai uang dan gizi; terbukti lewat uji awal |
| Server aplikasi | Uvicorn | 0.58.0 | Satu proses web dan satu proses pekerja kirim; hitung menu dibatasi 2 jalur sekaligus |
| Database server | PostgreSQL | 17–19 (disarankan 18/19) | Data aman dipakai bersamaan; aturan terkunci di tabel |
| Akses data & migrasi | SQLAlchemy Core + `psycopg[binary]` (v3) + Alembic | 2.1.10, 3.3.11, 1.20.1 | Koneksi sinkron `create_engine("postgresql+psycopg://...", pool_pre_ping=True)` untuk rute `def`, Alembic, dan pekerja kirim (tanpa `greenlet` dan bebas kendala *event loop* Windows); produksi pakai `psycopg[c]` |
| Halaman mitra | Jinja2 di FastAPI | 3.1.6 | Satu halaman web ringan untuk warung dan petugas |
| AI "Ubah menu" | Antarmuka `Penafsir` + `anthropic` | 2.25.0 | Penyedia AI mudah ditukar; bawaan `claude-haiku-5-5` lewat `AsyncAnthropic` |

<a id="alat-bantu"></a>
### Alat bantu dan pengujian

| Kebutuhan | Pilihan | Kegunaan singkat |
|---|---|---|
| Wadah kode (monorepo) | `pnpm 12.30.1` (TS), `uv 0.14.0` (Python) | Satu repo untuk HP dan server; setel `nodeLinker: hoisted` di `pnpm-workspace.yaml` agar paket Android tidak bentrok |
| Samakan bentuk data | `@hey-api/openapi-ts 0.99.0` (plugin `zod`) | Ubah OpenAPI 3.1 FastAPI jadi tipe TS dan aturan Zod v4; CI gagal bila beda |
| Cek gaya kode | `expo lint` (TS), `ruff 0.17.8` (Python) | Jaga kerapian kode dan tangkap salah ketik sebelum digabung |
| Uji klinis & layar (TS) | `Vitest 5.1.2` (`test.projects`) + `fast-check 5.0.1`; `jest-expo ~58.0.18` + `@testing-library/react-native 14.1.1` + `test-renderer 1.3.4` | Uji aturan gizi di HP dan lima keadaan tiap layar (React 19.3) |
| Uji solver & API (Python) | `pytest 9.2.0` + `hypothesis 6.177.4` + `httpx 0.29.0` + `schemathesis 4.36.5` | Uji aturan menu, database server, dan kontrak OpenAPI otomatis |
| Uji alur penuh di HP | `Maestro` | Uji ketuk otomatis pada APK nyata, daring dan mode pesawat |
| Bangun APK (CI) | GitHub Actions | Jalankan lint, uji, lalu `expo prebuild` + Gradle `assembleRelease` (atau `eas build --local`) dari tag |
| Cek rahasia | `gitleaks` (pemindai kunci rahasia) + pemindai isi APK | Cegah kunci API ikut masuk repo atau APK |

## Struktur repo

```
apps/mobile/            Aplikasi Expo (React Native): app/, components/ui, components/blocks, theme/, db/
packages/klinis/        Kode TS murni tanpa React: zscore, kecepatan, triase, periksaRencana
packages/kontrak/       openapi.json dan tipe TS + skema Zod hasil @hey-api/openapi-ts
services/api/
  rute/                 sesi, paket, rencana, asisten, snapshot, persetujuan, pesanan, rujukan, mitra
  optimasi/             model.py, jadwal.py, verifikator.py
  agen/                 penafsir.py, adaptor_*.py, alat.py
  kirim/                pekerja.py, simulasi.py
  db/                   tabel, migrasi Alembic
data/
  who/                  CSV kurva WHO (LMS dan kecepatan), beserta URL dan checksum
  tkpi/                 40 bahan pangan, sumber per nilai
  resep/                resep per kelompok usia, penanda pengesahan
  harga/                enam pedagang simulasi
  aturan/               aturan klinis berversi
tools/                  buat_atlas.py, cek_data.py, impor_who.py, ubah_harga.py
uji/                    vektor klinis, skenario demo, naskah Maestro
infra/                  Dockerfile, compose.yml
```

**Aturan batas antarbagian:** `packages/klinis` tidak mengimpor apa pun dari `apps/mobile` agar bisa diuji cepat tanpa HP. `optimasi/verifikator.py` tidak mengimpor `model.py` agar kesalahan solver tidak ikut masuk ke pemeriksanya.

## Atlas: menu cadangan di APK

Atlas adalah kumpulan menu yang dihitung solver yang sama saat APK dibangun, lalu dibawa di dalam HP agar tetap berguna tanpa sinyal.

| Dimensi | Nilai | Jumlah |
|---|---|---|
| Kelompok usia | 6–8, 9–11, 12–23 bulan | 3 |
| Status ASI | ya, tidak | 2 |
| Anggaran harian | Rp6.000, 9.000, 12.000, 18.000, 25.000 | 5 |
| Bahan yang bisa dibuang | telur, ikan, kedelai, sapi | 2⁴ = 16 |

Total 480 menu. Dengan waktu hitung median 2,2 detik, bangun atlas butuh sekitar 18 menit di satu proses (batas langkah dan waktu boleh dilonggarkan karena hanya berjalan saat build). Atlas tidak pernah memakai krustasea, kacang tanah, gandum, atau susu, dan selalu menganggap tanpa kulkas. Hari belanjanya 1 dan 4, atau 1, 3, 5, dan 7 bila telur dibuang.

Saat mencari menu cadangan, HP membuang menu yang memuat bahan terlarang atau lebih dari satu alergen `BELUM_PERNAH`, menghitung ulang total dengan harga terakhir (boleh kedaluwarsa dengan label tanggal), membuang yang lewat anggaran atau uang per belanja, lalu memilih kekurangan gizi terkecil. Bila kosong, HP jujur mengatakan belum bisa menyusun menu.

Menu atlas hanya untuk dimasak, tidak bisa dipesan ke warung karena belum tercatat di server.

## Anggaran waktu sistem

Target `p95` berarti 95 dari 100 percobaan selesai lebih cepat dari angka tersebut.

| Operasi | Target p95 | Cadangan bila lewat batas |
|---|---|---|
| Cek bahaya dan pertumbuhan di HP | < 100 ms | Tidak ada; harus selalu selesai |
| Susun menu (`POST /v1/rencana`) | < 5 detik; HP menunggu maks 7 detik | Pakai menu cadangan (atlas) |
| AI menafsirkan "Ubah menu" | < 8 detik | Pakai tombol cepat tanpa AI |
| Simpan persetujuan | < 1 detik | Kirim ulang dengan kunci sama |
| Bekukan pesanan (snapshot) | < 1 detik | Minta salinan beku baru |

Hasil uji awal di laptop: p95 3,3 detik pada 120 kasus umum; 6,3 detik terlama pada 144 kasus batas uang. Ukur ulang di server demo karena CPU kontainer kecil biasanya lebih lambat.

## Lingkungan

| Lingkungan | Isi | Catatan |
|---|---|---|
| Lokal | `docker compose up`: API, pekerja kirim, PostgreSQL | Dipakai juga sebagai cadangan demo lewat hotspot |
| Demo | Satu kontainer aplikasi dan satu PostgreSQL terkelola | Jaga selalu aktif agar tidak tidur saat dinilai |
| Produksi | Belum dibangun | Menunggu mitra nyata dan pemenuhan syarat hukum data |

## Keputusan arsitektur

### ADR-01 React Native dengan Expo (tetap React)
**Dipilih** dibanding React web + Capacitor dan PWA. **Untung:** tetap memakai React, komponen native Android, SQLite langsung, dan hasil APK nyata. **Rugi:** ukuran APK lebih besar daripada web dan perlu uji di HP asli. **Alasan:** proposal mewajibkan APK Android dan tim berpatokan pada React.

### ADR-02 Backend Python (FastAPI)
**Dipilih** dibanding NestJS atau rute API Expo. **Untung:** mesin menu SciPy HiGHS berjalan langsung tanpa jembatan tambahan. **Rugi:** dua bahasa (TS dan Python) di satu repo, tetapi dijaga oleh `@hey-api/openapi-ts` agar bentuk data selalu cocok.

### ADR-03 Mesin klinis hanya di HP
**Dipilih** dibanding menghitung di server atau di keduanya. **Untung:** jalan tanpa sinyal, cukup satu kode, dan data anak tidak keluar. **Rugi:** server mempercayai penanda `menu_diizinkan` dari HP. Risiko diterima karena ancamannya bug, bukan penyerang; database HP ikut mengunci menu tertutup, server hanya menerima `true`, dan `versi_minimum` bisa menarik aturan lama. Tingkat hasil tidak dikirim agar data kesehatan anak tetap di HP.

### ADR-04 Solver MILP resep per blok belanja
**Dipilih** dibanding hitung gram mentah dan hitung per hari. Hitung gram tidak jadi resep masakan. Hitung per hari sering kehabisan waktu karena urutan hari saling tertukar. Bukti ada di [10-mesin-optimasi.md](10-mesin-optimasi.md#hasil-spike).

### ADR-05 Atlas, bukan solver kedua di HP
Menulis dua mesin hitung di HP dan server rawan beda hasil. Atlas memakai hasil mesin server yang sama. **Rugi:** hanya mencakup 480 kombinasi umum.

### ADR-06 AI di balik antarmuka `Penafsir`
Bawaan: `claude-haiku-5-5` lewat SDK `anthropic` karena cepat, murah, dan akurat memanggil alat. Lomba tidak mewajibkan layanan Google. Bila penyedia AI perlu diganti (misalnya ke Gemini atau OpenAI), cukup ganti satu berkas adaptor tanpa mengubah fitur lain.

### ADR-07 Antrean kirim di PostgreSQL
Redis, Kafka, dan Temporal tidak dipakai. Beban demo kecil, dan menaruh antrean di PostgreSQL membuat persetujuan dan jadwal kirim tersimpan dalam satu transaksi aman.

### ADR-08 Riwayat anak tinggal di HP
**Untung:** data anak lebih aman dan mudah dihapus total. **Rugi:** ganti HP berarti riwayat hilang dan diisi ulang dari Buku KIA. Sinkronisasi cloud ditunda sampai ada dasar hukum dan kebutuhan nyata.

### ADR-09 Satu halaman web untuk mitra
**Untung:** warung dan petugas langsung pakai dari tautan tanpa pasang aplikasi. **Rugi:** pemegang tautan bisa bertindak untuk satu tugas itu. Dibatasi masa berlaku, satu tugas per tautan, tombol "Buka" sebelum data anak tampil, dan tanpa data anak untuk warung.

### ADR-10 Alur utama memakai kode, bukan AI
Urutan langkah selalu sama, jadi kode biasa jauh lebih cepat, murah, dan pasti benar. **Rugi:** klaim "agen AI" bertumpu pada fitur "Ubah menu" (F-09), sehingga fitur itu harus ditunjukkan jelas saat demo.

### ADR-11 Solver berjalan di utas terbatas di luar loop web
Agar server tidak macet saat menghitung menu (2–6 detik) dan tetap cepat melayani persetujuan, status, serta halaman warung, jalur tugas dipisah:
- **Rute database biasa (`def`):** memakai SQLAlchemy Core sinkron (`create_engine("postgresql+psycopg://...", pool_pre_ping=True)`). FastAPI menjalankannya otomatis di *threadpool*, seragam dengan Alembic dan pekerja kirim, tanpa `greenlet` atau aturan khusus `SelectorEventLoop` di Windows.
- **Rute solver dan AI (`async def`):** hanya `POST /v1/rencana` dan `POST /v1/asisten/tafsir`. Kueri database sinkron dijalankan lewat `def` dependency atau `anyio.to_thread.run_sync` (jangan panggil langsung di `async def`); panggilan AI memakai `AsyncAnthropic` di *event loop*. **Hanya** hitungan HiGHS (C++, melepas GIL Python) yang dibatasi `asyncio.Semaphore(2)` sebelum masuk `anyio.to_thread.run_sync`, agar cek cache database dan tunggu AI tidak ikut tertahan.
- **Batas konsistensi:** setiap tahap solver memakai `node_limit` sebagai batas utama (`INV-08`) dengan `time_limit` sebagai pengaman luar. Dipindah ke proses terpisah hanya bila beban pilot naik.
