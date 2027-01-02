# NOURBIE

Panduan ringkas buat tim frontend, mobile, sama backend supaya bisa langsung sambungin aplikasi ke server yang udah online atau jalanin sendiri di laptop tanpa pusing nyari-nyari dokumen dulu. Kalau mau lihat spesifikasi klinis, skema tabel lokal HP, atau catatan rancangan arsitektur lebih dalam, semuanya udah rapi di folder `plan-dev/`.

## 1. Gambaran Proyek dan Isi Folder

Semua bagian NOURBIE ada dalam satu repo ini. Backend-nya udah jalan live di Heroku dan udah terisi data gizi Indonesia (`kurasi`), jadi tim frontend bisa langsung pakai tanpa harus install Python atau PostgreSQL dulu.

| Folder / File | Isinya | Jalan di mana |
| --- | --- | --- |
| `services/api/` | Backend REST/JSON (Python 3.12, FastAPI, `uv`, SQLAlchemy Core, Alembic, SciPy HiGHS, Google Gemini `google-genai`). Urus 20 endpoint API, penyusun menu 7 hari, asisten AI, sama portal mitra `/m/{token}`. | Live: `https://nourbie-api-351c5fc26ae0.herokuapp.com` (Swagger: `/docs`), lokal: `http://127.0.0.1:8000` |
| `apps/mobile/` | Aplikasi pengasuh (Expo, React Native, Expo Router, TypeScript). Sekarang UI-nya udah lengkap dengan data contoh di `src/data/`, siap disambungkan ke API & DB lokal HP. | Expo Web (`pnpm mobile:web`) atau HP/Emulator Android & iOS (`pnpm mobile:android`) |
| `apps/partner-preview/` | Preview tampilan HTML/CSS/JS halaman mitra (warung & petugas gizi). Desain dan aset SVG/font-nya udah disatukan ke backend di `services/api/templates/mitra.html` dan `services/api/static/mitra/`. | Versi nyatanya langsung dibuka lewat link `tautan_simulasi` (`/m/{token}`) dari backend |
| `data/` | Dataset terkurasi NOURBIE: 10 tabel WHO (8.800 baris CSV di `data/who/`), 45 bahan pangan Indonesia (`bahan_kurasi.json`), 81 resep MPASI (`resep_kurasi.json`), 43 harga pasar (`harga_kurasi.json`), 62 kalimat uji emas AI (`data/uji/`), plus `MANIFEST.json`. | Jangan diedit manual sembarangan, checksum-nya dikunci tes CI |
| `packages/kontrak/` | `openapi.json` berisi bentuk resmi semua request & response 20 endpoint backend. | Acuan tipe data frontend, dikunci tes drift `ekspor_openapi.py --check` |
| `tools/` | Skrip muat data (`muat_data.py`), validasi 5 domain data (`cek_data.py`), simulasi naik harga (`ubah_harga.py`), ekspor OpenAPI (`ekspor_openapi.py`), release Heroku (`rilis_heroku.py`), sama uji live Gemini (`uji_gemini_live.py`). | Jalan lewat terminal |
| `infra/`, `Dockerfile`, `heroku.yml` | Konfigurasi Docker Compose lokal (`infra/compose.yml`) dan container deploy Heroku (`Dockerfile`, `heroku.yml`). | Docker Desktop lokal / Heroku Container Stack |
| `plan-dev/` | Dokumen perancangan lengkap: skema DB lokal HP (`plan-dev/skema/hp.sql`), aturan mesin klinis WHO (`plan-dev/09-mesin-klinis.md`), dan acuan hitungan klinis (`plan-dev/uji/klinis/mesin.py`). | Referensi wajib buat bagian offline HP |

## 2. Yang Perlu Disiapin

Kalau kalian dari **tim frontend / mobile** dan cuma mau langsung nyambung ke server Heroku live, cukup pasang dua ini aja:
- Node.js 20+ dan `pnpm` (versi workspace sekarang `pnpm@12`)
- Browser modern (buat `pnpm mobile:web`) atau HP/Emulator Android (buat `pnpm mobile:android`)

