import type { TextStyle } from 'react-native';

/**
 * Plus Jakarta Sans per ketebalan. Nama keluarga sama dengan nama berkas TTF
 * dari @expo-google-fonts/plus-jakarta-sans, sehingga cocok dengan:
 * - font yang ditanam lewat plugin expo-font di app.json (Android/iOS), dan
 * - font yang dimuat `useFonts` di web.
 * Jangan menambahkan `fontWeight`: di Android itu membuat font jatuh ke bawaan.
 */
export const fontFamilies = {
  500: 'PlusJakartaSans_500Medium',
  600: 'PlusJakartaSans_600SemiBold',
  700: 'PlusJakartaSans_700Bold',
  800: 'PlusJakartaSans_800ExtraBold',
} as const;

/** Letter-spacing di Figma dalam persen ukuran huruf. */
function toLetterSpacing(fontSize: number, percent: number) {
  return (fontSize * percent) / 100;
}

function textStyle(fontSize: number, lineHeight: number, weight: keyof typeof fontFamilies, percent = 0): TextStyle {
  return {
    fontFamily: fontFamilies[weight],
    fontSize: fontSize,
    lineHeight: lineHeight,
    letterSpacing: toLetterSpacing(fontSize, percent),
  };
}

/** Gaya huruf NOURBIE (gaya teks `NOURBIE/*` di Figma). Tidak ada teks di bawah 14. */
export const textStyles = {
  giant: textStyle(56, 60, 800, -4),
  display: textStyle(42, 46, 800, -3),
  number: textStyle(36, 42, 800, -3),
  heading1: textStyle(28, 34, 800, -2),
  heading2: textStyle(22, 28, 800, -1),
  heading3: textStyle(18, 24, 700),
  body: textStyle(16, 24, 500),
  bodyBold: textStyle(16, 24, 700),
  caption: textStyle(14, 20, 600),
  captionBold: textStyle(14, 20, 700),
} as const satisfies Record<string, TextStyle>;

export type TextVariant = keyof typeof textStyles;
