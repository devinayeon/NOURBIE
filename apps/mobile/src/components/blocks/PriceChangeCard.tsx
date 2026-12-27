import { Image } from 'expo-image';

import {
  StyleSheet,
  View,
  useWindowDimensions,
} from 'react-native';

import { ShopTopper } from '@/components/blocks/ShopCard';
import { Text } from '@/components/ui/Text';

import {
  changedOrderTotal,
  orderBudget,
  priceChange,
} from '@/data/order';

import { formatRupiah } from '@/lib/money';
import { colors, radius, spacing } from '@/theme';

export function PriceChangeCard() {
  const { fontScale } = useWindowDimensions();

  const largeText = fontScale >= 1.5;

  const withinBudget =
    changedOrderTotal <= orderBudget.limit;

  return (
    <View style={styles.container}>

      <View style={styles.card}>

        <ShopTopper color={priceChange.color} />

        <View style={styles.content}>

          <View style={styles.itemHeader}>

            <Image
              source={priceChange.image}
              style={styles.itemImage}
              contentFit="contain"
              accessible={false}
            />

            <View style={styles.itemInfo}>

              <Text variant="heading2">
                {priceChange.name}
              </Text>

              <Text variant="body">
                {priceChange.shopName}
              </Text>

            </View>

          </View>

          <View
            style={[
              styles.comparison,
              largeText && styles.stacked,
            ]}>

            <View style={styles.priceColumn}>

              <View
                style={[
                  styles.priceBox,
                  styles.previousPrice,
                ]}>
                <Text
                  variant="heading2"
                  style={styles.centerText}>
                  {formatRupiah(priceChange.previousPrice)}
                </Text>
              </View>

              <Text variant="bodyBold">
                Tadi
              </Text>

            </View>

            <View style={styles.priceColumn}>

              <View
                style={[
                  styles.priceBox,
                  styles.currentPrice,
                ]}>
                <Text
                  variant="heading2"
                  style={styles.centerText}>
                  {formatRupiah(priceChange.currentPrice)}
                </Text>
              </View>

              <Text variant="bodyBold">
                Sekarang
              </Text>

            </View>

          </View>

        </View>

      </View>

      <View
        style={[
          styles.totalCard,
          largeText && styles.stacked,
        ]}>

        <Text variant="bodyBold">
          Total baru
        </Text>

        <Text variant="heading2">
          {formatRupiah(changedOrderTotal)}
        </Text>

      </View>

      <View style={styles.budgetNotice}>

        <Image
          source={require('@/assets/ilustrasi/icon/dompet.svg')}
          style={styles.walletIcon}
          tintColor={
            withinBudget
              ? colors.text
              : colors.emergency
          }
          contentFit="contain"
          accessible={false}
        />

        <Text
          variant="bodyBold"
          color={
            withinBudget ? 'text' : 'emergencyText'
          }
          style={styles.noticeText}>

          {withinBudget
            ? `Masih di bawah batas ${formatRupiah(orderBudget.limit)}`
            : `Melebihi batas ${formatRupiah(orderBudget.limit)}`}

        </Text>

      </View>

    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    gap: spacing[16],
  },

  card: {
    backgroundColor: colors.sheet,
    borderRadius: radius.card,
    overflow: 'hidden',
  },

  content: {
    padding: spacing[20],
    gap: spacing[20],
  },

  itemHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[12],
  },

  itemImage: {
    width: 64,
    height: 64,
  },

  itemInfo: {
    flex: 1,
    minWidth: 0,
  },

  comparison: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    gap: spacing[12],
  },

  priceColumn: {
    flex: 1,
    minWidth: 0,
    alignItems: 'center',
    gap: spacing[8],
  },

  priceBox: {
    width: '100%',
    borderRadius: radius.button,
    padding: spacing[12],
    alignItems: 'center',
    justifyContent: 'center',
  },

  previousPrice: {
    minHeight: 84,
    backgroundColor: colors.orderPreviousPrice,
  },

  currentPrice: {
    minHeight: 96,
    backgroundColor: colors.orderChangedPrice,
  },

  totalCard: {
    minHeight: 56,
    borderRadius: radius.button,
    backgroundColor: colors.sheet,

    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    flexWrap: 'wrap',

    padding: spacing[16],
    gap: spacing[8],
  },

  budgetNotice: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: spacing[4],
    gap: spacing[12],
  },

  walletIcon: {
    width: 24,
    height: 24,
  },

  noticeText: {
    flex: 1,
  },

  centerText: {
    textAlign: 'center',
  },

  stacked: {
    flexDirection: 'column',
    alignItems: 'stretch',
  },
});
