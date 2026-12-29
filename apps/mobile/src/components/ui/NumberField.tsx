import type { ComponentRef, Ref } from 'react';
import { StyleSheet, TextInput, View, type TextInputProps } from 'react-native';

import { colors, radius, sizes, spacing, textStyles } from '@/theme';

import { Text } from './Text';

export type NumberFieldProps = Omit<TextInputProps, 'style' | 'keyboardType'> & {
  /** Satuan di kanan, misalnya "kg". */
  unit: string;
  /** Garis merah 3 dp saat isian salah (S-04 "Salah koma"). */
  invalid?: boolean;
  ref?: Ref<NumberFieldInput>;
};

export type NumberFieldInput = ComponentRef<typeof TextInput>;

/**
 * `IsianAngka` dari plan-dev/12-desain-ui.md (kolom berat S-04): garis 2 dp, lengkung 16,
 * tinggi minimal 56, angka Judul 3 dan satuan Isi tebal Tinta/2. Keyboard desimal.
 */
export function NumberField({ unit, invalid = false, ref, accessibilityLabel, ...rest }: NumberFieldProps) {
  return (
    <View style={[styles.box, invalid && styles.invalid]}>
      <TextInput
        ref={ref}
        keyboardType="decimal-pad"
        placeholderTextColor={colors.textMuted}
        accessibilityLabel={accessibilityLabel ? `${accessibilityLabel}, ${unit}` : undefined}
        {...rest}
        // Teks bayangan "Boleh kosong" memakai gaya Isi (S-19), angka memakai Judul 3.
        style={[styles.input, !rest.value && styles.placeholder]}
      />
      <Text variant="bodyBold" color="textMuted">
        {unit}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  box: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    minHeight: sizes.buttonHeight,
    paddingHorizontal: 14,
    paddingVertical: spacing[4],
    borderWidth: sizes.buttonBorder,
    borderColor: colors.inputBorder,
    borderRadius: radius.input,
    backgroundColor: colors.sheet,
  },
  // Garis 3 dp; padding dikurangi 1 agar isi tidak bergeser.
  invalid: {
    borderWidth: 3,
    borderColor: colors.emergency,
    paddingHorizontal: 13,
  },
  input: {
    ...textStyles.heading3,
    flex: 1,
    minWidth: 0,
    color: colors.text,
    padding: 0,
  },
  placeholder: {
    ...textStyles.body,
  },
});
