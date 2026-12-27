import { StyleSheet, View } from 'react-native';

import type { IconName } from '@/components/ui/Icon';
import { IconChip } from '@/components/ui/IconChip';
import { Text } from '@/components/ui/Text';
import { colors, spacing } from '@/theme';

/**
 * Kartu alasan S-05 Oranye: kartu putih lengkung 24, padding 16, jarak 12.
 * Tiap baris: chip 44 berlatar Jingga/Wortel muda dan teks Isi tebal.
 */
export function ReasonCard({ items }: { items: readonly { icon: IconName; text: string }[] }) {
  return (
    <View style={styles.card}>
      {items.map((item) => (
        <View key={item.text} style={styles.row}>
          <IconChip icon={item.icon} background="chipCarrot" size="reason" />
          <Text variant="bodyBold" style={styles.text}>
            {item.text}
          </Text>
        </View>
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    gap: spacing[12],
    padding: spacing[16],
    borderRadius: 24,
    backgroundColor: colors.sheet,
  },
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[12],
  },
  text: {
    flex: 1,
  },
});
