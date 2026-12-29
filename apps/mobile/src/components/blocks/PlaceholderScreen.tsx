import { router, type Href } from 'expo-router';
import { StyleSheet, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { BackButton } from '@/components/ui/BackButton';
import { Button } from '@/components/ui/Button';
import { Text } from '@/components/ui/Text';
import { colors, sizes, spacing } from '@/theme';

export type PlaceholderScreenProps = {
  /** Kode layar, misalnya "S-06". */
  code: string;
  title: string;
  body?: string;
  /** Layar berikutnya menurut user flow, agar alur tetap bisa dicoba. */
  next?: { label: string; href: Href };
};

/**
 * Layar sementara agar alur bisa dicoba sebelum desain layar tujuan di-slicing.
 * Ganti dengan layar sebenarnya saat tahapnya tiba.
 */
export function PlaceholderScreen({ code, title, body, next }: PlaceholderScreenProps) {
  const insets = useSafeAreaInsets();

  function goBack() {
    if (router.canGoBack()) router.back();
    else router.replace('/');
  }

  return (
    <View style={[styles.screen, { paddingTop: insets.top, paddingBottom: insets.bottom }]}>
      <View style={styles.column}>
        <BackButton onPress={goBack} />
        <Text variant="captionBold" color="textMuted">
          {code} (sementara)
        </Text>
        <Text variant="heading1" accessibilityRole="header">
          {title}
        </Text>
        {body ? <Text>{body}</Text> : null}
        {next ? <Button label={next.label} variant="primary" onPress={() => router.push(next.href)} /> : null}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    alignItems: 'center',
    backgroundColor: colors.sheet,
  },
  column: {
    width: '100%',
    maxWidth: sizes.maxContentWidth,
    padding: spacing[20],
    gap: spacing[12],
  },
});
