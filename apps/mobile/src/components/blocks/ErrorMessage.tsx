import { StyleSheet, View } from 'react-native';

import { Icon } from '@/components/ui/Icon';
import { Text } from '@/components/ui/Text';
import { spacing } from '@/theme';

/**
 * Pesan galat di bawah isian (S-04 "Salah koma"): ikon peringatan 18 dp,
 * Keterangan tebal Merah/Darurat, padding atas 4, jarak 6.
 */
export function ErrorMessage({ text }: { text: string }) {
  return (
    <View style={styles.error}>
      <Icon name="warning" size={18} />
      <Text variant="captionBold" color="emergency" accessibilityLiveRegion="polite" style={styles.text}>
        {text}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  error: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 6,
    paddingTop: spacing[4],
  },
  text: {
    flex: 1,
  },
});
