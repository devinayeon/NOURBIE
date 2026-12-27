import { Image } from 'expo-image';
import { StyleSheet, View, useWindowDimensions } from 'react-native';

import { Mascot } from '@/components/ui/Mascot';
import { colors, sizes } from '@/theme';

/**
 * Dacin S-04 (Figma "Dacin", 360 × 266 dp): jam timbangan dengan jarum yang mengikuti berat,
 * tiang, keranjang, dan maskot Anak Tegak. Gambar diam dari assets/ilustrasi/dacin; jarum
 * digambar di sini agar bisa berputar. Seluruh adegan diperkecil bila layar < 360 dp.
 */

const STAGE = { width: sizes.screenWidth, height: 266 };
const DIAL = { left: 14, top: 10, size: 176 };
const DIAL_CENTER = { x: DIAL.left + DIAL.size / 2, y: DIAL.top + DIAL.size / 2 };
const NEEDLE = { length: 59.3, thickness: 7.2 };
const HUB = 19.8;

/**
 * Sudut jarum (derajat dari arah jam 12, searah jarum jam) diturunkan dari dua frame Figma:
 * 7,68 kg → −50° (S-04 Berat anak) dan 76,8 kg → 126° (S-04 Salah koma).
 * Dibatasi pada garis skala terluar, ±135°.
 */
function needleAngle(kg: number | null) {
  const value = kg ?? 0;
  const degrees = -69.6 + 2.546 * value;
  return Math.max(-135, Math.min(135, degrees));
}

export function Scale({ weightKg }: { weightKg: number | null }) {
  const { width } = useWindowDimensions();
  const scale = Math.min(1, Math.min(width, sizes.maxContentWidth) / STAGE.width);
  const angle = needleAngle(weightKg);

  return (
    <View
      style={[styles.frame, { height: STAGE.height * scale }]}
      importantForAccessibility="no-hide-descendants"
      accessibilityElementsHidden>
      <View style={[styles.stage, { transform: [{ scale }] }]}>
        <Image source={require('@/assets/ilustrasi/dacin/tiang.svg')} style={styles.bar} contentFit="contain" />
        <Image source={require('@/assets/ilustrasi/dacin/muka.svg')} style={styles.dial} contentFit="contain" />
        <View style={[styles.needleTrack, { transform: [{ rotate: `${angle}deg` }] }]}>
          <View style={styles.needle} />
        </View>
        <View style={styles.hub} />
        <Image
          source={require('@/assets/ilustrasi/dacin/keranjang-belakang.svg')}
          style={styles.basket}
          contentFit="contain"
        />
        <Mascot pose="childStanding" size={148} style={styles.mascot} />
        <Image
          source={require('@/assets/ilustrasi/dacin/keranjang-depan.svg')}
          style={styles.basket}
          contentFit="contain"
        />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  frame: {
    width: '100%',
    alignItems: 'center',
    overflow: 'hidden',
  },
  // Skala dari tengah atas, supaya adegan tetap menempel ke atas saat diperkecil.
  stage: {
    width: STAGE.width,
    height: STAGE.height,
    transformOrigin: 'top',
  },
  bar: {
    position: 'absolute',
    left: 20,
    top: -10,
    width: 320,
    height: 266,
  },
  dial: {
    position: 'absolute',
    left: DIAL.left,
    top: DIAL.top,
    width: DIAL.size,
    height: DIAL.size,
  },
  // Kotak setinggi dua kali jarum, berpusat di poros: diputar, jarum di separuh atasnya ikut berputar.
  needleTrack: {
    position: 'absolute',
    left: DIAL_CENTER.x - NEEDLE.thickness / 2,
    top: DIAL_CENTER.y - NEEDLE.length,
    width: NEEDLE.thickness,
    height: NEEDLE.length * 2,
  },
  needle: {
    height: NEEDLE.length + NEEDLE.thickness / 2,
    borderRadius: NEEDLE.thickness / 2,
    backgroundColor: colors.scaleNeedle,
  },
  hub: {
    position: 'absolute',
    left: DIAL_CENTER.x - HUB / 2,
    top: DIAL_CENTER.y - HUB / 2,
    width: HUB,
    height: HUB,
    borderRadius: HUB / 2,
    backgroundColor: colors.scaleHub,
  },
  basket: {
    position: 'absolute',
    left: 178,
    top: 22,
    width: 182,
    height: 244,
  },
  mascot: {
    position: 'absolute',
    left: 199,
    top: 66,
  },
});
