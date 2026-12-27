import { StyleSheet, View } from 'react-native';

import { radius, colors, sizes } from '@/theme';

import { Icon, type IconName } from './Icon';

export type ChipBackground =
  | 'chipMint'
  | 'chipButter'
  | 'chipSky'
  | 'chipTomato'
  | 'chipCarrot'
  | 'sheet'
  | 'menuStepCompleted'
  | 'menuStepActive'
  | 'menuStepPending'
  | 'privacyLocalChip'
  | 'privacySentChip';

/**
 * Ukuran chip dari Figma:
 * - small: baris info S-01 (40 dp, lengkung 14, ikon 22)
 * - row: baris centang S-20 (40 dp, lengkung 14, ikon 24)
 * - reason: alasan hasil S-05 Oranye (44 dp, lengkung 15, ikon 24)
 * - medium: baris jawaban S-02 (48 dp, lengkung 16, ikon 26)
 * - large: kartu jawaban S-02 (96 dp, lengkung 34, ikon 56)
 */
const chipSizes = {
  small: { box: sizes.iconChip, corner: radius.small, icon: sizes.iconSmall },
  row: { box: sizes.iconChip, corner: radius.small, icon: sizes.icon },
  reason: { box: 44, corner: 15, icon: sizes.icon },
  medium: { box: sizes.touchTarget, corner: radius.input, icon: 26 },
  large: { box: 96, corner: 34, icon: 56 },
} as const;

export type IconChipSize = keyof typeof chipSizes;

export type IconChipProps = {
  icon: IconName;
  background: ChipBackground;
  size?: IconChipSize;
};

/** Kotak berwarna dengan ikon di tengah. */
export function IconChip({ icon, background, size = 'small' }: IconChipProps) {
  const s = chipSizes[size];
  return (
    <View
      style={[
        styles.chip,
        { width: s.box, height: s.box, borderRadius: s.corner, backgroundColor: colors[background] },
      ]}>
      <Icon name={icon} size={s.icon} />
    </View>
  );
}

const styles = StyleSheet.create({
  chip: {
    alignItems: 'center',
    justifyContent: 'center',
  },
});
