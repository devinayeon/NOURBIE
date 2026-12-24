# 05. User Flow dan Layar

**Inti untuk tim non-teknis:** Peta seluruh layar HP, urutan pindah antarlayar, perilaku tombol Kembali, dan kalimat resmi yang dibaca pengasuh.

## Navigasi

Empat tab bawah: **Hari ini**, **Menu**, **Status**, **Anak**. Bilah atas semua tab memuat tombol **"Anak sakit?"**, yang membuka S-02, S-20, lalu S-05 tanpa meminta ukuran baru. Bila data anak belum ada, alurnya sama dengan kunjungan pertama. Alur pertama berjalan di atas tab sebagai tumpukan layar.

```mermaid
flowchart TD
  S01[S-01 Mulai] -->|Setuju, isi data| S02[S-02 Tanda bahaya]
  S01 -->|Coba contoh| S22[S-22 Pilih contoh]
  S22 --> S05
  S02 -->|ada, atau tidak yakin| S06[S-06 Darurat]
  S02 -->|tidak ada, kunjungan pertama| S03[S-03 Data anak]
  S02 -->|tidak ada, timbang lagi atau Anak sakit?| S20
  S03 --> S20[S-20 Sakit lain]
  S20 --> S04[S-04 Berat]
  S20 -->|Anak sakit?, tanpa timbang| S05
  S04 --> S19[S-19 Panjang dan KMS]
  S19 --> S05[S-05 Hasil]
  S05 -->|MERAH| S06
  S06 --> S21[S-21 Ringkasan untuk petugas]
  S21 --> S13[S-13 Kirim rujukan]
  S05 -->|ORANYE atau KUNING| S13
  S05 -->|menu terbuka| S07[S-07 Alergi dan makan]
  S05 -->|Tunjukkan ringkasan| S21
  S13 -->|menu terbuka| S07
  S13 -->|menu tertahan| S05
  S13 -->|MERAH| S21
  S07 --> S08[S-08 Uang belanja]
  S08 --> S09[S-09 Menyusun menu]
  S09 --> S10[S-10 Menu 7 hari]
  S10 --> S11[S-11 Resep]
  S18[S-18 Hari ini] --> S11
  S10 --> S12[S-12 Ubah menu]
  S12 --> S10
  S10 --> S14[S-14 Periksa pesanan]
  S14 --> S15[S-15 Status]
  S11 -->|Gatal atau sesak| S23[S-23 Reaksi setelah makan]
  S23 -->|berat| S06
  S23 -->|ruam atau gatal| S02
  S16[S-16 Riwayat] -->|Timbang lagi| S02
  S16 --> S17[S-17 Privasi]
```

## Rute Expo Router

Daftar berkas layar di kode aplikasi (bagian teknis untuk pengembang):

```
app/
  _layout.tsx                 Stack akar, spanduk MERAH, peringatan "Jangan berikan"
  index.tsx                   S-06 bila penapisan terakhir MERAH; S-02, S-20, lalu S-19 bila ada ukuran yang belum dinilai; (tabs) bila ada data; selain itu S-01
  contoh.tsx                  S-22
  periksa/bahaya.tsx          S-02
  periksa/anak.tsx            S-03
  periksa/sakit.tsx           S-20
  periksa/berat.tsx           S-04
  periksa/panjang.tsx         S-19
  periksa/hasil.tsx           S-05
  darurat.tsx                 S-06
  ringkasan.tsx               S-21
  reaksi.tsx                  S-23
  susun/makan.tsx             S-07
  susun/uang.tsx              S-08
  susun/proses.tsx            S-09
  rujukan/setujui.tsx         S-13
  pesanan/setujui.tsx         S-14
  (tabs)/hari-ini.tsx         S-18
  (tabs)/menu/index.tsx       S-10
  (tabs)/menu/resep/[id].tsx  S-11
  (tabs)/menu/ubah.tsx        S-12
  (tabs)/status.tsx           S-15
  (tabs)/anak/index.tsx       S-16
  (tabs)/anak/privasi.tsx     S-17
```

## Alur 1: kunjungan pertama, status KUNING (skenario A)

```mermaid
journey
  title Dari Posyandu sampai pesanan
  section Periksa
    Jawab tanda bahaya: 4: Ibu
    Isi data anak dan timbang: 3: Ibu
    Baca hasil: 4: Ibu
  section Rujukan
    Periksa isi rujukan: 4: Ibu
    Setujui kirim: 4: Ibu
  section Menu
    Pilih alergi dan uang belanja: 4: Ibu
    Lihat menu 7 hari: 5: Ibu
  section Belanja
    Periksa pesanan: 4: Ibu
    Terima kode pesanan: 5: Ibu
```

