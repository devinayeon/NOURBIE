# 10. Mesin Optimasi Menu

Tujuan: menyusun menu 7 hari yang bisa dimasak, dibeli per kemasan warung, tidak melebihi uang yang ada, dan jujur bila ada gizi yang masih kurang.

**Inti untuk tim non-teknis:**
1. Buang dulu semua bahan yang memicu alergi, dilarang untuk usia anak, atau harganya kedaluwarsa.
2. Mesin hitung (SciPy HiGHS) memilih resep dan jumlah kemasan per hari belanja dengan urutan prioritas: cukup energi dan protein → ada pangan hewani tiap hari dan minimal 2 jenis → kejar zat besi, seng, folat, kalsium → cari biaya termurah.
3. Pemeriksa terpisah mengecek ulang semua batas uang, alergi, dan batas aman harian sebelum menu tampil ke pengasuh.

## Alur mesin

1. **Saring.** Buang bahan beralergen, bahan curiga, bahan yang dihindari, bahan di bawah usia minimum, dan harga kedaluwarsa. Buang resep yang memuatnya dan resep untuk kelompok usia lain.
2. **Hitung menu (MILP).** Mesin memilih jumlah tiap resep dan kemasan per blok belanja. Di server FastAPI, hitungan ini dibatasi maksimal 2 jalur bersamaan agar permintaan lain tetap lancar (lihat [ADR-11](06-arsitektur.md#keputusan-arsitektur)).
3. **Jadwalkan.** Sebar resep ke hari di dalam bloknya: resep paling cepat busuk dimasak dulu, lalu isi hari tanpa hewani, lalu hari dengan energi terendah. Seri diputus menurut kode resep.
4. **Periksa ulang.** Verifikator terpisah menghitung ulang semua batas dari nol.
5. **Beri status.** `CUKUP`, `SEBAGIAN`, `TIDAK_LAYAK`, atau `KATALOG_KURANG`.

Bila penjadwalan atau verifikator gagal, API menjawab 504 `SOLVER_LAMA` dengan `rincian.sebab = "VERIFIKASI"`, dan HP memakai menu cadangan (atlas).

## Blok belanja

| Keadaan | Hari belanja | Blok |
|---|---|---|
| Telur boleh, dengan atau tanpa kulkas | 1, 4 | 3 dan 4 hari |
| Telur dibuang, ada kulkas | 1, 3, 5 | 2, 2, dan 3 hari |
| Telur dibuang, tanpa kulkas | 1, 3, 5, 7 | 2, 2, 2, dan 1 hari |

Sebuah resep hanya boleh dimasak pada hari ke-k sesudah belanja bila k tidak melebihi daya simpan **terpendek** bahannya. Kulkas tidak menghapus batas ini: ayam dan daging mentah hanya tahan 1–2 hari, dan ikan berlemak seperti kembung dan lele 1–3 hari ([foodsafety.gov](https://www.foodsafety.gov/food-safety-charts/cold-food-storage-charts)).

Rancangan ini memakai batas 1–2 hari untuk semuanya; hari berikutnya mengandalkan telur. Karena itu jumlah hari belanja ditentukan terutama oleh telur, bukan kulkas ([buktinya di bawah](#hasil-spike)).

## Satu porsi

Satu baris `resep` adalah satu sajian untuk anak **ASI** di kelompok usianya (porsi 1,0). Solver memilih porsi 1,0 atau 1,5; anak non-ASI juga boleh 2,0. Porsi hati tidak pernah dikalikan.

| Usia | Slot sehari, ASI | Slot sehari, non-ASI |
|---|---|---|
| 6–8 bulan | 2 utama, 1 selingan | 3 utama, 1 selingan |
| 9–11 bulan | 3 utama, 1 selingan | 4 utama, 1 selingan |
| 12–23 bulan | 3 utama, 2 selingan | 4 utama, 2 selingan |

Semua angka slot dan porsi ASUMSI, dicocokkan dengan pedoman PMBA. Pada spike dengan Rp18.000 per hari, porsi dan slot ini memberi energi anak non-ASI 96–100% dari target bila ada kulkas, dan 81–100% bila tidak, untuk anak tanpa alergi atau alergi telur.

## Formulasi

**Himpunan:** resep `r`, bahan `i`, blok `b` dengan panjang `D_b`, kemasan `k` milik penawaran, nutrien `n`.

**Variabel**

| Variabel | Jenis | Arti |
|---|---|---|
| `y[r,s,b]` | bulat, 0–2 | Berapa kali resep `r` porsi `s` dimasak di blok |
| `p[k,b]` | bulat ≥ 0 | Kemasan yang dibeli |
| `c[i,b]` | ≥ 0 | Sisa bahan yang dibawa ke blok berikutnya; nol bila daya simpannya tidak sampai akhir blok itu |
| `d[n,b]` | ≥ 0 | Kekurangan nutrien |
| `h[b]`, `m[b]` | ≥ 0 | Hari tanpa pangan hewani; makan utama yang kurang dari minimum usianya |
| `w[a]` | biner | Alergen `BELUM_PERNAH` yang dipakai |
| `u[b]`, `q[g]`, `v` | biner, biner, bulat | Hewani di hari belanja, jenis hewani terpakai, kekurangan variasi |

**Kendala keras**

| Kendala | Bentuk |
|---|---|
| Uang total | Σ harga × `p` ≤ anggaran harian × 7. Satu hari boleh lebih, karena bahan dibeli per kemasan |
| Uang per belanja | Σ harga × `p[·,b]` ≤ kas per belanja, untuk tiap `b` |
| Bahan cukup | pemakaian ÷ BDD ≤ isi kemasan dibeli + sisa sebelumnya + stok rumah |
| Slot makan | jumlah resep utama ≤ slot utama × `D_b`; sama untuk selingan |
| Daya simpan | jumlah resep berdaya simpan ≤ t per blok ≤ slot × t, untuk t = 1 sampai `D_b` − 1; berlaku dengan atau tanpa kulkas |
| Alergen baru | Σ `w[a]` ≤ 1 per rencana |
| Minyak | ≤ 10 g per hari, dijamin oleh batas per sajian **sesudah dikali porsi**: resep utama ≤ 10 ÷ slot utama, selingan tanpa minyak tambahan |
| Energi | ≤ 1,2 × target × `D_b` (ASUMSI) |
| Vitamin A praform | ≤ 600 mcg per hari dari hati, telur, **dan minyak terfortifikasi**; hati ≤ 8 g per sajian, sekali seminggu, dan verifikator harian |
| Seng | ≤ 5 mg (6–11 bulan) atau 7 mg (12–23 bulan) per hari |
| Pengulangan | tiap resep ≤ 2× seminggu, semua porsinya digabung |

Menu kosong selalu memenuhi semua kendala keras, jadi model tidak pernah mustahil (*infeasible*). Itu sebabnya status kelayakan wajib ada.

**Urutan prioritas bertingkat (tujuan leksikografis).** Tiap tahap dikunci sebelum tahap berikutnya, dengan toleransi kecil.

| Tahap | Minimalkan | Toleransi (ASUMSI) |
|---|---|---|
| 1 | Kekurangan energi dan protein | 0,01 |
| 2 | Hari tanpa hewani + kurang dari dua jenis hewani + ½ × makan utama yang kurang | 0 |
| 3 | Kekurangan nutrien bermasalah: zat besi, seng, dan folat; ditambah kalsium untuk 12–23 bulan | 0,02 |
| 4 | Biaya | |

Batas utama di setiap tahap dan pengecekan cadangan adalah jumlah langkah pencarian (`node_limit`, dikalibrasi di server demo pada tugas 3.3) agar masukan yang sama selalu memberi hasil sama (INV-08). Sebagai pengaman luar agar server tidak macet, dipasang batas waktu (`time_limit`): tahap 1 maks 2 detik, tahap 2–4 maks 0,8 detik (ASUMSI). Bila satu tahap terhenti karena batas langkah atau waktu, solusi tahap terakhir yang sah dipakai.

**Jangan memutuskan "tidak cukup" dari solusi yang belum selesai.** Pada spike, tahap 1 yang dihentikan di 0,8 detik pernah berhenti di 24% energi, padahal dengan 4 detik kasus serupa mencapai 100%. Karena itu `TIDAK_LAYAK` dan `KATALOG_KURANG` hanya boleh diberikan bila solver membuktikannya. Terhenti karena batas langkah atau waktu bukan bukti.

**Urutan keputusan di server:**

1. Tahap 1 berjalan sampai `node_limit` tahap 1 (pengaman waktu maks 2 detik). Bila energi dan protein ≥ 80%, lanjut ke tahap 2–4 (masing-masing memakai `node_limit` sendiri, pengaman waktu maks 0,8 detik).
2. Bila tidak, periksa apakah energi dan protein ≥ 80% mungkin **tanpa batas uang** sampai `node_limit` cek katalog (pengaman waktu maks 1 detik). Solver menyatakan mustahil (*infeasible*) → `KATALOG_KURANG`.
3. Cari biaya termurah yang mencapai 80%, dengan batas uang per belanja tetap berlaku, sampai `node_limit` biaya minimum (pengaman waktu maks 3 detik):
   - ketemu dan masih di dalam anggaran → pakai sebagai menu;
   - mustahil, atau batas bawah biayanya (`mip_dual_bound`) tersedia (tidak `None`) dan di atas anggaran → `TIDAK_LAYAK`;
   - selain itu → 504 `SOLVER_LAMA`, dan HP memakai atlas (dihitung saat build dengan batas lebih longgar).

## Target harian

| Kelompok | Energi, ASI | Energi, non-ASI | Protein, ASI | Protein, non-ASI | Zat besi | Seng | Folat | Kalsium |
|---|---|---|---|---|---|---|---|---|
| 6–8 bulan | 200 kkal | 600 kkal | 9 g | 15 g | 11 mg | 3 mg | 80 mcg | 270 mg |
| 9–11 bulan | 300 kkal | 700 kkal | 9 g | 15 g | 11 mg | 3 mg | 80 mcg | 270 mg |
| 12–23 bulan | 550 kkal | 900 kkal | 11 g | 20 g | 7 mg | 3 mg | 160 mcg | 650 mg |

- Energi: prinsip panduan PAHO/WHO, lihat [K-10](00-temuan-draf.md#k-10).
- Protein: 15 g dan 20 g adalah angka total sehari di AKG Permenkes 28/2019, termasuk ASI. Untuk anak ASI, bagian dari MPASI dipatok 9 g dan 11 g (ASUMSI). Memakai angka total untuk anak ASI menjatuhkan sebagian menu 6–8 bulan ke bawah 80% pada spike.
- Zat besi, seng, folat, kalsium: AKG Permenkes 28/2019, angka total sehari. Angkanya sudah dicocokkan dengan peraturannya; ahli gizi masih perlu menetapkan bagian dari MPASI.
- Folat dan kalsium masuk karena draf sendiri menyebutnya sebagai nutrien bermasalah; lihat [K-17](00-temuan-draf.md#k-17).

Energi non-ASI adalah kebutuhan total. Juknis pemantauan MP-ASI Kemenkes halaman 24 menghitung susu terpisah: 1–2 gelas 250 ml sehari. Target di atas belum dikurangi energi susu, jadi `TIDAK_LAYAK` bisa muncul terlalu cepat untuk anak yang minum susu. Simpan pengurangnya sebagai satu parameter, `energi_susu_kkal`, bernilai 0 (ASUMSI) sampai ahli gizi menetapkannya. Menu tidak menggantikan susu, dan aplikasi menyarankan bertanya ke petugas.

## Status kelayakan (ambang ASUMSI)

| Status | Syarat | Pesan untuk pengasuh |
|---|---|---|
| `CUKUP` | Energi dan protein ≥ 95%, [makan utama minimum](09-mesin-klinis.md#gerbang-pangan-menurut-usia) dan pangan hewani setiap hari, zat besi dan seng ≥ 80% | Menu siap |
| `SEBAGIAN` | Energi dan protein ≥ 80% | Sebut setiap yang kurang, energi lebih dulu: "Energi dan zat besi belum cukup. Tanyakan ke petugas gizi." |
| `TIDAK_LAYAK` | Energi atau protein < 80% karena uang, terbukti | "Uang belanja belum cukup. Perlu sekitar RpX per hari." |
| `KATALOG_KURANG` | Energi atau protein < 80% walau batas uang dilepas, terbukti | "Bahan yang cocok belum tersedia", beserta sebabnya |

Kekurangan folat dan kalsium ditampilkan tetapi tidak menurunkan status, karena sebagian besar datang dari ASI atau susu yang tidak tercatat.

**`anggaran_minimum_rp`** adalah biaya termurah dari langkah 3, dibagi 7 lalu dibulatkan ke atas ke Rp500, **per hari**. Bila belum ketemu solusi, nilainya `null` dan pesan tampil tanpa angka; bila yang mengikat adalah uang per belanja, itu yang disebut. Pada spike hasilnya Rp6.500–15.500 per hari. Karena pencarian dibatasi langkah atau waktu, angka ini batas atas, sehingga layar menulis "sekitar".

**Pada spike dengan Rp18.000 per hari, belum ada kasus yang mencapai `CUKUP`.** Anak ASI 6–11 bulan hanya mendapat 23–47% zat besi dan 20–46% kalsium; kelompok lain terhalang jumlah makan utama, hari tanpa hewani, atau seng.

Jadi `SEBAGIAN` adalah hasil yang wajar, sehingga kalimatnya harus tenang (sejalan dengan draf bahwa zat besi sulit penuh dari pangan segar murah). Uji ulang dengan nilai TKPI sebelum menetapkan ambang.

## Hasil spike

Yang disimpan hanya model akhirnya, di [uji/solver/model.py](uji/solver/model.py). SciPy 1.18.1, HiGHS (setelan bawaan), satu proses di laptop pengembang. Resep, gizi, dan harga **sintetis**; angka ini menguji struktur dan kecepatan, bukan kecukupan gizi.

| Model | Kasus | Tanpa solusi | Melanggar batas | Waktu | Catatan |
|---|---|---|---|---|---|
| Gizi, anggaran, dan variasi semuanya keras | 384 | 198 | | | Tidak layak dipakai |
| Gram bahan per minggu, lunak | 576 | 0 | 0 | p95 84 ms | Cepat, tetapi hasilnya bukan masakan |
| Resep × hari | 54 | 0 | 0 | median 1,5–2,0 s | 27 kasus tidak tuntas semua tahap; hasil bisa buruk |
| Resep × blok, model awal | 144 | 0 | 0 | p95 2,4–2,7 s, maks 3,2 s | Minyak sampai 18 g per hari; ikan boleh 3 hari di kulkas |
| Resep × blok, dengan dan tanpa kulkas | 81 | 0 | 0 | maks 3,2 s | |
| Batas minyak per blok, bukan per resep | 36 | 0 | 12 | maks 3,2 s | Batas harian terlewati saat dijadwalkan |
| Hati 12 g, vitamin A minyak diabaikan | 162 | 0 | 10 | maks 4,4 s | Hati bersama telur melewati 600 mcg |
| **Resep × blok, model akhir (dipilih)** | 120 | 0 | 0 | median 2,2 s, p95 3,3 s, maks 4,6 s | Porsi, pengulangan 2×, makan utama minimum, daya simpan, minyak, hati 8 g, vitamin A minyak, folat, kalsium, kas, alergen baru |

Model akhir mencakup tiga usia, ASI dan non-ASI, dengan dan tanpa kulkas, tiga pola alergi, tiga anggaran, dan satu kasus dengan tiga alergen baru. 
Urutan keputusan di atas diuji terpisah pada 144 kasus dengan empat anggaran, Rp6.000 sampai Rp18.000:

| Hasil | Kasus |
|---|---|
| Menu | 66, tujuh di antaranya baru ditemukan di langkah 3 |
| `TIDAK_LAYAK` | 16 |
| `KATALOG_KURANG` | 48, semuanya anak dengan empat alergi |
| 504, memakai atlas | 14 |

Yang terlama 6,3 detik. Jumlah 504 bergantung pada kecepatan mesin, jadi ukur ulang di server demo. Uji ini memeriksa keputusannya saja; tahap 2–4 diuji di 120 kasus di atas.

**Jumlah hari belanja.** Hari tanpa pangan hewani dalam seminggu, Rp18.000 per hari, rentang dari enam kelompok (tiga usia, ASI dan non-ASI):

| Kondisi | Tanpa alergi | Alergi telur | Alergi telur, ikan, sapi, kedelai |
|---|---|---|---|
| Kulkas, belanja 2× | **0** | 3 | 5 |
| Kulkas, belanja 3× | tidak diuji | **1–2** | 5 |
| Tanpa kulkas, belanja 2× | **0–2** | 5 | 5 |
| Tanpa kulkas, belanja 4× | 0–3 | **3–4** | 5 |

Tanpa kulkas dan telur boleh, belanja dua kali memberi gizi lebih baik pada anggaran rendah, dan hampir sama pada Rp18.000. Rata-rata enam kelompok:

| Anggaran per hari | Belanja 2×: energi atau protein terendah, hari tanpa hewani | Belanja 4× |
|---|---|---|
| Rp9.000 | 86%, 1,7 hari | 73%, 4,0 hari |
| Rp12.000 | 94%, 0,8 hari | 87%, 3,2 hari |
| Rp18.000 | 95%, 0,3 hari | 99%, 1,2 hari |

Penyebabnya: belanja lebih sering berarti kemasan terkecil lebih sering dibeli, dan uang per belanja lebih kecil. Keluarga dengan uang paling sedikit paling dirugikan. Karena itu belanja lebih dari dua kali hanya dipakai bila telur dibuang.

**Anak dengan empat alergi** hanya mencapai 34–79% energi berapa pun anggarannya, karena resep sintetis yang tersisa terlalu sedikit. Itu masalah katalog, bukan solver. Dengan pengulangan paling banyak 2×, resep utama yang bebas telur, ikan, sapi, dan kedelai harus berjumlah cukup untuk mengisi seminggu:

| | 6–8 bulan | 9–23 bulan |
|---|---|---|
| Anak ASI | **7** (14 makan) | **11** (21 makan) |
| Anak non-ASI | 11 (21 makan) | 14 (28 makan) |

Angka untuk anak ASI adalah syarat kurasi di fase 3. Bila hanya itu yang tercapai, anak non-ASI dengan empat alergi tetap bisa mendapat `KATALOG_KURANG`, dan itu dicatat sebagai batas yang diketahui.

**Jumlah resep.** Fase 1: 12 per kelompok usia, yaitu 8 utama dan 4 selingan. Dengan jumlah ini `SEBAGIAN` akan sering muncul, dan itu wajar. Fase 3: 21 per kelompok usia, yaitu 14 utama dan 7 selingan, supaya seminggu bisa terisi dengan pengulangan paling banyak 2×. Resep 6–8 bulan harus memuat minimal 75 kkal per porsi; di bawah itu, energi anak non-ASI mentok di sekitar 89% dari target.

**Batas bukti ini:** 16 bahan dan kurang dari 60 resep sintetis. Dengan 40 bahan dan resep asli, ukur ulang. Kadar vitamin A hati ayam (4.957 mcg per 100 g) cocok dengan salinan TKPI 2017. Kadar minyak (13,5 mcg per gram) cocok dengan angka BPOM di hasil pencarian; teks SNI 7709 belum dibuka, jadi tetap PERLU VERIFIKASI.

## Katalog 40 bahan

Kolom **Tahan** adalah hari tanpa kulkas / dengan kulkas (ASUMSI, PERLU VERIFIKASI). Angka 1 berarti hanya boleh dimasak pada hari belanja. `7+` disimpan sebagai 30. Nilai gizi sengaja tidak dicantumkan: salin dari TKPI beserta kodenya, jangan dari ingatan.

**TKPI tidak cukup sendirian.** Tabelnya tidak punya kolom folat, dan seng hati ayam tertulis 0,0, yang hampir pasti data kosong. Ambil folat dan angka yang janggal dari sumber kedua, misalnya [USDA FoodData Central](https://fdc.nal.usda.gov/), dan catat sumbernya per nilai. Angka 0 pada pangan hewani diperlakukan sebagai "tidak ada data".

**Dua puluh bahan pertama** (fase 1): beras, kentang, ubi_kuning, telur_ayam, ayam_daging, hati_ayam, sapi_giling, kembung, lele, tempe, tahu, kacang_hijau, bayam, wortel, labu_kuning, tomat, pisang, pepaya, minyak_sawit, bawang. Keenam warung mendapat minimal satu bahan.

**Yang boleh ditinggalkan bila waktu habis:** telur_puyuh, hati_sapi, nila, teri_segar, brokoli, kangkung, daun_kelor, alpukat, mangga, santan_segar.

| No | Kode | Kelompok | Alergen | Tahan | Catatan |
|---|---|---|---|---|---|
| 1 | beras | Pokok | | 7+ / 7+ | |
| 2 | kentang | Pokok | | 7 / 14 | |
| 3 | ubi_kuning | Pokok | | 7 / 7 | |
| 4 | singkong | Pokok | | 2 / 4 | Harus matang sempurna |
| 5 | jagung_kuning | Pokok | | 2 / 4 | Lumatkan |
| 6 | tepung_beras | Pokok | | 7+ / 7+ | |
| 7 | telur_ayam | Hewani, telur | TELUR | 7 / 21 | Matang penuh |
| 8 | telur_puyuh | Hewani, telur | TELUR | 7 / 21 | Matang penuh, belah |
| 9 | ayam_daging | Hewani, unggas | | 1 / 2 | |
| 10 | hati_ayam | Hewani, unggas | | 1 / 2 | Maks 8 g, sekali seminggu |
| 11 | sapi_giling | Hewani, daging | | 1 / 2 | |
| 12 | hati_sapi | Hewani, daging | | 1 / 2 | Hitung batas vitamin A dari TKPI; berbagi kuota hati |
| 13 | kembung | Hewani, ikan | IKAN | 1 / 2 | Buang duri |
| 14 | lele | Hewani, ikan | IKAN | 1 / 2 | Buang duri |
| 15 | nila | Hewani, ikan | IKAN | 1 / 2 | Buang duri |
| 16 | tongkol | Hewani, ikan | IKAN | 1 / 2 | Harus sangat segar |
| 17 | teri_segar | Hewani, ikan | IKAN | 1 / 2 | Haluskan |
| 18 | udang | Hewani, krustasea | KRUSTASEA | 1 / 2 | |
| 19 | tempe | Nabati | KEDELAI | 2 / 5 | |
| 20 | tahu | Nabati | KEDELAI | 1 / 3 | |
| 21 | kacang_hijau | Nabati | | 7+ / 7+ | Lumatkan |
| 22 | kacang_merah | Nabati | | 7+ / 7+ | Rebus sampai lunak |
| 23 | kacang_tanah_halus | Nabati | KACANG_TANAH | 7 / 7+ | Hanya bentuk halus |
| 24 | bayam | Sayur | | 1 / 3 | |
| 25 | wortel | Sayur | | 5 / 14 | |
| 26 | labu_kuning | Sayur | | 7 / 14 | |
| 27 | labu_siam | Sayur | | 5 / 10 | |
| 28 | buncis | Sayur | | 3 / 7 | |
| 29 | brokoli | Sayur | | 2 / 5 | |
| 30 | tomat | Sayur | | 4 / 7 | |
| 31 | kangkung | Sayur | | 1 / 3 | |
| 32 | daun_kelor | Sayur | | 1 / 3 | |
| 33 | pisang | Buah | | 4 / 5 | |
| 34 | pepaya | Buah | | 3 / 5 | |
| 35 | alpukat | Buah | | 3 / 5 | |
| 36 | jeruk | Buah | | 7 / 14 | |
| 37 | mangga | Buah | | 4 / 7 | |
| 38 | minyak_sawit | Lemak | | 7+ / 7+ | Terfortifikasi; maks 10 g per hari |
| 39 | santan_segar | Lemak | | 1 / 2 | |
| 40 | bawang | Bumbu | | 7+ / 7+ | Bawang merah dan putih |

Kode ini menjadi nilai `bahan.kode`. Produk turunan yang bisa muncul di warung (terasi, petis, rebon, kecap, kaldu bubuk) tetap mendapat baris di tabel `bahan` beserta alergennya, tetapi tanpa penawaran dan tanpa resep. Dengan begitu reaksi terhadap terasi bisa dicatat, dan resep baru yang memakainya langsung tersaring.

### Enam pedagang sintetis

| Kode | Nama | Jenis |
|---|---|---|
| sayur-bu-rina | Warung Sayur Bu Rina | SAYUR |
| ikan-pak-dedi | Lapak Ikan Pak Dedi | IKAN |
| telur-barokah | Peternak Telur Barokah | TELUR |
| sembako-sari | Warung Sembako Sari | SEMBAKO |
| daging-pak-jaya | Kios Ayam dan Daging Pak Jaya | DAGING |
| buah-bu-nining | Lapak Buah Bu Nining | BUAH |

Untuk MVP, tiap bahan-kemasan diambil dari penawaran termurah yang berlaku. **Berlaku** berarti: `versi_harga` sama dengan versi paket HARGA yang aktif, `tersedia`, dan `berlaku_sampai > now()`. Memperbarui harga berarti menambah satu set baris dengan versi baru, bukan menimpa yang lama; harga lama masih dirujuk pesanan. Saat memeriksa persetujuan, harga dibandingkan lewat pedagang, bahan, dan kemasan, bukan lewat `penawaran_id`. Optimasi antarwarung dan ongkos jalan ditunda.

## Invarian

Aturan mutlak yang tidak pernah boleh dilanggar hasil menu. Semua dicek ulang oleh verifikator terpisah pada setiap rencana dan diuji acak di CI.

| ID | Invarian |
|---|---|
| INV-01 | Tidak ada bahan beralergen, curiga, atau dihindari, termasuk lewat resep |
| INV-02 | Belanja ≤ kas per belanja dan ≤ anggaran tujuh hari, dalam rupiah bulat |
| INV-03 | Vitamin A praform dan seng ≤ batas atas setiap hari |
| INV-04 | Pemakaian ≤ pembelian + stok; tidak ada bahan lewat daya simpan |
| INV-05 | Kemasan bilangan bulat; gizi dari BDD, biaya dari berat kotor |
| INV-06 | Anggaran naik tidak memperburuk tahap 1, di luar toleransi |
| INV-07 | Menambah alergi tidak memperbaiki tahap 1, di luar toleransi |
| INV-08 | Masukan dan versi harga sama menghasilkan rencana sama |
| INV-09 | `TIDAK_LAYAK` dan `KATALOG_KURANG` tidak bisa menjadi pesanan |
| INV-10 | Setiap masukan sah menghasilkan status, atau 504 yang mengalihkan HP ke atlas |
| INV-11 | Paling banyak satu alergen `BELUM_PERNAH` dalam satu rencana |
| INV-12 | Resep sesuai kelompok usia dan tekstur; `CUKUP` hanya bila makan utama minimum terpenuhi setiap hari |
| INV-13 | Minyak ≤ 10 g per hari; hati ≤ 8 g per sajian dan sekali seminggu |

**Cara menjaga hasil tetap sama (`INV-08`):**
- Pakai batas langkah (`node_limit`, dipetakan SciPy `1.18.1` ke `mip_max_nodes` HiGHS) sebagai batas utama di tiap tahap dan pengecekan < 80% (dikalibrasi di tugas 3.3); `time_limit` hanya pengaman luar agar kecepatan CPU tidak mengubah hasil.
- Periksa solusi lewat `r.x is not None`, bukan hanya `r.status in (0, 1)`: saat `node_limit` tercapai, SciPy `1.18.1` mengembalikan `status == 4` (HiGHS Status 16) meski solusi sah tetap ada di `r.x`. Jika `r.x is None`, `r.mip_dual_bound` juga `None` dan wajib dicek sebelum dibandingkan dengan anggaran.
- Kirim kamus `options` baru di tiap panggilan (SciPy mengubahnya di tempat) dan jangan kirim `threads` (memicu `RuntimeWarning` dan bisa gagal dengan galat *global scheduler* HiGHS bila nilainya berbeda dari inisialisasi awal).
- Simpan hasilnya saja per kunci masukan (SHA-256 dari kendala terurut ditambah versi katalog, harga, dan aturan); setiap sesi tetap mendapat baris `rencana` sendiri agar ID sesi lain tidak pernah keluar.

## Menjelaskan hasil ke pengasuh

- Sebut kekurangan dengan kata, bukan persen.
- Sebut alasan bahan hanya bila datanya ada: "Kembung: protein hewani termurah pekan ini."
- "Tambah RpX per hari" berasal dari perhitungan ulang, bukan perkiraan.
- Takaran memakai sendok makan dan potong; disimpan di `resep_bahan.takaran_rt` dan dikurasi bersama resep.
