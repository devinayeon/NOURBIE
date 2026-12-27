import { StyleSheet, View } from 'react-native';

import { colors } from '@/theme';

/**
 * Penanda radio dari komponen `Radio` di Figma (node 111:1712).
 * Hanya tampilan: bidang sentuh dan `accessibilityRole="radio"` dipasang di baris induknya.
 */
export function Radio({ selected }: { selected: boolean }) {
  return <View style={[styles.radio, selected ? styles.selected : styles.empty]} />;
}

const SIZE = 28;

const styles = StyleSheet.create({
  radio: {
    width: SIZE,
    height: SIZE,
    borderRadius: SIZE / 2,
    backgroundColor: colors.sheet,
  },
  empty: {
    borderWidth: 2,
    borderColor: colors.inputBorder,
  },
  selected: {
    borderWidth: 8,
    borderColor: colors.actionPrimary,
  },
});