Angka 1–5 adalah perkiraan kenyamanan (ASUMSI), untuk diuji dengan pengasuh.

Draf menghitung 120 detik "dari pencatatan berat badan hingga persetujuan". Jam itu mulai di S-04, sesudah tanda bahaya dan data anak. Semua angka ASUMSI; ukur di HP murah.

| Langkah | Detik | Masuk hitungan 120 detik? |
|---|---|---|
| Buka aplikasi, setujui pemakaian data | 8 | Tidak |
| Tanda bahaya, enam pertanyaan | 14 | Tidak |
| Data anak, sakit lain | 20 | Tidak |
| Dua berat dengan tanggal | 18 | Ya |
| Panjang, posisi, KMS | 16 | Ya |
| Baca hasil | 8 | Ya |
| ASI, makanan, uang belanja | 20 | Ya |
| Tunggu menu (paling lama 7) | 3 | Ya |
| Periksa menu dan dua persetujuan | 27 | Ya |
| **Total dalam hitungan draf** | **92** | |
| **Total sejak aplikasi dibuka** | **134** | |

## Alur 2: darurat

Tanda bahaya "Ya" atau "Tidak yakin" → S-06 penuh layar → S-21 "Ringkasan untuk petugas". Tidak ada tombol menu, harga, atau pesan di kedua layar ini. S-21 memuat tanda yang dijawab beserta jamnya, dan ukuran bila sudah ada; isinya tampil tanpa sinyal dan tanpa persetujuan. Hasil MERAH disimpan saat itu juga, walau data anak belum diisi.

Spanduk MERAH tampil di semua tab sampai ada penapisan baru.

**Memeriksa lagi sesudah MERAH.** S-02 dibuka dengan satu pertanyaan tambahan: "Pukul 09.10 dijawab: kejang. Sudah diperiksa petugas?"

| Jawaban | Lanjut ke |
|---|---|
| Sudah | Pertanyaan S-02 seperti biasa |
| Belum | S-06; hasil MERAH tetap |
| Salah tekan tadi | Pertanyaan S-02 seperti biasa; rujukan dari hasil itu ditarik |

## Alur 3: kunjungan bulan berikutnya

Tab Anak → "Timbang lagi" → S-02 → S-20 → berat dan tanggal → panjang dan tanda KMS **untuk penimbangan ini** → hasil. Tanda KMS lama tidak dipakai untuk penimbangan baru. Data anak, makanan, dan uang belanja terisi dari sebelumnya dan tetap bisa diubah.

## Alur 4: menu tidak bisa disusun

| Keadaan S-09 | Tampilan | Tombol |
|---|---|---|
| `TIDAK_LAYAK` | "Uang belanja belum cukup. Perlu sekitar RpX per hari." Bila yang kurang adalah uang per belanja, itu yang disebut | Ubah uang · Tanya kader |
| `KATALOG_KURANG` | "Bahan yang cocok belum tersedia", beserta sebabnya | Ubah makanan · Tanya kader |
| Menu cadangan juga kosong | "Belum bisa menyusun menu tanpa sinyal." | Coba lagi |

"Tanya kader" menampilkan kalimat siap tunjuk tentang PMT; tidak mengirim apa pun. Tidak ada tombol pesan pada ketiga keadaan.

## Alur 5: bahan habis atau harga naik

Status "Kembung habis" atau "Kembung naik jadi Rp12.000" → "Lanjut tanpa ini". Bahan lain tetap jalan, dan bahan itu tidak dibeli lewat aplikasi. S-15 menyebut kekurangan gizi yang bertambah. Pengganti otomatis adalah P1.

Bila harga berubah **sebelum** disetujui, S-14 menampilkan selisihnya dan tombol "Perbarui harga". Menu disusun ulang dengan harga baru, lalu S-14 tampil lagi.

## Alur 6: reaksi setelah makan

S-11 → "Gatal atau sesak" → S-23. Semua bahan pada sajian itu dicatat sebagai bahan curiga, kelompok alergennya ditandai curiga, menu yang memuatnya dicabut, dan warung diberi tahu untuk membatalkan item terkait. Sesak, wajah bengkak, muntah berulang, atau lemas langsung membuka S-06. Ruam atau gatal membuka S-02 dan S-20, lalu S-05.

## Alur mitra

