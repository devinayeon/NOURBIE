/**
 * S-08 Uang belanja. Nilai awal DUMMY sama dengan Figma 107:3016.
 * Satu koin Rp2.000 dan satu langkah per hari = satu koin (plan-dev/12-desain-ui.md, "Koin").
 * Langkah uang per belanja tidak tertulis di dokumen; Rp5.000 dipakai sementara.
 */
export const COIN_VALUE = 2_000;
export const DAILY_STEP = COIN_VALUE;
export const DAILY_MIN = COIN_VALUE;
export const PER_TRIP_STEP = 5_000;
export const PER_TRIP_MIN = PER_TRIP_STEP;
export const DAYS_PER_WEEK = 7;

export const fridgeOptions = [
  { value: 'yes', label: 'Ada' },
  { value: 'no', label: 'Tidak' },
] as const;

export type Fridge = (typeof fridgeOptions)[number]['value'];

export const dummyMoney: { daily: number; perTrip: number; fridge: Fridge } = {
  daily: 18_000,
  perTrip: 65_000,
  fridge: 'yes',
};
