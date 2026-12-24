# 09. Mesin Klinis

**Inti untuk tim non-teknis:** Mesin ini memeriksa tanda bahaya, status pertumbuhan (z-score), dan kecepatan naik berat anak langsung di HP, tanpa sinyal dan tanpa AI. Aturan ini **belum disahkan tenaga kesehatan**; kolom sumber menunjukkan mana yang sudah dicocokkan dengan dokumen resmi.

Implementasi teknis: fungsi murni TypeScript di `packages/klinis`.

## Tanda tangan fungsi

```ts
nilaiPertumbuhan(masukan: MasukanKlinis, tabel: TabelWho, aturan: AturanKlinis): HasilTriase
```

`HasilTriase` memuat `tingkat`, `izinMenu`, `aturanMenyala[]`, `zscore`, `kecepatan`, `dataKurang[]`, `versiAturan`, dan `berlakuSampai`.

## Urutan masukan

1. Tanda bahaya umum, lalu edema: tidak, satu kaki, dua kaki, atau tidak yakin.
2. Tanggal lahir, jenis kelamin, lahir cukup bulan atau tidak, dan minggu lahir bila prematur.
3. Gejala lain: demam, diare (berdarah atau lama), batuk lama, kontak TB, sulit menelan, penyakit lama.
4. Berat dengan tanggal, minimal dua bila ada. Usia di atas 12 bulan ditanya berat dua bulan lalu.
5. Panjang dengan tanggal dan posisi ukur.
6. LiLA, opsional.
7. Status KMS **untuk penimbangan terakhir**: N, T, atau tidak tahu. Setiap penimbangan baru ditanya lagi. "Anak sakit?" dan "Gatal atau sesak" tidak menimbang ulang, jadi keduanya memakai status milik penimbangan terakhir. Karena itu status disimpan di baris penimbangannya (`pengukuran.status_kms`), bukan dibaca dari penapisan sebelumnya.

Bila langkah 1 menghasilkan MERAH, langkah berikutnya tidak diminta. Hasilnya tetap disimpan, walau data anak belum ada. R13 sampai R15 tidak dievaluasi pada hasil ini, karena ukurannya memang belum ditanya.

## Perhitungan

### Usia

`usia_hari = tanggal ukur − tanggal lahir`. Lahir sebelum 37 minggu: `usia_koreksi = usia_hari − (40 − minggu_lahir) × 7`. Usia koreksi dipakai untuk z-score, kecepatan tumbuh, tekstur, dan larangan pangan. Koreksi usia tidak pernah membatalkan rujukan yang menyala dari aturan lain.

Bila pengasuh tidak tahu anaknya lahir cukup bulan, atau tidak tahu minggu lahirnya, z-score tetap memakai usia kronologis, sedangkan umur untuk **menu** dan R11 dianggap 12 minggu lebih muda (ASUMSI). Dengan cara ini menu tertahan sampai sekitar usia 9 bulan, lalu terbuka dengan tekstur yang lebih hati-hati, bukan tertutup selamanya.

**Batas layanan memakai bulan kalender** dari usia kronologis (tanggal ukur ≥ lahir + 6 bulan dan < lahir + 24 bulan):
- Bila tanggal tidak ada di bulan tujuan, pakai hari terakhir bulan itu (lahir 31 Agustus genap 6 bulan pada 28 Februari). Jangan andalkan `Date` JavaScript karena menghasilkan 3 Maret.
- Kelompok usia menu dan batas koreksi 6 bulan juga memakai bulan kalender, dihitung dari tanggal lahir yang digeser maju `(40 − minggu_lahir) × 7` hari bila prematur.
- Rumus `usia_hari / 30,4375` hanya untuk memilih baris tabel kecepatan WHO (bila dipakai untuk batas layanan, anak lahir 1 Feb yang diukur 1 Agu terbaca 5,95 bulan dan salah ditolak).

### Z-score LMS

