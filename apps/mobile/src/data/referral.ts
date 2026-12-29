export type ReferralVariant =
  | 'regular'
  | 'urgent'
  | 'emergency';

export type ReferralMenuPermission =
  | 'open'
  | 'held';

export type ReferralRow = {
  id: string;
  label: string;
  value: string;
};

export type ReferralSummaryData = {
  variant: ReferralVariant;
  menuPermission: ReferralMenuPermission;
  rows: readonly ReferralRow[];
  destination: string;
  purpose: string;
  isSimulation: boolean;
};

/**
 * Data contoh berdasarkan Figma S-13.
 *
 * Bukan hasil mesin klinis.
 * Nantinya berasal dari penapisan
 * dan pengukuran yang tersimpan di HP.
 */
const commonRows: readonly ReferralRow[] = [
  {
    id: 'child',
    label: 'Anak',
    value: 'Naya, perempuan,\n10 bulan',
  },
  {
    id: 'weight',
    label: 'Berat',
    value: '7,60 kg (23 Nov),\n7,68 kg (23 Des)',
  },
  {
    id: 'height',
    label: 'Panjang',
    value: '70,0 cm (23 Des)',
  },
  {
    id: 'kms',
    label: 'KMS',
    value: 'T, tidak naik',
  },
];

export const referralSummaries:
  Record<ReferralVariant, ReferralSummaryData> = {
    regular: {
      variant: 'regular',
      menuPermission: 'open',

      rows: [
        ...commonRows,

        {
          id: 'danger',
          label: 'Tanda bahaya',
          value: '6 ditanya, tidak ada',
        },
        {
          id: 'sickness',
          label: 'Sakit lain',
          value: 'Tidak ada',
        },
        {
          id: 'calculation',
          label: 'Hitungan',
          value: 'Skor WHO berat dan panjang',
        },
        {
          id: 'reason',
          label: 'Alasan',
          value: 'Berat perlu dicek minggu ini',
        },
      ],

      destination: 'Puskesmas simulasi',
      purpose: 'Untuk pemeriksaan minggu ini',
      isSimulation: true,
    },

    urgent: {
      variant: 'urgent',
      menuPermission: 'held',

      rows: [
        ...commonRows,

        {
          id: 'danger',
          label: 'Tanda bahaya',
          value: '6 ditanya, tidak ada',
        },
        {
          id: 'sickness',
          label: 'Sakit lain',
          value: 'Belum tersedia',
        },
        {
          id: 'calculation',
          label: 'Hitungan',
          value: 'Skor WHO berat dan panjang',
        },
        {
          id: 'reason',
          label: 'Alasan',
          value: 'Perlu diperiksa hari ini atau besok',
        },
      ],

      destination: 'Puskesmas simulasi',
      purpose: 'Untuk pemeriksaan hari ini atau besok',
      isSimulation: true,
    },

    emergency: {
      variant: 'emergency',
      menuPermission: 'held',

      rows: [
        ...commonRows,

        {
          id: 'danger',
          label: 'Tanda bahaya',
          value: 'Kejang pukul 09.10',
        },
        {
          id: 'sickness',
          label: 'Sakit lain',
          value: 'Belum ditanya',
        },
        {
          id: 'calculation',
          label: 'Hitungan',
          value: 'Skor WHO berat dan panjang',
        },
        {
          id: 'reason',
          label: 'Alasan',
          value: 'Anak perlu diperiksa sekarang',
        },
      ],

      destination: 'Puskesmas simulasi',
      purpose: 'Untuk pemeriksaan sekarang',
      isSimulation: true,
    },
  };

export function getReferralVariant(
  value: string | undefined,
): ReferralVariant {
  switch (value) {
    case 'emergency':
      return 'emergency';

    case 'urgent':
      return 'urgent';

    default:
      return 'regular';
  }
}
