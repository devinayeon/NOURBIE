import type { FoodTileItem } from '@/components/blocks/FoodTileGrid';

/**
 * Pilihan S-07 Makanan anak (Figma 107:2895 dan 107:2962). Urutan dan label dari Figma.
 * Belum ada mesin menu: jawaban hanya disimpan di state layar.
 */

export type AllergenId = 'egg' | 'fish' | 'shrimp' | 'cowMilk' | 'soy' | 'peanut' | 'wheat';

export const allergenTiles: readonly (FoodTileItem & { id: AllergenId })[] = [
  { id: 'egg', label: 'Telur', art: require('@/assets/ilustrasi/bahan/telur.svg') },
  { id: 'fish', label: 'Ikan', art: require('@/assets/ilustrasi/bahan/kembung.svg') },
  { id: 'shrimp', label: 'Udang', art: require('@/assets/ilustrasi/bahan/udang.svg') },
  { id: 'cowMilk', label: 'Susu sapi', art: require('@/assets/ilustrasi/bahan/susu.svg') },
  { id: 'soy', label: 'Kedelai', art: require('@/assets/ilustrasi/bahan/kedelai.svg') },
  { id: 'peanut', label: 'Kacang tanah', art: require('@/assets/ilustrasi/bahan/kacang-tanah.svg') },
  { id: 'wheat', label: 'Gandum', art: require('@/assets/ilustrasi/bahan/gandum.svg') },
];

export const breastfeedingOptions = [
  { value: 'yes', label: 'Ya' },
  { value: 'no', label: 'Tidak' },
] as const;

export type Breastfeeding = (typeof breastfeedingOptions)[number]['value'];

/**
 * Keterangan bahan yang ikut dibuang bila kelompok itu ditandai pemicu reaksi.
 * Hanya udang yang tertulis di dokumen (US-07 di plan-dev/03-user-story.md dan Figma);
 * kelompok lain belum diberi keterangan supaya tidak mengarang aturan.
 */
export const reactionNotes: Partial<Record<AllergenId, string>> = {
  shrimp: 'Udang, rebon, terasi, dan petis tidak dipakai.',
};
