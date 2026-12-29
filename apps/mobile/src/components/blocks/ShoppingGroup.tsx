import { Image } from 'expo-image';

import {
  StyleSheet,
  View,
  useWindowDimensions,
} from 'react-native';

import { ShopCard } from '@/components/blocks/ShopCard';
import { Text } from '@/components/ui/Text';

import {
  getShoppingDayTotal,
  type ShoppingDay,
} from '@/data/order';

import { formatRupiah } from '@/lib/money';
import { colors, spacing } from '@/theme';

export function ShoppingGroup({
  day,
}: {
  day: ShoppingDay;
}) {
  const { fontScale } = useWindowDimensions();

  const largeText = fontScale >= 1.5;

  return (
    <View style={styles.container}>

      <View
        style={[
          styles.header,
          largeText && styles.stackedHeader,
        ]}>

        <View style={styles.dateRow}>

          {!largeText && (
            <Image
              source={require('@/assets/ilustrasi/icon/kalender.svg')}
              style={styles.calendar}
              tintColor={colors.text}
              contentFit="contain"
              accessible={false}
            />
          )}

          <Text
            variant="heading3"
            style={styles.dateLabel}
            accessibilityRole="header">
            Ambil {day.dateLabel}
          </Text>

        </View>

        <Text
          variant={largeText ? 'heading3' : 'bodyBold'}>
          {formatRupiah(getShoppingDayTotal(day))}
        </Text>

      </View>

      <View style={styles.shops}>
        {day.shops.map((shop) => (
          <ShopCard key={shop.id} shop={shop} />
        ))}
      </View>

    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    gap: spacing[12],
  },

  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: spacing[8],
    flexWrap: 'wrap',
  },

  dateRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[8],
    flexShrink: 1,
  },

  dateLabel: {
    flexShrink: 1,
  },

  calendar: {
    width: 22,
    height: 22,
  },

  shops: {
    gap: spacing[12],
  },

  stackedHeader: {
    flexDirection: 'column',
    alignItems: 'flex-start',
  },
});