Z-score mengukur seberapa dekat berat atau panjang anak dengan standar pertumbuhan WHO memakai tiga angka kurva resmi (`L`, `M`, `S`).

```
z = ((X / M)^L − 1) / (L × S)        bila L ≠ 0
z = ln(X / M) / S                    bila L = 0
```

Untuk WAZ dan WLZ di luar ±3, WHO memakai jarak antar-SD:

```
z > 3 :  3 + (X − SD3)  / (SD3 − SD2)
z < −3: −3 + (X − SD−3) / (SD−2 − SD−3)
```

LAZ tidak memakai penyesuaian ini. Panjang yang diukur berdiri pada usia < 24 bulan ditambah 0,7 cm. WLZ dihitung bila tanggal ukur berat dan panjang berselisih ≤ 30 hari (ASUMSI).

**Panjang yang lebih lama tetap dipakai untuk peringatan.** Panjang anak tidak menyusut, dan pada berat yang sama WLZ selalu turun bila panjang bertambah. Jadi WLZ dari panjang lama adalah **batas atas**: bila batas atasnya saja sudah di bawah −3, WLZ sebenarnya pasti di bawah −3. Nilai ini boleh menyalakan R2 dan R5, tetapi tidak pernah dihitung sebagai data lengkap untuk R13 atau R14, dan tidak ditampilkan sebagai angka.

Tabel LMS yang dipakai adalah tabel harian WHO untuk BB/U dan PB/U, dan tabel per 0,1 cm untuk BB/PB. Tidak ada interpolasi.

### Kecepatan tumbuh

Bandingkan kenaikan dalam gram dengan p5 dan p15 di tabel WHO sesuai jenis kelamin. Tidak ada penskalaan terhadap hari.

| Syarat | Tabel |
|---|---|
| Usia akhir (dibulatkan) ≤ 12 bulan **dan** selang 26–35 hari (ASUMSI) | 1 bulan |
| Usia akhir (dibulatkan) ≤ 24 bulan **dan** selang 54–68 hari (ASUMSI) | 2 bulan |
| Keduanya tersedia di riwayat | Hitung keduanya, ambil yang terburuk |
| Tidak ada yang cocok | `TIDAK_DAPAT_DINILAI` |

"Berat turun" pada R8 selalu dibandingkan dengan penimbangan tepat sebelumnya, berapa pun selangnya. Bila beberapa penimbangan masuk satu jendela, semuanya dihitung dan yang terburuk dipakai.

Baris tabel dipilih dari usia akhir yang dibulatkan ke bulan terdekat (`usia_hari / 30,4375`). Usia akhir 10 bulan dengan selang 1 bulan memakai baris 9–10 bulan.

| Kondisi | Kategori |
|---|---|
| kenaikan < p5 | `DI_BAWAH_P5` |
| p5 ≤ kenaikan < p15 | `P5_P15` |
| kenaikan ≥ p15 | `P15_KE_ATAS` |

## Aturan triase

Semua aturan dievaluasi. Tingkat terparah menang: MERAH, ORANYE, KUNING, ABU, HIJAU. Izin menu terketat menang: TIDAK, TAHAN, DAMPING, YA. "Tidak yakin" pada tanda bahaya dihitung "ya".

