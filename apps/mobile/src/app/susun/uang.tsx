import { Image } from 'expo-image';
import { router } from 'expo-router';
import { useState } from 'react';
import { ScrollView, StyleSheet, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { CoinStack } from '@/components/blocks/CoinStack';
import { MoneyStepper } from '@/components/blocks/MoneyStepper';
import { ScreenHeader } from '@/components/blocks/ScreenHeader';
import { SegmentedChoice } from '@/components/blocks/SegmentedChoice';
import { Button } from '@/components/ui/Button';
import { Sheet } from '@/components/ui/Sheet';
import { Text } from '@/components/ui/Text';
import {
  COIN_VALUE,
  DAILY_MIN,
  DAILY_STEP,
  DAYS_PER_WEEK,
  PER_TRIP_MIN,
  PER_TRIP_STEP,
  dummyMoney,
  fridgeOptions,
  type Fridge,
} from '@/data/money';
import { formatRupiah } from '@/lib/money';
import { colors, sizes, spacing } from '@/theme';

/**
 * S-08 Uang belanja (Figma: NOURBIE UI > Draft > 4. Susun menu, 107:3016).
 * "Seminggu" = per hari × 7, batas total menu (US-08). Isian disimpan di state layar,
 * jadi tetap ada saat kembali dari S-09 "Batal".
 */
export default function ShoppingMoneyScreen() {
  const insets = useSafeAreaInsets();
  const [daily, setDaily] = useState(dummyMoney.daily);
  const [perTrip, setPerTrip] = useState(dummyMoney.perTrip);
  const [fridge, setFridge] = useState<Fridge | null>(dummyMoney.fridge);

  function goBack() {
    if (router.canGoBack()) router.back();
    else router.replace('/');
  }

  return (
    <View style={styles.screen}>
      <ScrollView
        contentContainerStyle={[styles.scrollContent, { paddingTop: insets.top }]}
        bounces={false}>
        <View style={styles.column}>
          <ScreenHeader title="Uang belanja" onBack={goBack} />

          <View style={styles.daily}>
            <Text variant="bodyBold">Per hari</Text>
            <MoneyStepper
              label="Per hari"
              value={daily}
              step={DAILY_STEP}
              min={DAILY_MIN}
              onChange={setDaily}
              size="large"
            />
            <View style={styles.coinRow}>
              <CoinStack value={daily} coinValue={COIN_VALUE} />
              <View style={styles.coinLegend}>
                <Text variant="caption">Satu koin</Text>
                <Text variant="bodyBold">{formatRupiah(COIN_VALUE)}</Text>
              </View>
            </View>
          </View>

          <Sheet withEars grow style={[styles.sheet, { paddingBottom: Math.max(insets.bottom, spacing[20]) }]}>
            <MoneyStepper
              label="Per belanja"
              value={perTrip}
              step={PER_TRIP_STEP}
              min={PER_TRIP_MIN}
              onChange={setPerTrip}
              size="compact"
            />

            <View style={styles.fridgeRow}>
              <View style={styles.fridgeQuestion}>
                <Text variant="bodyBold">Ada kulkas?</Text>
                <SegmentedChoice
                  options={fridgeOptions}
                  value={fridge}
                  onChange={setFridge}
                  accessibilityLabel="Ada kulkas?"
                />
              </View>
              <Image
                source={require('@/assets/ilustrasi/uang/kulkas.svg')}
                style={styles.fridge}
                contentFit="contain"
                accessible={false}
              />
            </View>

            <View style={styles.weekRow}>
              <Text variant="bodyBold">Seminggu</Text>
              <Text variant="heading3">{formatRupiah(daily * DAYS_PER_WEEK)}</Text>
            </View>

            <View style={styles.spacer} />
            <Button label="Susun menu" onPress={() => router.push('/susun/proses')} />
          </Sheet>
        </View>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: colors.moneyBackground,
  },
  scrollContent: {
    flexGrow: 1,
    alignItems: 'center',
  },
  column: {
    flexGrow: 1,
    width: '100%',
    maxWidth: sizes.maxContentWidth,
  },
  // Kolom atas: padding 0/20/44, jarak 12.
  daily: {
    gap: spacing[12],
    paddingHorizontal: spacing[20],
    paddingBottom: 44,
  },
  coinRow: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    justifyContent: 'space-between',
    gap: spacing[8],
    paddingTop: spacing[8],
  },
  coinLegend: {
    gap: 2,
    paddingBottom: spacing[4],
  },
  // Isi lembar: padding atas 28, jarak 16.
  sheet: {
    gap: spacing[16],
  },
  fridgeRow: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    gap: spacing[16],
  },
  fridgeQuestion: {
    flex: 1,
    gap: spacing[8],
  },
  fridge: {
    width: 76,
    height: 108,
  },
  weekRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: spacing[12],
    paddingHorizontal: spacing[16],
    paddingVertical: spacing[12],
    borderRadius: 18,
    backgroundColor: colors.chipMint,
  },
  spacer: {
    flexGrow: 1,
    minHeight: spacing[8],
  },
});
