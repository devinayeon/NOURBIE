import type { Href } from 'expo-router';

import type { IconName } from '@/components/ui/Icon';
import type { StatusTier } from '@/components/ui/StatusShape';

/**
 * Hasil S-05 per tingkat (plan-dev/05-user-flow.md, "Hasil per tingkat"; Figma section "2. Hasil").
 * DATA DUMMY: mesin klinis belum ada, jadi tingkat dan isinya tidak dihitung dari isian.
 * Contoh Kuning sama dengan isian dummy S-04 dan S-19 (KMS T, naik 80 gram dalam 30 hari).
 */

/** MERAH tidak punya layar hasil: langsung S-06 (plan-dev/05, "Hasil per tingkat"). */
export type ResultTier = Exclude<StatusTier, 'red'>;

export type ResultAction = {
  label: string;
  variant: 'primary' | 'secondary' | 'link';
  href: Href;
};

const referral: Omit<ResultAction, 'variant'> = { label: 'Siapkan rujukan', href: '/rujukan/setujui' };
const menu: Omit<ResultAction, 'variant'> = { label: 'Susun menu', href: '/susun/makan' };
const summary: Omit<ResultAction, 'variant'> = { label: 'Tunjukkan ringkasan', href: '/ringkasan' };

export type ResultBody =
  | { kind: 'weightGain'; value: string; caption: string; targetLabel: string; chips: string[] }
  | { kind: 'visitDays'; reasons: { icon: IconName; text: string }[] }
  | { kind: 'growthWatch'; chips: string[]; note: string }
  | { kind: 'reweigh'; subtitle: string; nextDate: { month: number; day: number }; chips: string[] }
  | { kind: 'outOfAge'; subtitle: string };

export type Result = {
  tier: ResultTier;
  /** Nama tingkat untuk pembaca layar. */
  tierLabel: string;
  title: string;
  body: ResultBody;
  actions: ResultAction[];
};

export const dummyResults: Record<ResultTier, Result> = {
  yellow: {
    tier: 'yellow',
    tierLabel: 'Tingkat kuning',
    title: 'Berat anak perlu dicek petugas minggu ini',
    body: {
      kind: 'weightGain',
      value: '80 g',
      caption: 'naik dalam 30 hari',
      targetLabel: '300 g, paling sedikit di KMS',
      chips: ['KMS bertanda T', 'Ini bukan diagnosis.'],
    },
    actions: [
      { ...referral, variant: 'primary' },
      { ...menu, variant: 'secondary' },
      { ...summary, variant: 'link' },
    ],
  },
  orange: {
    tier: 'orange',
    tierLabel: 'Tingkat oranye',
    title: 'Bawa anak ke Puskesmas hari ini atau besok',
    body: {
      kind: 'visitDays',
      reasons: [
        { icon: 'drop', text: 'Diare 2 minggu atau lebih' },
        { icon: 'bowl', text: 'Menu ditutup. Periksakan anak dulu.' },
      ],
    },
    actions: [
      { ...referral, variant: 'primary' },
      { ...summary, variant: 'secondary' },
    ],
  },
  green: {
    tier: 'green',
    tierLabel: 'Tingkat hijau',
    title: 'Tidak ada tanda yang kami kenali dari data ini',
    body: { kind: 'growthWatch', chips: ['Naik 350 gram', 'KMS bertanda N'], note: 'Timbang lagi bulan depan.' },
    actions: [{ ...menu, variant: 'primary' }],
  },
  gray: {
    tier: 'gray',
    tierLabel: 'Tingkat abu',
    title: 'Data belum cukup untuk menilai',
    body: {
      kind: 'reweigh',
      subtitle: 'Timbang lagi sekitar',
      nextDate: { month: 0, day: 23 },
      chips: ['Jarak timbang 12 hari'],
    },
    actions: [{ ...menu, variant: 'primary' }],
  },
  outOfAge: {
    tier: 'outOfAge',
    tierLabel: 'Di luar usia',
    title: 'Aplikasi ini untuk usia 6 sampai 23 bulan',
    body: { kind: 'outOfAge', subtitle: 'Tanyakan ke Posyandu.' },
    actions: [{ label: 'Ubah tanggal lahir', variant: 'primary', href: '/periksa/anak' }],
  },
};

/** Nilai parameter `?tingkat=` untuk melihat varian lain selama belum ada mesin klinis. */
export const tierParams: Record<string, ResultTier> = {
  kuning: 'yellow',
  oranye: 'orange',
  hijau: 'green',
  abu: 'gray',
  luar: 'outOfAge',
};

/**
 * Dummy preview skenario B dari S-22.
 * Tingkat final ditentukan mesin klinis
 * saat tahap integrasi.
 */
export const demoWeightLossResult: Result = {
  ...dummyResults.yellow,

  body: {
    kind: 'weightGain',
    value: '100 g',
    caption: 'turun dalam 30 hari',
    targetLabel: '300 g, paling sedikit di KMS',

    chips: [
      'KMS bertanda T',
      'Berat turun 100 gram',
      'Ini bukan diagnosis.',
    ],
  },
};