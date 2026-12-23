# 04. Fitur dan Alurnya

Setiap fitur memuat pemicu, alur utama, jalur gagal, keluaran, dan rujukan teknis. Urutannya mengikuti perjalanan pengguna.

## F-01 Mulai, izin data, dan mode demo

**Pemicu:** aplikasi dibuka pertama kali.
**Alur:**
1. Layar menawarkan "Coba contoh" dan "Isi data anak".
2. Pemberitahuan singkat menjelaskan data apa yang disimpan di HP dan kapan data keluar.
3. Pengguna menyetujui. HP membuat sesi: `POST /v1/sesi`.
4. "Coba contoh" membuka S-22. Pengguna memilih skenario A, B, atau C (lihat [15-rencana-bangun.md](15-rencana-bangun.md#skrip-demo)). Tanggalnya dihitung mundur dari hari ini, supaya hasilnya tidak kedaluwarsa. "Data contoh · Keluar" tampil di semua layar.

Persetujuan memuat pernyataan "Diisi orang tua atau wali". Versi naskah dan waktunya disimpan di tabel `izin`.

**Jalur gagal:** tanpa sinyal, sesi dibuat nanti; fitur di HP tetap berjalan. Menolak izin berarti hanya "Coba contoh" yang tersedia; mode itu tetap membuat sesi dengan `versi_izin_data` bernilai `CONTOH`, karena yang dikirim hanya data contoh dan tidak ada izin yang diberikan.
**Keluar dari contoh** menjalankan urutan [Hapus data](13-keamanan-privasi.md#hapus-data), termasuk sesi di server, supaya pesanan contoh lama tidak menghalangi contoh berikutnya.
**Keluaran:** token sesi di SecureStore, penanda mode.

## F-02 Data anak dan riwayat ukur

**Pemicu:** setelah tanda bahaya dijawab "tidak".
**Masukan:** nama panggilan, jenis kelamin, tanggal lahir, lahir cukup bulan atau tidak, minggu lahir bila prematur, minimal dua berat dengan tanggal, panjang dengan tanggal dan posisi ukur, tanda KMS untuk penimbangan ini, LiLA (opsional). Usia di atas 12 bulan ditanya berat dua bulan lalu.
**Alur:** isi → bacakan ulang angka → simpan ke SQLite → lanjut ke penapisan.
**Jalur gagal:**

| Kejadian | Perilaku |
|---|---|
| Hanya punya satu berat | Lanjut; kecepatan `TIDAK_DAPAT_DINILAI`, status KMS wajib ditanya |
| Tanggal ukur panjang dan berat berselisih > 30 hari (ASUMSI) | WLZ tidak ditampilkan dan hasil tidak bisa HIJAU; panjang lama tetap dipakai untuk peringatan ([alasannya](09-mesin-klinis.md#z-score-lms)) |
| Nilai di luar batas WHO | Ketik ulang; bila tetap di luar batas, aturan R4 menyala sampai diukur lagi |
| Sudah ada ukuran di tanggal yang sama | "Ganti angka lama?", lalu timpa |
| Usia di luar 6–23 bulan | Menu baru tidak disusun; tanda bahaya tetap diperiksa |

**Keluaran:** baris di `anak` dan `pengukuran`.

## F-03 Penapisan pertumbuhan

**Pemicu:** kunjungan pertama, "Timbang lagi", tombol "Anak sakit?" di semua tab, atau aplikasi dibuka saat ada ukuran yang belum dinilai.
**Sesudah MERAH:** S-02 lebih dulu bertanya apakah anak sudah diperiksa petugas. Jawaban "Belum" kembali ke layar darurat, supaya orang lain yang memakai HP yang sama tidak menghapus peringatannya tanpa sengaja.
**Alur:**

```mermaid
flowchart TD
  A[Jawab tanda bahaya dan edema] --> B{Ada tanda, dua kaki bengkak, atau tidak yakin?}
  B -->|Ya| M[MERAH, simpan, buka layar darurat]
  B -->|Tidak| C[Isi data anak, sakit lain, dan timbang]
  C --> D[Hitung usia, usia koreksi, WAZ, LAZ, WLZ]
  D --> E[Pilih selang WHO 1 atau 2 bulan]
  E --> F[Evaluasi semua aturan R1 sampai R15]
  F --> G[Ambil tingkat terparah dan izin menu terketat]
  G --> H[Simpan hasil dan versi aturan]
```

Semua aturan dievaluasi, bukan berhenti pada aturan pertama, supaya semua alasan tampil.
**"Anak sakit?"** hanya mengulang tanda bahaya dan sakit lain, lalu menilai ulang dengan ukuran dan tanda KMS terakhir.
**Hasil MERAH** disimpan walau data anak belum ada. Saat aplikasi dibuka lagi, layar darurat tampil lebih dulu.
**Jalur gagal:** data kurang menghasilkan ABU, tidak pernah HIJAU.
**Keluaran:** `penapisan` dengan tingkat, izin menu, daftar aturan, dan masa berlaku 7 hari (ASUMSI). Rincian di [09-mesin-klinis.md](09-mesin-klinis.md).

## F-04 Hasil dan tindak lanjut

| Tingkat | Yang dilihat pengasuh | Tombol utama | Menu |
|---|---|---|---|
| MERAH | Layar penuh: "Anak perlu diperiksa sekarang" | Tunjukkan ringkasan | Tertutup; menu yang berjalan berhenti |
| ORANYE | "Bawa anak ke Puskesmas hari ini atau besok" | Siapkan rujukan | Tertutup; menu yang berjalan berhenti |
| KUNING, izin DAMPING | "Berat anak perlu dicek petugas minggu ini" | Siapkan rujukan, lalu Susun menu | Terbuka, berlabel "bukan pengobatan" |
| KUNING, izin TAHAN | sama, beserta data yang kurang | Siapkan rujukan, lalu Lengkapi data bila memang ada yang kurang | Menu baru tertahan |
| ABU, izin DAMPING (R15) | "Data belum cukup", beserta tanggal timbang berikutnya bila selangnya tidak cocok | Susun menu, lalu Lengkapi data bila memang ada yang kurang | Terbuka, berlabel "bukan pengobatan" |
| ABU, izin TAHAN (R13) | "Data belum cukup" beserta data yang kurang | Lengkapi data | Menu baru tertahan |
| HIJAU | "Tidak ada tanda yang kami kenali dari data ini" | Susun menu | Terbuka |
| Di luar usia 6–23 bulan | "Aplikasi ini untuk usia 6 sampai 23 bulan" | Ubah tanggal lahir | Menu baru tertahan |

Spanduk MERAH tetap tampil di semua tab sampai ada penapisan baru. Alasan tampil sebagai daftar pendek, misalnya "KMS bertanda T" dan "Berat turun 100 gram".
**Menu yang sedang berjalan** berhenti bila hasil baru MERAH atau ORANYE. Persetujuan pesanan yang masih mengantre di HP ditarik, dan pesanan yang belum siap diambil ditawarkan untuk dibatalkan. TAHAN karena data kurang hanya menahan menu baru.
**Jalur gagal:** hasil lebih dari 7 hari meminta penapisan ulang sebelum menu baru.

## F-05 Alergi, ASI, dan anggaran

**Masukan:** status tiap kelompok alergen, bahan lain yang dihindari, masih ASI atau tidak, anggaran per hari, uang per belanja, ada kulkas atau tidak. Stok di rumah diisi lewat "Ubah menu" (F-09); isiannya di S-08 adalah P1.
**Tiga pertanyaan di S-07:** Masih minum ASI? Sudah pernah makan apa? Apa yang memicu reaksi?
**Pemetaan jawaban:** makanan yang dipilih "sudah pernah" menjadi `PERNAH_AMAN`. Yang memicu reaksi menjadi `CURIGA`, atau `TERDIAGNOSIS` bila dokter yang menyatakan. Yang tidak dipilih menjadi `BELUM_PERNAH`. Jawaban "Tidak ada" pada pertanyaan ketiga **tidak** membuat kelompok lain dianggap aman.
**Aturan gagal-tertutup:** menu tidak disusun sebelum pertanyaan reaksi dijawab. Tombolnya tetap bisa ditekan dan menjawab "Jawab dulu pertanyaan alergi."
**Alergen baru:** satu rencana memuat paling banyak satu kelompok `BELUM_PERNAH`.
**Turunan alergen:** krustasea mencakup udang, rebon, terasi, dan petis. Resep mewarisi alergen semua bahannya.
**Keluaran:** `alergen_anak`, `bahan_curiga`, `preferensi`.

## F-06 Katalog pangan dan harga warung

**Isi:** 40 bahan, enam pedagang sintetis, penawaran per kemasan dengan tanggal harga dan masa berlaku.
**Alur:** server menyajikan daftar versi lewat `GET /v1/paket`; HP mengunduh jenis yang berubah dan menyimpan salinannya. APK sudah membawa kelima paket sebagai aset.
**Aturan:** server tidak memakai harga kedaluwarsa. Menu cadangan di HP boleh memakainya dengan label "Harga {tanggal}, mungkin sudah berubah", dan menu itu tidak bisa dipesan. Harga yang menyimpang > 3× dari median bahan ditandai untuk diperiksa (ASUMSI).
**Jalur gagal:** semua harga suatu bahan kedaluwarsa berarti bahan itu dianggap tidak ada; bila menu tidak bisa disusun, statusnya `KATALOG_KURANG`.

## F-07 Penyusun menu

**Pemicu:** "Susun menu" dengan izin menu YA atau DAMPING. Bila S-02 dan S-20 terakhir dijawab pada tanggal lain, keduanya ditanyakan ulang lebih dulu.

```mermaid
sequenceDiagram
  participant HP
  participant API
  participant Solver
  HP->>HP: periksa izin menu dan masa berlaku triase
  HP->>API: POST /v1/rencana (kendala, tanpa identitas)
  API->>API: tolak bila menu tidak diizinkan
  API->>API: buang alergen, bahan curiga, bahan terlarang usia, harga basi
  API->>Solver: MILP resep per blok belanja
  Solver-->>API: jumlah resep dan kemasan
  API->>API: jadwalkan harian, lalu verifikator independen
  alt verifikasi lolos
    API-->>HP: rencana dan status kelayakan
  else gagal, 504, atau lewat 7 detik
    HP->>HP: cari di atlas, saring, hitung ulang harga
  end
  HP->>HP: periksaRencana() sebelum tampil
```

Layar S-09 menunjukkan langkah yang benar-benar berjalan: memeriksa alergi, mencocokkan harga, menyusun menu, memeriksa ulang.

| Status kelayakan | Tampilan | Bisa memesan? |
|---|---|---|
| `CUKUP` | Menu dan keranjang | Ya |
| `SEBAGIAN` | Menu, kekurangan disebut | Ya |
| `TIDAK_LAYAK` | Perkiraan anggaran minimum, arahan ke kader | Tidak |
| `KATALOG_KURANG` | Penyebab: alergi, harga basi, atau stok | Tidak |

**Yang bisa dipesan** hanya rencana dari server yang belum kedaluwarsa. Menu cadangan dan rencana lama menampilkan "Perbarui menu dan harga" di tempat tombol pesan.

## F-08 Menu 7 hari dan resep

**Isi:** masakan per hari, takaran rumah tangga, tekstur sesuai usia, daftar belanja per hari belanja, biaya, kekurangan gizi, sumber menu (langsung, tersimpan, atau cadangan) dengan tanggal harga.
**Tindakan:** buka resep, tandai sudah dimasak, "Gatal atau sesak", "Ubah menu", "Pesan bahan", bagikan daftar belanja.
**Gatal atau sesak** (S-23), untuk reaksi ringan maupun berat:
1. Semua bahan pada sajian itu masuk `bahan_curiga`, dan setiap kelompok alergennya menjadi `CURIGA`.
2. Menu yang memuatnya dicabut.
3. HP mengirim kode bahan dan kelompok alergennya ke `POST /v1/bahan-dilarang`; server menggugurkan snapshot dan membatalkan item pesanan terkait. Tanpa sinyal, permintaan ini mengantre.
4. Sesak, bengkak wajah, muntah berulang, atau lemas langsung membuka layar darurat. Ruam atau gatal membuka S-02 dan S-20 lebih dulu, lalu menghasilkan minimal KUNING dan menyarankan petugas.
5. Layar menulis "Catatan ini hanya ada di HP ini. Beri tahu pengasuh lain."

**Hari ini** (S-18): sebelum hari pertama tertulis "Menu mulai besok"; saat menu ditutup tertulis "Menu ditutup. Periksakan anak dulu."

## F-09 Ubah menu dengan agen

**Pemicu:** kolom teks di S-12. Bila S-02 dan S-20 terakhir dijawab pada tanggal lain, keduanya ditanyakan ulang lebih dulu, sama seperti "Susun menu".
**Alur:**
1. Pemberitahuan sekali: teks ini dikirim ke layanan AI, jangan tulis nama anak. Bila menu aktif berasal dari atlas dan ada sinyal, HP meminta `POST /v1/rencana` dulu, karena agen bekerja pada rencana di server.
2. Agen membaca teks dan memanggil alat: `ubah_kendala`, `susun_ulang`, `bandingkan` (maksimal tiga panggilan).
3. Layar menampilkan "Yang saya pahami" sebagai chip yang bisa dihapus, lalu menu lama dan usulan berdampingan: biaya, protein hewani, bahan yang berubah.
4. "Pakai" menjadikan usulan sebagai menu aktif. "Batal" membuang usulan.

**Batas:** tidak ada alat untuk menghapus alergen, menyetujui, atau memesan. Bila teks memuat tanda bahaya, aplikasi membuka S-02.
**Jalur gagal:** 8 detik tanpa jawaban, galat, atau kuota habis: tombol cepat tetap ada. Tombol itu mengirim `perubahan[]` ke endpoint yang sama, tanpa LLM.

## F-10 Gerbang persetujuan

**Prinsip:** yang disetujui adalah salinan beku yang persis tampil. Diagram ini untuk pesanan.

```mermaid
sequenceDiagram
  actor Ibu
  participant HP
  participant API
  participant DB
  HP->>API: POST /v1/snapshot {rencana_id}
  API->>DB: simpan isi_teks, hash, kedaluwarsa
  API-->>HP: snapshot_id, isi_teks, hash
  HP->>HP: hitung SHA-256 dari isi_teks, cocokkan, tampilkan
  Ibu->>HP: Pesan bahan
  HP->>HP: simpan kunci idempotensi
  HP->>API: POST /v1/persetujuan {snapshot_id, hash, SETUJU}
  API->>DB: satu transaksi: cek kunci, penarikan, hash, harga, stok, lalu buat pesanan dan antrean kirim
  alt harga naik, bahan habis, atau harga kedaluwarsa
    API-->>HP: 409 SNAPSHOT_GUGUR dan selisih
  else sah
    API-->>HP: 201 kode pesanan
  end
```

Gerbang rujukan tampil lebih dulu dan berbeda satu hal: HP sendiri yang membuat salinan beku dan hash-nya, lalu mengirim keduanya dalam `POST /v1/persetujuan`. Data anak tidak keluar dari HP sebelum "Kirim" ditekan. Menolak rujukan tidak mengirim apa pun.

**Harga berubah:** "Perbarui harga" memanggil `POST /v1/rencana` lagi, menampilkan menu dengan harga baru, lalu membuat snapshot baru. Membuat snapshot lagi dari rencana lama akan gugur terus.

**Jalur gagal:** tanpa sinyal, gerbang pesanan tidak bisa dibuka; pengasuh memakai daftar belanja. Rujukan boleh disetujui tanpa sinyal, dan dikirim saat aplikasi terbuka dengan sinyal selama triase masih berlaku. Bila sinyal putus sesudah tombol ditekan, HP mengirim ulang dengan kunci yang sama. Server mencari kunci itu **sebelum** memeriksa masa berlaku, jadi percobaan setelah kedaluwarsa tetap mengembalikan pesanan yang sudah terbentuk. Status "Belum terkirim" terlihat sampai ada jawaban.

## F-11 Prapesan warung

**Alur:** satu persetujuan menghasilkan satu pesanan per pedagang per tanggal ambil. Setiap pesanan punya kode pendek untuk ditunjukkan di warung.
**Aturan harga:** harga yang disetujui adalah batas atas. Harga turun ditagih lebih murah. Harga naik mengubah item menjadi `HARGA_NAIK`, dan item itu tidak dibeli.
**Sebagian habis atau naik:** item lain tetap berjalan. "Lanjut tanpa ini" menutup item itu dan menyebut kekurangan gizinya. Memesan pengganti adalah P1.
**Memesan lagi:** selama sesi masih punya pesanan hidup, pesanan baru ditolak dengan `PESANAN_MASIH_BERJALAN`.
**Alergi atau reaksi setelah setuju:** item terkait dibatalkan dan warung diberi tahu. Bila sudah diambil, "Jangan berikan {bahan}" tampil di atas semua tab.

## F-12 Rujukan Puskesmas

**Isi ringkasan:** nama panggilan, jenis kelamin, usia dalam bulan, riwayat berat dan panjang bertanggal, z-score, status KMS, tanda bahaya dan sakit lain yang dijawab, alasan (ID aturan dan kalimatnya), versi aturan.
**Alur:** ringkasan selalu dapat ditunjukkan di layar. Pengiriman lewat gerbang adalah tambahan.
**Status yang tampil:** Belum terkirim, Terkirim, Dibuka petugas, Ditindaklanjuti. Bila belum dibuka dalam dua hari kerja (ASUMSI), aplikasi meminta pengasuh datang langsung.
**Menarik rujukan** memakai kunci idempotensi, bukan ID rujukan, sehingga tetap bisa dilakukan saat jawaban pengiriman belum sampai. Permintaan yang datang terlambat ditolak.
**Gagal terkirim:** "Tunjukkan ringkasan" selalu tersedia, dan rujukan bisa dikirim ulang.
**MERAH:** arahan tampil tanpa menunggu persetujuan apa pun.

## F-13 Halaman mitra

Satu halaman web, `/m/{token}`, yang berubah sesuai peran.

| Peran | Melihat | Bisa menekan |
|---|---|---|
| Pedagang | Kode, bahan, kemasan, harga, jadwal | Sanggup, Habis, Harga naik, Siap, Sudah diambil |
| Kader (P1) | Kode, nama panggilan pengasuh, bahan, uang titipan | Sanggup, Tolak, Sudah diambil, Sudah diserahkan |
| TPG | Kode rujukan; isinya tampil setelah "Buka" ditekan | Buka, Tindak lanjuti, Selesai |

Membuka halaman tidak mengubah status, karena pratinjau tautan di aplikasi pesan juga membukanya. Karena itu data anak tidak pernah tampil sebelum "Buka" ditekan, judul halaman tidak memuat nama, dan halaman tidak disimpan di cache peramban. Tautan petugas mati saat rujukan `SELESAI` atau setelah 7 hari (ASUMSI). Siapa pun yang memegang tautan masih bisa menekan "Buka"; dalam pilot, petugas harus masuk lebih dulu.

## F-14 Titip lewat kader (P1)

Cara ambil dan cara bayar dipilih terpisah. Titip berarti uang diserahkan ke kader sebelum belanja, dan jumlahnya tercatat (ASUMSI). Kader harus menyanggupi; bila menolak atau diam, cara ambil kembali ke cadangan.

## F-15 Webhook dan penerima simulasi

Persetujuan, pesanan, dan antrean kirim ditulis dalam satu transaksi. Pekerja mengirim HTTP bertanda tangan ke penerima simulasi. Skenario penerima: `sanggup`, `habis_ikan`, `harga_naik`, `diam`, `error_500`. Skenario dan jedanya diatur lewat `SIM_SKENARIO` dan `SIM_JEDA_DETIK`; jeda 0 mematikannya. Bawaannya `sanggup` setelah 60 detik (ASUMSI), berlabel "simulasi", supaya juri yang mencoba sendirian tidak menunggu. Di mode DEMO, S-15 juga memuat tautan ke halaman mitra, sehingga juri bisa menjadi pedagang. Di panggung, penjawab otomatis dimatikan.

## F-16 Mode luring

| Kemampuan | Tanpa sinyal |
|---|---|
| Penapisan, hasil, ringkasan rujukan | Penuh |
| Menu | Dari atlas atau menu tersimpan, berlabel tanggal harga |
| Ubah menu | Tombol cepat, dengan pencarian di atlas |
| Pesan bahan | Tidak; daftar belanja bisa dibagikan |
| Kirim rujukan | Bisa disetujui; berstatus "Belum terkirim" sampai ada sinyal |

## F-17 Privasi dan hapus data

Hapus semua data, tarik rujukan atau pesanan, lihat data yang pernah dikirim, dan PIN (P1). Rincian di [13-keamanan-privasi.md](13-keamanan-privasi.md).

## F-18 Paket data berversi dan rilis APK

HP memeriksa daftar versi di `GET /v1/paket` saat ada sinyal, mengunduh jenis yang berubah, mencocokkan SHA-256 atas byte yang diterima, memeriksa skema, lalu mengganti paket lama dalam satu transaksi. Paket yang gagal diperiksa dibuang dan paket lama tetap dipakai. Paket memuat versi harga, katalog, resep, aturan klinis, dan `versi_minimum`. Aplikasi di bawah versi minimum menampilkan tautan unduhan dan menutup menu, tetapi tanda bahaya dan rujukan tetap berjalan.
