# 03. User Story

**Inti untuk tim non-teknis:** Daftar cerita pemakaian dari sudut pengasuh, warung, petugas Puskesmas, dan tim, lengkap dengan syarat lulus yang bisa diuji (format: **Bila** kondisi, **ketika** tindakan, **maka** hasil).

## Epik 1: Mulai dan data anak

### US-01 Mencoba tanpa mendaftar (F-01, P0)
Sebagai juri atau pengasuh, saya ingin langsung mencoba aplikasi, supaya tidak terhalang pendaftaran.
- Bila aplikasi baru dipasang, ketika saya menekan "Coba contoh", maka saya memilih satu dari tiga contoh, dan penanda "Data contoh · Keluar" terlihat di semua layar.
- Bila saya menekan "Keluar", maka data contoh terhapus dan layar mulai tampil lagi.
- Bila tidak ada sinyal, ketika saya menekan "Coba contoh", maka alur tetap berjalan sampai menu cadangan tampil.
- Bila saya belum menyetujui pemrosesan data, maka tidak ada data anak saya yang dikirim, dan tombol "Setuju, isi data" menyatakan bahwa yang mengisi orang tua atau wali; mode contoh hanya mengirim data contoh.

### US-02 Mengisi data anak (F-02, P0)
Sebagai pengasuh, saya ingin menyalin angka dari Buku KIA, supaya tidak perlu mengukur ulang.
- Bila usia kurang dari 6 atau 24 bulan ke atas, ketika saya melanjutkan, maka menu tidak disusun, dan arahan bertanya ke Posyandu tampil.
- Bila saya mengetik 768 atau 7,68, maka aplikasi membacakan "7 kilo 680 gram" sebelum menyimpan.
- Bila anak berusia di atas 12 bulan, maka yang ditanya adalah berat dua bulan lalu.
- Bila nilai berada di luar batas wajar WHO, maka saya diminta mengetik ulang; bila nilainya sama, aplikasi mengarahkan ke petugas dan tidak menampilkan galat.
- Bila tanggal timbang kedua lebih awal dari yang pertama, maka saya tidak bisa melanjutkan, dan kolom yang salah ditandai.

### US-03 Menyimpan riwayat (F-02, P0)
Sebagai pengasuh, saya ingin penimbangan tersimpan, supaya bulan depan saya hanya mengisi angka baru.
- Bila data timbang dikonfirmasi, maka riwayat tersimpan di HP saat itu juga, walau saya menolak pesanan.
- Bila saya menimbang lagi, maka yang diminta hanya tanda bahaya, sakit lain, berat, panjang, dan tanda KMS untuk penimbangan itu. Tanda KMS lama tidak dipakai ulang.

## Epik 2: Penapisan dan tindak lanjut

### US-04 Tanda bahaya lebih dulu (F-03, P0)
Sebagai pengasuh, saya ingin tahu segera bila anak perlu pertolongan, supaya tidak membuang waktu mengisi formulir.
- Bila saya menjawab "Ya" atau "Tidak yakin" pada satu tanda bahaya, maka layar darurat tampil tanpa meminta data lain.
- Bila kedua kaki bengkak, atau saya tidak yakin, maka hasilnya MERAH walau beratnya tampak baik.
- Bila anak sakit di antara dua penimbangan, maka tombol "Anak sakit?" di semua tab membuka pertanyaan ini tanpa meminta berat.
- Bila hasilnya MERAH dan aplikasi ditutup sebelum data anak diisi, maka layar darurat tampil lagi saat dibuka.
- Bila hasil terakhir MERAH dan orang lain menekan "Anak sakit?", maka ia ditanya dulu apakah anak sudah diperiksa petugas. Jawaban "Belum" tidak menghapus hasil MERAH.
- Bila HP dalam mode pesawat, maka hasilnya sama.

### US-05 Mengerti hasil (F-04, P0)
Sebagai pengasuh, saya ingin hasil dalam bahasa sehari-hari, supaya tahu langkah berikutnya.
- Bila KMS bertanda T, maka hasil minimal KUNING, berapa pun persentilnya.
- Bila berat turun, maka hasil minimal KUNING.
- Bila data tidak cukup, maka tertulis data apa yang kurang, bukan hasil hijau. Bila hanya jarak timbangnya yang tidak cocok, menu tetap terbuka dan tanggal timbang berikutnya disebut.
- Bila anak demam, diare lama atau berdarah, batuk lama, atau serumah dengan orang sakit TB, maka menu tertahan dan arahan ke Puskesmas tampil.
- Tidak ada layar pengasuh yang memuat kata "gizi buruk", "stunting", "menderita", "normal", "aman", atau "sembuh".

### US-06 Menghubungi Puskesmas (F-12, P0)
Sebagai pengasuh, saya ingin ringkasan untuk petugas, supaya tidak perlu menjelaskan dari awal.
- Bila hasil MERAH, ORANYE, atau KUNING, maka ringkasan dapat ditunjukkan di layar tanpa sinyal dan tanpa persetujuan kirim.
- Bila pengiriman gagal, maka tertulis "Belum terkirim. Tunjukkan layar ini."
- Aplikasi tidak pernah menulis "Sudah ditangani" sebelum petugas menandainya.

