/**
 * Pilihan dan isian awal S-19 Panjang dan KMS (plan-dev/05-user-flow.md, naskah S-19).
 * Isian awal adalah data dummy, sama dengan contoh di Figma.
 */

export type MeasurePosition = 'lying' | 'standing';

export const positionOptions = [
  { value: 'lying', label: 'Berbaring' },
  { value: 'standing', label: 'Berdiri' },
] as const satisfies readonly { value: MeasurePosition; label: string }[];

/** Huruf terakhir di KMS: N naik, T tidak naik, atau tidak tahu. */
export type KmsMark = 'N' | 'T' | 'unknown';

export const kmsOptions: readonly { value: KmsMark; letter: string | null; label: string }[] = [
  { value: 'N', letter: 'N', label: 'Naik' },
  { value: 'T', letter: 'T', label: 'Tidak naik' },
  { value: 'unknown', letter: null, label: 'Tidak tahu' },
];

export const dummyMeasuring: { position: MeasurePosition; length: string; kms: KmsMark; arm: string } = {
  position: 'lying',
  length: '70,0',
  kms: 'T',
  arm: '',
};
