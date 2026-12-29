"""Pemuatan katalog, resep, pedagang, penawaran, dan validasi versi aturan dari DB."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, time
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.engine import Connection

from db.tabel import (
    bahan,
    bahan_alergen,
    bahan_gizi,
    pedagang,
    penawaran,
    resep,
    resep_bahan,
    versi_data,
)
from galat import GalatApi
from optimasi import BahanInfo, PenawaranInfo, ResepBahanInfo, ResepInfo

JENIS_VERSI_CACHE = ("KATALOG", "HARGA", "RESEP", "ATURAN_KLINIS")


@dataclass(frozen=True, slots=True)
class DataKatalog:
    """Kumpulan data katalog, resep, pedagang, dan penawaran aktif."""

    bahan_list: list[BahanInfo]
    resep_list: list[ResepInfo]
    penawaran_list: list[PenawaranInfo]
    pedagang_batas: dict[str, time]
    versi_aktif: dict[str, str]
    versi_harga: int
    harga_per: str
    kode_bahan_sah: list[str]
    gram_per_satuan: dict[str, float]
    peta_kelompok_alergen: dict[str, list[str]]
    resep_hewani_kode: frozenset[str]


def ke_utc(waktu: datetime) -> datetime:
    """Pastikan datetime bertipe aware UTC."""
    return waktu.replace(tzinfo=UTC) if waktu.tzinfo is None else waktu.astimezone(UTC)


def validasi_versi_aturan(conn: Connection, versi_aturan: str) -> None:
    """Tolak versi aturan klinis yang tidak dikenal atau sudah ditarik."""
    baris = (
        conn.execute(
            select(versi_data.c.ditarik_pada).where(
                versi_data.c.jenis == "ATURAN_KLINIS",
                versi_data.c.versi == versi_aturan,
            )
        )
        .mappings()
        .first()
    )
    if baris is None or baris["ditarik_pada"] is not None:
        raise GalatApi(422, "ATURAN_DITARIK", "Versi aturan klinis tidak dikenal atau ditarik.")


def _muat_bahan(
    conn: Connection,
) -> tuple[list[BahanInfo], list[str], set[int], dict[str, float], dict[str, list[str]]]:
    gizi_map: dict[int, dict[str, float]] = {}
    for g in conn.execute(select(bahan_gizi)).mappings():
        gizi_map.setdefault(int(g["bahan_id"]), {})[str(g["nutrien"])] = float(g["per_100g"])

    alg_map: dict[int, set[str]] = {}
    for a in conn.execute(select(bahan_alergen)).mappings():
        alg_map.setdefault(int(a["bahan_id"]), set()).add(str(a["alergen"]).upper())

    bahan_list: list[BahanInfo] = []
    kode_sah: list[str] = []
    hewani_ids: set[int] = set()
    gram_satuan: dict[str, float] = {}
    peta_kel: dict[str, set[str]] = {}

    for b in conn.execute(select(bahan).order_by(bahan.c.id)).mappings():
        bid = int(b["id"])
        kode = str(b["kode"]).lower()
        kel = str(b["kelompok"]).upper()
        jh = str(b["jenis_hewani"]).upper() if b["jenis_hewani"] else None
        if kel == "HEWANI":
            hewani_ids.add(bid)
        kode_sah.append(kode)
        gram_satuan[kode] = float(b["gram_per_satuan"])
        aset = frozenset(alg_map.get(bid, set()))
        for kunci in (*aset, kel, *((jh,) if jh else ())):
            peta_kel.setdefault(kunci, set()).add(kode)
        bahan_list.append(
            BahanInfo(
                id=bid,
                kode=kode,
                nama=str(b["nama"]),
                kelompok=kel,
                jenis_hewani=jh,
                faktor_bdd=float(b["faktor_bdd"]),
                tahan_hari_ruang=int(b["tahan_hari_ruang"]),
                tahan_hari_kulkas=int(b["tahan_hari_kulkas"]),
                usia_min_bulan=int(b["usia_min_bulan"]),
                maks_gram_per_hari=float(b["maks_gram_per_hari"]),
                maks_kali_per_minggu=int(b["maks_kali_per_minggu"]),
                gizi_per_100g=gizi_map.get(bid, {}),
                alergen=aset,
            )
        )

    return (
        bahan_list,
        sorted(kode_sah),
        hewani_ids,
        gram_satuan,
        {k: sorted(v) for k, v in peta_kel.items()},
    )


def _muat_resep(conn: Connection, hewani_ids: set[int]) -> tuple[list[ResepInfo], frozenset[str]]:
    rb_map: dict[int, list[ResepBahanInfo]] = {}
    resep_h_ids: set[int] = set()
    for rb in conn.execute(select(resep_bahan).order_by(resep_bahan.c.resep_id)).mappings():
        rid, bid = int(rb["resep_id"]), int(rb["bahan_id"])
        if bid in hewani_ids:
            resep_h_ids.add(rid)
        rb_map.setdefault(rid, []).append(
            ResepBahanInfo(
                bahan_id=bid,
                gram_bdd=float(rb["gram_bdd"]),
                takaran_rt=str(rb["takaran_rt"]),
            )
        )

    resep_list: list[ResepInfo] = []
    resep_h_kode: set[str] = set()
    for r in conn.execute(select(resep).order_by(resep.c.id)).mappings():
        rid, kr = int(r["id"]), str(r["kode"])
        if rid in resep_h_ids:
            resep_h_kode.add(kr)
        resep_list.append(
            ResepInfo(
                id=rid,
                kode=kr,
                nama=str(r["nama"]),
                slot=str(r["slot"]),
                kelompok_usia=str(r["kelompok_usia"]),
                tekstur=str(r["tekstur"]),
                bahan=tuple(rb_map.get(rid, [])),
            )
        )
    return resep_list, frozenset(resep_h_kode)


def _muat_penawaran(
    conn: Connection, versi_harga: int, sekarang_utc: datetime, zona_waktu: str
) -> tuple[list[PenawaranInfo], dict[str, time], str]:
    ped_rows = list(conn.execute(select(pedagang)).mappings())
    ped_kode = {int(p["id"]): str(p["kode"]) for p in ped_rows}
    ped_batas = {str(p["kode"]): p["jam_batas_pesan"] for p in ped_rows}

    pen_list: list[PenawaranInfo] = []
    diamati_list: list[datetime] = []
    q_pen = select(penawaran).where(penawaran.c.versi_harga == versi_harga).order_by(penawaran.c.id)
    for pr in conn.execute(q_pen).mappings():
        pid, diamati = int(pr["pedagang_id"]), ke_utc(pr["diamati_pada"])
        diamati_list.append(diamati)
        pen_list.append(
            PenawaranInfo(
                id=int(pr["id"]),
                pedagang_id=pid,
                pedagang_kode=ped_kode[pid],
                bahan_id=int(pr["bahan_id"]),
                nama_kemasan=str(pr["nama_kemasan"]),
                isi_gram=int(pr["isi_gram"]),
                harga_rp=int(pr["harga_rp"]),
                tersedia=bool(pr["tersedia"]),
                diamati_pada=diamati,
                berlaku_sampai=ke_utc(pr["berlaku_sampai"]),
                versi_harga=int(pr["versi_harga"]),
            )
        )

    acuan = max(diamati_list) if diamati_list else ke_utc(sekarang_utc)
    harga_per = acuan.astimezone(ZoneInfo(zona_waktu)).date().isoformat()
    return pen_list, ped_batas, harga_per


def muat_data_katalog(
    conn: Connection, sekarang_utc: datetime, zona_waktu: str = "Asia/Jakarta"
) -> DataKatalog:
    """Muat seluruh bahan, gizi, alergen, resep, pedagang, dan penawaran aktif."""
    q_versi = select(versi_data.c.jenis, versi_data.c.versi).where(
        versi_data.c.aktif.is_(True), versi_data.c.jenis.in_(JENIS_VERSI_CACHE)
    )
    versi_aktif = {str(r["jenis"]): str(r["versi"]) for r in conn.execute(q_versi).mappings()}
    if "HARGA" not in versi_aktif:
        raise GalatApi(503, "LAYANAN_TIDAK_TERSEDIA", "Data harga aktif belum tersedia.")
    versi_harga = int(versi_aktif["HARGA"])

    bahan_list, kode_sah, hewani_ids, gram_satuan, peta_kel = _muat_bahan(conn)
    resep_list, resep_h_kode = _muat_resep(conn, hewani_ids)
    pen_list, ped_batas, harga_per = _muat_penawaran(conn, versi_harga, sekarang_utc, zona_waktu)

    return DataKatalog(
        bahan_list=bahan_list,
        resep_list=resep_list,
        penawaran_list=pen_list,
        pedagang_batas=ped_batas,
        versi_aktif=versi_aktif,
        versi_harga=versi_harga,
        harga_per=harga_per,
        kode_bahan_sah=kode_sah,
        gram_per_satuan=gram_satuan,
        peta_kelompok_alergen=peta_kel,
        resep_hewani_kode=resep_h_kode,
    )
