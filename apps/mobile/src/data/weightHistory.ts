export type WeightMeasurement = {
  id: string;
  month: string;
  dateLabel: string;
  weightGrams: number;

  gainGrams: number | null;
  targetGrams: number | null;
};

export type WeightHistoryState =
  | 'ready'
  | 'empty'
  | 'emergency'
  | 'single';

/**
 * Fixture berdasarkan desain Figma S-16.
 *
 * Target hanya untuk preview visual,
 * bukan hasil perhitungan klinis.
 */
export const weightHistory: WeightMeasurement[] = [
  {
    id: 'august',
    month: 'Agu',
    dateLabel: 'Agustus',
    weightGrams: 6700,
    gainGrams: 400,
    targetGrams: 400,
  },
  {
    id: 'september',
    month: 'Sep',
    dateLabel: 'September',
    weightGrams: 7050,
    gainGrams: 350,
    targetGrams: 300,
  },
  {
    id: 'october',
    month: 'Okt',
    dateLabel: 'Oktober',
    weightGrams: 7350,
    gainGrams: 300,
    targetGrams: 300,
  },
  {
    id: 'november',
    month: 'Nov',
    dateLabel: '23 Nov',
    weightGrams: 7600,
    gainGrams: 250,
    targetGrams: 300,
  },
  {
    id: 'december',
    month: 'Des',
    dateLabel: '23 Des',
    weightGrams: 7680,
    gainGrams: 80,
    targetGrams: 300,
  },
];

export function getWeightHistoryState(
  preview?: string,
): WeightHistoryState {
  switch (preview) {
    case 'empty':
    case 'emergency':
    case 'single':
      return preview;

    default:
      return 'ready';
  }
}

export function getWeightHistory(
  state: WeightHistoryState,
): WeightMeasurement[] {
  if (state === 'empty') {
    return [];
  }

  if (state === 'single') {
    return [
      {
        ...weightHistory[weightHistory.length - 1],
        gainGrams: null,
        targetGrams: null,
      },
    ];
  }

  return weightHistory;
}

export function formatWeight(
  grams: number,
): string {
  return (grams / 1000).toLocaleString('id-ID', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

export function formatWeightGain(
  grams: number | null,
): string {
  if (grams === null) {
    return 'Belum ada pembanding';
  }

  if (grams < 0) {
    return `Turun ${Math.abs(grams)} gram`;
  }

  if (grams === 0) {
    return 'Berat tidak berubah';
  }

  return `Naik ${grams} gram`;
}