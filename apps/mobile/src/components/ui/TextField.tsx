import { StyleSheet, TextInput, type StyleProp, type TextInputProps, type ViewStyle } from 'react-native';

import { colors, radius, sizes, spacing, textStyles } from '@/theme';

export type TextFieldProps = Omit<TextInputProps, 'style'> & {
  /** Garis merah saat isian belum benar. */
  invalid?: boolean;
  /** Rata tengah, untuk kotak tanggal dan tahun. */
  centered?: boolean;
  style?: StyleProp<ViewStyle>;
};

/**
 * Kolom isian dari Figma (S-03 "Nama panggilan"): garis 2 dp, lengkung 16,
 * tinggi minimal 56, teks Judul 3.
 */
export function TextField({ invalid = false, centered = false, style, ...rest }: TextFieldProps) {
  return (
    <TextInput
      placeholderTextColor={colors.textMuted}
      {...rest}
      style={[
        styles.field,
        centered && styles.centered,
        invalid && styles.invalid,
        style,
      ]}
    />
  );
}

const styles = StyleSheet.create({
  field: {
    ...textStyles.heading3,
    color: colors.text,
    minHeight: sizes.buttonHeight,
    paddingHorizontal: 14,
    paddingVertical: spacing[4],
    borderWidth: sizes.buttonBorder,
    borderColor: colors.inputBorder,
    borderRadius: radius.input,
    backgroundColor: colors.sheet,
  },
  centered: {
    textAlign: 'center',
    paddingHorizontal: spacing[4],
  },
  invalid: {
    borderColor: colors.emergency,
  },
});
