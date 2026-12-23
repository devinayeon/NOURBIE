# GiziTumbuh AI: Rancangan Sistem

Dokumen ini memetakan draf ide lomba menjadi rancangan yang siap dikembangkan. Sumbernya `plan-docs/Ideation Software Dev GDGOC IPB.md`. Pembacanya adalah tim pengembang, perancang, dan ahli gizi pendamping.

## Produk dalam satu kalimat

Aplikasi Android untuk pengasuh anak 6–23 bulan yang berat badannya tidak naik: menapis pertumbuhan, mengarahkan ke Puskesmas bila perlu, menyusun menu MPASI 7 hari sesuai anggaran, lalu mengirim prapesan ke warung sekitar setelah pengasuh menyetujuinya.

## Mulai di sini

1. **Semua orang** membaca halaman ini, lalu [01-prd.md](01-prd.md) dan [05-user-flow.md](05-user-flow.md). Itu cukup untuk paham produknya.
2. **Bagi peran**, lalu baca berkas peranmu di tabel bawah.
3. **Ambil tugas** dari [papan tugas](15-rencana-bangun.md#papan-tugas). Tiap baris menyebut siapa, menunggu apa, acuannya, dan kapan dianggap selesai.

| Orang dan peran | Baca sebelum mulai | Buka saat dibutuhkan | Tugas pertama |
|---|---|---|---|
| 1. Frontend | [05](05-user-flow.md), [06](06-arsitektur.md), [12](12-desain-ui.md), [hp.sql](skema/hp.sql) | [09](09-mesin-klinis.md), [08](08-kontrak-api.md), [04](04-fitur-dan-alur.md), [11](11-agen-dan-hitl.md), [13](13-keamanan-privasi.md) | 1.2, setelah 1.1 |
| 2. Backend | [06](06-arsitektur.md), [07](07-skema-data.md), [08](08-kontrak-api.md), [server.sql](skema/server.sql) | [10](10-mesin-optimasi.md), [11](11-agen-dan-hitl.md), [13](13-keamanan-privasi.md) | 1.1 |
| 3. Data dan gizi | [09](09-mesin-klinis.md), [10](10-mesin-optimasi.md) | [00](00-temuan-draf.md), [server.sql](skema/server.sql), [08](08-kontrak-api.md), [11](11-agen-dan-hitl.md), [14](14-rencana-uji.md) | 1.5, 1.6, 1.9 |
| 4. Desain, uji, dan ketua tim | [00](00-temuan-draf.md), [05](05-user-flow.md), [12](12-desain-ui.md), [15](15-rencana-bangun.md) | [02](02-pemetaan-ide.md), [03](03-user-story.md), [04](04-fitur-dan-alur.md), [06](06-arsitektur.md), [08](08-kontrak-api.md), [10](10-mesin-optimasi.md), [13](13-keamanan-privasi.md), [14](14-rencana-uji.md), [hp.sql](skema/hp.sql) | 0.1, 0.2, 1.12 |

Pembagian untuk 4 orang dan [jadwal sampai 1 Desember 2027](15-rencana-bangun.md#jadwal) ada di rencana bangun. Ikuti kolom "Butuh" di papan tugas, bukan nomor fasenya; beberapa fase berjalan bersamaan.

**Bila rancangan dan kenyataan berbeda**, ubah dokumennya di pull request yang sama dengan kodenya, supaya tim tidak memegang dua versi.

## Isi semua berkas

| Berkas | Isi | Pembaca utama |
|---|---|---|
| [00-temuan-draf.md](00-temuan-draf.md) | Kesalahan dan celah dalam draf, beserta buktinya | Ketua tim, penulis proposal |
| [01-prd.md](01-prd.md) | Masalah, hipotesis, cakupan, metrik | Semua |
| [02-pemetaan-ide.md](02-pemetaan-ide.md) | Setiap bagian draf dipetakan ke fitur, layar, dan data | Ketua tim |
| [03-user-story.md](03-user-story.md) | Cerita pengguna dan kriteria terima | Pengembang, penguji |
| [04-fitur-dan-alur.md](04-fitur-dan-alur.md) | 18 fitur: pemicu, alur, jalur gagal, keluaran | Pengembang |
| [05-user-flow.md](05-user-flow.md) | Peta layar, alur pengguna, naskah layar | Perancang, frontend |
| [06-arsitektur.md](06-arsitektur.md) | Tech stack, komponen, struktur repo, keputusan (ADR) | Pengembang |
| [07-skema-data.md](07-skema-data.md) | ERD, mesin status, isi snapshot | Backend, frontend |
| [skema/server.sql](skema/server.sql), [skema/hp.sql](skema/hp.sql) | DDL yang sudah diuji jalan | Backend, frontend |
| [08-kontrak-api.md](08-kontrak-api.md) | Endpoint, contoh isi, kode galat | Backend, frontend |
| [09-mesin-klinis.md](09-mesin-klinis.md) | Aturan triase, z-score, kecepatan tumbuh, vektor uji | Pengembang, ahli gizi |
| [10-mesin-optimasi.md](10-mesin-optimasi.md) | Formulasi MILP, katalog 40 bahan, hasil percobaan | Backend, ahli gizi |
| [11-agen-dan-hitl.md](11-agen-dan-hitl.md) | Peran LLM, alat, batas, gerbang persetujuan, webhook | Backend |
| [12-desain-ui.md](12-desain-ui.md) | Token, komponen, keadaan layar, aksesibilitas | Perancang, frontend |
| [13-keamanan-privasi.md](13-keamanan-privasi.md) | Model ancaman, data anak, rilis APK | Semua pengembang |
| [14-rencana-uji.md](14-rencana-uji.md) | Kasus tepi, uji per lapisan, yang sudah dijalankan | Penguji |
| [15-rencana-bangun.md](15-rencana-bangun.md) | Fase, papan tugas, skrip demo, risiko | Semua |
| [uji/](uji/README.md) | Uji skema, vektor klinis, mesin acuan, dan percobaan solver yang bisa dijalankan | Pengembang, penguji |
| [16-proses-swarm.md](16-proses-swarm.md) | Cara SwarmEvolve diterapkan, bukti, batasannya | Boleh dilewati |

## Tujuh keputusan yang membentuk sistem

1. **Penapisan jalan di HP, tanpa sinyal.** Spanduk darurat tidak boleh menunggu server.
2. **LLM tidak menyentuh angka.** Triase, gizi, harga, dan total berasal dari kode dan solver. LLM hanya menafsirkan permintaan bebas pengasuh menjadi perubahan kendala.
3. **Solver memilih resep, bukan gram bahan.** Semua target gizi lunak. Anggaran, alergi, dan batas atas vitamin A keras.
4. **Status MERAH menutup menu dan belanja.** Hanya arahan ke fasilitas kesehatan yang tampil.
5. **Dua persetujuan terpisah**, masing-masing terikat ke salinan beku dengan hash. Database menolak pesanan tanpa persetujuan yang sesuai.
6. **Riwayat anak tinggal di HP.** Identitas, ukuran, dan hasil penapisan anak hanya keluar di dalam rujukan yang sudah disetujui. Untuk menyusun menu, server menerima kelompok usia, ASI, bahan yang dibuang atau belum pernah dicoba, uang belanja, kulkas, stok rumah, dan izin menu, tanpa nama.
7. **Mitra memakai satu halaman web bertoken**, bukan aplikasi terpisah.

## Yang wajib diselesaikan sebelum mengirim proposal

| No | Tindakan | Alasan |
|---|---|---|
| 1 | Perbaiki contoh demo 80 g di draf bagian 8.B | Menurut tabel WHO, 80 g berada di persentil ~20, bukan di bawah persentil kelima. Lihat [K-01](00-temuan-draf.md#k-01) |
| 2 | Batasi klaim kecepatan 1 bulan WHO pada usia ≤ 12 bulan | Tabelnya tidak ada untuk 12–23 bulan. Lihat [K-02](00-temuan-draf.md#k-02) |
| 3 | Isi atau hapus penanda "PERLU DATA" di draf bagian 7 | Masih tertulis di naskah |
| 4 | Dapatkan pengesahan ahli gizi atau dokter untuk aturan bertanda ASUMSI | Aturan klinis tidak boleh disahkan oleh tim pengembang |
| 5 | Cocokkan cakupan dengan panduan lomba | Tenggat dan soal teknologi Google sudah jelas; kriteria nilai dan bentuk berkas belum |

## Penanda yang dipakai

| Penanda | Arti |
|---|---|
| **P0 / P1 / P2** | Wajib untuk demo / penting sesudahnya / nanti |
| **ASUMSI** | Nilai pilihan tim yang belum punya sumber; harus disahkan |
| **PERLU VERIFIKASI** | Ada sumber resminya, tetapi angka belum dicocokkan dengan dokumen asli |
| `K-xx` | Temuan atas draf |
| `F-xx`, `US-xx`, `S-xx`, `M-01` | Fitur, cerita pengguna, layar HP, halaman mitra |
| `ADR-xx` | Keputusan arsitektur |
| `R1`–`R15`, `V1`–`V35` | Aturan klinis dan vektor ujinya |
| `INV-xx`, `T-xx` | Invarian solver, ancaman keamanan |

## Glosarium

| Istilah | Arti |
|---|---|
| ASI, MPASI | Air susu ibu; makanan pendamping ASI |
| Atlas | 480 menu yang dihitung saat build dan dibawa di APK, untuk dipakai tanpa server |
| BB, PB, LiLA | Berat badan, panjang badan, lingkar lengan atas |
| BDD | Bagian yang dapat dimakan dari berat kotor bahan |
| BGM | Bawah garis merah, yaitu BB/U kurang dari −2 SD |
| HITL | *Human-in-the-loop*: manusia menyetujui sebelum tindakan berjalan |
| KBM | Kenaikan berat minimum per bulan, tertulis di KMS |
| KMS | Kartu Menuju Sehat di Buku KIA |
| Kumpulan emas | 60 kalimat uji beserta jawaban benarnya, untuk menilai LLM |
| LMS | Tiga parameter kurva WHO (L, M, S) untuk menghitung z-score |
| MILP | *Mixed-integer linear programming*, optimasi dengan sebagian variabel bilangan bulat |
| N / T | Status KMS: naik / tidak naik |
| `periksaRencana` | Fungsi di HP yang memeriksa ulang setiap menu sebelum tampil |
| PMT | Pemberian makanan tambahan |
| Snapshot | Salinan beku dari isi yang disetujui |
| Spike | Percobaan singkat untuk menguji satu gagasan, bukan kode yang dipakai |
| TKPI | Tabel Komposisi Pangan Indonesia |
| TPG | Tenaga Pelaksana Gizi di Puskesmas |
| UL | Batas atas asupan harian |
| WAZ, LAZ, WLZ | Z-score BB/U, PB/U, dan BB/PB |
