"""Pembantu deterministik untuk pengujian API, database, dan solver NOURBIE."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient

from keamanan import hash_sha256_bytes
from optimasi import BahanInfo, PenawaranInfo, ResepBahanInfo, ResepInfo

ROOT_DIR = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT_DIR / "data"
ZONA_WIB = ZoneInfo("Asia/Jakarta")


def auth_headers(token: str) -> dict[str, str]:
    """Header Bearer token untuk panggilan API terautentikasi."""
    return {"Authorization": f"Bearer {token}"}


def waktu_iso_utc(delta_menit: int = 0, *, dasar: datetime | None = None) -> str:
    """Bangun cap waktu ISO-8601 UTC deterministik."""
    acuan = dasar if dasar is not None else datetime.now(UTC)
    return (
        (acuan + timedelta(minutes=delta_menit))
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def tanggal_mulai_aman(offset_hari: int = 2) -> str:
    """Pilih tanggal mulai di masa depan agar tidak terkena geser batas pesan."""
    return (datetime.now(ZONA_WIB).date() + timedelta(days=offset_hari)).isoformat()


def buat_sesi_api(
    client: TestClient,
    *,
    mode: str = "DEMO",
    versi_izin_data: str = "2026-12-01",
) -> dict[str, Any]:
    """Buat sesi baru lewat POST /v1/sesi dan pastikan 201."""
    resp = client.post(
        "/v1/sesi",
        json={
            "mode": mode,
            "versi_izin_data": versi_izin_data,
            "izin_data_pada": waktu_iso_utc(0),
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["token"].startswith("nb_")
    return data


def payload_rencana_dasar(**overrides: Any) -> dict[str, Any]:
    """Payload sah POST /v1/rencana dengan data sintetis."""
    data: dict[str, Any] = {
        "kelompok_usia": "9-11",
        "minum_asi": True,
        "menu_diizinkan": True,
        "triase_berlaku_sampai": waktu_iso_utc(60 * 24),
        "versi_aturan": "klinis-1.0.0",
        "anggaran_harian_rp": 25000,
        "kas_per_belanja_rp": 100000,
        "punya_kulkas": True,
        "alergen_dibuang": [],
        "alergen_belum_pernah": [],
        "bahan_dihindari": [],
        "stok_rumah": [],
        "mulai": tanggal_mulai_aman(2),
    }
    data.update(overrides)
    return data


def payload_rujukan_mentah(
    *,
    berlaku_menit: int = 60 * 24,
    panggilan: str = "Adik — séhat",
    tujuan: str = "Puskesmas simulasi",
    tingkat: str = "MERAH",
    non_kanonik: bool = True,
) -> tuple[str, str]:
    """Buat isi_teks rujukan (opsional non-kanonik UTF-8) beserta SHA-256 byte mentah."""
    obj: dict[str, Any] = {
        "tujuan": tujuan,
        "versi_skema": 1,
        "anak": {"jenis_kelamin": "P", "panggilan": panggilan, "usia_bulan": 10},
        "versi_aturan": "klinis-1.0.0",
        "versi_izin": "2026-12-01",
        "dibekukan_pada": waktu_iso_utc(0),
        "berlaku_sampai": waktu_iso_utc(berlaku_menit),
        "tingkat": tingkat,
        "tanda_bahaya": {"kejang": True},
        "edema": "TIDAK",
        "gejala": {"demam": False},
        "ukuran": [{"jenis": "BB", "nilai": 7.4}],
        "alasan": ["Kejang atau tidak yakin"],
    }
    if non_kanonik:
        isi_teks = json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=False)
    else:
        isi_teks = json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    return isi_teks, hash_sha256_bytes(isi_teks.encode("utf-8"))


def buat_rencana_api(
    client: TestClient,
    token: str,
    **overrides: Any,
) -> dict[str, Any]:
    """Panggil POST /v1/rencana dan pastikan menghasilkan menu yang bisa dipesan."""
    resp = client.post(
        "/v1/rencana",
        headers=auth_headers(token),
        json=payload_rencana_dasar(**overrides),
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["status_kelayakan"] in ("CUKUP", "SEBAGIAN"), data
    return data


def buat_snapshot_api(
    client: TestClient,
    token: str,
    rencana_id: str,
    *,
    cara_ambil: str = "AMBIL_SENDIRI",
    cara_bayar: str = "BAYAR_DI_WARUNG",
) -> dict[str, Any]:
    """Panggil POST /v1/snapshot dan pastikan 201."""
    resp = client.post(
        "/v1/snapshot",
        headers=auth_headers(token),
        json={
            "jenis": "PESANAN",
            "rencana_id": rencana_id,
            "cara_ambil": cara_ambil,
            "cara_bayar": cara_bayar,
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def setujui_pesanan_api(
    client: TestClient,
    token: str,
    snap: dict[str, Any],
    *,
    kunci: str | None = None,
    keputusan: str = "SETUJU",
) -> tuple[str, Any]:
    """Kirim POST /v1/persetujuan untuk snapshot pesanan."""
    key = kunci or str(uuid.uuid4())
    resp = client.post(
        "/v1/persetujuan",
        headers={**auth_headers(token), "Idempotency-Key": key},
        json={
            "snapshot_id": snap["id"],
            "hash": snap["hash"],
            "keputusan": keputusan,
        },
    )
    return key, resp


def muat_katalog_json(
    data_dir: Path = DATA_DIR,
    *,
    sekarang: datetime | None = None,
) -> tuple[list[BahanInfo], list[ResepInfo], list[PenawaranInfo], int, str]:
    """Muat berkas JSON katalog, resep, dan harga langsung untuk uji solver murni."""
    acuan = sekarang if sekarang is not None else datetime(2026, 12, 24, 3, 0, tzinfo=UTC)
    katalog = json.loads((data_dir / "katalog" / "bahan_demo.json").read_text(encoding="utf-8"))
    resep_d = json.loads((data_dir / "resep" / "resep_demo.json").read_text(encoding="utf-8"))
    harga = json.loads((data_dir / "harga" / "harga_demo.json").read_text(encoding="utf-8"))
    ped_d = json.loads((data_dir / "pedagang" / "pedagang.json").read_text(encoding="utf-8"))

    ped_by_kode = {str(p["kode"]): int(p["id"]) for p in ped_d["pedagang"]}
    bahan_by_kode = {str(b["kode"]): int(b["id"]) for b in katalog["bahan"]}

    bahan_list = [
        BahanInfo(
            id=int(b["id"]),
            kode=str(b["kode"]),
            nama=str(b["nama"]),
            kelompok=str(b["kelompok"]),
            jenis_hewani=b.get("jenis_hewani"),
            faktor_bdd=float(b["faktor_bdd"]),
            tahan_hari_ruang=int(b["tahan_hari_ruang"]),
            tahan_hari_kulkas=int(b["tahan_hari_kulkas"]),
            usia_min_bulan=int(b.get("usia_min_bulan", 6)),
            maks_gram_per_hari=float(b["maks_gram_per_hari"]),
            maks_kali_per_minggu=int(b.get("maks_kali_per_minggu", 7)),
            gizi_per_100g={str(k): float(v) for k, v in b["gizi"].items()},
            alergen=frozenset(str(a) for a in b.get("alergen", [])),
        )
        for b in katalog["bahan"]
    ]
    resep_list = [
        ResepInfo(
            id=idx + 1,
            kode=str(r["kode"]),
            nama=str(r["nama"]),
            slot=str(r["slot"]),
            kelompok_usia=str(r["kelompok_usia"]),
            tekstur=str(r["tekstur"]),
            bahan=tuple(
                ResepBahanInfo(
                    bahan_id=bahan_by_kode[str(rb["bahan"])],
                    gram_bdd=float(rb["gram_bdd"]),
                    takaran_rt=str(rb.get("takaran_rt", "")),
                )
                for rb in r["bahan"]
            ),
        )
        for idx, r in enumerate(resep_d["resep"])
    ]
    versi_harga = int(harga["versi_harga"])
    berlaku = acuan + timedelta(days=int(harga.get("berlaku_hari", 30)))
    penawaran_list = [
        PenawaranInfo(
            id=idx + 1,
            pedagang_id=ped_by_kode[str(p["pedagang"])],
            pedagang_kode=str(p["pedagang"]),
            bahan_id=bahan_by_kode[str(p["bahan"])],
            nama_kemasan=str(p["nama_kemasan"]),
            isi_gram=int(p["isi_gram"]),
            harga_rp=int(p["harga_rp"]),
            tersedia=bool(p.get("tersedia", True)),
            diamati_pada=acuan,
            berlaku_sampai=berlaku,
            versi_harga=versi_harga,
        )
        for idx, p in enumerate(harga["penawaran"])
    ]
    harga_per = date(2026, 12, 24).isoformat()
    return bahan_list, resep_list, penawaran_list, versi_harga, harga_per
