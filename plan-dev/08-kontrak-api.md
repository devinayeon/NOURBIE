# 08. Kontrak API

**Inti untuk tim non-teknis:** Dokumen ini adalah kesepakatan cara HP berbicara dengan server, termasuk apa yang dikirim, apa yang dibalas, dan pesan saat gagal.

Alamat dasar: `https://<host>/v1`, format JSON UTF-8. Setiap panggilan memakai `Authorization: Bearer <token sesi>`, kecuali halaman mitra, `/sehat`, dan `/sim/webhook` (tanda tangan digital HMAC). Kontrak final dicetak otomatis oleh FastAPI sebagai OpenAPI 3.1 lalu diubah menjadi tipe TypeScript dan aturan Zod v4 lewat `@hey-api/openapi-ts` (lihat [06-arsitektur.md](06-arsitektur.md#tech-stack)).

## Daftar endpoint

Kolom **Aman diulang** (*idempoten*) berarti panggilan yang sama boleh dikirim ulang saat sinyal putus tanpa membuat data ganda.

| Metode dan jalur | Fitur | Guna | Aman diulang |
|---|---|---|---|
| `POST /v1/sesi` | F-01 | Buat sesi demo, catat izin data | Tidak |
| `DELETE /v1/sesi` | F-17 | Hapus sesi dan semua turunannya | Ya |
| `GET /v1/paket` | F-18 | Daftar jenis, versi, SHA-256, `versi_minimum`, pengesah | Ya |
| `GET /v1/paket/{jenis}/{versi}` | F-06, F-18 | Isi satu paket | Ya |
| `POST /v1/rencana` | F-07 | Susun menu | Aman diulang; tiap panggilan mendapat `id` baru |
| `GET /v1/rencana/{id}` | F-08 | Ambil ulang rencana | Ya |
| `POST /v1/asisten/tafsir` | F-09 | `teks` atau `perubahan[]` menjadi menu usulan | Tidak |
| `POST /v1/bahan-dilarang` | F-08, F-11 | Laporkan bahan yang memicu reaksi atau alergi baru | Ya |
| `POST /v1/snapshot` | F-10 | Bekukan isi pesanan yang akan disetujui | Tidak |
| `POST /v1/persetujuan` | F-10 | Setujui atau tolak | Ya, `Idempotency-Key` |
| `GET /v1/pesanan` | F-11 | Daftar pesanan sesi | Ya |
| `POST /v1/pesanan/{id}/batal` | F-11 | Batalkan | Ya |
| `POST /v1/pesanan/{id}/item/{item_id}/lewati` | F-11 | "Lanjut tanpa ini" | Ya |
| `GET /v1/rujukan` | F-12 | Status rujukan | Ya |
| `POST /v1/persetujuan/{kunci_idempotensi}/tarik` | F-10, F-12 | Tarik rujukan atau pesanan, walau permintaannya belum sampai | Ya |
| `POST /v1/rujukan/{id}/kirim-ulang` | F-12 | Coba kirim lagi dengan `event_id` yang sama | Ya |
| `GET /m/{token}` | F-13 | Halaman mitra. Untuk TPG hanya kode dan tombol "Buka" | Ya |
| `POST /m/{token}/aksi` | F-13 | Tindakan mitra | Ya, lewat `versi` |
| `POST /sim/webhook/{peran}` | F-15 | Penerima simulasi | Ya, lewat `event_id` |
| `GET /sehat` | F-18 | Pemeriksaan hidup | Ya |

## Contoh isi

### `POST /v1/sesi`

```json
{ "mode": "DEMO", "versi_izin_data": "2026-12-01", "izin_data_pada": "2026-12-23T06:50:00Z" }
```

`versi_izin_data` bernilai `CONTOH` bila pengguna hanya menekan "Coba contoh"; `izin_data_pada` lalu berisi waktu tombol itu ditekan.

Jawaban 201:

```json
{ "token": "nb_9f3c...", "kedaluwarsa_at": "2026-12-24T06:51:00Z" }
```

### `POST /v1/rencana`

Tidak ada nama, tanggal lahir, berat, atau tingkat hasil di permintaan ini. `bahan_dihindari` memuat bahan yang tidak disukai dan bahan curiga tanpa membedakan keduanya.

```json
{
  "kelompok_usia": "9-11",
  "minum_asi": true,
  "menu_diizinkan": true,
  "triase_berlaku_sampai": "2026-12-30T00:00:00Z",
  "versi_aturan": "klinis-1.0.0",
  "anggaran_harian_rp": 18000,
  "kas_per_belanja_rp": 70000,
  "punya_kulkas": false,
  "alergen_dibuang": ["KRUSTASEA"],
  "alergen_belum_pernah": [],
  "bahan_dihindari": [],
  "stok_rumah": [{ "bahan": "beras", "gram": 500 }],
  "mulai": "2026-12-24"
}
```

Jawaban 200 (dipotong; angka ilustratif):

```json
{
  "id": "6f0e8f0a-1111-4a6b-9c55-0d5a2b1c7e01",
  "status_kelayakan": "SEBAGIAN",
  "sumber": "LANGSUNG",
  "total_rp": 121800,
  "batas_rp": 126000,
  "versi_harga": 12,
  "harga_per": "2026-12-21",
  "kekurangan": [{ "nutrien": "BESI_MG", "tingkat": "BELUM_CUKUP" }],
  "hari": [
    {
      "tanggal": "2026-12-24",
      "sajian": [
        { "slot": "UTAMA", "resep": "bubur-kembung-bayam", "porsi": 1.0 },
        { "slot": "SELINGAN", "resep": "pisang-lumat", "porsi": 1.0 }
      ]
    }
  ],
  "belanja": [
    {
      "tanggal": "2026-12-24",
      "pedagang": "ikan-pak-dedi",
      "subtotal_rp": 10500,
      "item": [{ "penawaran_id": 41, "bahan": "kembung", "nama": "Kembung segar", "kemasan": "250 g", "jumlah": 1, "harga_rp": 10500 }]
    }
  ],
  "anggaran_minimum_rp": null,
  "kedaluwarsa_at": "2026-12-23T11:00:00Z"
}
```

`mulai` bawaannya besok. Bila batas pesan untuk besok sudah lewat, server menggesernya ke hari pertama yang masih bisa dipesan dan mengembalikan tanggal yang dipakai. Server juga membuang semua bahan di `sesi.bahan_dilarang`, walau tidak disebut di permintaan.

`kedaluwarsa_at` adalah batas pesan warung yang paling awal; pada contoh ini pukul 18.00 WIB sehari sebelum belanja pertama. `item[].bahan` dipakai HP untuk mencocokkan reaksi dan alergi dengan belanjaan saat tanpa sinyal.

`porsi` adalah pengali takaran resep: 1,0 berarti satu sajian anak ASI. `anggaran_minimum_rp` dinyatakan **per hari**.

`TIDAK_LAYAK` mengisi `anggaran_minimum_rp` dan mengosongkan `belanja`. `KATALOG_KURANG` mengisi `penyebab`.

Permintaan dengan kendala dan versi data yang sama memakai hasil hitung yang tersimpan, selama semua penawarannya masih tersedia dan berlaku. Tanpa syarat itu, menu yang memuat bahan habis akan terus kembali. Jawabannya selalu mendapat `id` baru milik sesi pemanggil.

### `POST /v1/asisten/tafsir`

```json
{
  "rencana_id": "6f0e8f0a-1111-4a6b-9c55-0d5a2b1c7e01",
  "triase_berlaku_sampai": "2026-12-30T00:00:00Z",
  "teks": "anak tidak suka ikan, di rumah masih ada 3 telur"
}
```

Jawaban 200:

```json
{
  "dipahami": [
    { "jenis": "HINDARI_BAHAN_KELOMPOK", "nilai": "IKAN" },
    { "jenis": "SUDAH_PUNYA", "bahan": "telur_ayam", "jumlah": 3, "satuan": "butir" }
  ],
  "tidak_dipahami": [],
  "tanda_bahaya": false,
  "usulan": {
    "rencana_id": "0a7d5c3e-2222-4f1d-8b1a-7f6e5d4c3b02",
    "status_kelayakan": "SEBAGIAN",
    "banding": { "selisih_rp": -6200, "hari_hewani": [7, 7], "bahan_keluar": ["kembung"], "bahan_masuk": ["ayam"] }
  },
  "sumber_tafsir": "AI"
}
```

`triase_berlaku_sampai` berasal dari penapisan terakhir di HP, karena hasil rencana induknya mungkin sudah kedaluwarsa. Bila `rencana.server_id` di HP kosong, HP memanggil `POST /v1/rencana` lebih dulu.

Isi `banding` dihitung kode dari dua rencana. LLM hanya mengisi `dipahami` dan `tidak_dipahami`.

Tombol cepat mengirim `perubahan[]` sebagai ganti `teks`, dan LLM tidak dipanggil:

```json
{
  "rencana_id": "6f0e8f0a-1111-4a6b-9c55-0d5a2b1c7e01",
  "triase_berlaku_sampai": "2026-12-30T00:00:00Z",
  "perubahan": [{ "jenis": "UBAH_ANGGARAN", "nilai": 14400 }]
}
```

"Lebih murah" berarti 80% dari anggaran sekarang (ASUMSI).

### `POST /v1/bahan-dilarang`

```json
{ "bahan": ["udang", "terasi"], "alergen": ["KRUSTASEA"] }
```

Server meluaskan `alergen` menjadi semua bahan yang mengandungnya lewat `bahan_alergen`, lalu menyimpan **kode bahannya**: lapor kembung dan `IKAN` berarti lele ikut dilarang. Sesudah itu server menambah daftar di sesi, menggugurkan snapshot yang memuatnya, membatalkan item pesanan yang belum diambil, dan mengantre pemberitahuan ke warung. Jawabannya memuat item yang sudah telanjur diambil. Daftar ini hanya bertambah; tidak ada endpoint penghapusnya.

### `POST /v1/snapshot`

```json
{
  "jenis": "PESANAN",
  "rencana_id": "6f0e8f0a-1111-4a6b-9c55-0d5a2b1c7e01",
  "cara_ambil": "AMBIL_SENDIRI",
  "cara_bayar": "BAYAR_DI_WARUNG"
}
```

Ditolak bila rencana kedaluwarsa (410), status kelayakannya `TIDAK_LAYAK` atau `KATALOG_KURANG` (422), memuat bahan di `sesi.bahan_dilarang` (422), atau sesi masih punya pesanan hidup (409).

Endpoint ini hanya untuk pesanan. Salinan beku rujukan dibuat di HP, supaya data anak tidak keluar sebelum pengasuh menekan "Kirim".

Jawaban 201:

```json
{
  "id": "b7c1d2e3-3333-4c4c-9d9d-1a2b3c4d5e6f",
  "isi_teks": "{\"anggaran_7_hari_rp\":126000,\"total_rp\":121800}",
  "hash": "9b0c4f0f5d0b0a4f6f1f2f3f4f5f6f7f8f9fafbfcfdfeff0f1f2f3f4f5f6f7f8",
  "kedaluwarsa_at": "2026-12-23T07:15:00Z"
}
```

### `POST /v1/persetujuan`

Header `Idempotency-Key: <uuid>`.

```json
{
  "snapshot_id": "b7c1d2e3-3333-4c4c-9d9d-1a2b3c4d5e6f",
  "hash": "9b0c4f0f5d0b0a4f6f1f2f3f4f5f6f7f8f9fafbfcfdfeff0f1f2f3f4f5f6f7f8",
  "keputusan": "SETUJU"
}
```

Jawaban 201 untuk pesanan:

```json
{ "pesanan": [{ "id": "c1d2e3f4-4444-4d4d-8e8e-2b3c4d5e6f70", "kode": "NB-7K2M", "pedagang": "ikan-pak-dedi", "status": "MENUNGGU_PEDAGANG" }] }
```

Untuk rujukan, isi beku ikut di permintaan yang sama. Contoh ini dipotong; isi lengkapnya ada di [07-skema-data.md](07-skema-data.md#isi-snapshot):

```json
{
  "jenis": "RUJUKAN",
  "isi_teks": "{\"anak\":{\"jenis_kelamin\":\"P\",\"panggilan\":\"Adik\",\"usia_bulan\":10}}",
  "hash": "4d2a4f0f5d0b0a4f6f1f2f3f4f5f6f7f8f9fafbfcfdfeff0f1f2f3f4f5f6f7f8",
  "keputusan": "SETUJU"
}
```

Server memeriksa hash, skema, dan masa berlaku, lalu menyimpan snapshot, persetujuan, rujukan, dan antrean kirim dalam satu transaksi. Menolak rujukan tidak memanggil server.

**Urutan pemeriksaan, wajib seperti ini:**

1. Kunci baris `sesi`, supaya dua permintaan dari sesi yang sama berjalan bergantian.
2. Cari `Idempotency-Key`. Bila ada dan isinya sama, kembalikan hasil tersimpan **walau snapshot sudah kedaluwarsa**. Bila kunci itu ada di `kunci_ditarik`, jawab 410 `PERSETUJUAN_DITARIK`; ini berlaku untuk pesanan dan rujukan.
3. Periksa status, hash, dan masa berlaku snapshot.
4. Periksa harga, stok, dan bahan terlarang.
5. Simpan persetujuan, pesanan atau rujukan, antrean kirim, dan audit, lalu perpanjang umur sesi.

Bila langkah 4 gagal, transaksi dibatalkan, lalu transaksi kedua menandai snapshot `GUGUR`. Menandainya di transaksi pertama akan ikut terhapus oleh pembatalan.

**Sesudah `SNAPSHOT_GUGUR`**, HP memanggil `POST /v1/rencana` lagi, baru `POST /v1/snapshot`. Snapshot baru dari rencana lama membekukan harga lama yang sama dan akan gugur terus.

Hash dihitung dari byte UTF-8 `isi_teks` persis seperti diterima, bukan dari JSON yang ditulis ulang.

### `POST /v1/persetujuan/{kunci_idempotensi}/tarik`

Tanpa isi. Endpoint ini mengunci baris `sesi` lebih dulu, seperti persetujuan, supaya keduanya tidak saling mendahului.

| Keadaan | Akibat |
|---|---|
| Rujukan sudah ada, termasuk yang `SELESAI` | Statusnya `DITARIK`, `isi_teks` dikosongkan, tautan petugas dicabut |
| Pesanan sudah ada | Pesanan yang belum `SIAP` dibatalkan |
| Belum ada | Kunci dicatat di `kunci_ditarik`; persetujuan yang datang terlambat dijawab 410 |

```json
{ "ditemukan": true, "sudah_dibuka": true, "pesanan_tidak_bisa_batal": [] }
```

`sudah_dibuka` dibaca dari `rujukan.dibuka_at`, jadi jawabannya sama walau dipanggil berulang.

### `GET /v1/pesanan`, `GET /v1/rujukan`

```json
{
  "pesanan": [{
    "id": "c1d2e3f4-4444-4d4d-8e8e-2b3c4d5e6f70", "kode": "NB-7K2M", "status": "DISANGGUPI", "versi": 2,
    "warung": { "nama": "Lapak Ikan Pak Dedi", "alamat": "Pasar simulasi, blok 3" },
    "tanggal_ambil": "2026-12-24", "batas_jawab_at": "2026-12-23T09:10:00Z", "total_rp": 10500, "bayar_rp": 10500,
    "item": [{ "id": 118, "bahan": "kembung", "nama": "Kembung segar", "kemasan": "250 g", "jumlah": 1, "status": "DISANGGUPI", "harga_akhir_rp": 10500, "dilewati": false }],
    "pesan_sampai": true,
    "tautan_simulasi": "https://host/m/xxxx"
  }]
}
```

```json
{ "rujukan": [{ "id": "d2e3f4a5-6666-4f4f-8a8a-3c4d5e6f7082", "kode": "RJ-3F9Q", "status": "TERKIRIM", "dibuka_at": null, "dibuat_at": "2026-12-23T07:05:00Z", "tautan_simulasi": "https://host/m/yyyy" }] }
```

`pesan_sampai` bernilai `false` bila `pengiriman.status` pesanan itu `MATI`; S-15 lalu menampilkan alamat warung.

`batal` dan `lewati` menjawab satu pesanan dengan bentuk yang sama. HP menyimpan setiap jawaban ke `status_server`.

### `POST /m/{token}/aksi`

```json
{ "aksi": "HARGA_NAIK", "item_id": 118, "harga_baru_rp": 12000, "versi": 1 }
```

`harga_baru_rp` adalah harga per kemasan. Pada `HARGA_NAIK` wajib diisi. Pada `SANGGUP` boleh kosong, artinya sama dengan harga yang disetujui; bila lebih murah, isi angkanya. `SANGGUP` dengan harga lebih mahal dijawab 422.

Aksi TPG `BUKA` membalas isi rujukan. Aksi ini boleh diulang selama tautannya hidup: status yang sudah `DIBUKA` atau `DITINDAKLANJUTI` tidak berubah, dan isinya dibalas lagi, supaya petugas yang kembali bisa menekan "Selesai". Isi itu tidak pernah ada di jawaban `GET`, supaya tautan yang diteruskan atau dipratinjau tidak langsung membuka data anak.

Aksi pedagang: `SANGGUP`, `HABIS`, `HARGA_NAIK`, `SIAP`, `DIAMBIL`. Aksi TPG: `BUKA`, `TINDAK_LANJUTI`, `SELESAI`. Aksi kader adalah P1 dan belum dirancang; kolom dan statusnya belum ada di skema.

### Webhook keluar

Header: `X-NB-Waktu`, `X-NB-Tanda` (HMAC-SHA256 dari `waktu.event_id.isi`).

```json
{ "event_id": "e5f6a7b8-5555-4e4e-9f9f-3c4d5e6f7081", "jenis": "PESANAN_BARU", "kode": "NB-7K2M", "versi": 1, "tautan": "https://host/m/xxxx" }
```

`tautan` disisipkan saat mengirim dan tidak disimpan di kolom `payload`. Cara membuat tokennya ada di [11-agen-dan-hitl.md](11-agen-dan-hitl.md#pengiriman-webhook).

`GET /v1/pesanan` dan `GET /v1/rujukan` memuat `tautan_simulasi` **hanya untuk sesi bermode DEMO**. S-15 meminta keduanya setiap 15 detik selama layar terbuka (ASUMSI); MVP tidak memakai notifikasi dorong.

## Galat

Panduan singkat kode HTTP: `200`/`201` berhasil, `401` sesi habis, `404` tidak ditemukan, `409` bentrok atau harga berubah, `410` kedaluwarsa, `422` isian ditolak, `429` terlalu sering, `503`/`504` AI atau hitung menu sedang sibuk.

Bentuk tunggal:

```json
{ "kode": "SNAPSHOT_GUGUR", "pesan": "Harga berubah. Periksa lagi sebelum memesan.", "id_permintaan": "req_01", "rincian": { "selisih_rp": 1500 } }
```

| HTTP | Kode | Kapan | Perilaku HP |
|---|---|---|---|
| 401 | `SESI_HABIS` | Token salah atau kedaluwarsa | Buat sesi baru; data HP tetap |
| 404 | `TIDAK_ADA` | Objek tidak ada **atau milik sesi lain** | Tampilkan "tidak ditemukan" |
| 409 | `SNAPSHOT_TIDAK_MENUNGGU` | Snapshot sudah diputuskan dengan kunci idempotensi lain, atau rujukan berisi sama sudah ada (`snapshot_rujukan_sekali`) | Ambil status terbaru |
| 409 | `SNAPSHOT_GUGUR` | Harga naik atau kedaluwarsa, bahan habis, atau alergi bertambah | Tampilkan selisih; "Perbarui harga" menyusun ulang menu, lalu minta setuju lagi |
| 409 | `HASH_BERBEDA` | Isi yang disetujui bukan isi yang tersimpan | Ambil snapshot baru |
| 409 | `PESANAN_MASIH_BERJALAN` | Sesi masih punya pesanan hidup | Tampilkan pesanan itu |
| 409 | `VERSI_BERUBAH` | Dua tindakan bersamaan | Muat ulang status |
| 409 | `SUDAH_SIAP` | Pesanan dibatalkan sesudah siap diambil | "Sudah disiapkan. Datang ke warung untuk membatalkan." |
| 410 | `KEDALUWARSA` | Rencana, snapshot (`SNAPSHOT_KEDALUWARSA` dari database), atau tautan mitra lewat waktu | Pesanan: "Perbarui menu dan harga". Rujukan: "Periksa anak lagi" |
| 410 | `PERSETUJUAN_DITARIK` | Persetujuan datang setelah pengasuh menariknya | Tandai "Ditarik" |
| 422 | `MENU_TIDAK_DIIZINKAN` | `menu_diizinkan` bukan `true`, atau triase kedaluwarsa | Kembali ke hasil |
| 422 | `BAHAN_DILARANG` | Rencana memuat bahan yang sudah dilaporkan | Susun ulang menu |
| 422 | `MENU_TIDAK_LAYAK` | Rencana `TIDAK_LAYAK` atau `KATALOG_KURANG` dicoba dipesan | Kembali ke menu |
| 422 | `ATURAN_DITARIK` | `versi_aturan` tidak dikenal atau punya `ditarik_pada`; hanya untuk `/v1/rencana`, tidak pernah menghalangi rujukan | Perbarui paket |
| 422 | `ISI_TIDAK_SAH` | Validasi gagal; penangan `RequestValidationError` di FastAPI membuang nilai masukan agar data anak tidak masuk log atau balasan (T-08) | Tandai kolom |
| 422 | `KUNCI_DIPAKAI_ISI_LAIN` | Kunci idempotensi sama, isi berbeda | Laporkan bug |
| 429 | `TERLALU_SERING` | Batas laju | Tunggu sesuai `Retry-After` |
| 503 | `AI_TIDAK_TERSEDIA` | Penyedia LLM gagal | Tampilkan tombol cepat |
| 504 | `SOLVER_LAMA` | Lewat batas langkah atau waktu, "uang belum cukup" belum terbukti, atau verifikator menolak (`rincian.sebab`) | Pakai atlas |

**Jam HP salah.** Bila header `Date` jawaban server berselisih lebih dari satu hari dengan jam HP, HP menampilkan "Tanggal HP salah. Betulkan di Pengaturan." sebagai ganti kalimat 410 dan 422. Tanpa itu, pengasuh diminta memperbarui menu berulang kali tanpa hasil.

`TIDAK_LAYAK` dan `KATALOG_KURANG` bukan galat. Keduanya jawaban 200.

## Batas

| Hal | Nilai (ASUMSI) |
|---|---|
| Rencana | 10 per menit per sesi |
| Asisten | 5 per menit, 30 per hari per sesi; teks maksimal 300 karakter |
| Ukuran isi | 32 KB |
| Batas hitung solver | Batas utama tiap tahap dan cek < 80%: `node_limit` (dikalibrasi di tugas 3.3). Pengaman waktu luar: tahap 1 maks 2 detik; tahap 2–4 maks 0,8 detik; cek katalog maks 1 detik; biaya minimum maks 3 detik |
| Snapshot pesanan | 15 menit, atau batas pesan pedagang bila lebih awal |
| Snapshot rujukan | Sampai triase kedaluwarsa |
