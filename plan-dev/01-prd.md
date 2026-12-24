# 01. PRD: NOURBIE

**Inti untuk tim non-teknis:** Dokumen ini merangkum masalah yang diselesaikan NOURBIE, siapa penggunanya, fitur yang dibuat dan tidak dibuat, serta ukuran keberhasilannya. Bagian yang belum dijawab draf ditandai ASUMSI atau pertanyaan terbuka.

## Pernyataan masalah

Pengasuh anak 6–23 bulan dari keluarga desil 1–4 (40% berpenghasilan terendah) pulang dari Posyandu dengan tanda "T" di KMS tanpa tahu harus memasak apa sesuai uang belanja. Brosur tidak mengikuti harga pasar, dan chatbot bisa mengarang takaran. Jika dibiarkan, berat tidak naik dapat berlanjut menjadi stunting yang jauh lebih sulit dipulihkan setelah usia dua tahun.

## Bukti

- Prevalensi stunting balita 19,8% pada SSGI 2024 (draf [7]).
- 170 dari 913 bayi 6–12 bulan yang diperiksa di Makassar mengalami pertambahan berat di bawah p15 WHO tanpa stunting (PubMed 39275150).
- Juknis Kemenkes 2025 menetapkan satu kali T sudah cukup untuk dirujuk.
- **Belum ada bukti dari pengguna sendiri.** ASUMSI: pengasuh mau mengisi data di HP dan mau memesan lewat aplikasi. Uji dengan 5 pengasuh sebelum menganggap ini benar.

## Solusi yang diusulkan

Aplikasi Android yang menapis pertumbuhan di HP, menampilkan arahan tindak lanjut, menyusun menu 7 hari dari resep terkurasi sesuai anggaran, alergi, dan harga warung, lalu meminta persetujuan terpisah untuk prapesan dan rujukan. Hitungan klinis dan biaya dapat diperiksa ulang secara pasti, berbeda dari jawaban bebas AI.

## Hipotesis utama

Kami percaya menu berbiaya pasti yang bisa langsung dipesan akan membantu pengasuh anak berstatus T bertindak pada hari yang sama. Kami tahu ini benar bila, dalam uji dengan pengasuh, minimal 4 dari 5 orang menyelesaikan alur sampai menu dan dapat menyebutkan dengan benar apa yang harus dilakukan ke Puskesmas (ambang ASUMSI).

## Yang tidak dibangun

| Di luar cakupan | Alasan |
|---|---|
| Blog resep, pencatat kalori | Ditolak di draf 6.4 |
| Diagnosis atau tata laksana gizi buruk | Draf 6.1; kasus ini langsung ke fasilitas kesehatan |
| Chat tanya jawab kesehatan | Jawaban tidak bisa dijamin benar |
| Pembayaran digital | Draf menetapkan bayar di warung |
| Integrasi nyata ke Puskesmas dan pedagang | Draf 6.2: MVP memakai data sintetis |
| Aplikasi terpisah untuk pedagang, kader, TPG | Satu halaman web bertoken cukup |
| iOS | Target draf adalah APK Android |
| Pembacaan foto Buku KIA | Salah satu digit mengubah status anak |

## Metrik keberhasilan

| Metrik | Target | Cara ukur |
|---|---|---|
| Masukan sah yang mendapat status jelas | 100% | Sapuan kombinasi usia, ASI, anggaran, alergi di CI |
| Rencana yang melanggar anggaran, alergi, atau batas atas | 0 | Verifikator terpisah dari solver |
| Triase cocok dengan vektor uji | 100% | Vektor di [09-mesin-klinis.md](09-mesin-klinis.md) |
| Tindakan keluar tanpa persetujuan | 0 | Uji API dan database |
| Waktu alur pertama, dari layar berat (S-04) sampai persetujuan | < 120 detik | Stopwatch pada uji pengguna, HP murah; peserta mengisi data anak fiktif, bukan memakai "Coba contoh" |
| Waktu sistem menyusun menu | p95 < 5 detik (95% percobaan di bawah 5 detik); HP pindah ke menu cadangan setelah 7 detik | Log durasi |
| Naskah tindak lanjut dipahami | 4 dari 5 pengasuh | Uji pengguna |
| Dampak pada anak | Belum ditetapkan; MVP tidak mengklaimnya | Pilot: proporsi anak berstatus T yang kembali N pada timbang berikutnya, dibanding kelompok pembanding |

