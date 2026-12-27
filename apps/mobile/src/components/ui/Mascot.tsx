import { Image } from 'expo-image';
import type { ImageStyle, StyleProp } from 'react-native';

/**
 * Pose maskot NOURBIE (komponen `Maskot`, varian `Pose=` di Figma).
 * Tahap 1 baru memuat pose untuk S-01.
 * Jangan tampil di layar darurat, rujukan, pesanan, atau reaksi.
 */
const poseSources = {
  motherGreeting: require('@/assets/ilustrasi/mascot/ibu-menyapa.svg'),
  childCheerful: require('@/assets/ilustrasi/mascot/anak-ceria.svg'),
  childStanding: require('@/assets/ilustrasi/mascot/anak-tegak.svg'),
  sick: require('@/assets/ilustrasi/mascot/sakit.svg'),
  growthWatch: require('@/assets/ilustrasi/mascot/pantau-tumbuh.svg'),
  cooking: require('@/assets/ilustrasi/mascot/masak.svg'),
  childSorry: require('@/assets/ilustrasi/mascot/anak-maaf.svg'),
  childRefusing: require('@/assets/ilustrasi/mascot/anak-tidak-mau.svg'),
  motherResting: require('@/assets/ilustrasi/mascot/ibu-istirahat.svg'),
  mealTime: require('@/assets/ilustrasi/mascot/waktunya-makan.svg'),
} as const;

/** Tinggi dibagi lebar untuk pose yang tidak persegi (`Pose=Sakit` dan `Pose=Pantau Tumbuh`, 240 × 210). */
const poseAspect: Partial<Record<keyof typeof poseSources, number>> = {
  sick: 210 / 240,
  growthWatch: 210 / 240,
};

export type MascotPose = keyof typeof poseSources;

export type MascotProps = {
  pose: MascotPose;
  /** Lebar gambar dalam dp; tinggi mengikuti bentuk pose (persegi bila tidak disebut). */
  size: number;
  style?: StyleProp<ImageStyle>;
};

/** Maskot selalu hiasan, jadi disembunyikan dari pembaca layar. */
export function Mascot({ pose, size, style }: MascotProps) {
  return (
    <Image
      source={poseSources[pose]}
      style={[{ width: size, height: size * (poseAspect[pose] ?? 1) }, style]}
      contentFit="contain"
      accessible={false}
      importantForAccessibility="no-hide-descendants"
    />
  );
}
