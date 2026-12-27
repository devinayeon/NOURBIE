import type { ReactNode } from 'react';
import { Pressable, StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/Text';
import { colors, radius, spacing } from '@/theme';

export type AnswerCardProps = {
  label: string;
  /** Gambar di atas label (ilustrasi atau chip ikon besar). */
  art: ReactNode;
  onPress: () => void;
  /** Jawaban yang tersimpan. Hanya untuk pembaca layar; tampilan tidak berubah. */
  selected?: boolean;
};

/**
 * Kartu jawaban bergambar S-02 (Figma: "Kolom" di S-02 Tanda bahaya 6): kartu putih
 * lengkung 28, tinggi 224, padding 12, area gambar 150 dp rata bawah, label Judul 3 di tengah.
 */
export function AnswerCard({ label, art, onPress, selected = false }: AnswerCardProps) {
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={label}
      accessibilityState={{ selected }}
      style={({ pressed }) => [styles.card, pressed && styles.pressed]}>
      <View style={styles.art} importantForAccessibility="no-hide-descendants" accessibilityElementsHidden>
        {art}
      </View>
      <Text variant="heading3" style={styles.label}>
        {label}
      </Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  card: {
    flex: 1,
    minHeight: 224,
    padding: spacing[12],
    borderRadius: radius.card,
    backgroundColor: colors.sheet,
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  pressed: {
    opacity: 0.8,
  },
  art: {
    height: 150,
    flexDirection: 'row',
    alignItems: 'flex-end',
    justifyContent: 'center',
    gap: spacing[4],
  },
  label: {
    textAlign: 'center',
  },
});
