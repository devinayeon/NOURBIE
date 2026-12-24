# NOURBIE: Rancangan Sistem

**Inti untuk tim non-teknis:** Dokumen ini mengubah draf ide lomba (`plan-docs/Ideation Software Dev GDGOC IPB.md`) menjadi panduan kerja lengkap yang mudah dibaca oleh pengembang, perancang, ketua tim, dan ahli gizi.

## Produk dalam satu kalimat

Aplikasi Android untuk pengasuh anak 6–23 bulan yang berat badannya tidak naik: cek bahaya dan pertumbuhan, arahkan ke Puskesmas bila perlu, susun menu MPASI 7 hari sesuai uang belanja, lalu kirim prapesan ke warung sekitar setelah pengasuh setuju.

## Ringkasan teknologi (untuk tim non-teknis)

- **Aplikasi HP:** dibangun dengan **React** (React Native + Expo SDK 58). Cek bahaya dan pertumbuhan jalan langsung di HP tanpa sinyal.
- **Server & mesin menu:** dibangun dengan Python (FastAPI + SciPy HiGHS + PostgreSQL). Tugasnya menghitung menu sesuai harga warung dan mengunci persetujuan.
- **AI:** hanya dipakai di fitur "Ubah menu" untuk menerjemahkan kalimat bebas pengasuh. Semua angka gizi, harga, dan status bahaya datang dari hitungan pasti.
- **Halaman warung & petugas:** cukup satu tautan web tanpa pasang aplikasi.

Rincian lengkap dan hasil cek versi terbaru ada di [06-arsitektur.md](06-arsitektur.md).

## Mulai di sini