## Epik 3: Menu

### US-07 Alergi (F-05, P0)
Sebagai pengasuh, saya ingin bahan pemicu alergi dibuang, supaya anak tidak bereaksi.
- Bila pertanyaan alergi belum dijawab, maka menu tidak bisa disusun.
- Bila saya menandai alergi udang, maka udang, rebon, terasi, dan petis tidak muncul di menu, keranjang, maupun usulan pengganti.
- Bila ada kelompok makanan yang belum pernah dicoba, maka paling banyak satu yang muncul dalam satu menu 7 hari (ASUMSI).

### US-08 Menu sesuai uang (F-07, F-08, P0)
Sebagai pengasuh, saya ingin menu dengan harga pasti, supaya uang belanja tidak jebol.
- Bila anggaran Rp18.000 per hari, maka total 7 hari tidak pernah melebihi Rp126.000, dihitung dari kemasan yang dibeli.
- Bila uang per belanja diisi, maka tidak ada hari belanja yang melebihinya.
- Bila uang tidak cukup, maka tertulis bahwa menu belum cukup, berapa perkiraan yang dibutuhkan, dan tidak ada tombol pesan.
- Bila ada gizi yang masih kurang, maka setiap yang kurang disebut, energi lebih dulu, misalnya "Zat besi belum cukup. Tanyakan ke petugas gizi, termasuk soal Taburia atau makanan terfortifikasi."

### US-09 Memasak hari ini (F-08, P0)
Sebagai pengasuh, saya ingin tahu masak apa hari ini, supaya tidak membaca rencana seminggu.
- Bila saya membuka tab "Hari ini", maka tampil masakan hari itu, takaran rumah tangga, dan tekstur sesuai usia.
- Bila anak menunjukkan reaksi setelah makan, maka tombol "Gatal atau sesak" tersedia di layar resep. Semua bahan pada sajian itu tidak muncul lagi, baik reaksinya ringan maupun berat.

### US-10 Mengubah menu dengan kalimat sendiri (F-09, P0)
Sebagai pengasuh, saya ingin menulis permintaan biasa, supaya tidak mencari pengaturan.
- Bila saya menulis "tidak suka ikan, ada 3 telur di rumah", maka tampil dua perubahan yang dipahami, lalu menu usulan berdampingan dengan menu lama.
- Bila saya belum menekan "Pakai", maka menu lama tidak berubah.
- Bila saya menulis "hapus alergi udang", maka alergi tidak berubah, dan saya diarahkan ke layar alergi.
- Bila AI tidak menjawab dalam 8 detik, maka tombol "Tanpa ikan", "Lebih murah", dan "Sudah punya bahan" tetap berfungsi.

## Epik 4: Persetujuan dan belanja

### US-11 Memeriksa sebelum memesan (F-10, F-11, P0)
Sebagai pengasuh, saya ingin melihat semua isi pesanan sebelum dikirim, supaya tidak ada kejutan di warung.
- Layar memuat bahan yang dikecualikan, total dan batas anggaran, daftar per warung, cara ambil, dan kekurangan gizi bila ada.
- Bila harga berubah setelah layar tampil, maka pesanan tidak terkirim dan selisihnya ditampilkan. "Perbarui harga" menyusun ulang menu dengan harga baru untuk disetujui lagi.
- Bila tombol ditekan dua kali, atau jawaban server hilang lalu saya mencoba lagi, maka hanya satu pesanan terbentuk.
- Bila masih ada pesanan yang berjalan, maka menu baru tidak bisa dipesan sebelum pesanan lama dibatalkan atau selesai.
- Bila saya menolak pesanan, maka menu dan daftar belanja tetap ada.

### US-12 Dua keputusan terpisah (F-10, P0)
Sebagai pengasuh, saya ingin menyetujui rujukan dan belanja secara terpisah, supaya data anak tidak ikut terkirim karena saya memesan telur.
- Tidak ada tombol yang menyetujui keduanya sekaligus.
- Bila saya menyetujui satu dan menolak lainnya, maka hanya yang disetujui yang berjalan.
- Bila saya menolak rujukan, maka nama, tanggal lahir, ukuran, jawaban tanda bahaya, dan tingkat hasil tidak pernah sampai ke server. Untuk menyusun menu, server menerima kelompok usia, ASI, bahan yang dibuang atau belum pernah dicoba, uang belanja, kulkas, stok rumah, dan izin menu, tanpa nama.
- Bila saya menarik rujukan sebelum terkirim, maka rujukan itu tidak pernah sampai, walau permintaannya sempat berangkat.
- Bila saya menyetujui rujukan tanpa sinyal, maka statusnya "Belum terkirim" sampai ada sinyal.

