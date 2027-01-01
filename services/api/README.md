# NOURBIE Backend API

Backend Python 3.12+ untuk API v1, migrasi PostgreSQL, mesin optimasi menu (SciPy HiGHS), agen AI, dan pekerja webhook.

## Struktur utama

- `konfigurasi.py`: `Pengaturan` berbasis `pydantic-settings` (`ambil_pengaturan`, `reset_pengaturan`).
- `galat.py`: `GalatApi`, amplop galat tunggal, pembersih `RequestValidationError` (T-08), dan pemetaan galat trigger/indeks PostgreSQL.
- `keamanan.py`: hash SHA-256, `json_kanonik`, token sesi `nb_`, dependency `ambil_sesi`, `PembatasLaju`, dan middleware ASGI batas 32 KB + sensor log `/m/[disensor]`.
- `db/tabel.py`: 20 tabel SQLAlchemy Core yang identik dengan `plan-dev/skema/server.sql`.
- `db/mesin.py`: engine PostgreSQL sinkron (`ADR-11`) dengan `pool_pre_ping=True`.
- `db/migrasi/`: migrasi Alembic (`0001_skema_awal.py`).

## Pemakaian lokal

```powershell
Copy-Item ..\..\.env.example ..\..\.env
uv sync --python 3.12
uv run alembic upgrade head
uv run python ..\..\tools\muat_data.py
```

Profil data dipilih lewat `--profil {demo,kurasi}` atau variabel lingkungan `DATA_PROFIL` (prioritas: `--profil` > `DATA_PROFIL` / `.env` > bawaan `demo`). Berkas `.env.example` dan `infra/compose.yml` menyetel `DATA_PROFIL=kurasi` (45 bahan, 81 resep, 43 penawaran).

### Ubah harga demo (versi baru tanpa menimpa data lama)

```powershell
uv run python ..\..\tools\ubah_harga.py --bahan kembung --harga 12000
uv run python ..\..\tools\ubah_harga.py --bahan telur_ayam --persen 15
```

### Menjalankan stack lokal

```powershell
docker compose -f ..\..\infra\compose.yml up --build
```

### Lint dan uji

```powershell
uv run ruff check . ..\..\tools
uv run ruff format --check . ..\..\tools
uv run pytest
```
