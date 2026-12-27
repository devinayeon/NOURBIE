import type { BirthDateValue } from '@/components/blocks/BirthDateField';
import type { ChildSex } from '@/components/ui/ChildAvatar';

/** Isian awal S-03 (data dummy, sama dengan contoh di Figma). */
export const dummyChildForm: { name: string; sex: ChildSex; birthDate: BirthDateValue } = {
  name: 'Naya',
  sex: 'female',
  birthDate: { day: '21', month: 1, year: '2026' },
};

/** Jawaban "Lahir cukup bulan?". */
export type TermAnswer = 'yes' | 'no' | 'unknown';

export const termOptions: { value: TermAnswer; label: string }[] = [
  { value: 'yes', label: 'Ya' },
  { value: 'no', label: 'Tidak' },
  { value: 'unknown', label: 'Tidak tahu' },
];

/** Batas penghitung "Lahir minggu ke berapa?" bila tidak cukup bulan (sebelum minggu 37). */
export const pretermWeekRange = { min: 22, max: 36, initial: 34 };

export const sexOptions: { value: ChildSex; label: string }[] = [
  { value: 'female', label: 'Perempuan' },
  { value: 'male', label: 'Laki-laki' },
];