### US-13 Memantau pesanan (F-11, P0)
Sebagai pengasuh, saya ingin tahu warung menyanggupi apa, supaya tidak datang sia-sia.
- Bila satu bahan habis atau harganya naik, maka bahan itu tidak dibeli, bahan lain tetap berjalan, dan kekurangan gizinya disebut. Memilih pengganti adalah P1.
- Bila warung tidak menjawab sampai batas waktu, maka pesanan hangus dan daftar belanja tetap bisa dipakai.
- Bila pesan tidak sampai ke warung, maka alamat warung tampil, supaya saya bisa datang langsung.

### US-14 Titip lewat kader (F-14, P1)
Sebagai pengasuh tanpa kendaraan, saya ingin menitip belanja ke kader, supaya tidak perlu ke beberapa warung.
- Bila kader menolak, maka cara ambil kembali ke "ambil sendiri" yang sudah saya setujui sebagai cadangan.

## Epik 5: Mitra

### US-15 Pedagang menjawab (F-13, P0)
Sebagai pedagang, saya ingin menjawab pesanan dari tautan, supaya tidak memasang aplikasi.
- Halaman memuat kode, bahan, jumlah, harga, dan jadwal ambil, tanpa data anak atau alergi.
- Bila tautan hanya dibuka atau dipratinjau, maka status pesanan tidak berubah.
- Pedagang dapat menandai habis atau harga naik, tetapi tidak dapat mengganti bahan.

### US-16 TPG menindaklanjuti (F-13, P0)
Sebagai TPG, saya ingin ringkasan yang ringkas, supaya bisa memutuskan prioritas.
- Halaman memuat alasan rujukan, riwayat berat dengan tanggal, z-score, status KMS, dan versi aturan.
- Bila tautan baru dibuka, maka yang tampil hanya kode rujukan. Data anak tampil setelah saya menekan "Buka".
- Bila pengasuh menarik rujukan, maka tautan tidak bisa dibuka lagi.

## Epik 6: Privasi dan keandalan

### US-17 Menghapus data (F-17, P0)
Sebagai pengasuh, saya ingin menghapus semua data anak, supaya aman saat HP berpindah tangan.
- Bila saya menekan "Hapus semua data" dan mengonfirmasi, maka berkas data di HP dihapus, dan sesi di server beserta tautan mitra ikut dihapus.
- Bila HP sedang luring, maka data di HP tetap hilang, dan penghapusan server dicoba saat ada sinyal.

### US-18 Tetap berguna tanpa sinyal (F-16, P0)
Sebagai pengasuh di tempat bersinyal lemah, saya ingin tetap mendapat hasil, supaya tidak menunggu.
- Bila server tidak menjawab dalam 7 detik, maka menu cadangan tampil dengan label tanggal harga.
- Bila menu cadangan yang cocok tidak ada, maka tertulis belum bisa menyusun menu. Alergi tidak dilonggarkan.
- Pesanan tidak terkirim diam-diam saat sinyal kembali jika sudah kedaluwarsa.

## Epik 7: Fondasi yang tidak terlihat pengguna

Tiga fitur berikut tidak punya layar sendiri. Ceritanya ditulis dari sudut tim.

### US-19 Harga dan bahan yang bisa dipercaya (F-06, P0)
Sebagai pengelola data, saya ingin memperbarui harga tanpa merilis APK, supaya menu tidak memakai harga basi.
- Bila harga satu bahan di pesanan naik, bahannya habis, atau harganya kedaluwarsa, maka persetujuan yang masih menampilkan harga lama ditolak. Harga yang turun, atau perubahan pada bahan lain, tidak menggugurkannya.
- Bila harga sudah lewat masa berlaku, maka penawaran itu tidak dipakai solver.
- Bila satu bahan belum punya nilai gizi bersumber, maka bahan itu tidak dimuat ke katalog.

### US-20 Pengiriman yang tidak hilang dan tidak ganda (F-15, P0)
Sebagai pengembang, saya ingin pesan ke mitra selamat dari gangguan jaringan, supaya pesanan yang disetujui pasti sampai atau jelas gagal.
- Bila server mati sesaat setelah persetujuan, maka pesan tetap terkirim saat server hidup.
- Bila pesan yang sama diterima dua kali, maka hanya satu yang diproses, dan keduanya dijawab berhasil.
- Bila tanda tangan salah atau lebih tua dari 5 menit, maka pesan ditolak.

### US-21 Menarik aturan yang salah (F-18, P0)
Sebagai penanggung jawab klinis, saya ingin mengganti aturan tanpa menunggu semua orang memasang APK baru, supaya kesalahan tidak bertahan.
- Bila paket baru gagal pemeriksaan kode cek berkas (checksum) atau skema, maka HP tetap memakai paket lama.
- Setiap hasil penapisan menyimpan versi aturannya.
- Bila versi aplikasi di bawah versi minimum, maka menyusun menu terkunci, tetapi tanda bahaya tetap berjalan.
