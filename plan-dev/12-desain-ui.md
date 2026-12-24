# 12. Desain UI

**Inti untuk tim non-teknis:** Dokumen ini berisi panduan tampilan layar, warna, huruf, grafik, dan maskot agar aplikasi mudah dibaca pengasuh di HP murah dan di bawah sinar matahari.

Gambar semua layar ada di Figma, berkas **UI Buna**, halaman **NOURBIE UI**, bagian [Draft](https://www.figma.com/design/P0eAykTNk5Ib7wjvfrB51g/UI-Buna?node-id=110-1546). Isinya 72 gambar layar dan keadaannya, tiga contoh huruf 200%, pustaka komponen, variabel warna, gaya huruf, dan prototipe yang bisa diketuk. Dokumen ini menjelaskan aturan di balik gambar itu. Bila keduanya berbeda, ikuti gambarnya, lalu perbaiki dokumen ini.

## Arah

**Buku bergambar yang cerah, berisi benda Posyandu dan warung.** Pengasuh membuka aplikasi ini sambil cemas, sering di HP murah, kadang di bawah sinar matahari. Warna cerah membuat layar terbaca di luar ruangan. Benda yang sudah dikenal, seperti dacin dan papan ukur, membuat isian terasa seperti kunjungan ke Posyandu.

Empat aturan menjaga supaya cerah tidak berubah menjadi ramai:

1. Satu layar menjawab satu pertanyaan, dan jawabannya menjadi benda terbesar di layar.
2. Warna penuh menempati bagian atas. Tulisan yang harus dibaca berada di lembar putih.
3. Warna latar menandai tempat, bentuk menandai arti. Arti tidak pernah dititipkan ke warna saja.
4. Makin gawat isinya, makin sepi layarnya. Layar darurat hanya memuat satu gambar, tiga perintah, dan dua tombol.

| Pilihan arah | Untung | Rugi | Keputusan |
|---|---|---|---|
| **Buku bergambar cerah** | Mudah diingat, terbaca di bawah matahari, angka menjadi gambar | Butuh banyak ilustrasi; layar darurat harus dijaga supaya tidak ikut ceria | Dipilih |
| Klinis dan pucat (arah sebelumnya) | Tenang, cepat dibangun | Terasa seperti formulir rumah sakit, sulit dibedakan dari aplikasi lain | Diganti |
| Foto masakan sebagai gambar utama | Menggugah selera | Berat di HP murah, dan foto masakan aslinya belum ada | Tidak dipakai di MVP |

## Warna

Mode terang saja untuk MVP. Hijau, kuning, dan putih adalah warna utama. Warna lain adalah pendamping, dan masing-masing punya satu tugas.

### Token

Nama token sama dengan nama variabel di koleksi **NOURBIE** di Figma. Kontras dihitung dengan standar keterbacaan WCAG terhadap `Tinta/1`, kecuali disebut lain.

| Token | Nilai | Tugas | Kontras |
|---|---|---|---|
| `Netral/Putih` | `#FFFFFF` | Lembar dan kartu, tempat membaca | 13,8 |
| `Kuning/Matahari` | `#FFD43B` | Tab Hari ini, S-01, S-04, S-08, hasil KUNING | 9,7 |
| `Kuning/Mentega` | `#FFE88A` | Pilihan yang sedang dipilih | 11,3 |
| `Kuning/Krem` | `#FFF8E1` | S-22, daftar belanja, S-18 saat menu ditutup | 13,0 |
| `Hijau/Daun` | `#1B5C3B` | Tombol utama, garis pilihan, dapur S-09 | 8,0 dengan teks putih |
| `Hijau/Matcha` | `#6EC682` | S-19, hasil HIJAU | 6,6 |
| `Hijau/Pucuk` | `#C7EC58` | Tab Menu, S-07, S-14 | 10,2 |
| `Hijau/Mint` | `#E2F4E3` | Latar ikon, angka yang dibacakan ulang, halaman warung | 12,0 |
| `Biru/Langit` | `#9ADDF8` | Tab Status, S-02, S-11, S-13, S-20 | 9,3 |
| `Biru/Laut` | `#12607F` | Amplop rujukan | 7,0 dengan teks putih |
| `Ungu/Ubi` | `#C9B6FF` | Tab Anak, S-03, S-17, semua layar usulan AI | 7,6 |
| `Ungu/Ubi tua` | `#4B3391` | Label simulasi, pita data contoh, peringatan AI | 9,6 dengan teks putih |
| `Jingga/Wortel` | `#FF9A4D` | Hasil ORANYE, koin, pot yang kurang | 6,6 |
| `Merah/Tomat muda` | `#FFE1DD` | S-21, S-23, pertanyaan alergi, "Sudah diperiksa petugas?" | 11,2 |
| `Merah/Darurat` | `#B3261E` | S-06, spanduk MERAH, tombol hapus | 6,5 dengan teks putih |
| `Netral/Abu` | `#E4EBE4` | Hasil ABU | 11,4 |
| `Netral/Garis` | `#6B8474` | Tepi kolom isian | 4,1 di putih |
| `Tinta/1` | `#123320` | Semua tulisan, bilah tab | |
| `Tinta/2` | `#3F5A49` | Keterangan | 7,6 di putih |

Tiga batas yang mudah terlanggar:

- `Tinta/2` tidak dipakai di atas `Hijau/Matcha`, `Jingga/Wortel`, atau `Ungu/Ubi`. Kontrasnya di bawah 4,5. Pakai `Tinta/1`.
- `Merah/Tomat` (`#EF5350`) hanya untuk gambar. Teks putih di atasnya cuma 3,5.
- Merah penuh hanya muncul saat darurat. Tombol yang menghapus atau membatalkan memakai garis merah di atas putih.

Kode memakai variabel berawalan `Peran/`, misalnya `Peran/Aksi utama` dan `Peran/Tab Menu`, bukan nama warnanya. Mengganti warna satu tab cukup di satu tempat.

### Warna menandai tempat

| Tempat | Latar | Alasan |
|---|---|---|
| Hari ini | Kuning | Matahari menunjukkan waktu makan |
| Menu dan belanja | Pucuk | Sayur dan pasar |
| Status, tanya bahaya, rujukan | Langit | Kabar yang dikirim dan ditunggu |
| Anak, usulan AI | Ubi | Data pribadi, dan pembeda yang jelas untuk hasil AI |
| Sakit dan reaksi | Tomat muda | Mendekati merah tanpa membuat panik |
| Darurat | Merah penuh | Hanya di S-06 dan spanduknya |

## Huruf, jarak, bentuk

Huruf: **Plus Jakarta Sans**, dibuat untuk Kota Jakarta oleh Tokotype. Hurufnya bulat dan lebar, jadi tetap terbaca pada ukuran 14. Tanam berkas per ketebalan (500, 600, 700, 800) saat bangun APK lewat plugin konfigurasi `expo-font` di `app.json` (cara resmi Expo SDK 58 untuk Android agar tidak ada kedip huruf dan langsung jalan tanpa sinyal).

| Gaya | Ukuran/baris | Tebal | Dipakai untuk |
|---|---|---|---|
| Raksasa | 56/60 | 800 | Satu angka hasil, misalnya "80 g" |
| Tampil | 42/46 | 800 | Judul S-01 dan S-06 |
| Angka | 36/42 | 800 | Uang dan berat |
| Judul 1 | 28/34 | 800 | Judul layar |
| Judul 2 | 22/28 | 800 | Judul kartu utama |
| Judul 3 | 18/24 | 700 | Nama bahan, nama warung |
| Isi dan Isi tebal | 16/24 | 500 dan 700 | Kalimat dan tombol |
| Keterangan | 14/20 | 600 dan 700 | Tanggal, satuan, label. Tidak ada teks lebih kecil |

Kolom harga dan berat memakai `fontVariant: ['tabular-nums']` supaya angkanya sejajar. Angka dan satuannya disambung spasi tak terputus: "80 g" tidak pernah terbelah menjadi dua baris.

| Hal | Nilai |
|---|---|
| Jarak | 4, 8, 12, 16, 20, 24, 32 |
| Lengkung | 14 untuk benda kecil, 16 untuk kolom isian, 20 untuk tombol, 28 untuk kartu, 32 untuk lembar |
| Target sentuh | minimal 48 × 48 dp (satuan ukuran layar Android), jarak antartarget 8 dp |
| Tombol utama | tinggi 56 dp, selebar layar dikurangi 20 dp tiap sisi, di bawah layar |

Tidak ada kotak teks bertinggi tetap.

### Tiga bentuk khas

Tiga bentuk ini membuat layar tetap terasa milik NOURBIE, walau maskotnya tidak tampil.

- **Lembar berkuping.** Lembar putih punya dua kuping di tepi atas. Dipakai di layar yang boleh ramah. S-06, S-13, S-14, dan S-21 tidak memakainya.
- **Tab kepala beruang.** Tab aktif berubah menjadi kepala beruang dengan warna tab itu. Bentuknya berubah, jadi tab aktif terbaca tanpa mengandalkan warna.
- **Tombol berbibir.** Tombol utama punya bibir gelap 4 dp di bawahnya, dan bibirnya hilang saat ditekan. Satu layar hanya punya satu tombol utama. Tindakan kedua bergaris, tindakan ketiga berupa tautan bergaris bawah.

### Bentuk status

| Hasil | Bentuk | Warna |
|---|---|---|
| MERAH | Segi delapan, seperti rambu berhenti | `Merah/Darurat` |
| ORANYE | Segitiga | `Jingga/Wortel` |
| KUNING | Belah ketupat | `Kuning/Matahari` |
| HIJAU | Lingkaran dengan centang | `Hijau/Matcha` |
| ABU | Lingkaran putus-putus dengan tanda tanya | `Netral/Abu` |
| Di luar usia | Kotak | `Biru/Langit` |

## Benda di balik tiap layar

Setiap layar meminjam satu benda. Bendanya bekerja: jarum dacin bergerak mengikuti angka, dan koin berkurang saat uang belanja dikurangi.

| Layar | Benda | Yang dikerjakan benda itu |
|---|---|---|
| S-01 | Pagi yang cerah | Menyambut. Tombol persetujuan langsung terlihat |
| S-22 | Tiga kartu cerita | Memilih kasus demo tanpa data sungguhan |
| S-02 | Gelas, sepasang kaki | Menggambarkan pertanyaannya. Dua kaki dan satu kaki digambar berbeda karena artinya berbeda |
| S-03 | Kartu nama, 40 manik | Satu manik satu minggu; yang belum terisi menunjukkan seberapa awal anak lahir |
| S-20 | Termometer | Sembilan pilihan tampil sekaligus dalam satu daftar |
| S-04 | Dacin | Jarum mengikuti berat, lalu berat dibacakan dengan kata |
| S-19 | Papan ukur | Panjang tampil sebagai geseran papan. Huruf N dan T sebesar di KMS |
| S-05 | Busur kenaikan, tujuh kotak hari, lembar kalender | Menunjukkan sisa kenaikan dan batas waktu berangkat |
| S-06 | Jalan ke Puskesmas | Mengarahkan. Tidak ada menu, harga, atau maskot |
| S-21 | Kertas nota | Diserahkan ke petugas. "Belum ditanya" ditulis apa adanya |
| S-13 | Amplop | Semua isinya terbaca sebelum dikirim |
| S-07 | Ubin bahan | Memilih dari gambar. Udang yang pernah memicu gatal bertanda silang merah |
| S-08 | Koin Rp2.000 | Mengurangi satu langkah berarti satu koin hilang |
| S-09 | Dapur | Tiga langkah dengan kata, jadi menunggu tidak terasa macet |
| S-10 | Tujuh map bertumpuk | Satu hari satu warna. Tanda belanja menempel di hari ambil |
| S-11 | Mangkuk sebesar layar | Takaran dalam sendok, tekstur sesuai usia ditandai |
| S-18 | Jalan matahari | Matahari berpindah dari pagi ke sore, makanan berikutnya paling besar |
| S-12 | Dua mangkuk berdampingan | Menu lama dan usulan dibandingkan sebelum "Pakai" |
| S-14 | Tenda warung | Belanja dikelompokkan per tanggal, lalu per warung |
| S-15 | Tenda dan jejak empat langkah | Rujukan di atas, lalu bahan yang siap diambil |
| S-23 | Lima gambar gejala | Sesak dan bengkak berada di baris pertama |
| S-16 | Lima tanaman dalam pot | Tinggi tanaman adalah kenaikan, garis putus-putus adalah target |
| S-17 | Dua rak | Yang tinggal di HP dan yang pernah dikirim |
| M-01 | Tenda warung, amplop tertutup | Warung melihat pesanannya, petugas menekan "Buka" lebih dulu |

## Grafik

Setiap grafik menjawab satu pertanyaan, dan jawabannya juga tertulis sebagai angka atau kalimat.

| Grafik | Pertanyaan | Cara membaca | Layar |
|---|---|---|---|
| Busur kenaikan | Naiknya sudah cukup? | Hijau adalah kenaikan, bagian bergaris adalah yang kurang | S-05, M-01 |
| Tujuh kotak hari | Kapan harus berangkat? | Tujuh kotak gelap, tujuh hari yang boleh dipakai | S-05 |
| Pot tanaman | Bulan mana yang kurang? | Tanaman jingga tidak sampai garis putus-putus | S-16 |
| 40 manik | Lahir seberapa awal? | Satu manik satu minggu | S-03 |
| Koin | Rp18.000 itu seberapa? | Satu koin Rp2.000 | S-08 |
| Batang uang | Uangnya masih cukup? | Hijau terpakai, arsir tersisa | S-10, S-14 |
| Mangkuk gizi | Gizi mana yang kurang? | Tinggi isi mangkuk dan tulisan di bawahnya selalu sama | S-10 |

Angka target di busur dan pot berasal dari [kenaikan berat minimum](09-mesin-klinis.md#kenaikan-berat-minimum). Busur hanya tampil bila jarak timbang 26 sampai 35 hari. Di luar itu, busur diganti kalimat, karena angkanya tidak bisa dibandingkan. Bila berat turun, busur kosong dan tulisannya "100 g turun dalam 30 hari", tanpa tanda minus.

Gunakan `react-native-svg` yang sudah ada di [tumpukan teknologi](06-arsitektur.md). Setiap grafik punya satu `accessibilityLabel` berisi kalimat, misalnya "Naik 80 gram dari 23 November ke 23 Desember", dan bagian-bagiannya disembunyikan dari TalkBack.

## Maskot

Sumbernya halaman **Mascot NOURBIE** di Figma: 19 pose, tersedia sebagai satu komponen dengan pilihan `Pose`. Dua belas pose sudah dipakai.

| Tampil saat | Pose | Layar |
|---|---|---|
| Menyambut dan memilih contoh | Ibu Menyapa, Anak Ceria, Anak Maaf | S-01, S-22 |
| Menjadi anak yang diukur | Anak Tegak | S-04, S-19 |
| Bertanya soal sakit ringan | Sakit | S-20 |
| Menunggu | Masak, Pantau Tumbuh | S-09, S-10 memuat, S-12 membaca |
| Menemani makan | Waktunya Makan | S-18 |
| Kabar baik dan riwayat | Pantau Tumbuh | S-05 HIJAU, S-16 |
| Belum ada isi | Ibu Istirahat, Cinta Sayur, Anak Suka Makan | S-18, S-10, S-15 kosong |
| Mengaku gagal | Anak Maaf | S-09 tanpa sinyal, S-12 gagal |
| Berterima kasih | Terima Kasih | M-01 sesudah dijawab |

**Maskot tidak tampil** di S-02, S-05 KUNING, ORANYE, dan ABU, S-06, S-07, S-13, S-14, S-21, S-23, dan semua layar selama hasil MERAH. Di sana yang utama adalah tulisannya, dan wajah tersenyum bisa dibaca sebagai "tidak apa-apa". Gelembung ucapan paling banyak dua kata: "Halo!", "Maaf, ya", "Makasih!", "Zzz". Kalimat penting tidak pernah ditaruh di gelembung.

## Komponen

Kolom Figma adalah nama di bagian [Komponen](https://www.figma.com/design/P0eAykTNk5Ib7wjvfrB51g/UI-Buna?node-id=110-1547) atau benda di layarnya. Kolom kode adalah nama komponennya.

| Kode | Di Figma | Dipakai di | Keadaan |
|---|---|---|---|
| `Tombol` | Tombol | semua | Utama, Kedua, Tautan, Hapus, Darurat, Darurat garis |
| `NavigasiBawah` | Navigasi bawah | semua tab | Hari ini, Menu, Status, Anak |
| `SpandukTriase` | Status, baris merah | S-05, semua tab bila MERAH | 5 tingkat, ditambah di luar usia |
| `TombolAnakSakit` | Tombol Anak sakit | bilah atas semua tab | biasa |
| `PertanyaanPilihan` | Baris jawaban | S-02 | belum dijawab, 3 atau 4 pilihan |
| `DaftarCentang` | Kotak centang | S-07, S-20, S-23 | "Tidak ada" mengosongkan pilihan lain |
| `IsianAngka` | Kolom berat, koin | S-04, S-08, S-19 | kosong, terisi, dibacakan, salah, minta ketik ulang |
| `IsianTanggal` | Kolom tanggal | S-03, S-04, S-19 | bisa diketik, bukan hanya digulir |
| `PertanyaanLangsung` | Radio | S-03, S-07, S-19 | satu pilihan |
| `RingkasanPetugas` | Kertas nota, isi amplop | S-06, S-13, S-21, M-01 | tersimpan, sudah dikirim |
| `PilihanAlergen` | Ubin bahan | S-07 | empat status per kelompok |
| `KartuHari` | Map hari | S-10, S-18 | akan datang, hari ini, sudah dimasak, dicabut |
| `BatangUang` | Batang uang | S-10, S-14 | total dibanding batas |
| `DaftarBelanja` | Tenda warung | S-10, S-14 | per warung, per tanggal |
| `ChipPerubahan` | "Yang saya pahami" | S-12 | dipahami, tidak dipahami |
| `BandingMenu` | Dua mangkuk | S-12 | lama dan usulan |
| `LembarSetuju` | Amplop, Periksa pesanan | S-13, S-14 | memuat, siap, gugur, mengirim, gagal |
| `StatusLangkah` | Jejak rujukan | S-15 | tiap status pesanan dan rujukan |
| `RincianStatus` | Dialog | S-15 | pesanan, rujukan |
| `GrafikBerat` | Pot tanaman | S-16 | satu titik, banyak titik, kosong |
| `BusurKenaikan` | Busur kenaikan berat | S-05, M-01 | naik kurang, naik cukup, turun |
| `LabelSumber` | "Harga 21 Des" | S-10 | langsung, tersimpan, cadangan, beserta tanggal harga |
| `PenandaContoh` | Pita ungu | semua | "Data contoh · Keluar", tampil bila data contoh |
| `PeringatanBahan` | Baris hitam | semua tab | "Jangan berikan {bahan} kepada anak." |

Komponen dasar ada di `components/ui`, memakai `StyleSheet` dan token di `theme/`. Gabungan yang dipakai dua layar atau lebih ada di `components/blocks`. Ilustrasi diam (42 ikon, 23 bahan, 8 hidangan, 19 pose maskot) diekspor dari Figma sebagai SVG satu berkas satu gambar, lalu ditampilkan lewat `expo-image` agar ringan dan tersimpan otomatis di memori Android. Grafik yang berubah ikut angka (`BusurKenaikan`, `GrafikBerat`, `BatangUang`, dacin, manik, koin) tetap memakai `react-native-svg`.

**Tombol tidak pernah mati tanpa penjelasan.** Tombol yang syaratnya belum terpenuhi tetap bisa ditekan, lalu fokus pindah ke isian yang kurang dan kalimatnya tampil, misalnya "Jawab dulu pertanyaan alergi." Pengecualian: tombol yang sedang mengirim.

**Angka dibacakan ulang** dengan kata setelah diisi: "7 kilo 680 gram. Betul?" Bila komanya bergeser, kalimatnya berubah menjadi "76 kilo? Periksa letak komanya."

**Menggulir.** Gambar S-10, S-11, S-14, dan S-15 di Figma ditampilkan sepanjang isinya. Di aplikasi, bilah tab menempel di bawah layar dan isinya bergulir di baliknya. Tombol S-14 ikut bergulir di akhir daftar, supaya pesanan dibaca sampai habis sebelum disetujui.

## Lima keadaan setiap layar data

Keadaan bertanda **(gambar)** punya gambarnya sendiri di Figma.

| Layar | Memuat | Kosong | Galat | Berlebih | Terisi |
|---|---|---|---|---|---|
| S-18 Hari ini | Data dari HP, tanpa tunggu | "Menu mulai besok" (gambar) atau "Belum ada menu" (gambar) | "Menu ditutup. Periksakan anak dulu." (gambar) | Lima sajian: gulir | Sajian hari ini (gambar) |
| S-10 Menu | Kerangka kartu, judul tetap (gambar) | "Belum ada menu" + Susun menu (gambar). Bila ditutup: "Menu ditutup. Periksakan anak dulu." (gambar) atau "Lengkapi data dulu" (gambar), tanpa Susun menu | "Menu cadangan dipakai" + Coba lagi (gambar) | Nama masakan dua baris | Menu (gambar) |
| S-12 Ubah | "Membaca permintaan" + Batal (gambar) | Contoh kalimat dan "Pilihan cepat" (gambar) | "AI belum bisa menjawab" + tombol cepat (gambar) | Teks dibatasi 300 huruf, penghitung tampil | Usulan (gambar) |
| S-14 Pesanan | Kerangka daftar, tombol tampil setelah rincian siap (gambar) | tidak terjadi | "Belum terkirim" + Coba lagi (gambar) | Lebih dari tiga warung: gulir (gambar) | Rincian (gambar) |
| S-15 Status | Data lama tetap tampil | "Belum ada pesanan" (gambar) | Tanggal pembaruan terakhir (gambar) | Dikelompokkan per tanggal | Status (gambar) |
| S-16 Riwayat | | "Belum ada timbang" + Timbang (gambar) | tidak terjadi (data di HP) | Grafik 12 bulan terakhir | Grafik (gambar); daftar timbang ada di bawahnya saat digulir |

**Selama hasil MERAH**, spanduk merah menempel di atas keempat tab dan mengetuknya membuka S-06. Tab Menu ditutup, pesanan batal, dan "Anak sakit?" membuka "Sudah diperiksa petugas?" lebih dulu. Keempat tab itu punya gambar di bagian 3 dan 11.

## Gerak

Gerak hanya dipakai saat ada yang berubah karena tindakan pengasuh. Tidak ada gerak yang berulang terus.

| Gerak | Lama | Alasan |
|---|---|---|
| Layar berikutnya masuk dari kanan | 300 ms | Menunjukkan arah maju dan mundur |
| Pindah tab dan dialog memudar | 200 ms | Tempatnya setara, tidak ada arah |
| Jarum dacin dan busur bergerak ke angkanya | 400 ms, sekali | Menghubungkan angka yang diketik dengan gambarnya |
| Bibir tombol turun | 80 ms | Tanda tombol tertekan |

Bila "kurangi animasi" menyala, semua gerak diganti perubahan langsung. Langkah S-09 tetap tampil sebagai teks.

## Aksesibilitas

- Pilihan memakai `accessibilityRole="radio"` atau `"checkbox"` dengan `accessibilityState`.
- Pilihan yang dipilih berubah pada garis, warna, dan tanda centangnya.
- Penanda fokus terlihat untuk pengguna papan ketik dan tombol pilih: garis 3 dp warna `Tinta/1` dengan sela putih 2 dp, supaya terlihat di semua warna latar.
- Setiap tombol ikon punya `accessibilityLabel`. Judul layar bertanda `header`.
- Ilustrasi hiasan disembunyikan dari TalkBack. Ilustrasi yang membawa arti, seperti kaki bengkak, punya label.
- Spanduk MERAH memakai `accessibilityLiveRegion="assertive"`. Pembaruan status lain memakai `polite`.
- Galat ditandai dengan ikon, kalimat, dan fokus pindah ke kolom yang salah.
- Uji TalkBack pada S-02, S-05, S-06, S-13, dan S-14 sebelum rilis.

### Huruf 200% pada lebar 360 dp

Tiga contoh ada di Figma [bagian 9](https://www.figma.com/design/P0eAykTNk5Ib7wjvfrB51g/UI-Buna?node-id=114-5743): S-05, S-18, dan S-14. Layar lain mengikuti aturan yang sama:

- Baris berisi dua hal menjadi dua baris. Harga pindah ke bawah nama bahan.
- Tombol yang sejajar menjadi bertumpuk, dan tombol utama ikut bergulir di bawah isi.
- Tujuh kotak hari menjadi satu kalimat: "Rab 23 sampai Sel 29".
- "Anak sakit?" pindah ke baris sendiri di bawah judul.
- Jalan matahari S-18 menjadi daftar waktu makan.
- Ubin tiga kolom menjadi dua kolom, lalu satu kolom bila namanya tetap tidak muat.
- Label tab dibatasi 18 dp (`maxFontSizeMultiplier`) supaya empat tab tetap muat.
- Spanduk MERAH menyusut menjadi satu baris yang bisa dibuka.

Android 14 memperbesar huruf secara tidak merata: 16 menjadi 28, sedangkan 42 menjadi 49. Judul besar karena itu tidak membesar dua kali lipat.

## Aturan naskah

- Satu judul per layar, tanpa kalimat penjelas di bawahnya.
- Paling banyak 40 kata tetap per layar. Isi yang berasal dari data, seperti daftar belanja, tidak dihitung.
- Sebut benda dan tindakan: "Pesan bahan", bukan "Konfirmasi".
- Hasil AI diberi label "Usulan AI" dan latar ubi sampai pengasuh menekan "Pakai".
- Sebutan "kamu/Anda" dihindari; kalimat langsung ke tindakan. Pengecualian: halaman petugas.
- Layar pengasuh tidak memakai kata gizi buruk, stunting, menderita, normal, aman, atau sembuh.
- Halaman warung tidak menyebut MPASI, gizi, atau balita.
- Dalam dialog, pilihan yang menjaga data atau pesanan berada di atas: "Jangan hapus", "Tetap darurat", "Tutup".

Naskah lengkapnya ada di [05-user-flow.md](05-user-flow.md#naskah-layar). Menggambar semua keadaan menambah lima kalimat yang belum ada di sana dan perlu disetujui tim:

| Tempat | Kalimat |
|---|---|
| S-09, "Tanya kader" | Judul "Tunjukkan ke kader". Isi: "Uang belanja belum cukup untuk makan anak. Ada PMT, makanan tambahan, di Posyandu?" Di bawahnya: "Tidak ada yang dikirim dari HP ini." |
| S-10, data kurang | Tombol "Isi data", membuka layar pertama yang datanya kurang |
| S-15, sesudah "Lanjut tanpa ini" | "{bahan} tidak dibeli", keterangan "{gizi} {hari} belum cukup" |
| S-05, berat turun | "100 g turun dalam 30 hari" |
| S-04, salah koma | "76 kilo? Periksa letak komanya." |

## Prototipe

Tekan tombol putar di Figma, lalu pilih titik mulai.

| Titik mulai | Yang bisa dicoba |
|---|---|
| 1. Kunjungan pertama | S-01 sampai kode pesanan di S-15 |
| 2. Darurat | Jawab "Tidak bisa" di S-02, tekan "Lihat status", lalu buka tab mana pun: menu tetap tertutup |
| 3. Bulan berikutnya | "Timbang lagi" dari S-16 |
| 4. Reaksi setelah makan | "Gatal atau sesak" dari S-11 |
| 5. Warung, 6. Petugas | M-01 yang dibuka lewat tautan |

Yang sengaja dipersingkat: S-02 melompat dari pertanyaan 1 ke 6, hanya resep hari Kamis yang bisa dibuka, dan "Anak sakit?" selalu lewat jalur kunjungan pertama. Di M-01, "Siap diambil" dan "Tindak lanjuti" berganti label di tempat, jadi di prototipe keduanya diam. "Ubah data anak" selama darurat juga diam, supaya prototipe tidak bisa melewati pertanyaan bahaya.

## Yang belum digambar

Layar berikut memakai tata letak yang sudah ada, jadi cukup diganti isinya saat dibangun:

- S-02 pertanyaan 2 sampai 5: sama dengan pertanyaan 1, dengan gambar masing-masing.
- S-05 KUNING dan ABU saat menu tertahan: "Susun menu" diganti "Lengkapi data", dan data yang kurang disebut di atas tombol.
- S-13 dan S-14 saat mengirim: tombol utama bertuliskan "Sedang dikirim" dan tidak bisa ditekan dua kali.
- S-15 keadaan lain di [tabel isi tab Status](05-user-flow.md#naskah-layar): baris yang sama, dengan ikon dan kalimatnya.
- S-16 daftar timbang di bawah grafik: baris tanggal dan berat.
- S-11 untuk resep selain bubur kembung bayam.

## Yang sudah dan belum diperiksa

Diperiksa 23 Desember 2026 pada gambar, bukan pada aplikasi.

| Hal | Hasil |
|---|---|
| Kontras teks | Semua teks aktif di layar memenuhi 4,5, atau 3 untuk teks besar |
| Target sentuh | Semua yang bisa diketuk di prototipe minimal 48 × 48 dp |
| Huruf | Semuanya Plus Jakarta Sans, tidak ada yang di bawah 14 |
| Tautan prototipe | Tujuan semua tautan ada. Dibaca dari berkas Figma, belum diketuk satu per satu |
| `check-comprehension` pada gambar baru | Lolos untuk S-01, S-02, S-05 KUNING, S-06, S-20, dan S-22. Layar lain **belum**, karena jatah bulanan alatnya habis |
| Jarak dengan `inspect-spacing` | **Belum**, alasan yang sama |
| Huruf 200% | Hanya tiga contoh. Tata letak biasa lainnya **belum lolos** pada 200% dan harus mengikuti aturan di atas |
| HP nyata, TalkBack, pengasuh sungguhan | **Belum**, karena belum ada aplikasinya |

Naskah sebelum gambar ini sudah diperiksa terpisah; hasilnya ada di [14-rencana-uji.md](14-rencana-uji.md#sudah-dijalankan).

## Gerbang desain di fase 4

Setiap layar yang selesai dibangun diperiksa di HP nyata:

- [ ] Sama dengan gambarnya di Figma, atau bedanya dicatat di dokumen ini.
- [ ] Tangkapan layar tiap keadaan di [tabel lima keadaan](#lima-keadaan-setiap-layar-data).
- [ ] Huruf sistem 200% pada lebar 360 dp: tidak ada teks terpotong, tombol utama bisa dicapai.
- [ ] TalkBack membaca judul, pilihan, dan tombol dengan urutan yang benar.
- [ ] Jarak antartarget minimal 8 dp dan target minimal 48 × 48 dp, diukur dengan Layout Inspector.
- [ ] Terbaca di luar ruangan pada siang hari dengan kecerahan layar 50%.
- [ ] Orang yang tidak membuat layar itu membaca kalimatnya dan bisa menyebutkan langkah berikutnya.

Tim yang memakai asisten kode dengan Better Design boleh menambahkan `check-comprehension`, `inspect-spacing`, dan `get-review-rules`. Temuan kritis dan serius selesai sebelum layar dianggap jadi.

Bila waktu terbatas, dahulukan S-02, S-05, S-06, S-10, S-13, dan S-14, karena salah baca di sana paling merugikan.
