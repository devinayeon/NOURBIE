import { Pressable, StyleSheet } from 'react-native';

import { colors, radius, sizes } from '@/theme';

import { Icon } from './Icon';

export type BackButtonProps = {
  onPress: () => void;
  /** Bawaan "Kembali". */
  accessibilityLabel?: string;
};

/** `Tombol kembali` di Figma (node 111:1714): kotak putih 48 dp, lengkung 16, ikon 24. */
export function BackButton({ onPress, accessibilityLabel = 'Kembali' }: BackButtonProps) {
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={accessibilityLabel}
      style={({ pressed }) => [styles.button, pressed && styles.pressed]}>
      <Icon name="back" size={sizes.icon} />
    </Pressable>
  );
}

const styles = StyleSheet.create({
  button: {
    width: sizes.touchTarget,
    height: sizes.touchTarget,
    borderRadius: radius.input,
    backgroundColor: colors.sheet,
    alignItems: 'center',
    justifyContent: 'center',
  },
  pressed: {
    opacity: 0.8,
  },
});