Kalau kalian juga mau **nyalain backend sendiri di laptop** (misalnya buat debug lokal atau ubah endpoint):
- Python 3.12+ dan `uv`
- Docker Desktop (paling gampang buat nyalain PostgreSQL 18 + API + pekerja latar sekaligus)
- Git (dan Heroku CLI kalau butuh atur config var atau deploy ulang ke Heroku)

## 3. Cara Mulai (Langsung Pakai Heroku Live atau Setup Lokal)

### Jalur A – Paling Cepat buat Tim Frontend (Langsung Pakai Server Live)

Server staging Heroku udah nyala terus di `https://nourbie-api-351c5fc26ae0.herokuapp.com`. Izin akses browser (CORS) udah dibuka otomatis buat semua alamat `http://localhost:*` dan `http://127.0.0.1:*`, jadi aman dipakai dari Expo Web maupun Android/iOS tanpa pusing ngatur IP laptop lagi.

Langkah 1 – Pastikan server hidup di browser:
- `https://nourbie-api-351c5fc26ae0.herokuapp.com/sehat` (harus balas `{"status": "ok"}`)
- `https://nourbie-api-351c5fc26ae0.herokuapp.com/docs` (halaman Swagger buat klik-klik coba semua 20 API)

Langkah 2 – Jalanin aplikasi mobile dari root repo:

```powershell
pnpm install
pnpm mobile:web
# atau untuk Android:
pnpm mobile:android
```

Arahkan base URL HTTP client di `apps/mobile` ke `https://nourbie-api-351c5fc26ae0.herokuapp.com`. Layar katalog komponen juga bisa dicek di rute `/dev/komponen`.

### Jalur B – Kalau Mau Jalanin Backend Sendiri di Lokal

Urutannya jangan dibolak-balik biar ga kena error migrasi atau file `.env` kosong.

Langkah 1 – Siapin file `.env` di root repo (aman, udah masuk `.gitignore`):

```powershell
copy .env.example .env
```

Yang perlu dicek di `.env`:
- `DATA_PROFIL=kurasi` (biar langsung muat 45 bahan, 81 resep, dan 43 penawaran; ganti `demo` kalau mau dataset mini).
- `HMAC_SECRET` isi string acak minimal 32 karakter (bisa bikin pakai `python -c "import secrets; print(secrets.token_urlsafe(48))"`).
- `AI_MODE=palsu` kalau mau tes asisten ubah menu tanpa makan kuota AI. Kalau mau tes AI Gemini beneran, ganti `AI_MODE=gemini` dan isi `GEMINI_API_KEY`.

Langkah 2 – Nyalain lewat Docker (paling praktis, langsung dapat Postgres 18 + API + pekerja latar):

```powershell
docker compose -f infra/compose.yml up --build
```

Atau kalau mau jalanin API langsung di Python lokal (asumsi PostgreSQL udah nyala sesuai `DATABASE_URL` di `.env`):

```powershell
cd services/api
uv sync --python 3.12
uv run alembic upgrade head
uv run python ../../tools/muat_data.py
uv run uvicorn main:app --reload --port 8000
```

Cek di `http://127.0.0.1:8000/sehat` dan `http://127.0.0.1:8000/docs`.

## 4. Daftar 20 API dan Alur Cara Pakainya

Biar langsung kebayang layar mana nembak endpoint yang mana, ini urutan alur dari awal buka aplikasi sampai pesanan warung atau rujukan petugas selesai.

### A. Publik (belum perlu token sesi)
- `GET /sehat` buat cek server & DB hidup.
- `GET /v1/paket` buat cek versi paket aktif (`KATALOG`, `HARGA`, `RESEP`, `ATURAN_KLINIS`) plus `sha256`.
- `GET /v1/paket/{jenis}/{versi}` buat unduh isi lengkap JSON paket buat disimpan di HP (balasan punya header `ETag`).

