import { StyleSheet, View } from 'react-native';

import { Icon } from '@/components/ui/Icon';
import { Text } from '@/components/ui/Text';
import { colors, radius, spacing } from '@/theme';

/**
 * Angka dibacakan ulang dengan kata (S-04): latar Hijau/Mint, lengkung 16,
 * ikon centang 22 dp, teks Isi tebal. Contoh: "7 kilo 680 gram. Betul?"
 */
export function ConfirmBanner({ text }: { text: string }) {
  return (
    <View style={styles.banner} accessibilityLiveRegion="polite">
      <Icon name="check" size={22} />
      <Text variant="bodyBold" style={styles.text}>
        {text}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  banner: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    paddingHorizontal: 14,
    paddingVertical: spacing[12],
    borderRadius: radius.input,
    backgroundColor: colors.chipMint,
  },
  text: {
    flex: 1,
  },
});
