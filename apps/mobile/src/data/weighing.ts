import type { BirthDateValue } from '@/components/blocks/BirthDateField';

/** Isian awal S-04 (data dummy, sama dengan contoh di Figma). */
export const dummyWeighing: {
  previous: { weight: string; date: BirthDateValue };
  current: { weight: string; date: BirthDateValue };
} = {
  previous: { weight: '7,60', date: { day: '23', month: 10, year: '2026' } },
  current: { weight: '7,68', date: { day: '23', month: 11, year: '2026' } },
};

/**
 * Anak di atas 12 bulan ditanya berat dua bulan lalu (plan-dev/05-user-flow.md, naskah S-04).
 */
export const TWO_MONTH_GAP_AFTER_MONTHS = 12;
