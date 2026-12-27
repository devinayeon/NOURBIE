import type { IconName } from '@/components/ui/Icon';
import type {
  ChipBackground,
} from '@/components/ui/IconChip';

export type PrivacyRow = {
  id: string;
  label: string;
  value: string;
};

export type PrivacySection = {
  id: string;
  title: string;
  icon: IconName;
  iconBackground: ChipBackground;
  rows: readonly PrivacyRow[];
};

export type PrivacyState =
  | 'ready'
  | 'confirm-delete'
  | 'empty'
  | 'offline-delete';

/**
 * Data contoh berdasarkan Figma S-17.
 *
 * Nantinya bagian data lokal berasal
 * dari SQLite dan riwayat pengiriman
 * berasal dari catatan persetujuan.
 */
export const privacySections:
  readonly PrivacySection[] = [
    {
      id: 'local',
      title: 'Tersimpan di HP ini',
      icon: 'phone',
      iconBackground: 'privacyLocalChip',

      rows: [
        {
          id: 'child',
          label: 'Data Naya',
          value: 'lahir 21 Feb 2026',
        },
        {
          id: 'weight',
          label: 'Riwayat berat',
          value: '5 kali',
        },
        {
          id: 'allergy',
          label: 'Alergi',
          value: 'udang',
        },
        {
          id: 'menu',
          label: 'Menu',
          value: '7 hari',
        },
      ],
    },
    {
      id: 'sent',
      title: 'Pernah dikirim',
      icon: 'send',
      iconBackground: 'privacySentChip',

      rows: [
        {
          id: 'menu-request',
          label: 'Untuk menu',
          value: '23 Des, tanpa nama',
        },
        {
          id: 'order',
          label: 'Pesanan bahan',
          value: '23 Des, tanpa nama',
        },
        {
          id: 'referral',
          label: 'Rujukan',
          value: '23 Des, dengan nama',
        },
      ],
    },
  ];

export const emptyPrivacySections:
  readonly PrivacySection[] =
    privacySections.map((section) => ({
      ...section,
      rows: [],
    }));

export const deleteDialog = {
  title: 'Hapus semua data anak?',

  description:
    'Pesanan ikut terhapus. Warung tidak diberi tahu. Petugas yang sudah membaca rujukan tetap mengetahuinya.',

  safeLabel: 'Jangan hapus',
  deleteLabel: 'Hapus',
};

export const offlineDeleteMessage =
  'Data di HP ini sudah dihapus. Buka aplikasi lagi saat ada sinyal, supaya data di server ikut terhapus. Jangan copot aplikasi dulu.';

export function getPrivacyState(
  preview?: string,
): PrivacyState {
  switch (preview) {
    case 'confirm-delete':
    case 'empty':
    case 'offline-delete':
      return preview;

    default:
      return 'ready';
  }
}
