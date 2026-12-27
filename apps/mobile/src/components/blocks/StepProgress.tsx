import { StyleSheet, View } from 'react-native';

import { colors, spacing } from '@/theme';

export type StepProgressProps = {
  /** Langkah aktif, mulai dari 1. */
  current: number;
  total: number;
};

/**
 * Penanda langkah dari header S-02: batang 8 dp berlengkung 4, jarak 4.
 * Langkah yang sudah dan sedang dijalani berwarna gelap. Teks "x dari y" di sebelahnya
 * sudah dibacakan, jadi batang ini disembunyikan dari pembaca layar.
 */
export function StepProgress({ current, total }: StepProgressProps) {
  return (
    <View style={styles.row} importantForAccessibility="no-hide-descendants" accessibilityElementsHidden>
      {Array.from({ length: total }, (_, i) => (
        <View key={i} style={[styles.step, { backgroundColor: i < current ? colors.stepDone : colors.stepTodo }]} />
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: 'row',
    gap: spacing[4],
  },
  step: {
    flex: 1,
    height: 8,
    borderRadius: 4,
  },
});
