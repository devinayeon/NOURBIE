import type { ChipBackground } from '@/components/ui/IconChip';
import type { IconName } from '@/components/ui/Icon';

/**
 * Data dummy S-02 Tanda bahaya (plan-dev/05-user-flow.md, "Pertanyaan S-02").
 * Belum ada mesin klinis: arti jawaban hanya dipakai layar untuk memilih langkah berikutnya.
 */

/** Panggilan anak dummy untuk judul "Periksa {panggilan}". */
export const dummyChild = { callName: 'Naya' };

/**
 * - safe: tidak ada tanda, lanjut ke pertanyaan berikutnya
 * - sign: ada tanda bahaya, buka S-06
 * - unsure: "Tidak yakin", dihitung sebagai ada tanda
 * - oneLeg: "Satu kaki", alur tetap lanjut (hasil nanti ORANYE)
 */
export type DangerAnswer = 'safe' | 'sign' | 'unsure' | 'oneLeg';

export type FootArt = 'swollen' | 'normal';

export type ListOption = {
  label: string;
  answer: DangerAnswer;
  icon: IconName;
  background: ChipBackground;
};

export type CardOption = {
  label: string;
  answer: DangerAnswer;
  /** Dua kaki kiri-kanan; kosong berarti chip "Tidak yakin". */
  feet?: [FootArt, FootArt];
};

export type DangerQuestion =
  | { id: string; title: string; layout: 'list'; illustration?: 'cup'; options: ListOption[] }
  | { id: string; title: string; layout: 'grid'; options: CardOption[] };

const yes: ListOption = { label: 'Ya', answer: 'sign', icon: 'check', background: 'chipMint' };
const no: ListOption = { label: 'Tidak', answer: 'safe', icon: 'cross', background: 'chipTomato' };
const unsure: ListOption = { label: 'Tidak yakin', answer: 'unsure', icon: 'question', background: 'chipButter' };

export const dangerQuestions: DangerQuestion[] = [
  {
    id: 'drink',
    title: 'Masih bisa minum atau menyusu?',
    layout: 'list',
    illustration: 'cup',
    options: [
      { label: 'Bisa', answer: 'safe', icon: 'check', background: 'chipMint' },
      { label: 'Tidak bisa', answer: 'sign', icon: 'cross', background: 'chipTomato' },
      unsure,
    ],
  },
  { id: 'vomit', title: 'Semua yang masuk dimuntahkan?', layout: 'list', options: [yes, no, unsure] },
  { id: 'seizure', title: 'Ada kejang?', layout: 'list', options: [yes, no, unsure] },
  {
    id: 'lethargic',
    title: 'Sangat lemas, sulit dibangunkan, atau tidak sadar?',
    layout: 'list',
    options: [yes, no, unsure],
  },
  { id: 'breathing', title: 'Sesak napas atau bibir membiru?', layout: 'list', options: [yes, no, unsure] },
  {
    id: 'edema',
    title: 'Kaki bengkak?',
    layout: 'grid',
    options: [
      { label: 'Dua kaki', answer: 'sign', feet: ['swollen', 'swollen'] },
      { label: 'Satu kaki', answer: 'oneLeg', feet: ['swollen', 'normal'] },
      { label: 'Tidak', answer: 'safe', feet: ['normal', 'normal'] },
      { label: 'Tidak yakin', answer: 'unsure' },
    ],
  },
];
