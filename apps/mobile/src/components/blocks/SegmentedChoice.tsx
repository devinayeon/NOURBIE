import { Pressable, StyleSheet, View } from 'react-native';

import { Icon } from '@/components/ui/Icon';
import { Text } from '@/components/ui/Text';
import { colors, radius, sizes, spacing } from '@/theme';

export type SegmentedChoiceProps<T extends string> = {
  options: readonly { value: T; label: string }[];
  value: T | null;
  onChange: (value: T) => void;
  /** Nama pertanyaan untuk pembaca layar, misalnya "Posisi ukur". */
  accessibilityLabel: string;
};

/**
 * Pilihan sebaris (S-19 "Berbaring / Berdiri"): tinggi minimal 52, lengkung 16, jarak 8.
 * Dipilih: latar dan garis Hijau/Daun, centang putih 18 dp, teks putih Isi tebal.
 */
export function SegmentedChoice<T extends string>({
  options,
  value,
  onChange,
  accessibilityLabel,
}: SegmentedChoiceProps<T>) {
  return (
    <View style={styles.row} accessibilityRole="radiogroup" accessibilityLabel={accessibilityLabel}>
      {options.map((option) => {
        const selected = option.value === value;
        return (
          <Pressable
            key={option.value}
            onPress={() => onChange(option.value)}
            accessibilityRole="radio"
            accessibilityLabel={option.label}
            accessibilityState={{ checked: selected }}
            style={[styles.segment, selected && styles.selected]}>
            {selected && <Icon name="checkOnDark" size={18} />}
            <Text variant="bodyBold" color={selected ? 'textOnDark' : 'text'}>
              {option.label}
            </Text>
          </Pressable>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: 'row',
    gap: spacing[8],
  },
  segment: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: spacing[8],
    minHeight: 52,
    paddingHorizontal: spacing[8],
    paddingVertical: spacing[4],
    borderRadius: radius.input,
    borderWidth: sizes.buttonBorder,
    borderColor: colors.inputBorder,
    backgroundColor: colors.sheet,
  },
  selected: {
    borderColor: colors.segmentSelected,
    backgroundColor: colors.segmentSelected,
  },
});
