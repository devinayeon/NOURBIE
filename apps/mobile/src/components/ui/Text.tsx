import { StyleSheet, Text as RNText, type TextProps as RNTextProps } from 'react-native';

import { textStyles, colors, type TextVariant, type ColorRole } from '@/theme';

export type TextProps = RNTextProps & {
  /** Gaya huruf NOURBIE. Bawaan: `body`. */
  variant?: TextVariant;
  /** Warna menurut peran. Bawaan: `text` (Tinta/1). */
  color?: ColorRole;
};

/** Semua teks di aplikasi lewat komponen ini, supaya huruf dan warnanya selalu dari token. */
export function Text({ variant = 'body', color = 'text', style, ...rest }: TextProps) {
  return <RNText style={[textStyles[variant], { color: colors[color] }, styles.dasar, style]} {...rest} />;
}

const styles = StyleSheet.create({
  dasar: {
    // Huruf Plus Jakarta Sans sudah punya ruang baris sendiri; padding bawaan Android menggeser teks.
    includeFontPadding: false,
  },
});
