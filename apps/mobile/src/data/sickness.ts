import type { IconName } from '@/components/ui/Icon';

/**
 * Pilihan S-20 Sakit lain (plan-dev/05-user-flow.md, naskah S-20; ikon dari Figma 107:3688).
 * Layar ini hanya mencatat jawaban; penilaiannya milik mesin klinis (R6, plan-dev/09).
 */
export type SicknessId =
  | 'fever'
  | 'bloodyDiarrhea'
  | 'longDiarrhea'
  | 'longCough'
  | 'tbContact'
  | 'hardToSwallow'
  | 'ongoingTreatment'
  | 'unsure';

export const sicknessOptions: readonly { id: SicknessId; label: string; icon: IconName }[] = [
  { id: 'fever', label: 'Demam', icon: 'thermometer' },
  { id: 'bloodyDiarrhea', label: 'Diare berdarah', icon: 'blood' },
  { id: 'longDiarrhea', label: 'Diare 2 minggu atau lebih', icon: 'drop' },
  { id: 'longCough', label: 'Batuk 2 minggu atau lebih', icon: 'cough' },
  { id: 'tbContact', label: 'Serumah dengan orang sakit TB', icon: 'house' },
  { id: 'hardToSwallow', label: 'Sulit menelan', icon: 'swallow' },
  { id: 'ongoingTreatment', label: 'Penyakit yang harus berobat terus, misalnya jantung', icon: 'heart' },
  { id: 'unsure', label: 'Tidak yakin', icon: 'question' },
];

/** "Tidak ada" mengosongkan pilihan lain (plan-dev/12-desain-ui.md, `DaftarCentang`). */
export const NO_SICKNESS_LABEL = 'Tidak ada';
