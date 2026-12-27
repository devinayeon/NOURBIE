import type { ReactNode } from 'react';
import { Pressable, StyleSheet } from 'react-native';

import { Text } from '@/components/ui/Text';
import { colors, sizes, spacing } from '@/theme';

export type ChoiceTileProps = {
  label: string;
  art: ReactNode;
  selected: boolean;
  onPress: () => void;
  /** regular: tinggi minimal 112 (S-03 "Kelamin"). compact: tinggi 104 (S-19 huruf KMS). */
  size?: 'regular' | 'compact';
  /** soft: latar Kuning/Mentega saat dipilih (S-03). strong: Kuning/Matahari (S-19). */
  highlight?: 'soft' | 'strong';
  /** Nama untuk pembaca layar bila berbeda dari label, misalnya "T, tidak naik". */
  accessibilityLabel?: string;
};

/**
 * Kartu pilihan bergambar: lengkung 22, garis 2 dp; dipilih: garis Hijau/Daun 3 dp.
 */
export function ChoiceTile({
  label,
  art,
  selected,
  onPress,
  size = 'regular',
  highlight = 'soft',
  accessibilityLabel,
}: ChoiceTileProps) {
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="radio"
      accessibilityLabel={accessibilityLabel ?? label}
      accessibilityState={{ checked: selected }}
      style={[
        styles.tile,
        size === 'compact' && styles.compact,
        selected ? [styles.selected, highlight === 'strong' && styles.strong] : styles.idle,
      ]}>
      {art}
      <Text variant="captionBold" style={styles.label}>
        {label}
      </Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  tile: {
    flex: 1,
    minHeight: 112,
    padding: spacing[8],
    gap: 6,
    borderRadius: 22,
    alignItems: 'center',
    justifyContent: 'center',
  },
  compact: {
    minHeight: 104,
    gap: spacing[2],
  },
  idle: {
    backgroundColor: colors.sheet,
    borderWidth: sizes.buttonBorder,
    borderColor: colors.inputBorder,
  },
  selected: {
    backgroundColor: colors.choiceSelected,
    borderWidth: 3,
    borderColor: colors.choiceSelectedBorder,
  },
  strong: {
    backgroundColor: colors.choiceSelectedStrong,
  },
  label: {
    textAlign: 'center',
  },
});
