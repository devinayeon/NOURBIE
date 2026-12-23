"""Uji skema/hp.sql di SQLite dalam memori. Jalankan: python uji_hp.py [jalur hp.sql]

Setiap uji memakai database baru, jadi urutannya bebas.
"""
import pathlib
import sqlite3
import sys

JALUR = sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent.parent / "skema" / "hp.sql"
DDL = pathlib.Path(JALUR).read_text(encoding="utf-8")
UJI = []
NANTI = "2099-01-01T00:00:00.000Z"


def uji(fungsi):
    UJI.append(fungsi)
    return fungsi


class Hp:
    """Satu HP dengan satu anak. Tiap pembantu mengisi nilai bawaan yang sah."""

    def __init__(self):
        self.c = sqlite3.connect(":memory:")
        self.c.executescript(DDL)
        self.isi("anak", id="a", panggilan="Adik", jenis_kelamin="P", tanggal_lahir="2026-02-21",
                 lahir_prematur="TIDAK", dibuat_at="x")

    def isi(self, tabel, **k):
        self.c.execute(f"INSERT INTO {tabel} ({','.join(k)}) VALUES ({','.join('?' * len(k))})", list(k.values()))

    def satu(self, sql, *p):
        return self.c.execute(sql, p).fetchone()[0]

    def tapis(self, id, tingkat, izin, **k):
        self.isi("penapisan", **{**dict(id=id, anak_id="a", tanda_bahaya="{}", gejala="{}", edema="TIDAK",
                 status_kms="N", tingkat=tingkat, izin_menu=izin, aturan_menyala="[]", zscore="{}",
                 kecepatan="P15_KE_ATAS", versi_aturan="k1", dihitung_pada="2026-12-22T00:00:00.000Z",
                 berlaku_sampai=NANTI), **k})

    def ukur(self, id, jenis="BERAT", nilai=7680, **k):
        self.isi("pengukuran", **{**dict(id=id, anak_id="a", jenis=jenis, nilai=nilai,
                 diukur_pada="2026-12-21", dibuat_at="x"), **k})

    def menu(self, id, penapisan, status="AKTIF", **k):
        self.isi("rencana", **{**dict(id=id, anak_id="a", penapisan_id=penapisan, sumber="ATLAS", status=status,
                 status_kelayakan="SEBAGIAN", isi="{}", versi_harga=1, harga_per="x", dibuat_at="x"), **k})

    def antre(self, kunci, jenis, **k):
        self.isi("kirim_tunda", **{**dict(kunci_idempotensi=kunci, jenis=jenis, hash="h" + kunci, isi_teks="{}",
                 status="BELUM_TERKIRIM", kedaluwarsa_at="x", dibuat_at="x"), **k})


def ditolak(f, pesan=""):
    try:
        f()
    except sqlite3.IntegrityError as e:
        assert pesan in str(e), f"ditolak dengan alasan lain: {e}"
        return
    raise AssertionError("seharusnya ditolak")


# ---------- Tingkat dan izin ----------
@uji
def pasangan_tingkat_dan_izin():
    sah = {("MERAH", "TIDAK"), ("ORANYE", "TIDAK"), ("ORANYE", "TAHAN"), ("HIJAU", "YA")}
    sah |= {(t, i) for t in ("KUNING", "ABU", "HIJAU") for i in ("TIDAK", "TAHAN", "DAMPING")}
    for t in ("MERAH", "ORANYE", "KUNING", "ABU", "HIJAU"):
        for i in ("TIDAK", "TAHAN", "DAMPING", "YA"):
            f = lambda: Hp().tapis("p", t, i)
            f() if (t, i) in sah else ditolak(f)


@uji
def tanpa_data_anak_hanya_merah():
    Hp().tapis("p", "MERAH", "TIDAK", anak_id=None)
    ditolak(lambda: Hp().tapis("p", "KUNING", "DAMPING", anak_id=None))


@uji
def jawaban_tidak_boleh_bertentangan_dengan_tingkat():
    for k in (dict(tanda_bahaya='{"kejang":"YA"}'), dict(tanda_bahaya='{"kejang":"TIDAK_YAKIN"}'), dict(reaksi="BERAT"),
              dict(edema="DUA_KAKI"), dict(edema="TIDAK_YAKIN"), dict(edema="BELUM_DITANYA"), dict(status_kms="BELUM_DITANYA")):
        Hp().tapis("p", "MERAH", "TIDAK", **k)
        ditolak(lambda: Hp().tapis("p", "ORANYE", "TAHAN", **k))
    for k in (dict(edema="SATU_KAKI"), dict(gejala='{"demam":"YA"}'), dict(gejala='{"demam":"TIDAK_YAKIN"}')):
        Hp().tapis("p", "ORANYE", "TAHAN", **k)
        ditolak(lambda: Hp().tapis("p", "KUNING", "DAMPING", **k))
    Hp().tapis("p", "KUNING", "DAMPING", reaksi="RINGAN")
    ditolak(lambda: Hp().tapis("p", "HIJAU", "YA", reaksi="RINGAN"))
    Hp().tapis("p", "HIJAU", "YA", tanda_bahaya='{"kejang":"TIDAK"}', gejala='{"demam":"TIDAK"}')


