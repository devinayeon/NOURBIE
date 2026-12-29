import { StyleSheet, View } from 'react-native';

import { Icon, type IconName } from '@/components/ui/Icon';
import { Text } from '@/components/ui/Text';
import { colors, spacing } from '@/theme';

export type NoticeRowProps = {
  icon: IconName;
  text: string;
  /** error: bergaris Merah/Darurat 2 dp (S-07 "Jawab dulu pertanyaan alergi."). */
  tone?: 'info' | 'error';
};

/**
 * Baris keterangan putih S-07: lengkung 18, padding 12 × 14, ikon 24, jarak 12, Keterangan tebal.
 */
export function NoticeRow({ icon, text, tone = 'info' }: NoticeRowProps) {
  return (
    <View
      style={[styles.row, tone === 'error' && styles.error]}
      accessibilityLiveRegion={tone === 'error' ? 'polite' : undefined}>
      <Icon name={icon} size={24} />
      <Text variant="captionBold" style={styles.text}>
        {text}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[12],
    paddingHorizontal: 14,
    paddingVertical: spacing[12],
    borderRadius: 18,
    backgroundColor: colors.sheet,
  },
  // Garis 2 dp ditambah di dalam; padding dikurangi agar tinggi baris tetap.
  error: {
    borderWidth: 2,
    borderColor: colors.emergency,
    paddingHorizontal: 12,
    paddingVertical: 10,
  },
  text: {
    flex: 1,
  },
});
