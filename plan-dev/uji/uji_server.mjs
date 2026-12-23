// Uji skema/server.sql di PGlite (PostgreSQL dalam memori).
// Sekali saja: npm install @electric-sql/pglite
// Jalankan: node uji_server.mjs [jalur server.sql]
// PGlite hanya satu koneksi. Dua permintaan bersamaan harus diuji di PostgreSQL asli (tugas 5a.7).
import { PGlite } from '@electric-sql/pglite'
import { createHash, randomUUID } from 'node:crypto'
import { readFileSync } from 'node:fs'

const jalur = process.argv[2] ?? new URL('../skema/server.sql', import.meta.url)
const db = new PGlite()
await db.exec(readFileSync(jalur, 'utf8'))

const sha = (s) => createHash('sha256').update(s).digest('hex')
const satu = async (sql, p) => (await db.query(sql, p)).rows[0]
const isi = (tabel, o) => {
  const k = Object.keys(o)
  return satu(`INSERT INTO ${tabel} (${k}) VALUES (${k.map((_, i) => '$' + (i + 1))}) RETURNING *`, Object.values(o))
}
const nanti = (menit) => new Date(Date.now() + menit * 60000).toISOString()
const sama = (a, b) => { if (a !== b) throw new Error(`dapat ${a}, seharusnya ${b}`) }
async function ditolak(janji, pesan = '') {
  try { await janji() } catch (e) {
    if (!e.message.includes(pesan)) throw new Error('ditolak dengan alasan lain: ' + e.message)
    return
  }
  throw new Error('seharusnya ditolak')
}

// ---------- Data dasar dan pembantu ----------
const CONTOH = { gram_per_satuan: 100, faktor_bdd: 0.6, tahan_hari_ruang: 1, tahan_hari_kulkas: 2, maks_gram_per_hari: 60 }
await isi('bahan', { id: 1, kode: 'kembung', nama: 'Kembung', kelompok: 'HEWANI', jenis_hewani: 'IKAN', nama_satuan: 'ekor', ...CONTOH })
await isi('bahan', { id: 2, kode: 'lele', nama: 'Lele', kelompok: 'HEWANI', jenis_hewani: 'IKAN', nama_satuan: 'ekor', ...CONTOH })
for (const bahan_id of [1, 2]) await isi('bahan_alergen', { bahan_id, alergen: 'IKAN' })
await isi('pedagang', { id: 1, kode: 'ikan-pak-dedi', nama: 'Lapak Ikan', alamat: 'Pasar simulasi, blok 3', jenis: 'IKAN', jam_batas_pesan: '18:00', url_webhook: 'http://sim', rahasia_ref: 'S1' })
for (const [bahan_id, harga_rp] of [[1, 10500], [2, 9000]])
  await isi('penawaran', { pedagang_id: 1, bahan_id, nama_kemasan: '250 g', isi_gram: 250, harga_rp, diamati_pada: nanti(-1), berlaku_sampai: nanti(2880), versi_harga: 12 })

const sesiBaru = () => isi('sesi', { token_hash: sha(randomUUID()), mode: 'DEMO', versi_izin_data: 'v1', izin_data_pada: nanti(0), kedaluwarsa_at: nanti(1440) })
const rencana = (s, k = {}) => isi('rencana', {
  sesi_id: s.id, kelompok_usia: '9-11', minum_asi: true, menu_diizinkan: true, triase_berlaku_sampai: nanti(1440), anggaran_harian_rp: 18000,
  kas_per_belanja_rp: 70000, kendala: '{}', status_kelayakan: 'SEBAGIAN', hasil: '{}', total_rp: 121800, versi_harga: 12, versi_aturan: 'k1', kedaluwarsa_at: nanti(600), ...k })