@uji
def merah_tidak_hilang_karena_orang_lain_menjawab():
    for anak in ("a", None):
        h = Hp()
        h.tapis("m", "MERAH", "TIDAK", anak_id=anak)
        ditolak(lambda: h.tapis("p", "HIJAU", "YA"), "MERAH_BELUM_DITANYA")
        h.tapis("p", "HIJAU", "YA", sesudah_merah="SUDAH_DIPERIKSA")
        h.tapis("q", "HIJAU", "YA")


# ---------- Menu mengikuti hasil ----------
@uji
def menu_hanya_untuk_hasil_terbuka():
    for t, i in (("MERAH", "TIDAK"), ("ORANYE", "TAHAN"), ("ABU", "TAHAN")):
        h = Hp()
        h.tapis("p", t, i)
        ditolak(lambda: h.menu("r", "p"), "MENU_TIDAK_DIIZINKAN")
    for t, i in (("KUNING", "DAMPING"), ("ABU", "DAMPING"), ("HIJAU", "YA")):
        h = Hp()
        h.tapis("p", t, i)
        h.menu("r", "p")


@uji
def menu_dari_hasil_lama_ditolak_walau_jam_hp_mundur():
    for anak, t, i in ((None, "MERAH", "TIDAK"), ("a", "ORANYE", "TAHAN")):
        h = Hp()
        h.tapis("p", "HIJAU", "YA", dihitung_pada="2026-12-23T00:00:00.000Z")
        h.menu("r", "p")
        h.tapis("m", t, i, anak_id=anak, dihitung_pada="2025-12-23T00:00:00.000Z")
        assert h.satu("SELECT status FROM rencana") == "DIGANTI"
        ditolak(lambda: h.menu("r2", "p", "DIHITUNG"), "MENU_TIDAK_DIIZINKAN")
        ditolak(lambda: h.c.execute("UPDATE rencana SET status = 'AKTIF'"), "MENU_TIDAK_DIIZINKAN")


@uji
def menu_dari_hasil_kedaluwarsa_ditolak():
    h = Hp()
    h.tapis("p", "HIJAU", "YA", berlaku_sampai="2026-01-01T00:00:00.000Z")
    ditolak(lambda: h.menu("r", "p"), "MENU_TIDAK_DIIZINKAN")


@uji
def data_basi_menahan_menu_baru_tanpa_menghentikan_yang_berjalan():
    h = Hp()
    h.tapis("p", "HIJAU", "YA")
    h.menu("r", "p")
    h.tapis("q", "ABU", "TAHAN")
    assert h.satu("SELECT status FROM rencana") == "AKTIF"
    ditolak(lambda: h.menu("r2", "p", "DIHITUNG"), "MENU_TIDAK_DIIZINKAN")
    h.c.execute("UPDATE rencana SET status = 'SELESAI'")


@uji
def ukuran_yang_belum_dinilai_menahan_menu():
    h = Hp()
    h.tapis("p", "HIJAU", "YA")
    h.ukur("b")
    ditolak(lambda: h.menu("r", "p"), "MENU_TIDAK_DIIZINKAN")
    h.tapis("q", "HIJAU", "YA")
    h.menu("r", "q")
    h.c.execute("UPDATE pengukuran SET nilai = 7000")
    ditolak(lambda: h.menu("r2", "q", "DIHITUNG"), "MENU_TIDAK_DIIZINKAN")


@uji
def merah_dari_s02_tidak_menilai_timbang_yang_belum_lengkap():
    h = Hp()
    h.ukur("b")
    h.tapis("m", "MERAH", "TIDAK", status_kms="BELUM_DITANYA")
    assert h.satu("SELECT sudah_dinilai FROM pengukuran") == 0
    h.tapis("p", "HIJAU", "YA", sesudah_merah="SUDAH_DIPERIKSA")
    assert h.satu("SELECT sudah_dinilai FROM pengukuran") == 1


@uji
def satu_menu_aktif_dan_atlas_tanpa_id_server():
    h = Hp()
    h.tapis("p", "HIJAU", "YA")
    h.menu("r", "p")
    ditolak(lambda: h.menu("r2", "p"))
    h.menu("r3", "p", "DIHITUNG")
    ditolak(lambda: h.menu("r4", "p", "DIHITUNG", server_id="s"))
    h.isi("sajian_dimasak", rencana_id="r", tanggal="2026-12-24", urutan=1, kode_resep="x", dimasak_pada="x")
    ditolak(lambda: h.isi("sajian_dimasak", rencana_id="r", tanggal="2026-12-24", urutan=1, kode_resep="x", dimasak_pada="x"))


# ---------- Ukuran ----------
@uji
def angka_yang_tidak_mungkin_ditolak():
    for jenis, baik, buruk in (("BERAT", 7680, (0, 768, 76800)), ("PANJANG", 700, (70, 7000)), ("LILA", 112, (11, 1120))):
        Hp().ukur("u", jenis, baik)
        for n in buruk:
            ditolak(lambda: Hp().ukur("u", jenis, n))


