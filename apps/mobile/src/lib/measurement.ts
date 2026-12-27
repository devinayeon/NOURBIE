/**
 * Membaca panjang badan dan lingkar lengan (LiLA) yang diketik, dalam cm.
 * Batas di sini hanya batas "angka tidak mungkin" dari tabel validasi isian
 * plan-dev/09-mesin-klinis.md; bukan aturan klinis, dan tidak menilai anak.
 */

export type Range = { min: number; max: number };

/** "Panjang di luar 40–120 cm … Tolak; angkanya tidak mungkin" (plan-dev/09). */
export const LENGTH_RANGE_CM: Range = { min: 40, max: 120 };
/** "LiLA di luar 5–30 cm … Tolak". LiLA 11,2 yang diketik 112 berhenti di sini (plan-dev/09). */
export const ARM_RANGE_CM: Range = { min: 5, max: 30 };

/** Angka desimal dengan koma atau titik, misalnya "70,0" atau "70.5". Null bila bukan angka. */
export function parseDecimal(raw: string): number | null {
  const text = raw.trim().replace('.', ',');
  if (!/^\d+(,\d*)?$/.test(text)) return null;
  const value = Number(text.replace(',', '.'));
  return value > 0 ? value : null;
}

/** "70,0": satu angka di belakang koma, seperti di Figma. */
export function formatCm(value: number) {
  return value.toFixed(1).replace('.', ',');
}

/** Kalimat bila angka di luar batas yang mungkin; null bila angkanya mungkin. */
export function outOfRangeMessage(value: number, range: Range) {
  if (value > range.max) return `${formatCm(value)} cm? Periksa letak komanya.`;
  if (value < range.min) return `${formatCm(value)} cm? Periksa angkanya.`;
  return null;
}
