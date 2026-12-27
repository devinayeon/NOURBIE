import { Pressable, StyleSheet, View } from 'react-native';

import { IconChip } from '@/components/ui/IconChip';
import { Text } from '@/components/ui/Text';
import { spacing } from '@/theme';

export type NumberStepperProps = {
  value: number;
  min: number;
  max: number;
  onChange: (value: number) => void;
  /** Nama nilai untuk pembaca layar, misalnya "minggu". */
  unit: string;
};

/** Penghitung dari S-03: tombol kurang dan tambah 48 dp (latar mint), angka gaya Angka. */
export function NumberStepper({ value, min, max, onChange, unit }: NumberStepperProps) {
  const canDecrease = value > min;
  const canIncrease = value < max;

  return (
    <View style={styles.row}>
      <Pressable
        onPress={() => canDecrease && onChange(value - 1)}
        accessibilityRole="button"
        accessibilityLabel={`Kurangi ${unit}`}
        accessibilityState={{ disabled: !canDecrease }}
        style={({ pressed }) => pressed && styles.pressed}>
        <IconChip icon="minus" background="chipMint" size="medium" />
      </Pressable>
      <Text variant="number" accessibilityLiveRegion="polite" accessibilityLabel={`${unit} ${value}`}>
        {value}
      </Text>
      <Pressable
        onPress={() => canIncrease && onChange(value + 1)}
        accessibilityRole="button"
        accessibilityLabel={`Tambah ${unit}`}
        accessibilityState={{ disabled: !canIncrease }}
        style={({ pressed }) => pressed && styles.pressed}>
        <IconChip icon="plus" background="chipMint" size="medium" />
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[8],
  },
  pressed: {
    opacity: 0.8,
  },
});