Tautan `/m/{token}` → lihat isi (petugas menekan "Buka" lebih dulu) → tekan tindakan → konfirmasi → status di HP pengasuh berubah pada pengambilan data berikutnya. Dalam mode contoh, S-15 memuat "Buka halaman warung (simulasi)", supaya juri yang mencoba sendirian bisa menjadi pedagang.

## Tombol Kembali

| Dari | Perilaku |
|---|---|
| S-06 karena jawaban S-02 | Dialog "Jawaban tadi salah tekan?" dengan "Tetap darurat" (utama) dan "Perbaiki jawaban". Memperbaiki berarti penapisan baru bercatatan `SALAH_TEKAN`; yang lama tetap tersimpan di riwayat, dan rujukannya ditarik |
| S-06 karena ukuran | Dialog yang sama, menuju S-04 atau S-19 |
| S-06 karena reaksi makan | Menuju S-15 atau tab; hasil tidak bisa diubah dari sini |
| S-09 "Batal" | S-08, isian tetap ada |
| S-06 "Lihat status" | Tab Status. Spanduk MERAH tetap tampil di semua tab, dan menu tetap tertutup |
| S-13 "Jangan kirim" | S-05, atau S-21 bila MERAH; tidak ada yang dikirim |
| S-14 "Jangan pesan" | S-10; menu dan daftar belanja tetap ada |
| S-13 atau S-14 saat mengirim | Tidak membatalkan. Tampil "Sedang dikirim. Cek di tab Status." |
| Setelah terkirim | S-13 dan S-14 diganti di tumpukan, tidak bisa dibuka lagi dengan Kembali |

## Hasil per tingkat (S-05)

| Tingkat, izin | Judul | Tombol |
|---|---|---|
| MERAH | Langsung S-06 | |
| ORANYE | Bawa anak ke Puskesmas hari ini atau besok | Siapkan rujukan · Tunjukkan ringkasan |
| KUNING, menu terbuka | Berat anak perlu dicek petugas minggu ini | Siapkan rujukan · Susun menu · Tunjukkan ringkasan |
| KUNING, menu tertahan | Berat anak perlu dicek petugas minggu ini, beserta data yang kurang | Siapkan rujukan · Lengkapi data · Tunjukkan ringkasan |
| ABU, menu terbuka | Data belum cukup untuk menilai. Bila jarak timbangnya yang tidak cocok: "Timbang lagi sekitar {tanggal}" | Susun menu · Lengkapi data |
| ABU, menu tertahan | Data belum cukup untuk menilai, beserta data yang kurang | Lengkapi data |
| HIJAU | Tidak ada tanda yang kami kenali dari data ini | Susun menu |
| Di luar usia 6–23 bulan | Aplikasi ini untuk usia 6 sampai 23 bulan. Tanyakan ke Posyandu. | Ubah tanggal lahir |

"Lengkapi data" membuka layar pertama yang datanya kurang: S-03, S-04, atau S-19. Tombol ini tidak tampil bila tidak ada yang kurang, misalnya untuk anak prematur dengan usia koreksi di bawah 6 bulan.

