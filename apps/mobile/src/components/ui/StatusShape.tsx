import { Image } from 'expo-image';

/**
 * Bentuk tingkat dari set `Status` di Figma (node 110:1627): bentuk lebih dulu, warna menyusul.
 * Merah segi delapan, kuning belah ketupat, oranye segitiga, hijau lingkaran centang, abu lingkaran putus-putus,
 * di luar usia kotak.
 */
const shapeSources = {
  red: require('@/assets/ilustrasi/status/merah.svg'),
  yellow: require('@/assets/ilustrasi/status/kuning.svg'),
  orange: require('@/assets/ilustrasi/status/oranye.svg'),
  green: require('@/assets/ilustrasi/status/hijau.svg'),
  gray: require('@/assets/ilustrasi/status/abu.svg'),
  outOfAge: require('@/assets/ilustrasi/status/luar.svg'),
} as const;

export type StatusTier = keyof typeof shapeSources;

export type StatusShapeProps = {
  tier: StatusTier;
  /** Sisi dalam dp. Bawaan 52, seperti di bilah atas S-05. */
  size?: number;
  /** Nama tingkat untuk pembaca layar, misalnya "Tingkat kuning". */
  accessibilityLabel: string;
};

export function StatusShape({ tier, size = 52, accessibilityLabel }: StatusShapeProps) {
  return (
    <Image
      source={shapeSources[tier]}
      style={{ width: size, height: size }}
      contentFit="contain"
      accessible
      accessibilityRole="image"
      accessibilityLabel={accessibilityLabel}
    />
  );
}
