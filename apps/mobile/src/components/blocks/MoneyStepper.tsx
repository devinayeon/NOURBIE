import { Pressable, StyleSheet, View } from 'react-native';

import { Icon } from '@/components/ui/Icon';
import { IconChip } from '@/components/ui/IconChip';
import { Text } from '@/components/ui/Text';
import { formatRupiah } from '@/lib/money';
import { colors, fontFamilies, radius, sizes, spacing } from '@/theme';

export type MoneyStepperProps = {
  label: string;
  value: number;
  step: number;
  min: number;
  onChange: (value: number) => void;
  /**
   * large: "Per hari" S-08 (tombol putih 56 bergaris Hijau/Daun, angka 40).
   * compact: "Per belanja" (label dan angka Judul 2 di kiri, tombol mint 48 di kanan).
   */
  size: 'large' | 'compact';
};

/** Isian uang dengan tombol kurang dan tambah; tidak turun di bawah `min`. */
export function MoneyStepper({ label, value, step, min, onChange, size }: MoneyStepperProps) {
  const canDecrease = value - step >= min;
  const amount = formatRupiah(value);

  const decrease = (
    <StepButton
      icon="minus"
      size={size}
      label={`Kurangi ${label.toLowerCase()} ${formatRupiah(step)}`}
      disabled={!canDecrease}
      onPress={() => canDecrease && onChange(value - step)}
    />
  );
  const increase = (
    <StepButton
      icon="plus"
      size={size}
      label={`Tambah ${label.toLowerCase()} ${formatRupiah(step)}`}
      onPress={() => onChange(value + step)}
    />
  );

  if (size === 'large') {
    return (
      <View style={styles.largeRow}>
        {decrease}
        <Text
          style={styles.largeAmount}
          numberOfLines={1}
          adjustsFontSizeToFit
          accessibilityLiveRegion="polite"
          accessibilityLabel={`${label} ${amount}`}>
          {amount}
        </Text>
        {increase}
      </View>
    );
  }

  return (
    <View style={styles.compactRow}>
      <View style={styles.compactText}>
        <Text variant="bodyBold">{label}</Text>
        <Text variant="heading2" accessibilityLiveRegion="polite" accessibilityLabel={`${label} ${amount}`}>
          {amount}
        </Text>
      </View>
      <View style={styles.compactButtons}>
        {decrease}
        {increase}
      </View>
    </View>
  );
}

function StepButton({
  icon,
  size,
  label,
  disabled = false,
  onPress,
}: {
  icon: 'minus' | 'plus';
  size: MoneyStepperProps['size'];
  label: string;
  disabled?: boolean;
  onPress: () => void;
}) {
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={label}
      accessibilityState={{ disabled }}
      style={({ pressed }) => [disabled && styles.disabled, pressed && styles.pressed]}>
      {size === 'large' ? (
        <View style={styles.largeButton}>
          <Icon name={icon} size={26} />
        </View>
      ) : (
        <IconChip icon={icon} background="chipMint" size="medium" />
      )}
    </Pressable>
  );
}

const styles = StyleSheet.create({
  largeRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: spacing[8],
  },
  // Angka 40/48, −1,2 (Figma S-08; tidak ada gaya teks bernama untuk ukuran ini).
  largeAmount: {
    flexShrink: 1,
    fontFamily: fontFamilies[800],
    fontSize: 40,
    lineHeight: 48,
    letterSpacing: -1.2,
    color: colors.text,
    textAlign: 'center',
  },
  largeButton: {
    width: sizes.buttonHeight,
    height: sizes.buttonHeight,
    alignItems: 'center',
    justifyContent: 'center',
    borderRadius: radius.button,
    borderWidth: sizes.buttonBorder,
    borderColor: colors.actionPrimary,
    backgroundColor: colors.sheet,
  },
  compactRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[12],
  },
  compactText: {
    flex: 1,
  },
  compactButtons: {
    flexDirection: 'row',
    gap: spacing[8],
  },
  disabled: {
    opacity: 0.4,
  },
  pressed: {
    opacity: 0.8,
  },
});