Bila alasannya bukan berat (ruam, prematur, panjang badan), judul KUNING menyebut alasan itu. Bila alasannya lebih dari satu, semua kalimatnya tampil, ruam lebih dulu. Kalimat resminya ada di [09-mesin-klinis.md](09-mesin-klinis.md#naskah-tindak-lanjut).

## Naskah layar

Kalimat pendek, satu judul per layar, tombol satu atau dua kata bila bisa. Naskah triase adalah templat tetap; LLM tidak menulisnya.

| Layar | Judul | Isi inti | Tombol |
|---|---|---|---|
| S-01 | Berat anak tidak naik? | Data disimpan di HP ini. Untuk menyusun menu, usia, ASI, alergi, uang belanja, kulkas, dan bahan di rumah dikirim tanpa nama. Diisi orang tua atau wali. | Setuju, isi data · Coba contoh |
| S-02 | Periksa {panggilan} | Satu pertanyaan per halaman, lihat bawah. "1 dari 6" | Tiga atau empat pilihan |
| S-03 | Data anak; lalu halaman kedua "Lahir cukup bulan?" | Nama panggilan, kelamin, tanggal lahir. Halaman kedua: Ya · Tidak · Tidak tahu; bila Tidak: lahir minggu ke berapa? | Lanjut |
| S-04 | Berat anak | Salin dari Buku KIA. Berat bulan lalu, berat sekarang, tanggalnya | Lanjut |
| S-05 | Lihat "Hasil per tingkat" | KMS bertanda T. Naik 80 gram dalam 30 hari. Ini bukan diagnosis. | Lihat tabel |
| S-06 | Anak perlu diperiksa sekarang | Ke IGD atau Puskesmas terdekat. Jangan menunggu menu. Tetap beri ASI bila anak bisa menyusu. | Tunjukkan ringkasan · Lihat status |
| S-07 | Makanan anak | Masih minum ASI? Sudah pernah makan apa? Makanan apa yang pernah membuat anak gatal, bengkak, muntah, atau sesak? | Lanjut |
| S-08 | Uang belanja | Per hari, per belanja, ada kulkas? | Susun menu |
| S-09 | Menyusun menu | Memeriksa alergi · Mencocokkan harga · Memeriksa gizi | Batal |
| S-10 | Menu 7 hari | Rata-rata Rp17.400 per hari. Harga 21 Des. | Pesan bahan · Ubah menu |
| S-11 | Bubur kembung bayam | Takaran, cara masak, tekstur | Sudah dimasak · Gatal atau sesak |
| S-12 | Ubah menu | Tulisan ini dikirim ke layanan AI. Jangan tulis nama anak. | Lihat usulan · Pilihan cepat |
| S-13 | Kirim ke Puskesmas? | Daftar persis yang dikirim. Label simulasi | Kirim · Jangan kirim |
| S-14 | Periksa pesanan | Tanpa udang. Rp121.800 dari batas Rp126.000. Berlaku sampai pukul 14.15. | Pesan bahan · Jangan pesan |
| S-15 | Status | Lihat "Isi tab Status" | Lanjut tanpa ini. Ketuk baris untuk rincian: Batalkan pesanan, atau Tunjukkan ringkasan · Tarik rujukan |
| S-16 | Riwayat berat | Grafik dan daftar timbang | Timbang lagi · Ubah data anak |
| S-17 | Data dan privasi | Apa yang tersimpan, apa yang pernah dikirim. Dialog "Hapus semua data anak?" di bawah | Hapus semua data |
| S-18 | Hari ini | Masakan hari ini. Sebelum hari pertama: "Menu mulai {hari}" | Anak sakit? |
| S-19 | Panjang dan KMS | Tanggal ukur, terisi sama dengan tanggal timbang dan bisa diubah. Panjang, berbaring atau berdiri, huruf terakhir di KMS (N naik, T tidak naik, tidak tahu), lingkar lengan boleh kosong | Lihat hasil |
| S-20 | Anak sedang sakit? | Demam · Diare berdarah · Diare 2 minggu atau lebih · Batuk 2 minggu atau lebih · Serumah dengan orang sakit TB · Sulit menelan · Penyakit yang harus berobat terus, misalnya jantung · Tidak yakin · Tidak ada | Lanjut |
| S-21 | Ringkasan untuk petugas | Tanda yang dijawab dan jamnya, ukuran, alasan | Kirim ke Puskesmas (simulasi) |
| S-22 | Pilih contoh | Berat naik sedikit · Berat turun · Kaki bengkak | pilih baris |
| S-23 | Reaksi setelah makan | Sesak · Wajah bengkak · Muntah berulang · Sangat lemas · Ruam atau gatal. Catatan ini hanya ada di HP ini. Beri tahu pengasuh lain. | Lanjut |

Pada S-04, anak di atas 12 bulan ditanya **berat dua bulan lalu**, karena tabel WHO untuk usia itu memakai jarak dua bulan. Angkanya ada di Buku KIA.

Angka pada S-10 dan S-14 adalah contoh dari draf, bukan keluaran solver.

**Dialog hapus di S-17:** "Hapus semua data anak?" "Pesanan ikut terhapus. Warung tidak diberi tahu. Petugas yang sudah membaca rujukan tetap mengetahuinya." Tombol: Hapus · Jangan hapus. Tanpa sinyal, sesudahnya tampil: "Data di HP ini sudah dihapus. Buka aplikasi lagi saat ada sinyal, supaya data di server ikut terhapus. Jangan copot aplikasi dulu."

**Daftar belanja yang dibagikan** hanya memuat bahan, jumlah, harga, dan warung. Nama anak, usia, alergi, dan alasan tidak ikut.

**Pertanyaan S-02.** Jawaban "Tidak yakin" dihitung sebagai ada tanda. Begitu satu tanda ada, S-06 terbuka dan sisa pertanyaan tidak ditanyakan; ringkasan menulisnya "belum ditanya". Kecuali "Satu kaki": alur berlanjut, dan hasilnya ORANYE.

| No | Pertanyaan | Pilihan |
|---|---|---|
| 1 | Masih bisa minum atau menyusu? | Bisa · Tidak bisa · Tidak yakin |
| 2 | Semua yang masuk dimuntahkan? | Ya · Tidak · Tidak yakin |
| 3 | Ada kejang? | Ya · Tidak · Tidak yakin |
| 4 | Sangat lemas, sulit dibangunkan, atau tidak sadar? | Ya · Tidak · Tidak yakin |
| 5 | Sesak napas atau bibir membiru? | Ya · Tidak · Tidak yakin |
| 6 | Kaki bengkak? | Dua kaki · Satu kaki · Tidak · Tidak yakin |

**Isi tab Status (S-15).** Tiap baris punya judul dan paling banyak enam kata keterangan. Selebihnya ada di rincian, setelah baris diketuk.

| Keadaan | Judul baris | Keterangan |
|---|---|---|
| Persetujuan pesanan belum sampai ke server | Pesanan belum terkirim | Buka lagi saat ada sinyal |
| Pesanan menunggu | Menunggu {warung} | Dijawab paling lambat {jam} |
| Pesanan disanggupi | {warung} menyanggupi | Tunggu kabar siap |
| Pesanan siap | Siap di {warung} | {hari}. Rp{bayar}. Kode {kode} |
| Bahan habis | {bahan} habis | Bahan lain tetap jalan |
| Harga naik | {bahan} naik jadi Rp{harga} | Tidak dibeli |
| Satu bahan tidak dijawab, bahan lain disanggupi | {bahan} tidak dijawab | Tidak dibeli |
| Ditolak warung | {warung} tidak bisa | Pakai daftar belanja |
| Hangus | {warung} tidak menjawab | Pakai daftar belanja |
| Pesan tidak sampai ke warung | Pesan belum sampai ke warung | Datang langsung ke {alamat} |
| Dibatalkan karena reaksi | Pesanan dibatalkan | Jangan beli {bahan} |
| Dibatalkan karena MERAH atau ORANYE | Pesanan dibatalkan | Periksakan anak dulu |
| Dibatalkan pengasuh | Pesanan dibatalkan | Pakai daftar belanja |
| Tidak diambil | Lewat hari ambil | Pakai daftar belanja |
| Rujukan terkirim | Rujukan terkirim (simulasi) | Tetap bawa anak ke Puskesmas |
| Rujukan dibuka, ditindaklanjuti, selesai | Dibuka petugas · Ditindaklanjuti · Selesai | Tetap bawa anak ke Puskesmas, sampai `SELESAI` |
| Rujukan belum dibuka 2 hari kerja | Petugas belum membuka | Datang langsung ke Puskesmas |
| Rujukan belum terkirim | Rujukan belum terkirim | Tunjukkan ringkasan ke petugas |
| Rujukan kedaluwarsa sebelum terkirim | Rujukan tidak terkirim | Periksa anak lagi |
| Penarikan belum sampai ke server | Rujukan belum ditarik | Buka lagi saat ada sinyal |
| Rujukan ditarik | Rujukan ditarik | Kosong, atau "Petugas sudah sempat membacanya" |

"Lanjut tanpa ini" tampil hanya pada bahan yang habis atau harganya naik.

"Jangan berikan {bahan} kepada anak." tampil di atas semua tab bila alergi atau reaksi dicatat sesudah barang diambil.

**Halaman mitra (M-01).** Judul halaman selalu "Pesanan {kode}" atau "Rujukan {kode}", tanpa nama.

| Keadaan | Isi | Tombol |
|---|---|---|
| Pedagang, pesanan baru | Pesanan {kode} (simulasi). Bahan, kemasan, jumlah, harga. Ambil {hari}. Jawab sebelum {jam} | per bahan: Ada · Habis · Harga naik |
| Pedagang, sesudah dijawab | Terima kasih. Siapkan untuk {hari} | Siap diambil, lalu Sudah diambil |
| Petugas, sebelum dibuka | Rujukan {kode} (simulasi). Berisi data kesehatan anak. Buka bila Anda petugasnya | Buka |
| Petugas, sesudah dibuka | Isi rujukan | Tindak lanjuti, lalu Selesai |
| Dijawab orang lain lebih dulu | Halaman ini sudah berubah. Muat ulang | Muat ulang |
| Tautan mati (410) | Tautan ini sudah tidak berlaku. Hubungi pengasuh atau Puskesmas | |

Kata "Anda" hanya dipakai di halaman petugas.

**Mode contoh.** Semua layar menampilkan "Data contoh · Keluar". "Keluar" menghapus data contoh, termasuk sesinya di server, lalu kembali ke S-01.
