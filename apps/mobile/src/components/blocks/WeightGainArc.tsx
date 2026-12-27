import { Image } from 'expo-image';
import { StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/Text';
import { spacing } from '@/theme';

export type WeightGainArcProps = {
  /** "80 g". */
  value: string;
  /** "naik dalam 30 hari". */
  caption: string;
  /** Label ujung kanan busur, misalnya "300 g, paling sedikit di KMS". */
  targetLabel: string;
};

/**
 * Busur kenaikan berat S-05 Kuning (Figma "Busur kenaikan berat", 320 × 200).
 * Gambar busurnya diam dari Figma (assets/ilustrasi/hasil); belum digambar dari angka,
 * karena react-native-svg belum dipasang dan hasilnya masih data dummy.
 */
export function WeightGainArc({ value, caption, targetLabel }: WeightGainArcProps) {
  return (
    <View style={styles.frame} accessible accessibilityLabel={`${value} ${caption}. ${targetLabel}.`}>
      <Image source={require('@/assets/ilustrasi/hasil/busur-kenaikan-berat.svg')} style={styles.arc} contentFit="contain" />
      <View style={styles.center}>
        <Text variant="giant">{value}</Text>
        <Text variant="bodyBold">{caption}</Text>
      </View>
      <Text variant="captionBold" style={styles.zero}>
        0
      </Text>
      <Text variant="captionBold" style={styles.target}>
        {targetLabel}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  frame: {
    alignSelf: 'center',
    width: 320,
    height: 200,
    paddingHorizontal: spacing[8],
  },
  arc: {
    width: 304,
    height: 176,
  },
  center: {
    position: 'absolute',
    left: spacing[8],
    top: 78,
    width: 304,
    alignItems: 'center',
    gap: 6,
  },
  zero: {
    position: 'absolute',
    left: 26,
    top: 180,
  },
  target: {
    position: 'absolute',
    right: spacing[8],
    top: 180,
  },
});
