# 16. Proses: Penerapan SwarmEvolve

Permintaan mensyaratkan metode dari [arXiv 2611.08483v1](https://arxiv.org/html/2611.08483v1) (SwarmEvolve) atau kawanan agen. Dokumen ini mencatat apa yang diterapkan, apa yang tidak bisa, dan buktinya.

## Yang tidak bisa diterapkan

Inti makalah itu adalah penalaran **laten**: puluhan agen berbagi satu model dan saling meneruskan isi KV-cache, tanpa menuliskan pikirannya sebagai teks. Itu butuh akses langsung ke dalam model. Agen yang dipakai di sini hanya bisa bertukar teks.

Jadi yang diterapkan adalah **protokolnya**, bukan mekanisme latennya. Klaim hasil di makalah itu tidak berlaku untuk pekerjaan ini.

## Pemetaan

| Unsur SwarmEvolve | Di makalah | Di sini |
|---|---|---|
| Arsip solusi | Program beserta skor | Berkas `plan-dev/`, salinan sebelum tiap ronde, hasil tiap varian solver |
| Jenis kawanan | Perbaikan, penggabungan, penjelajahan, mulai dari nol | Sama; lihat tabel ronde |
| Perintah agen | Fokus × cara berpikir | Sama; tiap agen mendapat satu fokus dan satu cara berpikir |
| Skala | 10 kawanan × 45 agen laten | 21 agen teks: 19 dalam empat ronde, 2 untuk pemeriksaan ulang |
| Saringan kebaruan | Menyimpan 30 dari 45 | Temuan yang sama digabung |
| Perangkum | Model menerima KV-cache | Sesi utama membaca laporan tertulis dan memutuskan |
| Penilai deterministik | Menjalankan program | Uji database, percobaan solver, tabel WHO, kontras, validator dokumen |
| Penyetelan parameter | Ubah satu angka per kali | Batas minyak, porsi hati, waktu solver, pengulangan resep, hari belanja |
| Berhenti | Anggaran waktu habis | Empat ronde; ronde keempat masih menemukan kesalahan berat, jadi jangan menganggap sisanya nol |

Agen tidak pernah menulis ke dokumen. Semua perubahan ditulis sesi utama setelah dicocokkan dengan draf, sumber, atau percobaan.

## Ronde 1: rancangan

| Agen | Jenis | Fokus |
|---|---|---|
| 1 | Perbaikan | Aturan klinis dan tabel WHO |
| 2 | Perbaikan | Mesin optimasi |
| 3 | Penjelajahan | Urutan pesanan dan persetujuan |
| 4 | Penjelajahan | Privasi dan keamanan |
| 5 | Mulai dari nol | Arsitektur, tanpa melihat rancangan lain |

Hasil terpenting: contoh 80 gram di draf ternyata bukan di bawah persentil kelima ([K-01](00-temuan-draf.md#k-01)), dan sebagian formulasi solver tidak punya solusi ([K-06](00-temuan-draf.md#k-06)). Keduanya dihitung ulang, bukan diterima dari laporan agen.

## Ronde 2: penyerangan

Lima agen membaca seluruh dokumen dengan satu tugas: temukan yang salah.

| Agen | Cara berpikir | Temuan |
|---|---|---|
| Pengasuh | Menjalani setiap layar sebagai ibu yang cemas | 12 |
| Pencocok draf | Membandingkan kalimat demi kalimat dengan draf | 13 |
| Pengembang hari pertama | Mencoba mulai membangun, mencari yang tidak bisa dijawab dokumen | 14 |
| Database, API, persetujuan | Mencari urutan kejadian yang merusak data | 14 |
| Klinis dan solver | Mencari masukan yang memberi hasil berbahaya | 12 |
| **Total** | | **65** |

Beberapa kesalahan ditemukan oleh tiga agen secara terpisah, dan itu menaikkan prioritasnya:

| Kesalahan pada rancangan ronde 1 | Perbaikan |
|---|---|
| Hasil MERAH pertama tidak bisa disimpan, karena data anak belum ada | `penapisan.anak_id` boleh kosong khusus MERAH |
| Sesi 24 jam menghapus pesanan untuk hari ketujuh | Setiap persetujuan memperpanjang sesi |
| Token dihapus sebelum dipakai menghapus data di server | Urutan hapus data diubah |
| Webhook ganda dijawab galat, sehingga pengirim mengulang terus | Dijawab 200 tanpa diproses |
| Tidak ada batas jumlah makanan baru dalam satu menu | Paling banyak satu per rencana |

Satu temuan mengoreksi pekerjaan ini sendiri: K-14 semula menuduh draf hanya punya satu tombol setuju, padahal draf 8.7 sudah meminta tombol terpisah.

### Yang disesuaikan atau ditunda

| Usulan agen | Keputusan | Alasan |
|---|---|---|
| Hanya boleh memesan untuk hari belanja terdekat | Ditolak | Draf menjanjikan prapesan mingguan |
| Halaman simulasi berkata sandi untuk juri | Diganti | Tautan simulasi di S-15 lebih sederhana |
| Endpoint untuk memesan pengganti | Ditunda ke P1 | "Lanjut tanpa ini" cukup untuk demo |
| Satu makanan baru per tiga hari | Disederhanakan | Satu per rencana lebih mudah diuji dan lebih hati-hati |
| Keluarga berkulkas selalu belanja tiga kali | Dipersempit | Percobaan menunjukkan hanya perlu bila telur dibuang |
| Kunci penanda pesanan ganda per warung dan tanggal saja | Diperluas | Menu baru yang bergeser sehari bisa lolos; kini satu sesi hanya punya satu pesanan mingguan hidup |

## Ronde 3: pencocokan ulang

Tiga agen mencocokkan ke-65 temuan ronde 2 dengan dokumen yang sudah diperbaiki. Agen keempat menelusuri lima perjalanan pengguna melalui semua dokumen.

| Hasil | Jumlah |
|---|---|
| Temuan ronde 2 yang tertutup penuh | 41 |
| Tertutup sebagian, lalu diselesaikan | 24 |
| Terbuka | 0 |

Kesalahan baru yang paling penting:

| Kesalahan | Perbaikan |
|---|---|
| "Anak sakit?" menghilangkan tanda KMS, sehingga menu anak sehat tertutup | Tanda KMS penimbangan terakhir dipakai |
| Hasil MERAH yang datang saat solver bekerja tidak menahan menu dari hasil lama | View dan dua trigger di `hp.sql` |
| Kejang membuat pertanyaan bengkak terlewat, tetapi database memaksa jawabannya diisi | Nilai `BELUM_DITANYA` |
| Sesak sesudah makan kembung tidak membuang ikan lain | Kelompok alergennya ikut ditandai |
| Panjang badan lama bisa menghasilkan HIJAU | Panjang harus berselisih ≤ 30 hari dari berat |
| Percobaan solver memakai pengulangan 3×, dokumen menulis 2× | Semua percobaan akhir diulang dengan 2×; beberapa angka memburuk dan sudah dikoreksi |

Kesalahan terakhir adalah kesalahan pengujian, bukan rancangan. Ia tidak akan terlihat dari dokumen saja; agen menemukannya karena membaca kode percobaannya.

### Penyetelan setelah ronde 2 dan 3

Setiap baris adalah satu angka yang diubah lalu dijalankan ulang. Angka lengkapnya ada di [10-mesin-optimasi.md](10-mesin-optimasi.md#hasil-spike).

| Parameter | Dari | Ke | Sebab |
|---|---|---|---|
| Batas minyak | per blok | per resep | Batas harian terlewati pada 12 dari 36 kasus |
| Hati per sajian | 12 g | 8 g | 10 dari 162 kasus melewati batas vitamin A |
| Waktu tahap 1 | 0,8 detik | 2 detik | Berhenti di 24% energi pada kasus yang sebenarnya bisa 100% |
| Cara membuktikan "uang belum cukup" | Memperpanjang tahap 1 | Mencari biaya termurah | Jawaban 504 turun dari 25 menjadi 14 dari 144 kasus |
| Protein anak ASI | 15 dan 20 g | 9 dan 11 g | Angka total sehari dipakai seolah semuanya dari MPASI |
| Hari belanja berkulkas tanpa telur | 2 | 3 | Hari tanpa pangan hewani turun dari 3 menjadi 1–2 |
| Hari belanja tanpa kulkas, telur boleh | 4 | 2 | Pada Rp9.000, energi atau protein terendah naik dari 73% menjadi 86% |

## Ronde 4: menjalankan, bukan membaca

Tiga ronde pertama kebanyakan membaca dokumen. Ronde keempat menjalankannya: lima agen, masing-masing dengan cara yang tidak bisa dilakukan dengan membaca saja.

| Agen | Cara | Hasil terpenting |
|---|---|---|
| Pencocok sumber | Membuka dokumen asli untuk tiap angka dan kutipan | Rumus z, batas WHO, AKG, tekstur, dan LiLA cocok. Aturan KBM keliru, folat tidak ada di TKPI, verifikasi pengembang Android terlewat |
| Pembangun ulang | Menulis mesin klinis hanya dari dokumen 09, lalu mengujinya dengan 40.000 anak acak | Kabar buruk bisa **membuka** menu; panjang lama menyembunyikan anak kurus |
| Penjalan API | Memainkan kontrak API di atas skema database | Pesanan yang ditolak karena harga tidak pernah bisa disetujui lagi; rencana hilang saat sesi berganti |
| Empat anggota tim | Menjalani papan tugas pekan demi pekan sebagai Orang 1 sampai 4 | Tidak ada tugas untuk server demo, pemuat data, dan pendaftaran pengasuh; beberapa tugas mendahului yang dibutuhkannya |
| Pemakai HP bersama | Mengikuti layar, data, dan rencana uji saat HP berpindah tangan | Hasil MERAH bisa ditimpa orang berikutnya; tautan petugas langsung membuka data anak |

| Kesalahan | Perbaikan |
|---|---|
| Hasil MERAH tertimpa bila orang lain menekan "Anak sakit?" dan menjawab tidak | Pertanyaan "Sudah diperiksa petugas?", dijaga trigger di `hp.sql` |
| Jam HP yang mundur membuat hasil lama dianggap terbaru | Nomor urut `penapisan.nomor` |
| Izin menu melonggar saat KMS N menjadi T (1.062 dari 40.000 anak) | R13 dievaluasi terpisah; R15 berizin DAMPING |
| R8 memakai KBM untuk anak berhuruf N, sehingga sekitar separuh anak sehat jadi KUNING | KBM hanya dipakai saat status KMS tidak diketahui |
| `SNAPSHOT_GUGUR` tidak punya jalan keluar | "Perbarui harga" menyusun ulang menu |
| Isi rujukan tampil begitu tautan dibuka, termasuk oleh pratinjau pesan | Hanya kode yang tampil sampai "Buka" ditekan |

**Pemeriksaan ulang.** Sesudah koreksi ditulis, dua agen lain mencari pertentangan yang ditimbulkan koreksi itu. Mereka menemukan 40, enam di antaranya berat. Contohnya: aplikasi yang mati di tengah penimbangan melanjutkan ke S-19 tanpa menanyakan tanda bahaya lagi, dan daftar potong ikut membuang semua buah serta minyak. Semuanya ditangani; setelah itu tidak ada putaran agen lagi.

Usulan yang tidak diikuti:

| Usulan agen | Keputusan | Alasan |
|---|---|---|
| Batas gula dan garam di solver | Diganti | Resep aplikasi tidak memakai keduanya |
| Kurangi target non-ASI dengan energi susu sekarang | Ditunda | Angkanya milik ahli gizi; disiapkan sebagai parameter bernilai 0 |
| Pertanyaan perdarahan di S-02 | Ditunda | Menambah satu halaman; ditanyakan ke ahli |

Dua klaim agen diperiksa ulang di sumbernya sebelum mengubah aturan: tabel KBM dibaca dari gambar KMS di Buku KIA, dan bagian anak di bawah KBM dihitung dari tabel WHO.

## Hasil penilai deterministik

Daftar lengkap dan angkanya ada di [14-rencana-uji.md](14-rencana-uji.md#sudah-dijalankan). Uji `hp.sql` dijalankan juga pada skema sebelum ronde 4: hanya 4 dari 20 yang lolos di sana; dua uji lain ditambahkan sesudahnya. Uji `server.sql` yang sekarang belum dijalankan pada skema lama. Ujinya ada di [uji/](uji/README.md) dan bisa dijalankan siapa pun di tim.

## Batas metode ini

- Semua agen memakai keluarga model yang sama, jadi bisa punya titik buta yang sama. Ahli gizi dan pengasuh sungguhan tetap diperlukan.
- Agen bisa salah kutip. Angka klinis yang tidak berhasil dicocokkan dengan sumbernya diberi tanda PERLU VERIFIKASI.
- Percobaan solver memakai nilai gizi dan harga ilustratif. Yang dibuktikan adalah bentuk modelnya, bukan kecukupan gizi menunya.
