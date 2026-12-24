# 02. Pemetaan Ide ke Fitur

**Inti untuk tim non-teknis:** Peta penghubung antara gagasan di proposal lomba, 18 fitur aplikasi, layar HP, dan data apa saja yang keluar dari HP.

## Daftar fitur

| ID | Fitur | Prioritas | Layar | Tempat berjalan |
|---|---|---|---|---|
| F-01 | Mulai, izin data, dan mode demo | P0 | S-01, S-22 | HP + server |
| F-02 | Data anak dan riwayat ukur | P0 | S-03, S-04, S-19, S-16 | HP |
| F-03 | Penapisan pertumbuhan | P0 | S-02, S-20 | HP |
| F-04 | Hasil dan tindak lanjut | P0 | S-05, S-06, S-21 | HP |
| F-05 | Alergi, ASI, dan anggaran | P0 | S-07, S-08 | HP |
| F-06 | Katalog pangan dan harga warung | P0 | tidak ada layar sendiri | server, salinan di HP |
| F-07 | Penyusun menu | P0 | S-09 | server; cadangan di HP |
| F-08 | Menu 7 hari dan resep | P0 | S-10, S-11, S-18, S-23 | HP |
| F-09 | Ubah menu dengan agen | P0 | S-12 | server (LLM) + tombol di HP |
| F-10 | Gerbang persetujuan | P0 | S-13, S-14 | server + HP |
| F-11 | Prapesan warung | P0 | S-14, S-15 | server |
| F-12 | Rujukan Puskesmas | P0 | S-13, S-15 | server + HP |
| F-13 | Halaman mitra | P0 | M-01 | server (web) |
| F-14 | Titip lewat kader | P1 | S-14, M-01 | server |
| F-15 | Webhook dan penerima simulasi | P0 | tidak ada | server |
| F-16 | Mode luring | P0 | semua | HP |
| F-17 | Privasi dan hapus data | P0 (PIN P1) | S-17 | HP + server |
| F-18 | Paket data berversi dan rilis APK | P0 | S-17 | CI, server, HP |

## Hubungan antarfitur

Diagram alur antarfitur dari membuka aplikasi sampai pesanan dan rujukan selesai:

```mermaid
flowchart LR
  F01[F-01 Mulai] --> F02[F-02 Data anak]
  F02 --> F03[F-03 Penapisan]
  F03 --> F04[F-04 Hasil]
  F04 -->|izin menu YA atau DAMPING| F05[F-05 Alergi dan anggaran]
  F04 -->|MERAH, ORANYE, KUNING| F12[F-12 Rujukan]
  F05 --> F07[F-07 Penyusun menu]
  F06[F-06 Katalog dan harga] --> F07
  F18[F-18 Paket data] --> F03
  F18 --> F06
  F07 --> F08[F-08 Menu 7 hari]
  F08 <--> F09[F-09 Ubah menu]
  F09 --> F07
  F08 --> F10[F-10 Gerbang]
  F12 --> F10
  F10 --> F11[F-11 Prapesan]
  F11 --> F14[F-14 Titip kader]
  F11 --> F15[F-15 Webhook]
  F12 --> F15
  F15 --> F13[F-13 Halaman mitra]
  F13 --> F11
  F13 --> F12
  F16[F-16 Mode luring] -.menjaga.-> F03
  F16 -.menjaga.-> F07
  F17[F-17 Privasi] -.menghapus.-> F02
```

Dua cabang keluar dari F-04 dan bertemu lagi di F-10. Rujukan tidak pernah menunggu menu, dan menu tidak pernah menunggu rujukan terkirim.

## Matriks jejak: draf ke rancangan

Setiap pernyataan draf yang menuntut kemampuan sistem ada di sini. "Berubah" berarti rancangan sengaja berbeda; alasannya di kolom temuan.

