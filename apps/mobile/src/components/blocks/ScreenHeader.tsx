import { StyleSheet, View } from 'react-native';

import { BackButton } from '@/components/ui/BackButton';
import { Text } from '@/components/ui/Text';
import type { TextVariant } from '@/theme';
import { spacing } from '@/theme';

/**
 * Baris judul layar isian (S-04, S-19): tombol kembali dan Judul 1.
 * S-21 memakai Judul 2 (`titleVariant="heading2"`); langkah kedua S-07 memakai Keterangan tebal.
 * Tinggi minimal 64, padding 16 × 8, jarak 12.
 */
export function ScreenHeader({
  title,
  onBack,
  titleVariant = 'heading1',
}: {
  title: string;
  onBack: () => void;
  titleVariant?: Extract<TextVariant, 'heading1' | 'heading2' | 'captionBold'>;
}) {
  return (
    <View style={styles.header}>
      <BackButton onPress={onBack} />
      <Text variant={titleVariant} accessibilityRole="header" style={styles.title}>
        {title}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[12],
    minHeight: 64,
    paddingHorizontal: spacing[16],
    paddingVertical: spacing[8],
  },
  title: {
    flexShrink: 1,
  },
});