### B. Masuk tanpa akun & lapor reaksi bahan
1. Bikin sesi anonim (`POST /v1/sesi`). NOURBIE ga pakai email atau password. Waktu pengasuh setuju kebijakan privasi, kirim `{ "mode": "DEMO", "versi_izin_data": "v1", "izin_data_pada": "<ISO UTC>" }`. Pakai `mode: "DEMO"` selama pengembangan supaya link simulasi warung & petugas muncul. Simpan `token` (`nb_...`) di HP, lalu kirim sebagai header `Authorization: Bearer <token>` di semua panggilan berikutnya.
2. Hapus data (`DELETE /v1/sesi`). Dipanggil dari menu Privasi (`anak/privasi.tsx`) untuk menghapus sesi beserta datanya di server.
3. Catat bahan bikin reaksi (`POST /v1/bahan-dilarang`). Dipanggil dari layar `reaksi.tsx` supaya bahan tersebut otomatis dibuang dari rekomendasi menu berikutnya.

### C. Susun menu 7 hari & asisten ubah menu
4. Hitung menu 7 hari (`POST /v1/rencana`). Kirim usia (`6-8`, `9-11`, `12-23`), status ASI, `menu_diizinkan: true` (dari hasil cek tanda bahaya di HP), `triase_berlaku_sampai`, `versi_aturan: "klinis-1.0.0"`, bujet harian, uang per belanja, status kulkas, dan daftar alergen. Endpoint ini balas `200 OK` berisi 7 hari menu lengkap dan daftar belanjanya.
5. Ambil ulang rencana (`GET /v1/rencana/{id}`). Buat muat ulang detail menu 7 hari di tab Hari Ini dan Menu.
6. Ubah menu lewat teks atau tombol cepat (`POST /v1/asisten/tafsir`). Kirim tepat satu: `teks` (kalimat bebas, misal `"tidak suka ikan"`) atau `perubahan` (tombol cepat tanpa AI, misal ubah anggaran). Server balas usulan `rencana_id` baru dan perbandingannya (`banding`). Kalau teksnya mengandung tanda bahaya anak (misal `"anak kejang"`), server otomatis balas `tanda_bahaya: true` dan `usulan: null`, lalu layar harus langsung arahkan ke halaman darurat.

### D. Persetujuan pengasuh, pesanan warung, & rujukan petugas
7. Kunci ringkasan pesanan (`POST /v1/snapshot`). Sebelum pengasuh klik setuju belanja, kirim `{ "jenis": "PESANAN", "rencana_id": "<id>", "cara_ambil": "AMBIL_SENDIRI", "cara_bayar": "BAYAR_DI_WARUNG" }`. Simpan `id` dan `hash` yang dikembalikan.
8. Catat tombol Setuju (`POST /v1/persetujuan`). Wajib pakai header `Idempotency-Key: <UUID unik per klik>` supaya klik ganda tidak bikin pesanan dobel.
   - Buat pesanan belanja: kirim `{ "snapshot_id": "<id>", "hash": "<hash>", "keputusan": "SETUJU" }` (jangan tambah field `jenis`).
   - Buat rujukan ke tenaga gizi: kirim `{ "jenis": "RUJUKAN", "isi_teks": "<JSON string>", "hash": "<sha256 isi_teks>", "keputusan": "SETUJU" }`.
9. Tarik persetujuan (`POST /v1/persetujuan/{kunci_idempotensi}/tarik`). Buat batalkan persetujuan kalau baru saja salah pencet dalam jeda aman.
10. Pantau & kelola pesanan (`GET /v1/pesanan`, `POST /v1/pesanan/{pesanan_id}/batal`, `POST /v1/pesanan/{pesanan_id}/item/{item_id}/lewati`). Di mode `DEMO`, tiap pesanan punya field `tautan_simulasi` (link `/m/{token}`). Buka link itu di browser untuk coba peran warung.
11. Pantau & kirim ulang rujukan (`GET /v1/rujukan`, `POST /v1/rujukan/{rujukan_id}/kirim-ulang`). Di mode `DEMO`, tiap rujukan juga punya `tautan_simulasi` (`/m/{token}`) untuk coba peran petugas gizi (TPG).
12. Portal mitra & simulasi (`GET /m/{token}`, `POST /m/{token}/aksi`, `POST /sim/webhook/{peran}`). Halaman mitra warung dan TPG langsung dilayani server dengan desain `partner-preview`. Warung bisa pilih Ada (`SANGGUP`), Habis (`HABIS`), Harga naik (`HARGA_NAIK`), lalu Siap diambil (`SIAP`) dan Sudah diambil (`DIAMBIL`). Petugas gizi melihat amplop tertutup dulu tanpa data anak, lalu klik Buka (`BUKA`), Tindak Lanjuti (`TINDAK_LANJUTI`), dan Selesai (`SELESAI`). Endpoint `/sim/webhook/{peran}` dipanggil otomatis oleh pekerja latar backend, jadi frontend ga perlu panggil langsung.

