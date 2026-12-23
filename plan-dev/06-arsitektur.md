# 06. Arsitektur dan Tech Stack

## Gambaran sistem

```mermaid
flowchart TB
  subgraph HP[HP pengasuh, React Native]
    UI[Layar Expo Router]
    KLINIS[packages/klinis: penapisan dan periksaRencana]
    ATLAS[Atlas menu cadangan]
    SQLITE[(SQLite: riwayat anak)]
    TUNDA[Kirim tunda]
  end
  subgraph SRV[Server, satu kontainer FastAPI]
    API[API v1]
    OPT[Mesin optimasi SciPy HiGHS]
    AGEN[Agen Ubah menu]
    MITRA[Halaman mitra HTML]
    KERJA[Pekerja pengiriman]
    SIM[Penerima simulasi]
  end
  PG[(PostgreSQL)]
  LLM[Penyedia LLM]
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

| Kemampuan | HP | Server | Alasan |
|---|---|---|---|
| Penapisan dan arahan | Ya | Tidak | Darurat tidak boleh menunggu sinyal; data anak tidak perlu keluar |
| Menyusun menu | Cadangan (atlas) | Utama | Solver butuh Python dan harga terbaru |
| Memeriksa menu | Ya | Ya | Dua pemeriksa menutup jalur atlas dan server |
| Ubah menu dengan AI | Tombol cepat | Ya | Kunci LLM tidak boleh ada di APK |
| Persetujuan | Tampil dan tekan | Simpan dan tegakkan | Harga dan hash diperiksa di satu transaksi |
| Riwayat timbang | Ya | Tidak | Minimalkan data |

## Tech stack

Versi diperiksa di registry npm dan PyPI pada 23 Desember 2026. Untuk paket Expo, pakai `npx expo install` supaya versinya cocok dengan SDK.

### Frontend (React)

| Kebutuhan | Pilihan | Versi | Alasan |
|---|---|---|---|
| Kerangka | React Native + Expo SDK | 58.1.5, RN 0.88.2 | React untuk APK Android native |
| Bahasa | TypeScript, mode strict | | Tipe dibagi dengan kontrak API |
| Navigasi | expo-router | ~58.1.2 | Rute berkas, tombol kembali Android |
| Data server | @tanstack/react-query | 5.108.9 | Cache, ulang, dan status muat |
| Data lokal | expo-sqlite | ~58.0.20 | Riwayat anak dan antrean kirim |
| Token | expo-secure-store | ~58.0.4 | Tidak disimpan di SQLite |
| Formulir | react-hook-form + zod | 7.94.0, 4.6.7 | Validasi sama dengan kontrak |
| Grafik | react-native-svg | 15.16.0 | Kurva berat sederhana |
| Daftar | @shopify/flash-list | ~2.3.2 | Lancar di HP murah |
| Hash | expo-crypto | ikuti SDK | SHA-256 untuk snapshot dan paket |

Kelima paket data (katalog, harga, resep, aturan, atlas) ikut di APK sebagai aset, jadi pemasangan pertama tanpa sinyal tetap berfungsi. Tidak ada notifikasi dorong di MVP; layar Status memperbarui diri setiap 15 detik selama terbuka.

Tidak memakai pustaka state global. Data server ada di React Query, data anak di SQLite, dan state formulir di react-hook-form.

### Backend

| Kebutuhan | Pilihan | Versi | Alasan |
|---|---|---|---|
| API | FastAPI + Pydantic | 0.168.4, 2.14.4 | OpenAPI otomatis untuk kontrak |
| Solver | SciPy `milp` (HiGHS) | 1.18.1 | Dibuktikan lewat spike; disebut di draf |
| Server aplikasi | Uvicorn | 0.58.0 | Satu proses web, satu proses pekerja |
| Database | PostgreSQL | 17 ke atas | Transaksi, `FOR UPDATE SKIP LOCKED`, trigger |
| Akses data | SQLAlchemy Core + Alembic | Alembic 1.20.1 | SQL tetap terlihat; migrasi berversi |
| Halaman mitra | Jinja2 di FastAPI | | Tidak perlu aplikasi web kedua |
| LLM | Antarmuka `Penafsir` dengan adaptor | | Penyedia bisa ditukar |

### Alat bantu

| Kebutuhan | Pilihan |
|---|---|
| Monorepo | pnpm workspaces (TS), uv (Python) |
| Kontrak | OpenAPI dari FastAPI → tipe TS dan skema Zod; CI gagal bila berbeda |
| Uji | Vitest (klinis), Jest (hanya untuk React Native Testing Library), pytest + Hypothesis (solver, API), Maestro (alur HP) |
| CI | GitHub Actions: lint, uji, bangun APK dari tag |
| Rahasia | gitleaks pada setiap push; pemindaian isi APK |

## Struktur repo

```
apps/mobile/            Expo: app/, components/ui, components/blocks, db/
packages/klinis/        TS murni, tanpa React: zscore, kecepatan, triase, periksaRencana
packages/kontrak/       openapi.json dan tipe hasil generate
services/api/
  rute/                 sesi, paket, rencana, asisten, snapshot, persetujuan, pesanan, rujukan, mitra
  optimasi/             model.py, jadwal.py, verifikator.py
  agen/                 penafsir.py, adaptor_*.py, alat.py
  kirim/                pekerja.py, simulasi.py
  db/                   tabel, migrasi
