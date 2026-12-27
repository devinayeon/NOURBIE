/**
 * Membaca berat yang diketik (plan-dev/03-user-story.md US-02 dan 12-desain-ui.md):
 * "7,68" atau "768" sama-sama 7 kilo 680 gram. Bukan aturan klinis.
 */

/**
 * "Berat di luar 1–30 kg … Tolak; angkanya tidak mungkin" (tabel validasi isian
 * plan-dev/09-mesin-klinis.md). Di luar rentang ini kalimat "Periksa letak komanya" muncul.
 */
export const COMMA_CHECK_RANGE_KG = { min: 1, max: 30 };

/** Berat dalam kg, atau null bila teks belum berupa angka. */
export function parseWeightKg(raw: string): number | null {
  const text = raw.trim().replace('.', ',');
  if (!/^\d+(,\d*)?$/.test(text)) return null;

  if (text.includes(',')) {
    const kg = Number(text.replace(',', '.'));
    return kg > 0 ? kg : null;
  }
  const whole = Number(text);
  if (whole <= 0) return null;
  // Tanpa koma, tiga angka atau lebih dibaca sebagai kg dengan dua desimal: 768 → 7,68.
  return text.length >= 3 ? whole / 100 : whole;
}

function splitKiloGram(kg: number) {
  const grams = Math.round(kg * 1000);
  return { kilo: Math.floor(grams / 1000), gram: grams % 1000 };
}

/** "7 kilo 680 gram", "8 kilo", atau "680 gram". */
export function weightInWords(kg: number) {
  const { kilo, gram } = splitKiloGram(kg);
  if (kilo === 0) return `${gram} gram`;
  if (gram === 0) return `${kilo} kilo`;
  return `${kilo} kilo ${gram} gram`;
}

/** Kalimat koma bergeser, atau null bila angkanya masuk akal. */
export function commaWarning(kg: number) {
  const { kilo, gram } = splitKiloGram(kg);
  if (kg > COMMA_CHECK_RANGE_KG.max) return `${kilo} kilo? Periksa letak komanya.`;
  if (kg < COMMA_CHECK_RANGE_KG.min) return `${kilo === 0 ? `${gram} gram` : weightInWords(kg)}? Periksa letak komanya.`;
  return null;
}