### Bagian yang tetap harus jalan lokal (offline) di HP

Demi privasi anak dan supaya fitur penting tetap hidup waktu sinyal putus, bagian berikut sengaja **tidak dibuatkan API server** dan harus dikerjakan di `apps/mobile`:
- Simpan nama panggilan anak, tanggal lahir, riwayat timbang, alergi lokal, dan token `nb_...` di penyimpanan lokal HP (acuannya ada di `plan-dev/skema/hp.sql`).
- Hitung status pertumbuhan anak (kurva WHO / KMS) dan cek tanda bahaya di layar `periksa/*` langsung di HP (aturan di `plan-dev/09-mesin-klinis.md`, contoh hitungan di `plan-dev/uji/klinis/mesin.py`, dan tabel WHO di `data/who/`).

## 5. Cek Sebelum Commit dan Alat Uji

Sebelum commit atau buka PR, jalanin cek standar ini dulu biar CI GitHub Actions tetap hijau:

```powershell
# Backend (dari folder services/api/)
uv run ruff check . ../../tools
uv run ruff format --check . ../../tools
uv run python ../../tools/ekspor_openapi.py --check
uv run python ../../tools/cek_data.py --cek-saja
uv run pytest

# Mobile (dari folder apps/mobile/)
pnpm exec tsc --noEmit
pnpm exec eslint src
```

Alat bantu tambahan di folder `tools/`:
- `tools/ubah_harga.py`: buat simulasi menaikkan harga bahan di DB lokal (misal `uv run python ../../tools/ubah_harga.py --bahan kembung --harga 12000`) waktu ngetes tampilan harga naik.
- `tools/uji_gemini_live.py`: skrip evaluasi langsung ke Google Gemini Free Tier (`--mode smoke` atau `--mode emas`). Hanya dijalankan kalau memang sengaja mau ngetes kuota live Gemini.

## 6. Pengaturan Server Staging Heroku (Mode AI & CORS)

Server staging sekarang aktif di app Heroku `nourbie-api` dengan setelan `DATA_PROFIL=kurasi`, `AI_MODE=palsu`, dan `ENABLE_EMBEDDED_WORKER=true`.

Kalau mau ganti mode AI ke Gemini asli waktu demo atau presentasi (ga perlu deploy ulang):

```powershell
heroku config:set AI_MODE=gemini GEMINI_API_KEY=<kunci-gemini-baru> -a nourbie-api
```

Kalau mau balik lagi ke mode hemat tanpa kuota Gemini:

```powershell
heroku config:set AI_MODE=palsu -a nourbie-api
```

Kalau frontend web nanti di-deploy ke domain baru (misal Vercel/Netlify), daftarkan domainnya ke CORS tanpa perlu ubah kode:

```powershell
heroku config:set CORS_ALLOW_ORIGINS=https://domain-web-kalian.vercel.app -a nourbie-api
```

Buat cek log server kalau lagi debug error dari frontend:

```powershell
heroku logs --tail -a nourbie-api
```

## 7. Masalah yang Sering Kejadian (Troubleshooting)