| Bagian draf | Tuntutan | Fitur | Status | Temuan |
|---|---|---|---|---|
| 1 Platform | APK Android lewat GitHub Release publik | F-18 | Tetap | |
| 1 Domain sekunder | Anggaran terlindung dari harga pangan | F-06, F-07 | Tetap | |
| 1 Domain sekunder | Keranjang prapesan langsung ke UMKM | F-11, F-13 | Tetap | |
| 1 Domain sekunder | Pengambilan kolektif bersama kader | F-14 | Tetap, P1 | |
| 1 Persona | Anak 6–23 bulan, status T atau < p15 | F-03 | Berubah | K-02, K-03 |
| 1 Tolok ukur | Konvergensi 100% | F-07 | Berubah | K-06 |
| 1 Tolok ukur | Porsi sesuai kelompok umur | F-07, F-08 | Tetap | |
| 1 Tolok ukur | Biaya di bawah batas pengguna | F-07, F-10 | Berubah: ditegakkan pada total 7 hari dan per belanja, bukan per hari | K-11, K-12 |
| 1 Tolok ukur | Di bawah 120 detik | F-02 sampai F-10 | Tetap, cara ukur diperjelas | |
| 4.1, 5.1 | Penapisan deterministik LMS dan kecepatan | F-03 | Tetap | K-01, K-02 |
| 4.1 | Pisahkan kasus rujukan dari optimasi di rumah | F-04 | Tetap | K-05 |
| 4.2, 5.2 | Goal programming dengan kendala lunak | F-07 | Berubah menjadi MILP (mesin pilih resep & kemasan) | K-06, K-07 |
| 4.3, 5.3 | HITL untuk alergi, uang, dan data | F-10 | Tetap | K-14 |
| 5.2 | Sarankan suplementasi bila Fe/Zn kurang | F-08, F-12 | Berubah: "tanyakan petugas", tanpa anjuran suplemen | K-18 |
| 6.1 | WLZ < −3 atau edema: spanduk merah permanen | F-04 | Tetap | K-04, K-05 |
| 6.2 | Enam pedagang dan webhook sintetis | F-06, F-15 | Tetap | K-15 |
| 6.3 | 40 bahan pangan lokal | F-06 | Tetap | |
| 6.4 | Bukan blog resep atau pencatat kalori | semua | Tetap | |
| 8.1 | Masukan gagal-tertutup (aman bila kosong) | F-02, F-05 | Tetap, masukan ditambah | K-04, K-10 |
| 7, 8.2 | Nutrien bermasalah per kelompok usia: besi, seng, folat, kalsium | F-07 | Tetap; draf 8.5 dilengkapi | K-17 |
| 8.2 | Agen memecah tujuan jadi lima langkah | F-07, F-09 | Berubah | K-13 |
| 8.3 | WAZ, LAZ, WLZ, kecepatan, spanduk | F-03, F-04 | Tetap | K-03 |
| 8.3 | Kuning Tinggi untuk < p5, intensifikasi hewani untuk p5–p15 | F-03, F-07, F-12 | Berubah: satu tingkat, dua alasan; hewani diutamakan untuk semua | K-18 |
| 8.4 | Buang alergen sebelum optimasi | F-07 | Tetap, diperluas ke turunan | |
| 8.5 | Batas porsi: hati 25 g, minyak 10 g, 2 jenis hewani | F-07 | Hati menjadi 8 g; minyak tetap; dua jenis hewani menjadi target lunak | K-06, K-08 |
| 8.5 | Taburia atau pangan terfortifikasi bila kurang | F-08 | Berubah: saran bertanya | K-18 |
| 8.6 | Menu 7 hari, keranjang per pedagang, ringkasan TPG | F-08, F-11, F-12 | Tetap | K-12 |
| 8.7 | Layar persetujuan: alergen, total, defisit | F-10 | Tetap | K-14 |
| 8.7 | Pilih bayar di warung atau kolektif kader | F-11, F-14 | Berubah: cara ambil dan cara bayar dipisah | |
| 8.8 | Simpan riwayat, kode pesanan, notifikasi | F-02, F-11, F-15 | Berubah: riwayat disimpan saat diisi, di HP | |
| 8.B | Skenario demo | F-01 | Berubah | K-01 |

## Fitur yang tidak ada di draf tetapi harus ada

| Fitur | Mengapa |
|---|---|
| F-13 Halaman mitra | Tanpa jawaban pedagang, prapesan berhenti di "terkirim" |
| F-16 Mode luring | Arahan darurat dan demo tidak boleh bergantung pada sinyal |
| F-17 Privasi | Data kesehatan anak termasuk data pribadi yang dilindungi khusus |
| F-18 Paket data berversi | APK dari GitHub tidak memperbarui diri; aturan klinis yang salah harus bisa ditarik |
| "Gatal atau sesak" di F-08 | Alergi baru bisa muncul saat makan |
| LiLA opsional di F-02 | Penapisan gizi buruk tetap mungkin bila panjang tidak ada |
| Stok rumah di F-09 | "Masih ada 3 telur" harus ikut dihitung |
| Hari ini, sudah dimasak, bagikan daftar belanja di F-08 | Menu dipakai setiap hari dan tetap berguna tanpa pesanan |

## Pemetaan data ke fitur

| Data | Dibuat di | Dipakai oleh | Keluar dari HP? |
|---|---|---|---|
| Tanggal lahir, jenis kelamin | F-02 | F-03 | Hanya sebagai usia dalam bulan, di rujukan yang disetujui |
| Berat, panjang, LiLA | F-02 | F-03, F-12 | Hanya di rujukan yang disetujui |
| Jawaban tanda bahaya, edema, N/T | F-03 | F-04, F-12 | Hanya di rujukan yang disetujui |
| Alergen dan bahan dihindari | F-05 | F-07, F-10 | Ya, sebagai kode bahan tanpa identitas |
| Anggaran, kas, ASI, kulkas | F-05 | F-07 | Ya, tanpa identitas |
| Boleh atau tidaknya menu | F-04 | F-07 | Hanya `true`; tingkat hasil tidak dikirim |
| Bahan curiga | F-08 | F-07, F-11 | Ya, sebagai kode bahan tanpa identitas |
| Rencana menu | F-07 | F-08, F-10 | Dibuat di server, tanpa identitas |
| Teks permintaan bebas | F-09 | F-09 | Ya, ke server lalu penyedia LLM, setelah pemberitahuan |
| Isi pesanan | F-10 | F-11, F-13 | Ya, ke pedagang, tanpa data anak |
| Isi rujukan | F-10 | F-12, F-13 | Ya, ke TPG simulasi |
