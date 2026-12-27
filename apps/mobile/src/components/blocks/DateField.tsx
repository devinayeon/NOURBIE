import { Pressable, StyleSheet } from 'react-native';

import { Text } from '@/components/ui/Text';
import { colors, radius, sizes, spacing } from '@/theme';

export type DateFieldProps = {
  /** Tanggal yang sudah diformat, misalnya "23 Nov 2026". */
  label: string;
  /** Nama isian untuk pembaca layar, misalnya "Tanggal ditimbang bulan lalu". */
  accessibilityLabel: string;
  expanded: boolean;
  invalid?: boolean;
  onPress: () => void;
};

/**
 * Kotak tanggal ringkas (S-04 "Ditimbang"). Diketuk untuk membuka isian tanggal
 * (tanggal dan tahun bisa diketik), yang ditampilkan induknya di bawah baris.
 */
export function DateField({ label, accessibilityLabel, expanded, invalid = false, onPress }: DateFieldProps) {
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={`${accessibilityLabel}, ${label}`}
      accessibilityState={{ expanded }}
      style={[styles.box, invalid && styles.invalid]}>
      <Text variant="heading3" numberOfLines={1}>
        {label}
      </Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  box: {
    minHeight: sizes.buttonHeight,
    justifyContent: 'center',
    paddingHorizontal: 14,
    paddingVertical: spacing[4],
    borderWidth: sizes.buttonBorder,
    borderColor: colors.inputBorder,
    borderRadius: radius.input,
    backgroundColor: colors.sheet,
  },
  invalid: {
    borderWidth: 3,
    borderColor: colors.emergency,
    paddingHorizontal: 13,
  },
});