Target 120 detik berasal dari draf. Angka itu diukur, bukan ditampilkan sebagai hitung mundur, supaya pengasuh tidak tergesa saat menyetujui.

## Pertanyaan terbuka

- [x] Kapan tenggat lomba, dan berapa anggota tim? 1 Desember 2027, 4 orang.
- [ ] Apa kriteria nilai lomba, dan berkas apa saja yang harus dikirim?
- [x] Apakah panduan mewajibkan teknologi Google (misalnya Gemini atau Firebase)? Tidak.
- [ ] Siapa ahli gizi atau dokter yang mengesahkan aturan dan resep? Belum ada; dicari lewat tugas 1.9.
- [ ] Bolehkah nilai TKPI didistribusikan ulang di repo publik?
- [ ] Apakah uji dengan pengasuh nyata boleh dilakukan, dan perlukah izin etik?
- [ ] Apakah aplikasi seperti ini tergolong alat kesehatan yang memerlukan izin edar bila dipakai di luar demo? Kemungkinan ya menurut KMK 951/2026; tanyakan ke Kemenkes sebelum pilot. Lihat [13](13-keamanan-privasi.md#dasar).
- [ ] Siapa yang membayar setelah lomba: Puskesmas, pemerintah desa, atau komisi pedagang?

## Pengguna

**Pengguna utama**
- **Siapa:** ibu, ayah, atau nenek yang mengasuh anak 6–23 bulan, desil 1–4, memakai HP Android murah yang kadang dipakai bergantian.
- **Perilaku sekarang:** menerima KMS bertanda T dan nasihat lisan singkat, lalu belanja harian di warung.
- **Pemicu:** pulang dari penimbangan bulanan.
- **Berhasil bila:** tahu kapan ke Puskesmas, tahu masak apa besok, dan tahu berapa uang yang keluar.

**Tugas yang ingin diselesaikan**
Ketika berat anak saya tidak naik, saya ingin tahu apa yang harus saya lakukan dan masak dengan uang yang saya punya, supaya berat anak saya naik lagi.

**Pengguna pendukung** (lewat halaman web, data simulasi): pedagang, kader Posyandu, TPG.

**Bukan pengguna:** anak < 6 bulan atau ≥ 24 bulan, anak dengan gizi buruk atau penyakit yang sedang dirawat, dan orang tua yang mencari resep umum. Pemeriksaan tanda bahaya tetap berjalan untuk anak di luar rentang usia.

## Pembanding

Dibaca dari hasil pencarian dan halaman toko aplikasi pada 23 Desember 2026, tidak dicoba langsung.

| Aplikasi | Yang sudah ada | Yang tidak ditemukan pada sumber itu |
|---|---|---|
| [PrimaKu](https://apps.apple.com/app/id1339519925) (diprakarsai IDAI) | Pemantauan pertumbuhan, artikel dokter, resep MPASI | Menu sesuai uang belanja dan harga warung |
| [Tentang Anak](https://apps.apple.com/app/id1595143441) | Pemantauan dari kehamilan sampai anak, mitra Kemenkes | sama |
| [e-PPGBM](https://www.halodoc.com/artikel/cara-mudah-menggunakan-e-ppgbm-untuk-pantau-gizi-anak) | Pencatatan gizi resmi oleh petugas | Bukan alat untuk pengasuh |

Pembeda yang bisa dibela: menu yang harganya dihitung dari kemasan warung, batas yang diperiksa ulang oleh mesin terpisah, dan prapesan yang berhenti di persetujuan pengasuh. Pemantauan pertumbuhan **bukan** pembeda. Sebelum lomba, coba ketiganya dan isi kolom kanan dari pengalaman sendiri.

## Model operasi (ASUMSI)

Draf menjanjikan ekonomi dua sisi, tetapi tidak menyebut siapa menjalankan sisi warung.

| Hal | MVP | Pilot, belum dibangun |
|---|---|---|
| Harga | Data sintetis, diubah lewat skrip | Pengelola data memperbarui mingguan dari pesan warung |
| Pesanan ke warung | Penerima simulasi | Tautan dikirim lewat aplikasi pesan yang sudah dipakai warung |
| Pendaftaran warung | Tidak ada | Kader mendaftarkan warung sekitar Posyandu |
| Biaya | Ditanggung tim | Belum ditetapkan; gratis untuk pengasuh |
| Perluasan | Satu kecamatan simulasi | Satu katalog harga per kecamatan; aturan klinis dan resep sama |

## Kemampuan inti (MoSCoW)

Pengelompokan prioritas: **Must** = wajib untuk demo, **Should** = penting bila sempat, **Could** = opsional nanti, **Won't** = sengaja tidak dibuat.

| Prioritas | Kemampuan | Alasan |
|---|---|---|
| Must | Penapisan dan arahan tindak lanjut di HP | Inti keselamatan |
| Must | Menu 7 hari sesuai anggaran, alergi, dan kemasan | Inti nilai produk |
| Must | Dua gerbang persetujuan | Syarat draf tujuan 3 |
| Must | Prapesan dan rujukan ke penerima simulasi | Lingkaran ekonomi dua sisi di draf |
| Must | Agen "Ubah menu" | Bagian AI yang benar-benar berguna |
| Must | Menu cadangan tanpa server | Demo dan sinyal lemah |
| Should | Titip belanja lewat kader dengan konfirmasi kader | Ada di draf, butuh peran ketiga |
| Should | PIN aplikasi, stok bahan di rumah, grafik riwayat | Menambah nilai, tidak menghalangi demo |
| Could | Pengingat timbang, bahasa daerah, baca suara | Setelah uji pengguna |
| Won't | Semua di tabel "Yang tidak dibangun" | |

## Cakupan MVP

Satu anak, satu kecamatan simulasi, 40 bahan, 6 pedagang, resep terkurasi minimal 21 per kelompok usia (ASUMSI), dua skenario demo utama ditambah satu skenario MERAH.

## Alur kritis

Tanda bahaya → data anak dan timbang → hasil → setujui rujukan → alergi dan anggaran → menu → setujui pesanan → status.

## Kelayakan teknis: TINGGI, dengan satu syarat

Mesin klinis dan solver sudah dibuktikan lewat spike. Yang belum terbukti adalah **data**: nilai TKPI 40 bahan, resep terkurasi, dan harga. Itu pekerjaan manual dan menjadi jalur kritis proyek.

| Risiko | Kemungkinan | Mitigasi |
|---|---|---|
| Resep dan data gizi terlambat | Tinggi | Mulai pada fase pertama, paralel dengan kode |
| Aturan klinis tidak disahkan | Sedang | Tandai ASUMSI, mode demo, jangan klaim siap pakai |
| Server atau LLM mati saat demo | Sedang | Atlas di APK, tombol pengganti agen |
| Solver lambat dengan 40 bahan | Sedang | Batas langkah (`node_limit`) dan waktu pengaman per tahap, atlas, ukur ulang |
| APK ditolak HP juri karena pengembangnya tidak terdaftar | Sedang | Daftarkan akun pengembang; lihat [13](13-keamanan-privasi.md#verifikasi-pengembang-android) |

## Fase pembangunan

Rincian di [15-rencana-bangun.md](15-rencana-bangun.md).

| # | Fase | Hasil | Status | Paralel | Bergantung |
|---|---|---|---|---|---|
| 1 | Fondasi dan data | Repo, kontrak, tabel WHO, katalog, resep | pending | - | - |
| 2 | Mesin klinis | Penapisan di HP lulus vektor uji | pending | 3 | 1 |
| 3 | Mesin optimasi | Solver, verifikator, atlas | pending | 2 | 1 |
| 4 | Alur utama di HP | Periksa, hasil, menu, resep, riwayat | pending | 5a | 2, 3 |
| 5a | Persetujuan di server | Gerbang, pesanan, rujukan, webhook, halaman mitra | pending | 2, 3, 4 | 1 |
| 5b | Persetujuan di HP | Layar rujukan, pesanan, status | pending | 6 | 4, 5a |
| 6 | Agen "Ubah menu" | Tafsir, usulan, perbandingan | pending | 5b | 3, 4 |
| 7 | Pengerasan dan rilis | Hapus data, uji luring, keamanan, APK bertanda tangan, gladi demo | pending | - | 5b, 6 |

## Catatan keputusan

Lihat ADR di [06-arsitektur.md](06-arsitektur.md#keputusan-arsitektur).

*Status: DRAF, menunggu validasi pengguna dan pengesahan ahli gizi.*
