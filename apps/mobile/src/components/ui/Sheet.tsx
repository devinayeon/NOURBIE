import { Image } from 'expo-image';
import type { PropsWithChildren } from 'react';
import { StyleSheet, View, type StyleProp, type ViewStyle } from 'react-native';

import { spacing, radius, colors } from '@/theme';

const EARS = { width: 360, height: 56, /** Kuping mencuat 26 dp di atas lembar. */ overlap: 26 };

export type SheetProps = PropsWithChildren<{
  /** Lembar berkuping: dua kuping beruang di tepi atas. Hanya untuk layar yang boleh ramah. */
  withEars?: boolean;
  /** Lembar mengisi sisa tinggi induknya (formulir dengan tombol di dasar layar). */
  grow?: boolean;
  style?: StyleProp<ViewStyle>;
}>;

/** Lembar putih tempat membaca, lengkung atas 32 dp. */
export function Sheet({ withEars = false, grow = false, style, children }: SheetProps) {
  return (
    <View style={[styles.container, grow && styles.grow]}>
      {withEars && (
        <Image
          source={require('@/assets/ilustrasi/background/kuping-lembar.svg')}
          style={styles.ears}
          contentFit="contain"
          accessible={false}
          importantForAccessibility="no"
        />
      )}
      <View style={[styles.sheet, grow && styles.grow, style]}>{children}</View>
    </View>
  );
}

const styles = StyleSheet.create({
  // Tinggi lembar mengikuti isinya; ruang sisa diambil oleh induknya (misalnya area hero).
  container: {},
  grow: {
    flexGrow: 1,
  },
  ears: {
    position: 'absolute',
    top: -EARS.overlap,
    alignSelf: 'center',
    width: EARS.width,
    height: EARS.height,
  },
  sheet: {
    backgroundColor: colors.sheet,
    borderTopLeftRadius: radius.sheet,
    borderTopRightRadius: radius.sheet,
    paddingTop: 28,
    paddingHorizontal: spacing[20],
    gap: spacing[12],
  },
});
