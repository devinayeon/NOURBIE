import { StyleSheet, View } from 'react-native';

import { colors, sizes } from '@/theme';

import { Icon } from './Icon';

/**
 * Penanda kotak centang dari komponen `Kotak centang` di Figma (node 111:1709): 28 dp, lengkung 10.
 * Hanya tampilan: bidang sentuh dan `accessibilityRole="checkbox"` dipasang di baris induknya.
 */
export function Checkbox({ checked }: { checked: boolean }) {
  return (
    <View style={[styles.box, checked ? styles.checked : styles.empty]}>
      {checked && <Icon name="checkOnDark" size={18} />}
    </View>
  );
}

const SIZE = 28;

const styles = StyleSheet.create({
  box: {
    width: SIZE,
    height: SIZE,
    borderRadius: 10,
    borderWidth: sizes.buttonBorder,
    alignItems: 'center',
    justifyContent: 'center',
  },
  empty: {
    backgroundColor: colors.sheet,
    borderColor: colors.inputBorder,
  },
  checked: {
    backgroundColor: colors.actionPrimary,
    borderColor: colors.actionPrimary,
  },
});
