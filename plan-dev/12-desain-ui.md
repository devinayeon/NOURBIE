# 12. Desain UI

## Arah

Pengguna membaca layar ini sambil cemas, sering di HP murah, kadang di bawah sinar matahari. Tampilan harus tenang, terang, dan langsung. Status anak dan uang adalah dua hal terbesar di layar.

**Titik awal komponen:** sistem [Paddock](https://better-design.com/design-systems/paddock) dari katalog Better Design, dengan warna, huruf, dan radius yang disesuaikan.

| Pilihan | Untung | Rugi | Cocok? |
|---|---|---|---|
| **Paddock** (dipilih) | Tenang, warna per status sudah menjadi bagian sistem, angka sejajar | Terasa klinis | Ya, karena status kesehatan adalah isi utama |
| Mallow | Ramah, angka uang jelas | Ungu dan bayangan lembut melemahkan peringatan | Sebagian |
| Cream editorial | Hangat | Huruf serif dan aksen terakota bertabrakan dengan warna peringatan | Tidak |

Kesan klinis dilunakkan lewat foto masakan asli pada menu dan bahasa sehari-hari. Arah ini usulan; tim boleh mengganti sebelum tugas 1.10, karena sesudah itu komponen dasarnya sudah dibuat.

## Token warna

Mode terang saja untuk MVP. Rasio kontras dihitung dengan rumus WCAG.

| Token | Nilai | Dipakai untuk | Kontras |
|---|---|---|---|
| `latar` | `#F7FAFA` | Dasar layar | |
| `kartu` | `#FFFFFF` | Kartu, lembar | |
| `teks` | `#14262B` | Teks utama | 14,9 di latar |
| `teksRedup` | `#4A5F66` | Keterangan | 6,4 di latar |
| `utama` | `#0F6B6B` | Tombol utama, tab aktif | 6,3 dengan teks putih |
| `garis` | `#6F8289` | Tepi kolom isian | 4,0 di kartu |
| `merah` / `merahLatar` | `#8C1D18` / `#FCE8E6` | MERAH | 7,7 |
| `merahTombol` | `#B3261E` | Tombol di layar darurat | 6,5 dengan teks putih |
| `kuning` / `kuningLatar` | `#6B4100` / `#FFF1D6` | KUNING, ORANYE | 7,9 |
| `biru` / `biruLatar` | `#174A85` / `#E6F0FB` | Info, menunggu | 7,7 |
| `hijau` / `hijauLatar` | `#17562F` / `#E5F4EA` | Selesai, disanggupi | 7,7 |
| `netral` / `netralLatar` | `#3D5057` / `#ECF1F2` | ABU, tidak aktif | 7,4 |

ORANYE dan KUNING berbagi warna, tetapi berbeda ikon dan kalimat. Warna tidak pernah menjadi satu-satunya pembeda.

## Huruf, jarak, bentuk

| Hal | Nilai |
|---|---|
| Huruf | Figtree, angka tabular untuk uang dan berat |
| Judul layar | 24/32, tebal |
| Angka utama (berat, total) | 32/40, tebal |
| Isi | 16/24 |
| Keterangan | 14/20; tidak ada teks lebih kecil |
| Jarak | 4, 8, 12, 16, 24, 32 |
| Radius | 8 untuk kontrol, 12 untuk kartu |
| Target sentuh | minimal 48 × 48 dp, jarak antartarget 8 dp |
| Tombol utama | tinggi minimal 52 dp, lebar penuh, di bawah layar |

Tidak ada kotak teks bertinggi tetap. Semua layar harus tetap terbaca pada ukuran huruf sistem 200%.

## Komponen

| Komponen | Dipakai di | Keadaan |
|---|---|---|
| `SpandukTriase` | S-05, semua tab bila MERAH | 5 tingkat, ditambah di luar usia |
| `TombolAnakSakit` | bilah atas semua tab | biasa |
| `PertanyaanPilihan` | S-02 | belum dijawab, 3 atau 4 pilihan |
| `DaftarCentang` | S-07, S-20, S-23 | "Tidak ada" mengosongkan pilihan lain |
| `IsianAngka` | S-04, S-08, S-19 | kosong, terisi, dibacakan, salah, minta ketik ulang |
| `IsianTanggal` | S-03, S-04, S-19 | bisa diketik, bukan hanya digulir |
| `PertanyaanLangsung` | S-03, S-07, S-19 | radio, satu pilihan |
| `RingkasanPetugas` | S-06, S-13, S-21 | tersimpan, sudah dikirim |
| `PilihanAlergen` | S-07 | empat status per kelompok |
| `KartuHari` | S-10, S-18 | akan datang, hari ini, sudah dimasak, dicabut |
| `BatangUang` | S-10, S-14 | total dibanding batas |
| `DaftarBelanja` | S-10, S-14 | per warung, per tanggal |
| `ChipPerubahan` | S-12 | dipahami, tidak dipahami |
| `BandingMenu` | S-12 | lama dan usulan |
| `LembarSetuju` | S-13, S-14 | memuat, siap, gugur, mengirim, gagal |
| `StatusLangkah` | S-15 | tiap status pesanan dan rujukan |
| `GrafikBerat` | S-16 | satu titik, banyak titik, kosong |
| `LabelSumber` | S-10 | langsung, tersimpan, cadangan, beserta tanggal harga |
| `PenandaContoh` | semua | "Data contoh · Keluar", tampil bila data contoh |
| `PeringatanBahan` | semua tab | "Jangan berikan {bahan} kepada anak." |

Aturan: komponen dasar ada di `components/ui`, gabungan yang dipakai dua layar atau lebih ada di `components/blocks`.

**Tombol tidak pernah mati tanpa penjelasan.** Tombol yang syaratnya belum terpenuhi tetap bisa ditekan, lalu fokus pindah ke isian yang kurang dan kalimatnya tampil, misalnya "Jawab dulu pertanyaan alergi." Pengecualian: tombol yang sedang mengirim.

**Angka dibacakan ulang** dengan huruf besar setelah diisi: "Berat 7 kilo 680 gram. Betul?"

## Lima keadaan setiap layar data

| Layar | Memuat | Kosong | Galat | Berlebih | Terisi |
|---|---|---|---|---|---|
| S-18 Hari ini | Data dari HP, tanpa tunggu | "Menu mulai besok" atau "Belum ada menu" | "Menu ditutup. Periksakan anak dulu." | Lima sajian: gulir | Sajian hari ini |
| S-10 Menu | Kerangka tujuh kartu, judul tetap | "Belum ada menu" + Susun menu. Bila ditutup: "Menu ditutup. Periksakan anak dulu." atau "Lengkapi data dulu.", tanpa Susun menu | "Menu cadangan dipakai" + Coba lagi | Nama masakan dua baris | Menu |
| S-12 Ubah | "Membaca permintaan" + Batal | Contoh kalimat dan "Pilihan cepat" | "AI belum bisa menjawab" + tombol cepat | Teks dibatasi 300 huruf, penghitung tampil | Usulan |
| S-14 Pesanan | Kerangka daftar, tombol tampil setelah rincian siap | tidak terjadi | "Belum terkirim" + Coba lagi | Lebih dari tiga warung: gulir | Rincian |
| S-15 Status | Data lama tetap tampil | "Belum ada pesanan" | Tanggal pembaruan terakhir | Dikelompokkan per tanggal | Status |
| S-16 Riwayat | | "Belum ada timbang" + Timbang | tidak terjadi (data di HP) | Grafik 12 bulan terakhir | Grafik dan daftar |

## Aksesibilitas

- Pilihan memakai `accessibilityRole="radio"` atau `"checkbox"` dengan `accessibilityState`.
- Penanda fokus terlihat untuk pengguna papan ketik dan tombol pilih: garis 3 dp warna `utama`.
- Pada huruf 200% dan lebar 360 dp, isi boleh bergulir dan tombol utama ikut bergulir di bawah isi, tidak menutupinya. Tombol yang sejajar menjadi bertumpuk, label tab tidak terpotong, dan spanduk MERAH menyusut menjadi satu baris yang bisa dibuka.
- Setiap tombol ikon punya `accessibilityLabel`. Judul layar bertanda `header`.
- Spanduk MERAH memakai `accessibilityLiveRegion="assertive"`. Pembaruan status lain memakai `polite`.
- Grafik berat punya ringkasan teks: "Naik 80 gram dari 23 November ke 23 Desember."
- Angka berat dibacakan dalam kata setelah diisi, untuk mencegah salah ketik dan membantu TalkBack.
- Galat ditandai dengan ikon, kalimat, dan fokus pindah ke kolom yang salah.
- Gerak mengikuti pengaturan "kurangi animasi".
- Uji TalkBack pada S-02, S-05, S-06, S-13, dan S-14 sebelum rilis.

## Aturan naskah

- Satu judul per layar, tanpa kalimat penjelas di bawahnya.
- Paling banyak 40 kata tetap per layar.
- Sebut benda dan tindakan: "Pesan bahan", bukan "Konfirmasi".
- Hasil AI diberi label "Usulan AI" sampai pengasuh menekan "Pakai".
- Sebutan "kamu/Anda" dihindari; kalimat langsung ke tindakan.

Naskah ke-23 layar HP dan halaman mitra M-01 lolos `check-comprehension` Better Design untuk permukaan ponsel; yang tersisa hanya catatan ringan. Tiga layar semula gagal dan diubah: S-12 menampilkan empat tombol sekaligus, sehingga tiga tombol cepat pindah ke balik "Pilihan cepat"; S-04 dipecah menjadi S-04 dan S-19; S-03 menjadi dua halaman supaya paling banyak tiga isian terlihat sekaligus. S-19 memuat empat isian dan lolos sebagai formulir. Halaman kedua S-03 juga lolos. Kalimat yang diubah sesudahnya (S-02 sesudah MERAH, S-05 ABU, S-14 "Perbarui harga", S-15, S-17, dan M-01) juga diperiksa; hasilnya ada di [14-rencana-uji.md](14-rencana-uji.md#sudah-dijalankan). Belum ada layar yang dirender, jadi jarak, kontras nyata, dan pemotongan teks **belum terverifikasi**.

## Gerbang desain di fase 4

Setiap layar yang selesai dibangun diperiksa di HP nyata:

- [ ] Tangkapan layar tiap keadaan di [tabel lima keadaan](#lima-keadaan-setiap-layar-data).
- [ ] Huruf sistem 200% pada lebar 360 dp: tidak ada teks terpotong, tombol utama bisa dicapai.
- [ ] TalkBack membaca judul, pilihan, dan tombol dengan urutan yang benar.
- [ ] Jarak antartarget minimal 8 dp dan target minimal 48 × 48 dp, diukur dengan Layout Inspector.
- [ ] Orang yang tidak membuat layar itu membaca kalimatnya dan bisa menyebutkan langkah berikutnya.

Tim yang memakai asisten kode dengan Better Design boleh menambahkan `check-comprehension`, `inspect-spacing`, dan `get-review-rules`. Temuan kritis dan serius selesai sebelum layar dianggap jadi.

Bila waktu terbatas, dahulukan S-02, S-05, S-06, S-10, S-13, dan S-14, karena salah baca di sana paling merugikan.
