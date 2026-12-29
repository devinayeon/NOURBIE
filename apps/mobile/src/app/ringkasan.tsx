import { router } from 'expo-router';
import { ScrollView, StyleSheet, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { ScreenHeader } from '@/components/blocks/ScreenHeader';
import { SummaryReceipt } from '@/components/blocks/SummaryReceipt';
import { Button } from '@/components/ui/Button';
import { dummySummary } from '@/data/summary';
import { colors, sizes, spacing } from '@/theme';

/**
 * S-21 Ringkasan untuk petugas (Figma: NOURBIE UI > Draft > 3. Darurat dan rujukan, 107:2745).
 * Tampil tanpa sinyal dan tanpa persetujuan kirim; tanpa maskot dan tanpa lembar berkuping.
 * Isinya masih data dummy (lihat src/data/summary.ts).
 */
export default function SummaryScreen() {
  const insets = useSafeAreaInsets();

  function goBack() {
    if (router.canGoBack()) router.back();
    else router.replace('/');
  }

  return (
    <View style={[styles.screen, { paddingTop: insets.top }]}>
      <View style={styles.column}>
        <ScreenHeader title="Ringkasan untuk petugas" titleVariant="heading2" onBack={goBack} />
      </View>

      {/* Kertas digulir sendiri; tombol kirim tetap di bawah. */}
      <ScrollView style={styles.scroll} contentContainerStyle={styles.scrollContent} bounces={false}>
        <View style={[styles.column, styles.paperBox]}>
          <SummaryReceipt {...dummySummary} />
        </View>
      </ScrollView>

      <View style={[styles.column, styles.actions, { paddingBottom: Math.max(insets.bottom, spacing[20]) }]}>
        <Button
          label="Kirim ke Puskesmas (simulasi)"
          onPress={() =>
            router.push({
              pathname: '/rujukan/setujui',

              params: {
                variant: 'emergency',
                menu: 'held',
              },
            })
          }
        />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: colors.summaryBackground,
  },
  column: {
    alignSelf: 'center',
    width: '100%',
    maxWidth: sizes.maxContentWidth,
  },
  scroll: {
    flex: 1,
  },
  scrollContent: {
    flexGrow: 1,
  },
  // "Kertas ringkasan": padding atas 8, samping 16.
  paperBox: {
    paddingTop: spacing[8],
    paddingHorizontal: spacing[16],
    paddingBottom: spacing[16],
  },
  // Kolom tombol: padding 12/20, jarak 8.
  actions: {
    gap: spacing[8],
    paddingTop: spacing[12],
    paddingHorizontal: spacing[20],
  },
});
