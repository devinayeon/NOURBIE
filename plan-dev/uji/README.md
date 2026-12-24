# Uji rancangan

**Inti untuk tim non-teknis:** Folder ini berisi skrip pengujian otomatis untuk membuktikan struktur database, aturan kesehatan anak, dan mesin hitung menu sudah berjalan benar sebelum aplikasi dibangun.

Pindahkan ke repo aplikasi saat mengerjakan tugas 1.2 (`uji_hp.py`), 1.3 (`uji_server.mjs`), dan 2.3 (`klinis/`).

| Berkas | Yang diuji | Cara menjalankan |
|---|---|---|
| `uji_hp.py` | [skema/hp.sql](../skema/hp.sql) di SQLite, 22 uji | `python uji_hp.py` |
| `uji_server.mjs` | [skema/server.sql](../skema/server.sql) di PGlite, 27 uji | `npm install @electric-sql/pglite`, lalu `node uji_server.mjs` |
| `klinis/uji_vektor.py` | V1 sampai V35 di [09-mesin-klinis.md](../09-mesin-klinis.md#vektor-uji) | `python uji_vektor.py -v` di folder `klinis` |
| `klinis/uji_acak.py` | Sifat aturan triase pada anak acak, lalu disimpan ke `hp.sql` | `python uji_acak.py 5000 1` di folder `klinis` |
| `solver/model.py` | Percobaan solver di [10-mesin-optimasi.md](../10-mesin-optimasi.md#hasil-spike) | `python model.py 9-11 asi` di folder `solver`, sekitar 30 detik |

Butuh Python 3.12 ke atas (syarat resmi SciPy 1.18.1). `solver/` juga butuh `numpy` dan `scipy`. Uji klinis dan uji HP hanya memakai pustaka bawaan.

`klinis/mesin.py` adalah **mesin acuan**, bukan kode aplikasi. Kode aplikasi ditulis terpisah di `packages/klinis`, lalu keduanya dibandingkan dengan vektor yang sama.

`solver/model.py` adalah kode percobaan: resep, gizi, dan harganya sintetis, dan gayanya bukan contoh. Yang patut ditiru adalah bentuk modelnya.

## Tabel WHO

Tabel WHO tidak disertakan. Unduh sepuluh berkas ini ke `klinis/who/` dengan nama di kolom pertama. Untuk anak laki-laki, ganti `girls` menjadi `boys` di nama dan alamatnya.

| Nama berkas | Alamat |
|---|---|
| `wfa_girls.xlsx` | https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/weight-for-age/expanded-tables/wfa-girls-zscore-expanded-tables.xlsx |
| `lfa_girls.xlsx` | https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/length-height-for-age/expandable-tables/lhfa-girls-zscore-expanded-tables.xlsx |
| `wfl_girls.xlsx` | https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/weight-for-length-height/expanded-tables/wfl-girls-zscore-expanded-table.xlsx |
| `kecepatan_girls_1.xlsx` | https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/weight-velocity/ttt-weight-girls-1mon-p.xlsx |
| `kecepatan_girls_2.xlsx` | https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/weight-velocity/ttt-weight-girls-2mon-p.xlsx |
