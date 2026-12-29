import { StyleSheet, View } from 'react-native';

import { IconChip, type ChipBackground } from '@/components/ui/IconChip';
import type { IconName } from '@/components/ui/Icon';
import { Text } from '@/components/ui/Text';
import { spacing } from '@/theme';

export type InfoRowProps = {
  icon: IconName;
  background: ChipBackground;
  text: string;
};

/** Chip ikon dan satu kalimat keterangan, seperti tiga baris persetujuan di S-01. */
export function InfoRow({ icon, background, text }: InfoRowProps) {
  return (
    <View style={styles.row}>
      <IconChip icon={icon} background={background} />
      <Text variant="caption" style={styles.text}>
        {text}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: spacing[12],
  },
  text: {
    flex: 1,
    paddingTop: spacing[2],
  },
});
