import { Pressable, StyleSheet } from 'react-native';

import { Radio } from '@/components/ui/Radio';
import { Text } from '@/components/ui/Text';
import { colors, radius, sizes, spacing } from '@/theme';

export type RadioRowProps = {
  label: string;
  selected: boolean;
  onPress: () => void;
};

/**
 * Baris radio (S-03 "Lahir cukup bulan?"): bidang sentuhnya seluruh baris, tinggi minimal 60,
 * lengkung 20. Dipilih: latar Kuning/Mentega dan garis Hijau/Daun 3 dp.
 */
export function RadioRow({ label, selected, onPress }: RadioRowProps) {
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="radio"
      accessibilityLabel={label}
      accessibilityState={{ checked: selected }}
      style={[styles.row, selected ? styles.selected : styles.idle]}>
      <Radio selected={selected} />
      <Text variant="heading3" style={styles.label}>
        {label}
      </Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[12],
    minHeight: 60,
    paddingHorizontal: spacing[16],
    paddingVertical: spacing[8],
    borderRadius: radius.button,
  },
  idle: {
    backgroundColor: colors.sheet,
    borderWidth: sizes.buttonBorder,
    borderColor: colors.inputBorder,
  },
  selected: {
    backgroundColor: colors.choiceSelected,
    borderWidth: 3,
    borderColor: colors.choiceSelectedBorder,
  },
  label: {
    flex: 1,
  },
});