| ID | Kondisi | Tingkat | Menu | Sumber |
|---|---|---|---|---|
| R1 | Tidak bisa minum atau menyusu, memuntahkan semua, kejang, sangat lemas atau tidak sadar, sesak atau bibir membiru | MERAH | TIDAK | Bagan IMCI WHO dan Buku KIA 2024. Bagan MTBS Indonesia belum dibuka |
| R2 | Kedua kaki bengkak, atau tidak yakin kakinya bengkak; WLZ atau batas atasnya < −3; LiLA < 11,5 cm | MERAH | TIDAK | Juknis 2025 |
| R3 | Sesudah makan: sesak, bengkak wajah, muntah berulang, lemas | MERAH | TIDAK; semua bahan di sajian itu dicatat curiga | [NHS](https://www.nhs.uk/conditions/food-allergy/) |
| R4 | Satu kaki bengkak; WAZ < −3; berat turun ≥ 5% dari berat tertinggi dalam 90 hari sebelum timbang terakhir, atau dari timbang sebelumnya bila 90 hari itu kosong (ASUMSI); ukuran terakhir masih di luar batas wajar setelah diketik ulang | ORANYE | TAHAN | ASUMSI |
| R5 | WLZ atau batas atasnya −3 sampai < −2; LiLA 11,5 sampai < 12,5 cm | ORANYE | TAHAN | Batas: juknis 2025. Tingkat: ASUMSI |
| R6 | Demam; diare ≥ 14 hari atau berdarah; batuk ≥ 2 minggu; kontak TB; sulit menelan; penyakit yang harus berobat terus; atau tidak yakin | ORANYE | TAHAN | Diare: bagan IMCI. Sulit menelan dan penyakit lama: belum ada sumber, tanyakan ahli |
| R7 | WAZ −3 sampai < −2 (BGM) | KUNING | DAMPING | Juknis 2025 |
| R8 | Status KMS T; berat tetap; berat turun; atau status KMS tidak diketahui dan kenaikan 26–35 hari di bawah [KBM](#kenaikan-berat-minimum) | KUNING | DAMPING | Juknis 2025 (1T dirujuk); Buku KIA 2024 |
| R9 | Kecepatan < p5, atau p5 sampai < p15 | KUNING | DAMPING | Tabel WHO; stratifikasi Tanjung dkk. (6–12 bulan) |
| R10 | LAZ < −2, WAZ > +1 (garis oranye KMS), atau WLZ > +2 | KUNING | DAMPING | Juknis 2025 |
| R11 | Umur untuk menu < 6 bulan, karena prematur atau minggu lahirnya tidak diketahui | KUNING | TAHAN | ASUMSI |
| R12 | Ruam atau gatal sesudah makan | KUNING | DAMPING; semua bahan di sajian itu dicatat curiga dan menu aktif dicabut | ASUMSI |
| R13 | WLZ dan LiLA (diukur ≤ 31 hari lalu, ASUMSI) sama-sama kosong; timbang terakhir > 31 hari lalu (ASUMSI); KMS dan kecepatan sama-sama tidak diketahui | ABU | TAHAN | ASUMSI |
| R14 | Tidak ada aturan lain menyala, **dan** WAZ, LAZ, serta WLZ terhitung dari panjang yang berselisih ≤ 30 hari dengan berat, status KMS N, kecepatan `P15_KE_ATAS`, timbang terakhir ≤ 31 hari | HIJAU | YA | |
| R15 | Tidak ada aturan lain menyala dan syarat R14 tidak terpenuhi | ABU | DAMPING | ASUMSI |

R9 menampilkan alasan berbeda: < p5 menyebut "petugas gizi Puskesmas", p5–p15 menyebut "kader atau petugas". Tingkatnya sama.

Batas "WAZ < −2" dan "WLZ < −2" memakai kurang dari. Nilai tepat −2,00 tidak menyala. Pembandingan memakai nilai belum dibulatkan; pembulatan hanya untuk tampilan.

R14 dan R15 saling melengkapi, jadi setiap masukan mendapat tepat satu tingkat. Tanpa R15, dua timbang berjarak 45 hari dengan status N tidak punya tingkat, atau salah terbaca HIJAU.

### Kenaikan berat minimum

KBM dalam gram per bulan, disalin dari KMS di Buku KIA 2024 halaman 131 dan 143. Umur memakai bulan kalender dari usia kronologis.

| | 6 | 7 | 8–10 | 11 | 12–24 bulan |
|---|---|---|---|---|---|
| Laki-laki | 400 | 400 | 300 | 300 | 200 |
| Perempuan | 400 | 300 | 300 | 200 | 200 |

**KBM tidak membatalkan huruf N.** Buku KIA menyatakan berat naik bila grafiknya mengikuti garis pertumbuhan **atau** kenaikannya mencapai KBM, dan KBM dipakai "bila ada keraguan". Jadi R8 memakainya hanya saat status KMS tidak diketahui. Bila KBM juga dipakai untuk anak berhuruf N, sekitar 40–60% anak dalam standar WHO usia 7–12 bulan akan ditandai KUNING; untuk perempuan di bulan ke-10, 61%. Anak berhuruf N yang naiknya terlalu lambat sudah ditangkap R9. Ahli gizi perlu menyetujui pilihan ini.

### Izin menu dan masa berlaku

**Kenapa R15 membuka menu.** Pada R15 anak sudah dinyatakan tidak sakit, tidak kurus menurut WLZ atau LiLA, dan baru ditimbang; yang belum diketahui hanya kecepatan tumbuhnya. Anak dengan KMS T dan kecepatan di bawah p5 mendapat menu. Menahan menu dari anak yang keadaannya lebih baik berarti kabar buruk membuka menu, dan itu terbalik. Yang menahan menu adalah R13, dan R13 berlaku walau aturan lain ikut menyala.

**Selang timbang tidak cocok tabel** (misalnya 45 atau 92 hari) mengisi alasan `SELANG_TIDAK_COCOK`. Layar menulis "Timbang lagi sekitar {tanggal}", yaitu 30 hari sesudah timbang terakhir.

**LiLA** dinilai hanya bila diukur pada usia 6 bulan ke atas. LiLA rendah tetap menyalakan R2 atau R5 berapa pun umurnya, sampai LiLA diukur lagi. LiLA yang baik kedaluwarsa setelah 31 hari.

**Usia di luar 6–23 bulan:** menu baru tertahan; menu yang sedang berjalan saat anak genap 24 bulan boleh diteruskan sampai habis. R1, R2, R3, R6, dan "satu kaki bengkak" di R4 tetap berjalan; bayi 5 bulan yang demam tetap harus ke Puskesmas. Bila tidak ada yang menyala, hasilnya ABU, TAHAN, dengan alasan `DI_LUAR_USIA`.

**Bahan curiga.** Reaksi ringan maupun berat mencatat **semua bahan** pada sajian itu di `bahan_curiga`, karena pemicunya belum diketahui. Setiap kelompok alergen pada sajian itu juga menjadi `CURIGA`: sesak sesudah kembung berarti lele dan tongkol ikut dibuang. Bahan itu dibuang dari menu berikutnya sampai pengasuh mengubahnya di S-07 setelah bertanya ke petugas. Di server, larangannya berlaku sampai sesi berakhir, supaya kesalahan tekan di HP tidak membuka pesanan yang berbahaya.

**Hasil baru menutup menu lama.** MERAH dan ORANYE langsung menghentikan menu aktif, menarik persetujuan pesanan yang masih mengantre, dan menawarkan pembatalan pesanan yang belum siap diambil. TAHAN karena data kurang atau basi hanya menahan menu **baru**; menu yang sedang berjalan diteruskan. Usulan menu yang baru selesai dihitung dari hasil lama ditolak pada keduanya.

**MERAH tidak hilang begitu saja.** HP sering dipakai bergantian. Bila hasil terakhir MERAH, S-02 dibuka dengan pertanyaan "Pukul {jam} dijawab: {tanda}. Sudah diperiksa petugas?"

| Jawaban | Akibat |
|---|---|
| Belum | S-06 tampil lagi; tidak ada penapisan baru |
| Sudah diperiksa | Lanjut; dicatat `SUDAH_DIPERIKSA` |
| Tadi salah tekan | Lanjut; dicatat `SALAH_TEKAN`, dan rujukan dari hasil itu ditarik |

Database HP menolak hasil bukan MERAH tanpa salah satu catatan itu.

**Ruam dari S-23** membuka S-02 dan S-20 lebih dulu, supaya hasilnya tidak dinilai dari jawaban yang belum ditanyakan. Reaksi berat langsung MERAH.

**Masa berlaku:** 7 × 24 jam sejak dihitung (ASUMSI). Penapisan "terakhir" adalah yang bernomor terbesar, bukan jam terbaru, karena jam HP bisa mundur.

Ukuran tersimpan yang belum dinilai (misalnya aplikasi mati sebelum S-19) menahan menu baru; aplikasi membuka S-02, S-20, lalu S-19 karena jawaban sebelumnya ikut hilang. Menyusun atau mengubah menu juga menanyakan ulang S-02 dan S-20 bila jawaban terakhir bukan dari tanggal hari ini.

Panjang lama tidak boleh menghasilkan HIJAU. Contoh hitungan: perempuan 10 bulan, 6,9 kg, panjang sebenarnya 74,5 cm punya WLZ −3,17, yaitu MERAH. Bila 45 hari lalu panjangnya 72,5 cm dan hanya itu yang tersedia, batas atas WLZ-nya −2,64: hasilnya ORANYE, bukan HIJAU.

## Batas ketik ulang

| Kejadian | Tindakan |
|---|---|
| WAZ di luar −6 sampai +5, LAZ ±6, WLZ ±5 (batas WHO) | Minta ketik ulang |
| Kenaikan di atas p99 tabel WHO | Minta ketik ulang |
| LiLA di luar 8,0–22,0 cm (ASUMSI) | Minta ketik ulang |
| Panjang, setelah koreksi posisi, lebih pendek > 1,0 cm (ASUMSI) dari ukuran sebelumnya | Minta ketik ulang |
| Nilai kedua sama dengan yang pertama | Terima, simpan `DIULANG_SAMA`, nyalakan R4, jangan tampilkan galat |
| Nilai kedua berbeda tetapi tetap di luar batas | Simpan sebagai `BELUM_SAH`, jangan pakai untuk menghitung, nyalakan R4. Bila kedua nilai sama-sama memenuhi R2 (misalnya LiLA 7,9 lalu 7,6 cm), simpan sebagai `BELUM_SAH_MERAH` dan nyalakan R2 |
| Berat di luar 1–30 kg, panjang di luar 40–120 cm, LiLA di luar 5–30 cm | Tolak; angkanya tidak mungkin. LiLA 11,2 cm yang diketik 112 berhenti di sini |
| Sudah ada ukuran di tanggal yang sama | Tanyakan "Ganti angka lama?", lalu timpa |
| Tanggal ukur sesudah hari ini | Tolak |

R4 dan R2 dari ketik ulang menyala terus sampai ukuran itu diukur lagi. Tanpa penanda yang tersimpan, menekan "Anak sakit?" sesudahnya akan menghapus rujukannya.

## Gerbang pangan menurut usia

Umur untuk menu: usia koreksi bila prematur, atau 12 minggu lebih muda bila minggu lahirnya tidak diketahui.

| Usia | Tekstur | Makan utama minimum per hari |
|---|---|---|
| 6–8 bulan | Lumat kental | 2 |
| 9–11 bulan | Cincang lunak | 3 |
| 12–23 bulan | Makanan keluarga, dipotong kecil | 3 |

Tabel ini cocok dengan Buku KIA 2024 halaman 58 dan juknis pemantauan MP-ASI Kemenkes halaman 35. Jumlah slot yang diisi solver, termasuk selingan dan tambahan untuk anak non-ASI, ada di [10-mesin-optimasi.md](10-mesin-optimasi.md#satu-porsi).

| Larangan | Usia |
|---|---|
| Madu | < 12 bulan |
| Gula dan garam tambahan di resep aplikasi | semua |
| Kacang utuh, bakso, sosis, dan anggur bulat | semua |
| Telur, ikan, dan daging kurang matang; ikan berduri | semua |
| Kental manis, teh, kopi | semua |

Kemenkes sebenarnya membolehkan gula dan garam terbatas. Resep aplikasi tidak memakai keduanya sama sekali, supaya solver tidak perlu batas tambahan.

**Status alergen:** `CURIGA` dan `TERDIAGNOSIS` dibuang. `PERNAH_AMAN` bebas. Alergen yang tidak dijawab dianggap `BELUM_PERNAH`. Satu rencana 7 hari memuat paling banyak **satu** alergen `BELUM_PERNAH` (ASUMSI), supaya pemicu reaksi bisa dikenali. Alergen baru yang sudah dimasak dalam 7 hari terakhir memakai jatah rencana berikutnya. Aturan ini berlaku juga untuk menu cadangan.

## Naskah tindak lanjut

| Tingkat | Kalimat |
|---|---|
| MERAH | Anak perlu diperiksa sekarang. Ke IGD atau Puskesmas terdekat. Jangan menunggu menu. Tetap beri ASI bila anak bisa menyusu. |
| ORANYE | Bawa anak ke Puskesmas hari ini atau besok. |
| KUNING karena berat (R7, R8, R9) | Berat anak perlu dicek petugas minggu ini. Ini bukan diagnosis. |
| KUNING karena hal lain (R10, R11) | Pertumbuhan anak perlu dicek petugas minggu ini. Ini bukan diagnosis. |
| KUNING karena ruam (R12) | Tanyakan ruam ini ke dokter atau Puskesmas. Jangan berikan bahan ini dulu. |
| ABU | Data belum cukup untuk menilai. |
| ABU, `SELANG_TIDAK_COCOK` | Data belum cukup untuk menilai. Timbang lagi sekitar {tanggal}. |
| ABU, `DI_LUAR_USIA` | Aplikasi ini untuk usia 6 sampai 23 bulan. Tanyakan ke Posyandu. |
| HIJAU | Tidak ada tanda yang kami kenali dari data ini. Timbang lagi bulan depan. |

Bila beberapa alasan KUNING menyala, semua kalimatnya tampil: ruam lebih dulu, lalu berat, lalu hal lain. Kalimat "Jangan berikan bahan ini dulu" tidak boleh tertutup alasan lain.

Tabel ini satu-satunya sumber kalimat; dokumen lain dan kode mengambilnya dari sini. CI memeriksa naskah layar pengasuh dan menolak kata: gizi buruk, stunting, menderita, normal, aman, sembuh.

## Vektor uji

Angka p5 dan p15 diambil dari tabel WHO yang diunduh. Kecuali disebut lain: lahir cukup bulan pada 21 Feb 2026, ditimbang dan diukur panjangnya 21 Des 2026, tanpa tanda bahaya. "Seperti V2" berarti data V2 dengan perubahan yang disebut. Seluruh tabel ini bisa dijalankan: lihat [uji/](uji/README.md).

| # | Anak | Data | KMS | Kecepatan | Hasil |
|---|---|---|---|---|---|
| V1 | P, 10 bln, PB 70,0 | 7,60 → 7,68 kg, 30 hari | T | `P15_KE_ATAS` (p15 = 41 g) | KUNING, R8 |
| V2 | sama | 7,60 → 7,95 kg | N | `P15_KE_ATAS` | HIJAU, R14 |
| V3 | sama | 7,60 → 7,50 kg | N | `DI_BAWAH_P5` (p5 = −70 g) | KUNING, R8 dan R9 |
| V4 | sama | 7,60 → 7,63 kg | N | `P5_P15` | KUNING, R9 |
| V5 | sama | 7,60 → 7,53 kg | N | `P5_P15` (tepat p5, tidak di bawahnya) | KUNING, R8 dan R9 |
| V6 | sama | 7,60 → 7,641 kg | N | `P15_KE_ATAS` (tepat p15) | HIJAU, R14 |
| V7 | P, 14 bln, PB 76,0 | 8,80 → 9,00 kg, 30 hari | tidak tahu | `TIDAK_DAPAT_DINILAI` | ABU, TAHAN, R13 |
| V8 | sama | 8,90 → 9,00 kg, 60 hari | N | `P5_P15` (tabel 2 bulan: p5 = −19, p15 = 140) | KUNING, R9 |
| V9 | L, 10 bln, PB 73,0 | 8,80 → 8,734 kg | N | `P5_P15` (tepat p5 = −66) | KUNING, R8 dan R9 |
| V10 | sama dengan V1 | 7,60 → 8,10 kg, kedua kaki bengkak | N | `P15_KE_ATAS` | MERAH, R2 |
| V11 | siapa pun | "Tidak yakin" pada kejang | tidak tahu | `TIDAK_DAPAT_DINILAI` | MERAH, R1 |
| V12 | sama dengan V2 | ditambah diare 20 hari | N | `P15_KE_ATAS` | ORANYE, R6 |
| V13 | sama dengan V2 | selang 45 hari | N | `TIDAK_DAPAT_DINILAI` | ABU, DAMPING, R15 |
| V14 | P, lahir 1 Feb 2026, PB 65,5 | 6,70 → 7,20 kg, diukur 1 Agu 2026 | N | `P15_KE_ATAS` | HIJAU, R14. Diukur sehari sebelumnya: ABU, `DI_LUAR_USIA` |
| V15 | siapa pun | "Tidak yakin" pada kaki bengkak | tidak tahu | `TIDAK_DAPAT_DINILAI` | MERAH, R2 |
| V16 | sama dengan V2 | ruam setelah makan | N | `P15_KE_ATAS` | KUNING, DAMPING, R12 |
| V17 | seperti V2 | sesak sesudah makan | N | `P15_KE_ATAS` | MERAH, R3 |
| V18 | P, 10 bln, PB 74,5 | 6,55 → 6,90 kg; WLZ −3,17 | N | `P15_KE_ATAS` | MERAH, R2 |
| V19 | seperti V18 | panjang 74,5 diukur 45 hari lalu, LiLA 12,8 | T | `P15_KE_ATAS` | MERAH, R2 dan R8 |
| V20 | seperti V2 | LiLA 11,4 | N | `P15_KE_ATAS` | MERAH, R2 |
| V21 | seperti V2 | LiLA 11,5; lalu 12,5 | N | `P15_KE_ATAS` | ORANYE, R5; lalu HIJAU, R14 |
| V22 | seperti V2 | satu kaki bengkak | N | `P15_KE_ATAS` | ORANYE, R4 |
| V23 | sama dengan V1 | 8,00 → 7,20 kg, selang 91 hari | N | `TIDAK_DAPAT_DINILAI` | ORANYE, R4 dan R8 |
| V24 | P, 10 bln, PB 73,0 | 6,90 → 7,25 kg; WLZ −2,18 | N | `P15_KE_ATAS` | ORANYE, R5 |
| V25 | P, 10 bln, PB 64,0 | 5,60 → 5,90 kg; WAZ −3,05 | N | `P15_KE_ATAS` | ORANYE, R4 dan R10 |
| V26 | P, 10 bln, PB 66,0 | 6,30 → 6,60 kg; WAZ −2,08; LAZ −2,20 | N | `P15_KE_ATAS` | KUNING, DAMPING, R7 dan R10 |
| V27 | P, lahir 22 Jun 2026 | demam, belum ditimbang | tidak tahu | `TIDAK_DAPAT_DINILAI` | ORANYE, R6 |
| V28 | P, lahir 21 Mei 2026 pada 32 minggu, PB 62,0 | 5,90 → 6,50 kg | N | `P15_KE_ATAS` | KUNING, TAHAN, R11 |
| V29 | P, lahir 21 Apr 2026, tidak tahu cukup bulan, PB 68,0 | 7,20 → 7,60 kg | N | `P15_KE_ATAS` | KUNING, TAHAN, R11. Seperti V2 dengan jawaban sama (10 bulan): HIJAU |
| V30 | seperti V13 | KMS T; lalu KMS N dengan ruam | T; N | `TIDAK_DAPAT_DINILAI` | KUNING, DAMPING, R8; lalu R12 |
| V31 | seperti V2 | satu ukuran `BELUM_SAH` | N | `P15_KE_ATAS` | ORANYE, R4, dan tetap ORANYE sesudah "Anak sakit?" |
| V32 | seperti V2 | dinilai lagi 32 hari sesudah timbang; lalu sama dengan KMS T | N; T | `P15_KE_ATAS` | ABU, TAHAN, R13; lalu KUNING, TAHAN, R8 dan R13 |
| V33 | sama dengan V1 | 7,60 → 7,85 kg, di bawah KBM 300 g | tidak tahu | `P15_KE_ATAS` | KUNING, DAMPING, R8 |
| V34 | sama dengan V1 | 7,60 → 7,90 kg, tepat KBM | tidak tahu | `P15_KE_ATAS` | ABU, DAMPING, R15 |
| V35 | seperti V2 | LiLA diketik 7,9 lalu 7,6 cm (`BELUM_SAH_MERAH`) | N | `P15_KE_ATAS` | MERAH, R2 dan R4, dan tetap MERAH pada penapisan berikutnya |

Z-score V1 pada hari ke-303: WAZ −0,81; LAZ −0,58; WLZ −0,68, dihitung dari tabel LMS harian WHO. Panjang 70,0 cm adalah ASUMSI karena draf tidak menyebutkannya.

V1 memakai kenaikan 80 g dengan status T, dan itu sejalan dengan cara kader mengisi KMS. KBM adalah angka per bulan, jadi hanya dibandingkan bila selang timbang 26–35 hari.

## Sebelum rilis

- [ ] Transkrip tabel WHO dengan skrip, bukan ketik manual, lalu simpan checksum.
- [ ] Dua orang mencocokkan 20 baris acak dengan berkas asli.
- [ ] Orang kedua mencocokkan tabel KBM dengan Buku KIA cetak.
- [ ] Ahli menjawab pertanyaan di [daftar pertanyaan ahli](#pertanyaan-untuk-ahli).
- [ ] Ahli gizi atau dokter menandatangani versi aturan. Tanpa itu, database hanya mengizinkan versi berpenanda `untuk_demo`, dan aplikasi menulis "aturan belum disahkan".
- [ ] Semua penanda PERLU VERIFIKASI diselesaikan atau aturannya dicabut.

## Pertanyaan untuk ahli

Bawa daftar ini ke ahli gizi atau dokter pada tugas 2.5. Jawabannya mengubah aturan, bukan hanya kalimat.

1. Anak berhuruf N yang naiknya di bawah KBM: cukup dijaga R9, atau perlu peringatan sendiri?
2. Bolehkah menu dibuka saat kecepatan tumbuh belum diketahui (R15) dan saat hasilnya KUNING?
3. Batas "berat turun ≥ 5% dalam 90 hari" untuk R4: angkanya tepat? Penurunan yang lebih lambat dari itu sekarang hanya KUNING.
4. Anak yang minggu lahirnya tidak diketahui dianggap 12 minggu lebih muda untuk menu: terlalu hati-hati?
5. Hati paling banyak 8 g per sajian mengikuti batas atas vitamin A, sedangkan Buku KIA halaman 59 mencontohkan semur hati 45 g. Mana yang dipakai, dan apa penjelasannya untuk pengasuh?
6. "Sulit menelan" dan "penyakit yang harus berobat terus" menahan menu (R6): tepat?
7. Berapa energi susu yang dikurangkan dari target anak non-ASI?
8. Perdarahan tercantum di Buku KIA sebagai tanda bahaya. Perlukah ditanyakan untuk usia 6–23 bulan?