data/
  who/                  CSV LMS dan kecepatan, beserta URL dan checksum
  tkpi/                 40 bahan, sumber per nilai
  resep/                resep per kelompok usia, penanda pengesahan
  harga/                enam pedagang sintetis
  aturan/               aturan klinis berversi
tools/                  buat_atlas.py, cek_data.py, impor_who.py, ubah_harga.py
uji/                    vektor klinis, skenario demo, naskah Maestro
infra/                  Dockerfile, compose.yml
```

Aturan ketergantungan: `packages/klinis` tidak mengimpor apa pun dari aplikasi. `optimasi/verifikator.py` tidak mengimpor `model.py`, supaya kesalahan solver tidak ikut terbawa ke pemeriksanya.

## Atlas: menu cadangan di APK

Atlas adalah hasil solver yang sama, dihitung saat build.

| Dimensi | Nilai | Jumlah |
|---|---|---|
| Kelompok usia | 6–8, 9–11, 12–23 | 3 |
| ASI | ya, tidak | 2 |
| Anggaran harian | Rp6.000, 9.000, 12.000, 18.000, 25.000 | 5 |
| Bahan yang bisa dibuang | telur, ikan, kedelai, sapi | 2⁴ = 16 |

Total 480 penyelesaian. Dengan median spike 2,2 detik, perkiraannya sekitar 18 menit pada satu proses, dan lebih lama bila batas waktu tahap 1 dilonggarkan. Longgarkan saja, karena ini berjalan saat build. Atlas tidak pernah memakai krustasea, kacang tanah, gandum, atau susu, dan selalu menganggap tidak ada kulkas. Hari belanjanya 1 dan 4, atau 1, 3, 5, dan 7 bila telur dibuang.

Saat dicari, HP membuang entri yang memuat bahan terlarang atau lebih dari satu alergen `BELUM_PERNAH`, menghitung ulang harga dengan paket terakhir (boleh kedaluwarsa, dengan label), membuang yang melewati anggaran atau uang per belanja, lalu memilih kekurangan gizi terkecil. Bila kosong, HP mengatakan belum bisa.

Menu atlas hanya untuk dimasak, tidak bisa dipesan, karena tidak punya baris `rencana` di server.

## Anggaran waktu sistem

| Operasi | Target p95 | Jalan keluar |
|---|---|---|
| Penapisan di HP | < 100 ms | tidak ada; harus selesai |
| `POST /v1/rencana` | < 5 detik; HP menunggu paling lama 7 detik | Atlas |
| Agen menafsirkan | < 8 detik | Tombol cepat |
| Persetujuan | < 1 detik | Ulangi dengan kunci yang sama |
| Snapshot | < 1 detik | Minta yang baru |

Nilai spike pada mesin pengembang: p95 3,3 detik pada 120 kasus umum. Pada 144 kasus yang menguji keputusan "uang belum cukup", yang terlama 6,3 detik. Ukur ulang di server yang dipakai demo, karena CPU kontainer kecil bisa lebih lambat.

## Lingkungan

| Lingkungan | Isi | Catatan |
|---|---|---|
| Lokal | `docker compose up`: API, pekerja, PostgreSQL | Dipakai juga sebagai cadangan demo lewat hotspot |
| Demo | Satu kontainer dan satu PostgreSQL terkelola | Jaga tetap hangat; tidak tidur saat dinilai |
| Produksi | Belum ada | Menunggu mitra dan dasar pemrosesan data |

## Keputusan arsitektur

### ADR-01 React Native dengan Expo
**Dipilih** atas React web + Capacitor dan PWA. **Untung:** komponen native, SQLite, APK langsung. **Rugi:** ukuran APK lebih besar daripada PWA, dan perlu menguji di perangkat. **Cocok karena** draf mewajibkan APK dan permintaan menyebut React.

### ADR-02 Backend Python
**Dipilih** atas NestJS atau API Route Expo. **Untung:** SciPy HiGHS dipakai langsung. **Rugi:** dua bahasa di satu repo. Kontrak OpenAPI menutup celah tipe.

### ADR-03 Mesin klinis hanya di HP
**Dipilih** atas menghitung di server atau di keduanya. **Untung:** jalan tanpa sinyal, satu implementasi, data anak tidak keluar. **Rugi:** server mempercayai `menu_diizinkan` dari HP. Risiko itu diterima karena ancamannya adalah bug, bukan penyerang. Database HP menolak menu untuk hasil yang tertutup, server hanya menerima nilai `true`, dan `versi_minimum` bisa menarik aturan yang salah. Tingkat hasil sengaja tidak dikirim, karena itu data kesehatan anak.

### ADR-04 MILP resep per blok belanja
**Dipilih** atas LP gram bahan dan MILP resep per hari. LP gram tidak menghasilkan masakan. MILP per hari sering kehabisan waktu karena hari-harinya saling tertukar tanpa mengubah hasil. Bukti di [10-mesin-optimasi.md](10-mesin-optimasi.md#hasil-spike).

### ADR-05 Atlas, bukan solver kedua di HP
Dua implementasi solver bisa memberi hasil berbeda. Atlas memakai solver yang sama. **Rugi:** hanya mencakup kombinasi umum.

### ADR-06 LLM di balik antarmuka
Bawaan yang disarankan: model kecil dengan pemanggilan alat, misalnya `claude-haiku-5-5`. Lomba tidak mewajibkan teknologi Google, jadi pilihan penyedia bebas. Menukar penyedia hanya mengganti adaptornya; fitur lain tidak berubah.

### ADR-07 Antrean di PostgreSQL
Redis, Kafka, dan Temporal ditolak. Volume demo kecil, dan antrean di database ikut dalam transaksi persetujuan.

### ADR-08 Riwayat anak di HP
**Untung:** permukaan data kecil, penghapusan mudah. **Rugi:** ganti HP berarti riwayat hilang; pengasuh mengisi ulang dari Buku KIA. Sinkronisasi ditunda sampai ada dasar hukum dan kebutuhan nyata.

### ADR-09 Satu halaman mitra
**Untung:** tanpa pemasangan. **Rugi:** siapa pun yang memegang tautan bisa bertindak sebagai mitra untuk satu pesanan itu. Dibatasi dengan masa berlaku, satu tugas per tautan, dan tanpa data anak untuk pedagang.

### ADR-10 Orkestrasi alur utama tanpa LLM
Langkahnya tetap, jadi kode lebih cepat dan bisa diuji. **Rugi:** klaim "agentic" bertumpu pada F-09, dan itu harus terlihat jelas saat demo.