@uji
def penanda_ketik_ulang_tersimpan():
    for k in ("WAJAR", "DIULANG_SAMA", "BELUM_SAH", "BELUM_SAH_MERAH"):
        Hp().ukur("u", "LILA", 79, keabsahan=k)
    ditolak(lambda: Hp().ukur("u", "LILA", 79, keabsahan="SALAH"))


@uji
def tanda_kms_menempel_pada_penimbangan():
    h = Hp()
    h.ukur("b", status_kms="T")
    h.tapis("m", "MERAH", "TIDAK", status_kms="BELUM_DITANYA")
    assert h.satu("SELECT status_kms FROM pengukuran WHERE jenis = 'BERAT' ORDER BY diukur_pada DESC") == "T"
    ditolak(lambda: Hp().ukur("p", "PANJANG", 700, status_kms="N"))


@uji
def koreksi_di_tanggal_sama_menimpa():
    h = Hp()
    h.ukur("b")
    ditolak(lambda: h.ukur("b2", nilai=7600))
    h.c.execute("INSERT INTO pengukuran (id,anak_id,jenis,nilai,diukur_pada,dibuat_at) VALUES ('b3','a','BERAT',7500,'2026-12-21','x') "
                "ON CONFLICT (anak_id,jenis,diukur_pada) DO UPDATE SET nilai = excluded.nilai")
    assert h.satu("SELECT nilai FROM pengukuran") == 7500


@uji
def minggu_lahir_hanya_untuk_prematur():
    k = dict(panggilan="B", jenis_kelamin="L", tanggal_lahir="x", dibuat_at="x")
    Hp().isi("anak", id="b", lahir_prematur="YA", minggu_lahir=32, **k)
    Hp().isi("anak", id="b", lahir_prematur="YA", **k)
    ditolak(lambda: Hp().isi("anak", id="b", lahir_prematur="YA", minggu_lahir=39, **k))
    ditolak(lambda: Hp().isi("anak", id="b", lahir_prematur="TIDAK", minggu_lahir=32, **k))


@uji
def alergi_wajib_dijawab():
    k = dict(anak_id="a", minum_asi=1, anggaran_harian_rp=18000, kas_per_belanja_rp=70000, punya_kulkas=0)
    Hp().isi("preferensi", alergi_dijawab_pada="x", **k)
    ditolak(lambda: Hp().isi("preferensi", **k))


# ---------- Antrean kirim ----------
@uji
def bentuk_antrean():
    h = Hp()
    h.tapis("p", "KUNING", "DAMPING")
    h.antre("1", "PESANAN", snapshot_id="s")
    ditolak(lambda: h.antre("2", "PESANAN"))
    ditolak(lambda: h.antre("3", "PESANAN", snapshot_id="s"))
    ditolak(lambda: h.antre("4", "RUJUKAN"))
    h.antre("5", "TARIK")
    h.antre("6", "BAHAN_DILARANG")


@uji
def satu_hasil_satu_rujukan():
    h = Hp()
    h.tapis("p", "KUNING", "DAMPING")
    h.antre("1", "RUJUKAN", penapisan_id="p", hash="waktu-1")
    ditolak(lambda: h.antre("2", "RUJUKAN", penapisan_id="p", hash="waktu-2"))
    h.c.execute("UPDATE kirim_tunda SET status = 'DITARIK'")
    h.antre("3", "RUJUKAN", penapisan_id="p")


@uji
def merah_menghentikan_pesanan_yang_mengantre():
    h = Hp()
    h.antre("1", "PESANAN", snapshot_id="s")
    h.tapis("m", "MERAH", "TIDAK")
    assert h.satu("SELECT status FROM kirim_tunda") == "DITARIK"


@uji
def status_dan_izin_tersimpan():
    h = Hp()
    h.isi("status_server", jenis="PESANAN", server_id="1", kode="NB-1", isi="{}", diperbarui_pada="x")
    h.isi("izin", jenis="DATA", versi_naskah="1", disetujui_pada="x")
    ditolak(lambda: h.isi("izin", jenis="LAIN", versi_naskah="1", disetujui_pada="x"))


@uji
def hapus_anak_menghapus_turunan():
    h = Hp()
    h.tapis("p", "HIJAU", "YA")
    h.ukur("b")
    h.tapis("q", "HIJAU", "YA")
    h.menu("r", "q")
    h.antre("1", "RUJUKAN", penapisan_id="q")
    h.isi("bahan_curiga", anak_id="a", kode_bahan="kembung", reaksi="BERAT", dicatat_pada="x")
    h.c.execute("DELETE FROM anak")
    for t in ("pengukuran", "penapisan", "rencana", "kirim_tunda", "bahan_curiga"):
        assert h.satu(f"SELECT count(*) FROM {t}") == 0, t


gagal = 0
for f in UJI:
    try:
        f()
        print("LULUS", f.__name__)
    except (AssertionError, sqlite3.Error) as e:
        gagal += 1
        print("GAGAL", f.__name__, "->", e)
print(f"HP: {len(UJI) - gagal}/{len(UJI)} lulus")
raise SystemExit(gagal > 0)
