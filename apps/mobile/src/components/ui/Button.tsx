import { Pressable, StyleSheet, View, type PressableProps } from 'react-native';

import { radius, colors, sizes, spacing, type ColorRole } from '@/theme';

import { Text } from './Text';

export type ButtonVariant = 'primary' | 'secondary' | 'link' | 'destructive' | 'emergency' | 'emergencyOutline';

type Appearance = {
  background: string;
  /** Warna bibir di bawah tombol; kosong berarti tanpa bibir. */
  lip?: string;
  border?: string;
  text: ColorRole;
  underline?: boolean;
};

/** Enam jenis dari komponen `Tombol` di Figma (node 111:1616). */
const appearances: Record<ButtonVariant, Appearance> = {
  primary: { background: colors.actionPrimary, lip: colors.actionPrimaryLip, text: 'textOnDark' },
  secondary: { background: colors.sheet, border: colors.actionPrimary, text: 'actionPrimary' },
  link: { background: 'transparent', text: 'actionPrimary', underline: true },
  destructive: { background: colors.sheet, border: colors.actionDestructive, text: 'actionDestructive' },
  emergency: { background: colors.sheet, lip: colors.emergencyLip, text: 'emergencyText' },
  emergencyOutline: { background: colors.emergency, border: colors.sheet, text: 'textOnDark' },
};

export type ButtonProps = Omit<PressableProps, 'children' | 'style'> & {
  label: string;
  variant?: ButtonVariant;
};

/**
 * Satu tombol utama per layar. Tombol utama dan darurat punya bibir 5 dp
 * yang hilang saat ditekan. Tinggi minimal 56 dp, tautan 48 dp.
 * Teks boleh membungkus ke baris baru saat huruf diperbesar.
 */
export function Button({ label, variant = 'primary', accessibilityLabel, ...rest }: ButtonProps) {
  const r = appearances[variant];
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={accessibilityLabel ?? label}
      style={[styles.button, variant === 'link' && styles.link, r.lip ? { backgroundColor: r.lip } : null]}
      {...rest}>
      {({ pressed }) => (
        <View
          style={[
            styles.face,
            variant === 'link' && styles.link,
            { backgroundColor: r.background },
            r.border ? { borderColor: r.border, borderWidth: sizes.buttonBorder } : null,
            r.lip && !pressed ? styles.faceWithLip : null,
            variant !== 'primary' && pressed && !r.lip ? styles.pressedFace : null,
          ]}>
          <Text variant="bodyBold" color={r.text} style={[styles.label, r.underline && styles.underline]}>
            {label}
          </Text>
        </View>
      )}
    </Pressable>
  );
}

const styles = StyleSheet.create({
  button: {
    alignSelf: 'stretch',
    borderRadius: radius.button,
    minHeight: sizes.buttonHeight,
  },
  link: {
    minHeight: sizes.touchTarget,
  },
  face: {
    flexGrow: 1,
    minHeight: sizes.buttonHeight,
    alignItems: 'center',
    justifyContent: 'center',
    borderRadius: radius.button,
    paddingHorizontal: spacing[16],
    paddingVertical: spacing[4],
  },
  faceWithLip: {
    // Muka tombol naik 5 dp; bibir gelap terlihat di bawahnya.
    marginBottom: sizes.buttonLip,
    minHeight: sizes.buttonHeight - sizes.buttonLip,
  },
  pressedFace: {
    opacity: 0.8,
  },
  label: {
    textAlign: 'center',
  },
  underline: {
    textDecorationLine: 'underline',
  },
});
