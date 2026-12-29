import { StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/Text';
import { colors, radius, spacing } from '@/theme';

/** Keping keterangan putih (S-05 "KMS bertanda T"): tinggi minimal 36, lengkung 14, Keterangan tebal. */
export function InfoChip({ label }: { label: string }) {
  return (
    <View style={styles.chip}>
      <Text variant="captionBold">{label}</Text>
    </View>
  );
}

/** Deretan keping, jarak 8; turun ke baris baru bila tidak muat. */
export function InfoChipRow({ labels }: { labels: readonly string[] }) {
  return (
    <View style={styles.row}>
      {labels.map((label) => (
        <InfoChip key={label} label={label} />
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: spacing[8],
  },
  chip: {
    minHeight: 36,
    justifyContent: 'center',
    paddingHorizontal: spacing[12],
    paddingVertical: spacing[8],
    borderRadius: radius.small,
    backgroundColor: colors.sheet,
  },
});