const snapshot = (s, r, k = {}) => isi('snapshot', { sesi_id: s.id, jenis: r ? 'PESANAN' : 'RUJUKAN', rencana_id: r?.id ?? null, isi_teks: '{}', hash: sha('{}'), kedaluwarsa_at: nanti(15), ...k })
const putus = (x, k = {}) => isi('persetujuan', { snapshot_id: x.id, hash: x.hash, keputusan: 'SETUJU', kunci_idempotensi: randomUUID(), ...k })
const pesan = (p, k = {}) => isi('pesanan', { kode: 'NB-' + randomUUID(), persetujuan_id: p.id, pedagang_id: 1, tanggal_ambil: '2026-12-24', cara_ambil: 'AMBIL_SENDIRI', cara_bayar: 'BAYAR_DI_WARUNG', total_rp: 10500, batas_jawab_at: nanti(120), ...k })
const rujuk = (p, k = {}) => isi('rujukan', { kode: 'RJ-' + randomUUID(), persetujuan_id: p.id, tujuan: 'Puskesmas simulasi', ...k })
const siapPesan = async () => { const s = await sesiBaru(), r = await rencana(s), x = await snapshot(s, r); return { s, r, x, p: await putus(x) } }

const UJI = {
  // ---------- Rencana ----------
  async 'rencana tanpa izin menu ditolak'() { const s = await sesiBaru(); await ditolak(() => rencana(s, { menu_diizinkan: false }), 'menu_diizinkan') },
  async 'total rencana paling banyak anggaran tujuh hari'() { const s = await sesiBaru(); await rencana(s, { total_rp: 126000 }); await ditolak(() => rencana(s, { total_rp: 126001 })) },

  // ---------- Persetujuan ----------
  async 'menyetujui mengubah status snapshot'() { const { x } = await siapPesan(); sama((await satu('SELECT status FROM snapshot WHERE id = $1', [x.id])).status, 'DISETUJUI') },
  async 'hash berbeda ditolak'() { const s = await sesiBaru(), x = await snapshot(s, await rencana(s)); await ditolak(() => putus(x, { hash: sha('lain') }), 'HASH_BERBEDA') },
  async 'snapshot hanya diputuskan sekali'() { const { x } = await siapPesan(); await ditolak(() => putus(x), 'SNAPSHOT_TIDAK_MENUNGGU') },
  async 'kunci idempotensi tidak bisa dipakai ulang'() { const { s, r, p } = await siapPesan(); const y = await snapshot(s, r); await ditolak(() => putus(y, { kunci_idempotensi: p.kunci_idempotensi })) },
  async 'snapshot kedaluwarsa atau gugur ditolak dengan kode sendiri'() {
    const s = await sesiBaru(), r = await rencana(s)
    await ditolak(async () => putus(await snapshot(s, r, { kedaluwarsa_at: nanti(-1) })), 'SNAPSHOT_KEDALUWARSA')
    await ditolak(async () => putus(await snapshot(s, r, { status: 'KEDALUWARSA' })), 'SNAPSHOT_KEDALUWARSA')
    await ditolak(async () => putus(await snapshot(s, r, { status: 'GUGUR' })), 'SNAPSHOT_GUGUR')
  },
  async 'snapshot rujukan tidak membawa rencana'() { const s = await sesiBaru(), r = await rencana(s); await ditolak(() => snapshot(s, r, { jenis: 'RUJUKAN' })) },
  async 'setuju ditolak selama pesanan lama hidup, menolak tetap boleh'() {
    const { s, r, p } = await siapPesan(); await pesan(p)
    const y = await snapshot(s, r); await ditolak(() => putus(y), 'PESANAN_MASIH_BERJALAN'); await putus(y, { keputusan: 'TOLAK' })
  },
  async 'persetujuan yang sudah ditarik ditolak, untuk rujukan dan pesanan'() {
    const s = await sesiBaru()
    for (const x of [await snapshot(s, null), await snapshot(s, await rencana(s))]) {
      const kunci_idempotensi = randomUUID(); await isi('kunci_ditarik', { kunci_idempotensi, sesi_id: s.id })
      await ditolak(() => putus(x, { kunci_idempotensi }), 'PERSETUJUAN_DITARIK')
    }
  },
  async 'rujukan yang sama sekali saja, kecuali yang lama sudah ditarik'() {
    const s = await sesiBaru(), x = await snapshot(s, null); await ditolak(() => snapshot(s, null), 'snapshot_rujukan_sekali')
    await db.query(`UPDATE snapshot SET isi_teks = '' WHERE id = $1`, [x.id]); await snapshot(s, null)
  },

  // ---------- Pesanan ----------
  async 'pesanan hanya dari persetujuan SETUJU berjenis PESANAN'() {
    const { s, r, p } = await siapPesan(); await pesan(p)
    const tolak = await putus(await snapshot(s, r), { keputusan: 'TOLAK' }); await ditolak(() => pesan(tolak), 'TANPA_PERSETUJUAN')
    const ruj = await putus(await snapshot(s, null)); await ditolak(() => pesan(ruj), 'TANPA_PERSETUJUAN')
    await rujuk(ruj); await ditolak(() => rujuk(p), 'TANPA_PERSETUJUAN')
  },
  async 'sesi pesanan diambil dari snapshot, bukan dari pemanggil'() { const { s, p } = await siapPesan(); sama((await pesan(p, { sesi_id: (await sesiBaru()).id })).sesi_id, s.id) },
  async 'dua pesanan hidup ke warung dan tanggal yang sama ditolak'() {
    const s = await sesiBaru(), r = await rencana(s), a = await putus(await snapshot(s, r)), b = await putus(await snapshot(s, r))
    const o = await pesan(a); await ditolak(() => pesan(a)); await ditolak(() => pesan(b), 'pesanan_satu_hidup')
    await db.query(`UPDATE pesanan SET status = 'DIBATALKAN' WHERE id = $1`, [o.id]); await pesan(b)
  },
  async 'titip uang hanya bersama titip kader'() { const { p } = await siapPesan(); await ditolak(() => pesan(p, { cara_bayar: 'TITIP_UANG_KADER' })); await pesan(p, { cara_bayar: 'TITIP_UANG_KADER', cara_ambil: 'TITIP_KADER' }) },
  async 'harga akhir item tidak melewati yang disetujui'() {
    const { p } = await siapPesan(), o = await pesan(p), item = (k) => isi('pesanan_item', { pesanan_id: o.id, penawaran_id: 1, jumlah_kemasan: 1, harga_disetujui_rp: 10500, ...k })
    await ditolak(() => item({ status: 'DISANGGUPI', harga_akhir_rp: 10501 })); await ditolak(() => item({ status: 'DISANGGUPI' })); await item({ status: 'DISANGGUPI', harga_akhir_rp: 9000 })
  },
  async '"Lanjut tanpa ini" tidak menimpa jawaban warung'() {
    const { p } = await siapPesan(), o = await pesan(p), item = (penawaran_id, k) => isi('pesanan_item', { pesanan_id: o.id, penawaran_id, jumlah_kemasan: 1, harga_disetujui_rp: 10500, ...k })
    sama((await item(1, { status: 'HABIS', dilewati_pada: nanti(0) })).status, 'HABIS'); await ditolak(() => item(2, { dilewati_pada: nanti(0) })); await item(2, { status: 'TIDAK_DIJAWAB' })
  },
  async 'melaporkan kelompok alergen meluas ke semua bahannya'() {
    const r = await db.query(`SELECT DISTINCT b.kode FROM bahan b LEFT JOIN bahan_alergen a ON a.bahan_id = b.id WHERE b.kode = ANY($1) OR a.alergen = ANY($2) ORDER BY 1`, [['kembung'], ['IKAN']])
    sama(r.rows.map((x) => x.kode).join(), 'kembung,lele')
  },
  async 'penyapu menghanguskan pesanan yang tidak dijawab'() {
    const { p } = await siapPesan(), o = await pesan(p, { batas_jawab_at: nanti(-1) })
    await db.query(`UPDATE pesanan SET status = 'HANGUS', versi = versi + 1 WHERE status = 'MENUNGGU_PEDAGANG' AND batas_jawab_at <= now()`)
    sama((await satu('SELECT status FROM pesanan WHERE id = $1', [o.id])).status, 'HANGUS')
  },

  // ---------- Mitra dan pengiriman ----------
  async 'tautan mitra sesuai perannya'() {
    const { s, p } = await siapPesan(), o = await pesan(p), j = await rujuk(await putus(await snapshot(s, null)))
    const token = (peran, pesanan_id, rujukan_id) => isi('token_mitra', { token_hash: sha(randomUUID()), peran, pesanan_id, rujukan_id, kedaluwarsa_at: nanti(60) })
    await token('PEDAGANG', o.id, null); await token('TPG', null, j.id); await ditolak(() => token('PEDAGANG', null, j.id)); await ditolak(() => token('TPG', o.id, null))
  },
  async 'pesan yang sama tidak mengantre dua kali'() {
    const { p } = await siapPesan(), o = await pesan(p), kirim = (k) => isi('pengiriman', { jenis: 'PESANAN_BARU', pesanan_id: o.id, versi_objek: 1, payload: '{}', ...k })
    await kirim(); await ditolak(() => kirim(), 'pengiriman_sekali'); await kirim({ jenis: 'PESANAN_BATAL', versi_objek: 2 })
  },
  async 'waktu dibuka tetap ada sesudah rujukan ditarik'() {
    const s = await sesiBaru(), j = await rujuk(await putus(await snapshot(s, null)), { status: 'DIBUKA', dibuka_at: nanti(0) })
    sama((await satu(`UPDATE rujukan SET status = 'DITARIK' WHERE id = $1 RETURNING dibuka_at IS NOT NULL AS ada`, [j.id])).ada, true)
  },

  // ---------- Paket data ----------
  async 'versi data: satu aktif, yang ditarik tidak aktif, bukan demo wajib disahkan'() {
    const versi = (k) => isi('versi_data', { jenis: 'ATURAN_KLINIS', sumber: 'x', isi: '{}', sha256: sha('x'), aktif: true, ...k })
    await ditolak(() => versi({ versi: '1', untuk_demo: false })); await ditolak(() => versi({ versi: '1', ditarik_pada: nanti(0) }))
    await versi({ versi: '1' }); await ditolak(() => versi({ versi: '2' }), 'versi_data_satu_aktif'); await versi({ versi: '2', aktif: false })
  },
  async 'versi harga berupa angka'() { const v = (versi) => isi('versi_data', { jenis: 'HARGA', versi, sumber: 'x', isi: '{}', sha256: sha('x') }); await v('12'); await ditolak(() => v('desember')) },
  async 'tekstur resep sesuai kelompok usia'() { const r = (tekstur) => isi('resep', { kode: 'r' + tekstur, nama: 'x', slot: 'UTAMA', kelompok_usia: '6-8', tekstur, langkah: 'x' }); await r('LUMAT'); await ditolak(() => r('KELUARGA')) },

  // ---------- Hapus ----------
  async 'menghapus sesi menghapus semua turunannya, audit tetap tanpa sesi'() {
    const { s, p } = await siapPesan(), o = await pesan(p); await isi('pesanan_item', { pesanan_id: o.id, penawaran_id: 1, jumlah_kemasan: 1, harga_disetujui_rp: 1 })
    await rujuk(await putus(await snapshot(s, null))); const a = await isi('audit', { sesi_id: s.id, pelaku: 'PENGASUH', kejadian: 'LEWATI', objek: 'PESANAN_ITEM', objek_id: '118' })
    await db.query('DELETE FROM sesi WHERE id = $1', [s.id])
    for (const t of ['rencana', 'snapshot', 'pesanan', 'rujukan', 'kunci_ditarik']) sama((await satu(`SELECT count(*)::int n FROM ${t} WHERE sesi_id = $1`, [s.id])).n, 0)
    sama((await satu('SELECT count(*)::int n FROM pesanan_item WHERE pesanan_id = $1', [o.id])).n, 0); sama((await satu('SELECT sesi_id FROM audit WHERE id = $1', [a.id])).sesi_id, null)
  },
  async 'penyapu menghapus sesi kedaluwarsa'() {
    const s = await sesiBaru(); await db.query('UPDATE sesi SET kedaluwarsa_at = now() WHERE id = $1', [s.id]); await db.query('DELETE FROM sesi WHERE kedaluwarsa_at <= now()')
    sama((await satu('SELECT count(*)::int n FROM sesi WHERE id = $1', [s.id])).n, 0)
  },
}

let gagal = 0
for (const [nama, f] of Object.entries(UJI)) {   // tiap uji membuat sesinya sendiri
  try { await f(); console.log('LULUS', nama) } catch (e) { gagal++; console.log('GAGAL', nama, '->', e.message) }
}
const n = Object.keys(UJI).length
console.log(`Server: ${n - gagal}/${n} lulus`)
process.exit(gagal ? 1 : 0)
