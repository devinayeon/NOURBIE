import { Pressable, StyleSheet } from 'react-native';

import { Checkbox } from '@/components/ui/Checkbox';
import type { IconName } from '@/components/ui/Icon';
import { IconChip } from '@/components/ui/IconChip';
import { Text } from '@/components/ui/Text';
import { colors, radius, sizes, spacing } from '@/theme';

export type CheckRowProps = {
  label: string;
  checked: boolean;
  onPress: () => void;
  /** Ikon di chip putih kiri. Tanpa ikon: baris "Tidak ada" bergaya baris radio. */
  icon?: IconName;
};

/**
 * Baris kotak centang (`DaftarCentang` S-20). Bidang sentuhnya seluruh baris.
 * - Dengan ikon: latar Hijau/Mint muda, lengkung 18, tinggi minimal 56, chip putih 40, Isi tebal.
 * - Tanpa ikon ("Tidak ada"): tinggi minimal 60, lengkung 20, Judul 3; dicentang: Kuning/Mentega
 *   dan garis Hijau/Daun 3 dp, sama dengan `RadioRow`.
 */
export function CheckRow({ label, checked, onPress, icon }: CheckRowProps) {
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="checkbox"
      accessibilityLabel={label}
      accessibilityState={{ checked }}
      style={[
        styles.row,
        icon ? styles.item : [styles.none, checked ? styles.noneChecked : styles.noneIdle],
      ]}>
      {icon && <IconChip icon={icon} background="sheet" size="row" />}
      <Text variant={icon ? 'bodyBold' : 'heading3'} style={[styles.label, !icon && styles.noneLabel]}>
        {label}
      </Text>
      <Checkbox checked={checked} />
    </Pressable>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[12],
    paddingVertical: spacing[8],
  },
  item: {
    minHeight: 56,
    paddingLeft: spacing[8],
    paddingRight: 14,
    borderRadius: 18,
    backgroundColor: colors.checkRow,
  },
  none: {
    minHeight: 60,
    paddingHorizontal: 14,
    borderRadius: radius.button,
  },
  noneIdle: {
    backgroundColor: colors.sheet,
    borderWidth: sizes.buttonBorder,
    borderColor: colors.inputBorder,
  },
  noneChecked: {
    backgroundColor: colors.choiceSelected,
    borderWidth: 3,
    borderColor: colors.choiceSelectedBorder,
  },
  label: {
    flex: 1,
  },
  noneLabel: {
    paddingLeft: spacing[4],
  },
});
