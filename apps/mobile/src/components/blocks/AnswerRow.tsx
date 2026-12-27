import { Pressable, StyleSheet } from 'react-native';

import { IconChip, type ChipBackground } from '@/components/ui/IconChip';
import type { IconName } from '@/components/ui/Icon';
import { Text } from '@/components/ui/Text';
import { colors, spacing } from '@/theme';

export type AnswerRowProps = {
  label: string;
  icon: IconName;
  background: ChipBackground;
  onPress: () => void;
  /** Jawaban yang tersimpan. Hanya untuk pembaca layar; tampilan tidak berubah. */
  selected?: boolean;
};

/**
 * Baris jawaban S-02 (Figma: "Baris" di S-02 Tanda bahaya 1): kartu putih lengkung 24,
 * tinggi minimal 72, chip 48 dp, teks Judul 3. Seluruh baris adalah bidang sentuh.
 */
export function AnswerRow({ label, icon, background, onPress, selected = false }: AnswerRowProps) {
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={label}
      accessibilityState={{ selected }}
      style={({ pressed }) => [styles.row, pressed && styles.pressed]}>
      <IconChip icon={icon} background={background} size="medium" />
      <Text variant="heading3" style={styles.label}>
        {label}
      </Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 14,
    minHeight: 72,
    paddingLeft: spacing[12],
    paddingRight: spacing[16],
    paddingVertical: spacing[12],
    borderRadius: 24,
    backgroundColor: colors.sheet,
  },
  pressed: {
    opacity: 0.8,
  },
  label: {
    flex: 1,
  },
});
