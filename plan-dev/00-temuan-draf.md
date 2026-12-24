# 00. Temuan atas Draf

**Inti untuk tim non-teknis:** Draf proposal lomba diperiksa terhadap tabel resmi WHO, aturan Kemenkes, dan uji mesin menu sungguhan. Tabel ini merangkum 18 koreksi penting agar klaim proposal dan aplikasi tetap akurat.

## Ringkasan

| ID | Temuan | Dampak | Keputusan |
|---|---|---|---|
| [K-01](#k-01) | Contoh demo 80 g bukan di bawah persentil kelima | Demo utama salah menurut mesinnya sendiri | Dua skenario demo baru |
| [K-02](#k-02) | Tabel WHO 1 bulan tidak ada untuk usia > 12 bulan | Separuh rentang usia tidak bisa dinilai | Pakai selang 2 bulan |
| [K-03](#k-03) | Status "T" harus dirujuk, bukan hanya < p5 | Bertentangan dengan juknis Kemenkes 2025 | T menjadi masukan dan aturan sendiri |
| [K-04](#k-04) | Edema dan tanggal timbang dipakai tetapi tidak ditanyakan | Spanduk merah tidak bisa menyala | Ditanyakan sebelum angka |
| [K-05](#k-05) | Anak MERAH masih bisa masuk mesin menu | Belanja menunda pertolongan | Menu ditutup |
| [K-06](#k-06) | "Minimal dua hewani" sebagai kendala keras bisa membuat kasus tanpa solusi | Tolok ukur "100% konvergen" tidak tercapai | Semua target gizi lunak, 0 dari 120 gagal |
| [K-07](#k-07) | "Minimal 2 jenis protein hewani" bukan kendala linear | Pemecah LP murni tidak cukup | MILP |
| [K-08](#k-08) | Hati ayam 25 g per sajian ≈ 2× batas atas vitamin A | Risiko kelebihan vitamin A | Maksimal 8 g, sekali seminggu |
| [K-09](#k-09) | "Biaya minimum" menghasilkan menu tempe-tahu-hati | Bertentangan dengan tujuan protein hewani | Lantai hewani harian, batas kacang |
| [K-10](#k-10) | Status ASI tidak ditanyakan | Target energi meleset sampai 3× | Ditanyakan |
| [K-11](#k-11) | Gram solver tidak sama dengan kemasan warung | Total belanja nyata berbeda | Beli per kemasan bulat |
| [K-12](#k-12) | Ikan segar untuk 7 hari dalam satu keranjang | Bahan busuk | Belanja 2×; 3× atau 4× hanya bila telur dibuang |
| [K-13](#k-13) | "Agen memecah tujuan" padahal langkahnya selalu sama | Klaim agen lemah, latensi naik | Alur tetap berupa kode; agen di "Ubah menu" |
| [K-14](#k-14) | Persetujuan terpisah diminta draf, tetapi salinan yang disetujui, masa berlaku, dan kegagalannya belum dirinci | Gerbang tidak bisa diuji | Dua gerbang dirinci |
| [K-15](#k-15) | APK publik bisa diisi data anak asli | Data spesifik diproses tanpa dasar | Mode demo sebagai bawaan |
| [K-16](#k-16) | Klaim sumber yang perlu dikoreksi | Mudah dipatahkan penilai | Lihat rincian |
| [K-17](#k-17) | Folat dan kalsium disebut bermasalah, tetapi tidak masuk mesin | Janji pemetaan nutrien tidak terpenuhi | Masuk target lunak |
| [K-18](#k-18) | Suplementasi dan Taburia disarankan otomatis | Aplikasi seperti memberi resep suplemen | Hanya "tanyakan ke petugas gizi" |

## Rincian dan bukti

<a id="k-01"></a>
### K-01. Contoh demo tidak cocok dengan tabel WHO

Draf 8.B: bayi perempuan 10 bulan naik 80 g (7,60 → 7,68 kg) "berada di bawah persentil kelima".

Tabel WHO *weight velocity* perempuan, selang 1 bulan:

| Selang usia | p5 | p15 | p25 | Posisi +80 g |
|---|---|---|---|---|
| 9–10 bulan | −70 g | +41 g | +110 g | persentil 20 |
| 10–11 bulan | −89 g | +24 g | +95 g | persentil 23 |

Pada usia ini persentil kelima bernilai negatif: anak harus **turun** berat untuk berada di bawahnya. Dengan panjang badan 70 cm (ASUMSI), z-score anak ini juga tidak rendah: WAZ −0,82, LAZ −0,60, WLZ −0,68.

**Keputusan.** Demo memakai dua skenario:

| Skenario | Data | Aturan yang menyala | Hasil |
|---|---|---|---|
| A | 7,60 → 7,68 kg, kader menulis **T** di KMS | Status T | KUNING, rujuk + menu |
| B | 7,60 → 7,50 kg | Berat turun dan < p5 (persentil 3,4) | KUNING, rujuk TPG + menu |

Skenario A mempertahankan cerita asli draf dengan alasan yang benar.

<a id="k-02"></a>
### K-02. Tabel 1 bulan WHO berhenti di 12 bulan

WHO menerbitkan selang 1 bulan untuk 0–12 bulan, dan selang 2, 3, 4, serta 6 bulan untuk 0–24 bulan. Draf memakai penimbangan "bulan lalu" untuk seluruh 6–23 bulan.

**Keputusan.** Usia > 12 bulan memakai pasangan berjarak 2 bulan. Bila riwayat belum ada, kecepatan berstatus `TIDAK_DAPAT_DINILAI` dan aturan T tetap berlaku. Penelitian Tanjung dkk. yang menjadi dasar stratifikasi juga hanya mencakup usia 6–12 bulan.

<a id="k-03"></a>
### K-03. Rujukan nasional dipicu oleh T

Juknis PMT Lokal Kemenkes 2025 (HK.02.02/B/576/2025) meminta kader merujuk ke tenaga kesehatan bila anak **satu kali** tidak naik (1T), di bawah garis merah, atau di atas garis oranye. T dibaca dari grafik KMS: naik tidak adekuat, tetap, atau turun. Draf menyamakan T dengan persentil WHO dan hanya merujuk bila < p5.

**Keputusan.** T dan persentil adalah dua masukan berbeda. Persentil yang baik tidak membatalkan T. Aplikasi menyalin status dari KMS, tidak menebaknya.

<a id="k-04"></a>
### K-04. Masukan yang hilang

Dipakai atau dibutuhkan, tetapi tidak ada di daftar masukan draf 8.1: edema, tanda bahaya umum, **tanggal** kedua penimbangan, tanggal ukur panjang, status N/T, status ASI, usia lahir prematur, tempat menyimpan makanan, uang per belanja.

**Keputusan.** Semua masuk alur F-02 sampai F-05. Tanda bahaya ditanyakan lebih dulu, karena edema menaikkan berat dan membuat angka tampak baik.

<a id="k-05"></a>
### K-05. MERAH tidak menghentikan alur

Draf 6.1 menyatakan kasus berat tidak ditangani "dengan pola makan rumahan semata", tetapi pipeline 8.3–8.6 tetap berlanjut ke menu dan keranjang.

**Keputusan.** `izin_menu = TIDAK` untuk MERAH dan `TAHAN` untuk ORANYE. Tiga lapis menolaknya: layar, API, dan database, baik di server maupun di HP. Lapis di HP penting karena menu cadangan tidak melewati server.

<a id="k-06"></a>
### K-06. Kendala keras membuat sebagian kasus tanpa solusi

Draf meminta kekurangan nutrien bersifat lunak, dan itu benar. Yang belum ditentukan adalah sifat energi, protein, dan "minimal dua jenis hewani". Diuji dengan SciPy 1.18.1 (HiGHS), 16 bahan, nilai gizi dan harga **ilustratif**.

| Formulasi | Tanpa solusi |
|---|---|
| Gizi keras + anggaran keras + variasi keras | 198 dari 384 |
| Gizi lunak seperti draf, variasi hewani tetap keras | Gagal saat alergi telur + ikan + sapi |
| Rancangan akhir (resep per blok belanja, semua target lunak) | **0 dari 120**, tidak pernah melewati anggaran |

**Keputusan.** Tolok ukur diganti menjadi: setiap masukan sah menghasilkan **status yang jelas**, bukan selalu menghasilkan menu. Anggaran Rp0 memang punya solusi matematis berupa menu kosong, dan itu harus dilaporkan sebagai `TIDAK_LAYAK`. Rincian di [10-mesin-optimasi.md](10-mesin-optimasi.md).

<a id="k-07"></a>
### K-07. LP atau MILP

Syarat "minimal dua jenis" membutuhkan pilihan ya/tidak (biner), dan kemasan warung harus bilangan bulat. Hitungan linear biasa (LP) tidak cukup; sistem memakai `scipy.optimize.milp` (MILP, mesin hitung bilangan bulat). Istilah *goal programming* di proposal tetap benar; sebutkan "MILP leksikografis" (prioritas bertingkat).

<a id="k-08"></a>
### K-08. Hati ayam dan vitamin A

Batas atas vitamin A praform (bentuk aktif dari hewani dan fortifikasi) untuk usia 0–3 tahun adalah 600 mcg per hari (Linus Pauling Institute, merujuk IOM).

Hati ayam menurut TKPI sekitar 4.957 mcg per 100 g (sumber sekunder, PERLU VERIFIKASI), sehingga 25 g ≈ 1.240 mcg. Minyak sawit terfortifikasi menambah ~13,5 mcg per gram (PERLU VERIFIKASI), dan komite toksikologi Inggris menyarankan maksimal satu porsi hati per minggu untuk anak > 6 bulan.

**Keputusan.** Batas keras harian 600 mcg, dihitung dari hati, telur, dan minyak. Hati maksimal 8 g per sajian, sekali seminggu: 8 g ≈ 397 mcg, ditambah 10 g minyak ≈ 135 mcg dan satu telur ≈ 30 mcg, masih di bawah 600. Dengan 12 g, sepuluh dari 162 kasus uji melewati batas. Hitung ulang setelah nilai TKPI diverifikasi.

<a id="k-09"></a>
### K-09. Termurah bukan terbaik

Dengan tujuan biaya minimum, solver memilih menu Rp3.569 per hari yang didominasi tempe, tahu, dan hati. Zat besi nabati menutupi kekurangan zat besi di atas kertas, padahal penyerapannya lebih rendah.

**Keputusan.** Urutan tujuan: energi dan protein, lalu hewani setiap hari dan minimal dua jenis, lalu nutrien bermasalah, baru biaya.

<a id="k-10"></a>
### K-10. ASI mengubah target

Energi dari MPASI menurut prinsip panduan PAHO/WHO:

| Usia | Masih ASI | Tidak ASI |
|---|---|---|
| 6–8 bulan | 200 kkal | 600 kkal |
| 9–11 bulan | 300 kkal | 700 kkal |
| 12–23 bulan | 550 kkal | 900 kkal |

Angka ini berasal dari prinsip panduan lama, bukan dari pedoman WHO 2023 yang dikutip draf [6]. Sitasinya perlu diperbaiki.

<a id="k-11"></a>
### K-11. Gram bukan kemasan

Warung menjual butir, ikat, dan ekor. Rencana gram pecahan senilai Rp24.985 per minggu menjadi Rp31.700 setelah dibulatkan ke kemasan. Selisih seperti itu bisa menembus anggaran tanpa terlihat.

**Keputusan.** Variabel beli berupa jumlah kemasan. Biaya dihitung dari berat kotor, gizi dari BDD. Akibatnya anggaran harian di draf ditegakkan sebagai total tujuh hari dan uang per belanja, bukan per hari; layar menulis "rata-rata per hari".

<a id="k-12"></a>
### K-12. Daya simpan dan uang tunai

Rp121.800 sekaligus berat bagi keluarga berpenghasilan harian, dan ikan tidak tahan tujuh hari tanpa kulkas.

**Keputusan.** Pengasuh mengisi uang per belanja dan status kulkas. Jadwal normal: belanja hari 1 dan 4; ikan dan ayam dimasak pada hari belanja (di kulkas pun hanya tahan 1–2 hari), sedangkan telur mengisi hari lain.

Bila telur dibuang, belanja menjadi 3× (ada kulkas) atau 4× (tanpa kulkas). Hasil spike: tanpa kulkas dan tanpa telur, belanja 2× menyisakan 5 hari tanpa hewani, sedangkan 4× menurunkannya jadi 3–4 hari; sebaliknya, bila telur boleh, belanja 4× justru merugikan keluarga beranggaran rendah.

<a id="k-13"></a>
### K-13. Di mana agen AI berguna

Lima langkah draf 8.2 selalu berurutan sama, jadi menyerahkannya ke LLM hanya menambah latensi dan titik gagal. LLM berguna ketika masukannya bebas: "anak tidak suka ikan, di rumah masih ada tiga telur."

**Keputusan.** Alur utama berupa kode. Agen dengan alat (ubah kendala, susun ulang, bandingkan) ada di F-09. Klaim "agen AI" di proposal sebaiknya menunjuk ke fitur ini.

<a id="k-14"></a>
### K-14. Dua persetujuan terpisah perlu dirinci

Draf 8.7 sudah meminta tombol persetujuan terpisah untuk prapesan dan rujukan. Narasi 8.B menyederhanakannya menjadi satu tekan "setuju"; samakan dengan 8.7. Yang ditambahkan rancangan: isi yang disetujui dibekukan dan dikunci dengan hash, tiap gerbang punya masa berlaku, dan menolak yang satu tidak membatalkan yang lain. Lihat [11-agen-dan-hitl.md](11-agen-dan-hitl.md).

<a id="k-15"></a>
### K-15. Data anak asli di APK publik

Draf 6.2 menyebut data sintetis, tetapi siapa pun yang mengunduh APK dapat mengisi data asli. Layar pertama menawarkan data contoh. Pengisian data sendiri tetap tersedia supaya alurnya bisa dinilai, tetapi semua sesi MVP bermode DEMO. Penerima pesanan dan rujukan adalah simulasi, dan layarnya mengatakan itu.

<a id="k-16"></a>
### K-16. Koreksi klaim sumber

| Klaim draf | Hasil pemeriksaan |
|---|---|
| Tanjung dkk.: 170 dari 913; 82,8%; 80,0%; 264,1 g vs 137,4 g; 2,35 vs 2,14 cm | Cocok dengan abstrak PubMed |
| "Uji klinis komunitas" | Tambahkan: **tidak diacak**, usia 6–12 bulan, dan dua penulis menerima dukungan dari produsen produk nutrisi |
| Pemulihan 82,8% vs 80,0% | Kelompoknya berbeda tingkat keparahan, jadi angkanya tidak bisa dibandingkan sebagai bukti keunggulan |
| Target energi "pedoman WHO 2023 [6]" | Lihat K-10 |
| "(PERLU DATA: elastisitas konsumsi…)" | Masih kosong. Isi dengan sumber atau hapus kalimatnya |
| Sitasi [2]–[5] dan [7] | Tidak diperiksa isinya pada pekerjaan ini |

<a id="k-17"></a>
### K-17. Folat dan kalsium

Draf bagian 7 menyebut nutrien bermasalah: zat besi, seng, dan folat untuk 6–11 bulan; seng, folat, dan kalsium untuk 12–23 bulan. Langkah 8.2 menjanjikan pemetaannya, tetapi mesin di 8.5 hanya menangani zat besi dan seng.

**Keputusan.** Tahap 3 solver memuat zat besi, seng, dan folat untuk semua usia, ditambah kalsium untuk 12–23 bulan. Pada spike dengan nilai ilustratif, folat hampir selalu tercapai pada Rp18.000 per hari, sedangkan kalsium hanya 20–46% pada anak ASI, karena katalog 40 bahan tidak memuat susu. Kekurangannya ditampilkan apa adanya.

<a id="k-18"></a>
### K-18. Suplementasi, Taburia, dan "Kuning Tinggi"

Draf meminta status Kuning Tinggi dengan rujukan suplementasi gizi oral untuk < p5, intensifikasi protein hewani untuk p5–p15, dan saran Taburia otomatis bila zat besi atau seng kurang.

**Keputusan** (ASUMSI, untuk disahkan ahli gizi):
- Aplikasi tidak menganjurkan suplemen. Kalimatnya: "Zat besi belum cukup. Tanyakan ke petugas gizi, termasuk soal Taburia atau makanan terfortifikasi."
- Tingkat < p5 dan p5–p15 sama-sama KUNING, karena tindakan pengasuh sama: datang ke Puskesmas minggu ini. Alasannya berbeda, dan kategori kecepatan tercantum di ringkasan TPG, yang memutuskan suplementasi.
- Protein hewani diutamakan untuk **semua** menu lewat tahap 2 solver, bukan hanya untuk p5–p15.

## Sumber yang dibuka

- WHO, *Weight velocity*: https://www.who.int/tools/child-growth-standards/standards/weight-velocity (tabel XLSX 1 dan 2 bulan)
- WHO, tabel LMS BB/U, PB/U, BB/PB perempuan 0–2 tahun (cdn.who.int)
- Kemenkes, Juknis PMT Lokal 2025: https://kesprimkom.kemkes.go.id/assets/uploads/contents/others/2025Kepdirjenkesprimkom576.pdf
- Permenkes 2/2020 Standar Antropometri Anak: https://www.peraturan.go.id/files/bn7-2020.pdf (batang tubuh; lampiran tabel tidak terbaca)
- Linus Pauling Institute, vitamin A dan seng: https://lpi.oregonstate.edu/mic/vitamins/vitamin-A, https://lpi.oregonstate.edu/mic/minerals/zinc
- Saran pemerintah Inggris tentang hati, dikutip UK Committee on Toxicity: dibaca dari hasil pencarian; tautan aslinya sudah mati pada Desember 2026
- Buku KIA 2024 (KBM, tanda bahaya, tekstur): https://kesprimkom.kemkes.go.id/assets/uploads/contents/others/Buku_KIA_2024.pdf
- Bagan IMCI WHO (tanda bahaya umum): https://cdn.who.int/media/docs/default-source/mca-documents/child/imci-integrated-management-of-childhood-illness/imci-in-service-training/imci-chart-booklet.pdf
- Juknis pemantauan praktik MP-ASI Kemenkes (salinan repositori UHAMKA): http://repository.uhamka.ac.id/35597/1/Kemenkes%20RI_Juknis%20Pemantauan%20Praktik%20MP-ASI.pdf
- AKG, Permenkes 28/2019: https://peraturan.bpk.go.id/Download/129886/Permenkes%20Nomor%2028%20Tahun%202019.pdf
- Penyimpanan dingin bahan mentah (melalui hasil pencarian): https://www.foodsafety.gov/food-safety-charts/cold-food-storage-charts
- PubMed 39275150: https://pubmed.ncbi.nlm.nih.gov/39275150/
