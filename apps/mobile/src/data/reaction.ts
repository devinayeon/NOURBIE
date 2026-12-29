export type ReactionSymptomId =
  | 'breathing'
  | 'swollenFace'
  | 'vomiting'
  | 'weakness'
  | 'rash';

export type ReactionSymptom = {
  id: ReactionSymptomId;
  label: string;
  image: number;
  urgent: boolean;
};

/**
 * S-23 Reaksi setelah makan.
 *
 * Pilihan dan tujuan navigasi mengikuti
 * dokumentasi NOURBIE.
 */
export const reactionSymptoms: readonly ReactionSymptom[] = [
  {
    id: 'breathing',
    label: 'Sesak',
    image: require(
      '@/assets/ilustrasi/icon/napas.svg'
    ),
    urgent: true,
  },
  {
    id: 'swollenFace',
    label: 'Wajah bengkak',
    image: require(
      '@/assets/ilustrasi/icon/wajah.svg'
    ),
    urgent: true,
  },
  {
    id: 'vomiting',
    label: 'Muntah berulang',
    image: require(
      '@/assets/ilustrasi/icon/muntah.svg'
    ),
    urgent: true,
  },
  {
    id: 'weakness',
    label: 'Sangat lemas',
    image: require(
      '@/assets/ilustrasi/icon/lemas.svg'
    ),
    urgent: true,
  },
  {
    id: 'rash',
    label: 'Ruam atau gatal',
    image: require(
      '@/assets/ilustrasi/icon/ruam.svg'
    ),
    urgent: false,
  },
];