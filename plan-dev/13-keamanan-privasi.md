# 13. Keamanan dan Privasi

**Inti untuk tim non-teknis:** Data kesehatan dan data anak dilindungi hukum secara khusus. Karena itu, riwayat anak disimpan di HP saja, bukan di server. Data anak hanya keluar bila pengasuh menekan "Kirim" pada rujukan, dan bisa dihapus total dari satu tombol.

## Dasar

Data kesehatan dan data anak termasuk data pribadi yang bersifat spesifik menurut UU 27/2022 tentang Pelindungan Data Pribadi. Pemrosesan data anak memerlukan persetujuan orang tua atau wali.

| Aturan | Isi yang mengikat aplikasi ini |
|---|---|
| [UU 27/2022](https://peraturan.bpk.go.id/Download/224884/UU%20Nomor%2027%20Tahun%202022.pdf) Pasal 4 dan 25 | Data kesehatan dan data anak bersifat spesifik; pemrosesan data anak perlu persetujuan orang tua atau wali |
| UU 27/2022 Pasal 34 dan 46 | Penilaian dampak untuk pemrosesan berisiko tinggi; pemberitahuan kebocoran paling lambat 3 × 24 jam |
| [PP 33/2026](https://pemerintahdigital.id/assets/resources/PP33_2026-PeraturanPelaksanaanUU27_2022_PerlindunganDataPribadi.pdf), berlaku mulai 16 Januari 2027 | Pasal 38: persetujuan orang tua atau wali harus **diverifikasi** dengan mempertimbangkan teknologi yang tersedia. Pasal 114: isi pemberitahuan kebocoran |

PP 33/2026 dibaca dari salinan, bukan dari situs resmi. Cocokkan dengan naskah resminya sebelum mengutipnya di proposal (PERLU VERIFIKASI).

**Alat kesehatan.** [KMK 951/2026](https://jdih.kemkes.go.id/storage/documents/pdfs/2026kepmenkes951.pdf) memasukkan perangkat lunak yang mendukung skrining dan pemantauan sebagai alat kesehatan. Penapisan di aplikasi ini kemungkinan termasuk bila diedarkan di luar demo. Itu kesimpulan tim, bukan pendapat hukum; tanyakan ke Kemenkes sebelum pilot.

MVP berjalan sebagai demo. Data contoh ditawarkan di layar pertama; pengguna tetap bisa mengisi data sendiri yang tersimpan di HP, sedangkan pesanan dan rujukan hanya menuju penerima simulasi.

Pernyataan "Diisi orang tua atau wali" di S-01 **bukan** verifikasi menurut Pasal 38. Pemakaian dengan data keluarga nyata memerlukan persetujuan terverifikasi, penilaian dampak, penanggung jawab data, dan prosedur pemberitahuan kebocoran (di luar MVP).

## Prinsip

1. APK dan API dianggap publik dan bisa dibongkar. Semua kontrol yang penting ada di server.
2. Data yang tidak dikirim tidak bisa bocor.
3. Penerima hanya melihat yang dibutuhkan untuk tugasnya.

## Siapa melihat apa

| Data | HP | Server | LLM | Pedagang | Kader | TPG |
|---|---|---|---|---|---|---|
| Nama panggilan anak | Ya | Hanya di rujukan | Tidak | Tidak | Tidak | Ya |
| Tanggal lahir | Ya | Tidak | Tidak | Tidak | Tidak | Tidak, hanya usia |
| Ukuran, z-score, jawaban tanda bahaya, tingkat hasil | Ya | Hanya di rujukan | Tidak | Tidak | Tidak | Ya |
| Boleh atau tidaknya menu | Ya | Hanya `true` | Tidak | Tidak | Tidak | Tidak |
| Alergi dan bahan curiga | Ya | Kode bahan, tanpa identitas | Tidak | Tidak | Tidak | Tidak |
| Anggaran | Ya | Tanpa identitas | Tidak | Tidak | Tidak | Tidak |
| Isi pesanan | Ya | Ya | Tidak | Ya | Ya | Tidak |
| Teks "Ubah menu" | Sementara | Tidak disimpan | Ya | Tidak | Tidak | Tidak |

Pesan ke pedagang tidak memakai kata "MPASI", "gizi", atau "balita".

## Model ancaman

| ID | Ancaman | Dampak | Kontrol | Prioritas |
|---|---|---|---|---|
| T-01 | Mengganti `id` di permintaan untuk membaca data sesi lain | Data anak bocor | Setiap kueri memfilter `sesi_id` dari token; jawab 404; uji silang dua sesi di CI | P0 |
| T-02 | Kunci LLM atau rahasia webhook diambil dari APK | Biaya, pemalsuan | Semua rahasia di server; CI membongkar APK dan memindainya | P0 |
| T-03 | APK palsu atau keystore hilang | Pengguna memasang aplikasi berbahaya | Keystore di rahasia CI dan satu cadangan luring; SHA-256 APK di catatan rilis | P0 |
| T-04 | Kalimat injeksi di kolom teks atau catatan pedagang | Alergen lolos, pesanan tanpa izin | Alat dibatasi, tidak ada alat penghapus alergen atau pemesan; teks pedagang tidak pernah masuk LLM | P0 |
| T-05 | API dipanggil langsung untuk memesan tanpa layar | Belanja tanpa izin | Pesanan butuh `persetujuan_id`; trigger database memeriksa hash dan jenis | P0 |
| T-06 | Tautan mitra diteruskan orang lain | Status palsu, data anak terbaca | Token HMAC 256-bit (simpan hash), satu tugas, kedaluwarsa, aksi POST, `Referrer-Policy: no-referrer`, `Cache-Control: no-store`. Tautan petugas hanya tampilkan kode sampai "Buka" (pilot butuh login) | P0 |
| T-07 | HP dipakai bergantian atau dipindah ke HP baru | Status anak terbaca | Tanpa notifikasi dorong; tombol hapus data; `android.allowBackup: false`; `dataExtractionRules` tolak cadangan SQLite & `SecureStore` (Android 12+); `FLAG_SECURE` (`expo-screen-capture`) aktif di data asli, mati di mode contoh; PIN | P0, PIN P1 |
| T-08 | Isi permintaan masuk log atau pelacak galat | Data anak di log | Penangan `RequestValidationError` (422) di FastAPI membuang nilai masukan; log hanya memuat ID, rute, status, durasi; token disensor dari jalur | P0 |
| T-09 | Skrip membanjiri solver atau LLM | Demo mati, biaya naik | Batas laju per sesi dan IP, kuota harian, batas langkah dan waktu solver, batas belanja di akun LLM | P0 |
| T-10 | Webhook dipalsukan atau diputar ulang | Status palsu | HMAC, jendela 5 menit, `event_id` unik | P0 |
| T-11 | Data demo dianggap nyata | Ibu menunggu petugas yang tidak ada | Label "simulasi" di S-13, S-14, S-15, dan halaman mitra | P0 |

## Autentikasi

Sesi anonim terikat perangkat. `POST /v1/sesi` mengembalikan token acak; server menyimpan hash-nya. Token disimpan di SecureStore dan berlaku 24 jam untuk demo; setiap persetujuan memperpanjangnya sampai pesanan atau rujukannya selesai. Tanpa perpanjangan itu, pesanan untuk hari ketujuh hilang di hari kedua. Tidak ada kata sandi, OTP, atau login Google, karena juri harus bisa langsung mencoba dan nomor HP sering dipakai bersama.

Akibatnya, kehilangan HP berarti kehilangan akses ke pesanan demo. Itu dapat diterima untuk data contoh.

## Persetujuan data

| Saat | Isi | Bila menolak |
|---|---|---|
| Pertama kali membuka | Apa yang disimpan di HP, apa yang dikirim untuk menyusun menu | Hanya mode contoh |
| Pertama kali memakai "Ubah menu" | Teks dikirim ke penyedia AI | Tombol cepat |
| Setiap rujukan | Daftar persis data yang dikirim | Tidak ada yang terkirim |

Setiap persetujuan menyimpan versi naskah dan waktunya. Menarik persetujuan sama mudahnya dengan memberi: "Tarik rujukan" di rincian S-15, dan "Hapus semua data" di S-17.

## Hapus data

Urutannya penting: token dibutuhkan untuk menghapus data di server, jadi tidak boleh hilang lebih dulu.

1. Pindahkan token ke `hapus_tertunda` di SecureStore.
2. Lepas (`unmount`) `<SQLiteProvider>` agar koneksi tertutup bersih (jangan tutup dari layar anak). Panggil `deleteDatabaseAsync()` di `expo-sqlite` (hapus berkas utama, `-wal`, `-shm`), kosongkan cache, pasang ulang provider dengan `key` baru, lalu buka layar mulai.
3. Panggil `DELETE /v1/sesi` dengan token itu sampai dijawab 204 atau 401, lalu hapus `hapus_tertunda`. Tanpa sinyal, langkah ini diulang saat aplikasi dibuka.
4. Sesi baru dibuat hanya setelah langkah 3 selesai.

Bila `hapus_tertunda` sudah ada saat aplikasi dibuka, langkah 2 dijalankan lagi sebelum apa pun, karena aplikasi mungkin mati di tengahnya. Bila aplikasi dicopot sebelum langkah 3, tokennya hilang; sesi di server terhapus sendiri saat kedaluwarsa.

**Saat sinyal kembali**, urutannya: hapus tertunda → sesi → `bahan-dilarang` dan penarikan → rujukan dan pesanan yang mengantre → status → paket.

**Akibatnya bagi warung:** pesanan yang masih berjalan ikut terhapus tanpa pemberitahuan. Dialog hapus mengatakannya, dan pengasuh bisa membatalkan pesanan lebih dulu.

Server menghapus rencana, snapshot, persetujuan, pesanan, rujukan, dan tautan mitra. Audit tersisa tanpa penghubung ke sesi. Rujukan yang sudah dibaca petugas tidak bisa ditarik dari ingatan orang, dan layar mengatakan itu.

## Rilis APK

- Bangun dari tag di GitHub Actions (`expo prebuild` + Gradle `assembleRelease`, atau `eas build --local`), bukan dari laptop.
- Pakai `expo-build-properties` untuk jenis prosesor Android (`buildArchs`: `arm64-v8a`, `armeabi-v7a`), pengecil APK R8 (`enableMinifyInReleaseBuilds` aktif bawaan Expo 58 + `enableShrinkResourcesInReleaseBuilds`), `usesCleartextTraffic: false` (HTTPS saja), dan matikan mode debug.
- Unggah APK, SHA-256, dan sidik jari sertifikat ke GitHub Release.
- Jalankan `gitleaks` (pemindai kunci rahasia) pada riwayat repo sebelum repo dibuka ke publik.
- Uji pasang bersih dan uji perbarui dari versi sebelumnya di HP nyata.

### Verifikasi pengembang Android

Google memperluas [verifikasi pengembang](https://developer.android.com/developer-verification/guides) ke seluruh dunia pada 2027, dan Indonesia termasuk fase pertama sejak 30 September 2026. Pada fase pertama, pemasangan langsung dari berkas APK belum diperiksa menurut [FAQ-nya](https://developer.android.com/developer-verification/guides/faq); halaman lain di situs yang sama menyebut sebaliknya. Saat penjurian di Desember 2027, anggap pemeriksaannya sudah berlaku.

| Pilihan | Biaya | Batas | Cocok untuk |
|---|---|---|---|
| Akun penuh | US$25, perlu KTP | Tanpa batas perangkat | **Disarankan**, bila juri memasang sendiri |
| Akun distribusi terbatas | Gratis, tanpa KTP | 50 perangkat yang diberi izin satu per satu | Uji dengan pengasuh |
| Tanpa akun | Gratis | Pemasang harus melewati *advanced flow* dengan masa tunggu satu hari, atau dipasang lewat ADB | HP milik tim |

Nama paket dan kunci tanda tangan didaftarkan bersama akunnya, jadi keystore harus sudah tetap sebelum pendaftaran. Kerjakan di tugas 7.2, dan baca ulang halaman itu pada Agustus 2027.

## Yang sengaja tidak dibuat

Enkripsi ujung ke ujung, *certificate pinning*, dan deteksi root: biayanya besar, sedangkan ancaman utama MVP adalah bug otorisasi dan rahasia yang bocor.