1. **Semua orang** baca halaman ini, [01-prd.md](01-prd.md), dan [05-user-flow.md](05-user-flow.md). Itu cukup untuk paham produknya.
2. **Bagi peran**, lalu baca berkas wajib di tabel bawah.
3. **Ambil tugas** dari [papan tugas](15-rencana-bangun.md#papan-tugas). Tiap baris menyebut siapa, menunggu apa, acuan, dan syarat selesai.

| Orang dan peran | Baca sebelum mulai | Buka saat dibutuhkan | Tugas pertama |
|---|---|---|---|
| 1. Frontend | [05](05-user-flow.md), [06](06-arsitektur.md), [12](12-desain-ui.md), [hp.sql](skema/hp.sql) | [09](09-mesin-klinis.md), [08](08-kontrak-api.md), [04](04-fitur-dan-alur.md), [11](11-agen-dan-hitl.md), [13](13-keamanan-privasi.md) | 1.2, setelah 1.1 |
| 2. Backend | [06](06-arsitektur.md), [07](07-skema-data.md), [08](08-kontrak-api.md), [server.sql](skema/server.sql) | [10](10-mesin-optimasi.md), [11](11-agen-dan-hitl.md), [13](13-keamanan-privasi.md) | 1.1 |
| 3. Data dan gizi | [09](09-mesin-klinis.md), [10](10-mesin-optimasi.md) | [00](00-temuan-draf.md), [server.sql](skema/server.sql), [08](08-kontrak-api.md), [11](11-agen-dan-hitl.md), [14](14-rencana-uji.md) | 1.5, 1.6, 1.9 |
| 4. Desain, uji, dan ketua tim | [00](00-temuan-draf.md), [05](05-user-flow.md), [12](12-desain-ui.md), [15](15-rencana-bangun.md) | [02](02-pemetaan-ide.md), [03](03-user-story.md), [04](04-fitur-dan-alur.md), [06](06-arsitektur.md), [08](08-kontrak-api.md), [10](10-mesin-optimasi.md), [13](13-keamanan-privasi.md), [14](14-rencana-uji.md), [hp.sql](skema/hp.sql) | 0.1, 0.2, 1.12 |

Pembagian 4 orang dan [jadwal sampai 1 Desember 2027](15-rencana-bangun.md#jadwal) ada di rencana bangun. Ikuti kolom "Butuh" di papan tugas, bukan nomor fase, karena beberapa fase berjalan bersamaan.

**Bila rancangan dan kode berbeda**, perbarui dokumennya di pull request yang sama agar tim tidak memegang dua versi.

## Isi semua berkas

| Berkas | Isi | Pembaca utama |
|---|---|---|
| [00-temuan-draf.md](00-temuan-draf.md) | Kesalahan dan celah draf beserta buktinya | Ketua tim, penulis proposal |
| [01-prd.md](01-prd.md) | Masalah, tujuan, cakupan, dan ukuran sukses | Semua |
| [02-pemetaan-ide.md](02-pemetaan-ide.md) | Peta ide draf ke fitur, layar, dan data | Ketua tim |
| [03-user-story.md](03-user-story.md) | Cerita pengguna dan syarat lulus | Pengembang, penguji |
| [04-fitur-dan-alur.md](04-fitur-dan-alur.md) | 18 fitur: pemicu, alur, jalur gagal, hasil | Pengembang |
| [05-user-flow.md](05-user-flow.md) | Peta layar, alur pengguna, naskah layar | Perancang, frontend |
| [06-arsitektur.md](06-arsitektur.md) | Pilihan teknologi (React + Python), komponen, keputusan (ADR) | Semua, terutama pengembang |
| [07-skema-data.md](07-skema-data.md) | Peta simpan data (HP vs server), status, isi salinan beku | Backend, frontend |
| [skema/server.sql](skema/server.sql), [skema/hp.sql](skema/hp.sql) | Struktur tabel database yang sudah diuji jalan | Backend, frontend |
| [08-kontrak-api.md](08-kontrak-api.md) | Daftar jalur komunikasi HP dan server, contoh isi, kode galat | Backend, frontend |
| [09-mesin-klinis.md](09-mesin-klinis.md) | Aturan cek bahaya, z-score, kecepatan tumbuh, data uji | Pengembang, ahli gizi |
| [10-mesin-optimasi.md](10-mesin-optimasi.md) | Cara mesin menghitung menu, katalog 40 bahan, hasil uji awal | Backend, ahli gizi |
| [11-agen-dan-hitl.md](11-agen-dan-hitl.md) | Peran AI, batasnya, gerbang persetujuan, kabar otomatis ke mitra | Backend, ketua tim |
| [12-desain-ui.md](12-desain-ui.md) | Gambar layar di Figma, warna, grafik, maskot, aksesibilitas | Perancang, frontend |
| [13-keamanan-privasi.md](13-keamanan-privasi.md) | Perlindungan data anak, ancaman, cara rilis APK | Semua |
| [14-rencana-uji.md](14-rencana-uji.md) | Daftar uji, kasus tepi, hasil uji yang sudah jalan | Penguji, semua |
| [15-rencana-bangun.md](15-rencana-bangun.md) | Fase, papan tugas, skrip demo, risiko | Semua |
| [uji/](uji/README.md) | Skrip uji database, klinis, dan mesin menu yang bisa dijalankan | Pengembang, penguji |

## Tujuh keputusan yang membentuk sistem

1. **Cek bahaya jalan di HP tanpa sinyal.** Layar darurat tidak boleh menunggu server.
2. **AI tidak menyentuh angka.** Status klinis, gizi, dan harga berasal dari kode dan solver. AI hanya menafsirkan permintaan bebas pengasuh.
3. **Mesin memilih resep, bukan gram bahan.** Target gizi bersifat lentur (lunak); uang belanja, alergi, dan batas vitamin A bersifat mutlak (keras).
4. **Status MERAH menutup menu dan belanja.** Hanya arahan ke fasilitas kesehatan yang tampil.
5. **Dua persetujuan terpisah**, masing-masing terkunci ke salinan beku dengan kode sidik isi (hash). Database menolak pesanan tanpa persetujuan sah.
6. **Riwayat anak tinggal di HP.** Nama, ukuran, dan hasil cek hanya keluar di rujukan yang disetujui. Untuk menyusun menu, server hanya menerima kelompok usia, ASI, pantangan, uang belanja, kulkas, stok rumah, dan izin menu, tanpa nama.
7. **Warung dan petugas memakai satu tautan web**, bukan aplikasi terpisah.

## Yang wajib diselesaikan sebelum mengirim proposal

| No | Tindakan | Alasan |
|---|---|---|
| 1 | Perbaiki contoh demo 80 g di draf bagian 8.B | Menurut tabel WHO, 80 g berada di persentil ~20, bukan di bawah persentil kelima. Lihat [K-01](00-temuan-draf.md#k-01) |
| 2 | Batasi klaim kecepatan 1 bulan WHO pada usia ≤ 12 bulan | Tabelnya tidak ada untuk 12–23 bulan. Lihat [K-02](00-temuan-draf.md#k-02) |
| 3 | Isi atau hapus penanda "PERLU DATA" di draf bagian 7 | Masih tertulis di naskah |
| 4 | Dapatkan pengesahan ahli gizi atau dokter untuk aturan bertanda ASUMSI | Aturan klinis tidak boleh disahkan tim pengembang |
| 5 | Cocokkan cakupan dengan panduan lomba | Tenggat dan soal teknologi Google sudah jelas; kriteria nilai dan bentuk berkas belum |

## Penanda yang dipakai

| Penanda | Arti |
|---|---|
| **P0 / P1 / P2** | Wajib untuk demo / penting sesudahnya / nanti |
| **ASUMSI** | Nilai pilihan tim yang belum punya sumber; wajib disahkan |
| **PERLU VERIFIKASI** | Ada sumber resmi, tetapi angka belum dicocokkan dengan dokumen asli |
| `K-xx` | Temuan atas draf |
| `F-xx`, `US-xx`, `S-xx`, `M-01` | Fitur, cerita pengguna, layar HP, halaman mitra |
| `ADR-xx` | Keputusan arsitektur |
| `R1`–`R15`, `V1`–`V35` | Aturan klinis dan contoh ujinya |
| `INV-xx`, `T-xx` | Aturan wajib mesin menu, daftar ancaman keamanan |

## Glosarium

| Istilah | Arti singkat |
|---|---|
| ABI | Jenis prosesor HP Android (misalnya 64-bit dan 32-bit) yang didukung APK |
| API / Kontrak API | Jalur komunikasi HP dan server beserta kesepakatan bentuk datanya |
| APK | Berkas pemasangan aplikasi Android |
| ASI, MPASI | Air susu ibu; makanan pendamping ASI |
| Atlas | 480 menu cadangan yang sudah dihitung sebelumnya dan dibawa di APK |
| BB, PB, LiLA | Berat badan, panjang badan, lingkar lengan atas |
| BDD | Bagian yang dapat dimakan dari berat kotor bahan |
| BGM | Bawah garis merah, yaitu BB/U kurang dari −2 SD |
| CI | Sistem otomatis yang menguji kode dan membangun APK tiap ada perubahan |
| DDL / ERD | Perintah pembuat tabel database / gambar peta hubungan antar tabel |
| Desil 1–4 | Kelompok 40% keluarga berpenghasilan terendah di Indonesia |
| Endpoint | Alamat jalur API tertentu di server (misalnya `/v1/rencana`) |
| Gagal-tertutup | *Fail-closed*: bila data wajib kosong atau tidak yakin, sistem memilih jalur paling aman |
| `gitleaks` | Alat otomatis yang memindai kode agar kunci rahasia tidak ikut terunggah |
| Hash (SHA-256) | Kode sidik isi unik; berubah total bila satu huruf saja diubah |
| HITL | *Human-in-the-loop*: manusia wajib setuju sebelum tindakan jalan |
| HMAC | Tanda tangan digital memakai kunci rahasia agar pesan tidak bisa dipalsukan |
| Idempoten | Aman ditekan atau dikirim ulang tanpa membuat pesanan ganda |
| *Infeasible* | Mustahil diselesaikan oleh mesin hitung karena aturan saling bertabrakan |
| Invarian | Aturan mutlak yang tidak pernah boleh dilanggar hasil menu |
| JSON | Format teks standar untuk bertukar data antara HP dan server |
| KBM | Kenaikan berat minimum per bulan, tertulis di KMS |
| Keystore | Berkas kunci rahasia untuk menandatangani APK resmi tim |
| KMS | Kartu Menuju Sehat di Buku KIA |
| Kumpulan emas | 60 kalimat uji beserta jawaban benarnya untuk menilai AI |
| Leksikografis | Urutan prioritas bertingkat: prioritas 1 selesai dulu sebelum prioritas 2 |
| LLM | Model AI bahasa (misalnya Claude Haiku) yang hanya dipakai di fitur "Ubah menu" |
| LMS | Tiga angka kurva WHO (L, M, S) untuk menghitung z-score |
| MILP / Solver | Mesin hitung matematika yang memilih resep dan kemasan paling pas |
| MoSCoW | Kelompok prioritas fitur: *Must* (wajib), *Should* (penting), *Could* (opsional), *Won't* (tidak dibuat) |
| MVP | Versi awal aplikasi yang cukup untuk demo lomba dan uji inti |
| N / T | Status KMS: naik / tidak naik |
| OpenAPI | Berkas daftar resmi semua jalur dan bentuk data API |
| p95 | 95 dari 100 percobaan selesai lebih cepat dari angka batas tersebut |
| `periksaRencana` | Pemeriksa ulang di HP sebelum menu tampil |
| PMT | Pemberian makanan tambahan |
| PostgreSQL | Database utama di server untuk katalog, harga, pesanan, dan rujukan |
| R8 | Alat Android yang mengecilkan ukuran dan merapikan kode di APK |
| SecureStore | Penyimpanan terenkripsi di HP khusus untuk token sesi |
| Snapshot | Salinan beku dari isi yang sedang disetujui |
| Spike | Uji coba singkat untuk membuktikan gagasan sebelum bangun aplikasi |
| SQLite | Database ringan di dalam HP untuk riwayat anak tanpa sinyal |
| TalkBack | Pembaca layar bawaan Android untuk pengguna dengan gangguan penglihatan |
| TKPI | Tabel Komposisi Pangan Indonesia |
| Token | Kode rahasia sementara sebagai tanda pengenal sesi atau tautan mitra |
| TPG | Tenaga Pelaksana Gizi di Puskesmas |
| Trigger | Aturan otomatis di dalam database yang menolak data tidak sah |
| UL | Batas atas asupan harian yang aman |
| Utas / *Threadpool* | Jalur kerja terpisah di server agar tugas lambat tidak membuat server macet |
| WAZ, LAZ, WLZ | Z-score berat/umur, panjang/umur, dan berat/panjang |
| Webhook | Pesan otomatis dari server ke sistem warung atau Puskesmas |
| Z-score | Angka pembanding berat atau panjang anak terhadap standar WHO (satuan SD) |