| Masalah | Penyebabnya | Cara beresinnya |
| --- | --- | --- |
| `POST /v1/persetujuan` pesanan balas `422 extra_forbidden` | Ikut mengirim field `"jenis": "PESANAN"` di body pesanan. | Hapus field `jenis` untuk pesanan (cukup `snapshot_id`, `hash`, `keputusan: "SETUJU"`). Field `jenis: "RUJUKAN"` cuma dipakai buat rujukan. |
| `POST /v1/rencana` balas `422` (`menu_diizinkan` missing atau `MENU_TIDAK_DIIZINKAN`) | Field `menu_diizinkan: true` belum dikirim, atau waktu `triase_berlaku_sampai` udah lewat dari jam sekarang. | Pastikan kirim `menu_diizinkan: true` dan `triase_berlaku_sampai` minimal di masa depan (misal +24 jam format ISO UTC). |
| `POST /v1/asisten/tafsir` balas `503 AI_TIDAK_TERSEDIA` | Server memakai `AI_MODE=gemini`, tapi `GEMINI_API_KEY` kosong atau server Gemini lagi sibuk/timeout lewat 8 detik. | Arahkan pengguna pakai tombol cepat (`perubahan`) yang jalan tanpa AI, atau geser staging ke `AI_MODE=palsu`. |
| Kena `429 TERLALU_SERING` | Melebihi batas pemakaian per sesi (rencana maks 10x/menit; asisten maks 5x/menit & 30x/hari). | Baca header `Retry-After` (dalam detik) lalu tampilkan pesan tunggu ke pengguna. |
| Request dari browser web baru kena blokir CORS | Domain web frontend belum masuk `localhost`/`127.0.0.1` atau daftar `CORS_ALLOW_ORIGINS`. | Jalankan `heroku config:set CORS_ALLOW_ORIGINS=https://<domain-web> -a nourbie-api` atau isi di `.env` lokal. |
| `git push heroku` ditolak di Windows (`Do not authenticate with username and password`) | Windows Credential Manager masih menyimpan kredensial lama buat `git.heroku.com`. | Hapus entri `git.heroku.com` di Windows Credential Manager lalu `heroku login`, atau deploy pakai plugin resmi `heroku builds:create -a nourbie-api --source-tar <arsip.tar.gz>`. |
| CI Backend gagal karena panjang berkas atau rahasia | Ada file `.py`, `.html`, atau `.yml` di `services/api`, `tools`, `infra`, atau `.github/workflows` melebihi 400 baris, atau ada kunci `AIza...` / `sk-ant-...` ikut ke-commit. | Pecah file jadi modul kecil (`<= 400` baris) dan pastikan semua kunci cuma ada di `.env` lokal atau Config Vars Heroku. |

## 8. Catatan Terakhir dan Bagian yang Masih Terbuka

Biar seluruh tim langsung tahu batas pengerjaan sampai sini dan ga kaget waktu mulai nyambungin kode:

Layar mobile masih pakai data contoh.
Seluruh tampilan di `apps/mobile` (`src/data/*`) belum terhubung ke penyimpanan lokal HP (`plan-dev/skema/hp.sql`), mesin klinis WHO offline (`plan-dev/09-mesin-klinis.md`), maupun client HTTP ke server Heroku.

Data katalog kurasi masih menunggu pengesahan ahli gizi.
45 bahan dan 81 resep kurasi udah aktif dipakai di backend, tapi metadatanya masih bertanda `untuk_demo: true` dan `disahkan_oleh: null`.

Mode AI staging sementara memakai `palsu`.
Tujuannya biar tim frontend bebas ngetes fitur ubah menu tanpa mikir kuota Free Tier Gemini. Waktu mau demo pakai Gemini asli (`gemini-3.5-flash-lite`), tinggal nyalakan lewat satu perintah `heroku config:set` di bagian 6.

Paket dyno Heroku aktif di Basic.
Karena langganan Eco belum diaktifkan di halaman Billing akun Heroku, server staging jalan di 1 dyno `Basic` (USD 7/bulan, selalu aktif tanpa tidur) plus `Postgres Essential-0` (USD 5/bulan), total USD 12/bulan dan masih masuk kredit GitHub Student (USD 13/bulan).

Jangan asal ubah.
File di `data/who/` dan `data/MANIFEST.json` (dikunci cek checksum CI), kontrak `packages/kontrak/openapi.json` (harus lewat `tools/ekspor_openapi.py` kalau ada perubahan skema API), batas panjang file kode `<= 400` baris, dan jangan pernah commit `.env`.

Segitu dulu hal paling penting biar tim bisa langsung lanjut integrasi tanpa macet. Kalau pas nyambungin endpoint ada detail field yang mau dicek cepat, monggo langsung buka `/docs` di server live atau lihat kontrak lengkapnya di `packages/kontrak/openapi.json`.
