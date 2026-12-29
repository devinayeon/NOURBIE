import { Image } from 'expo-image';

import {
  StyleSheet,
  View,
  useWindowDimensions,
} from 'react-native';

import { Text } from '@/components/ui/Text';

import {
  getShopTotal,
  type ShopOrder,
  type ShoppingItem,
} from '@/data/order';

import { formatRupiah } from '@/lib/money';

import {
  colors,
  radius,
  spacing,
  type ColorRole,
} from '@/theme';

export function ShopTopper({
  color,
}: {
  color: ColorRole;
}) {
  return (
    <Image
      source={require('@/assets/ilustrasi/gambar/warung-topper.svg')}
      style={styles.topper}
      tintColor={colors[color]}
      contentFit="fill"
      accessible={false}
    />
  );
}

function ShoppingItemRow({
  item,
  largeText,
}: {
  item: ShoppingItem;
  largeText: boolean;
}) {
  return (
    <View style={styles.itemRow}>

      <Image
        source={item.image}
        style={[
          styles.itemImage,
          largeText && styles.largeItemImage,
        ]}
        contentFit="contain"
        accessible={false}
      />

      <View
        style={[
          styles.itemContent,
          largeText && styles.stackedItem,
        ]}>

        <Text
          variant="body"
          style={styles.itemName}>
          {item.name} {item.quantity}
        </Text>

        <Text variant="bodyBold">
          {formatRupiah(item.price)}
        </Text>

      </View>

    </View>
  );
}

export function ShopCard({
  shop,
}: {
  shop: ShopOrder;
}) {
  const { fontScale } = useWindowDimensions();

  const largeText = fontScale >= 1.5;

  return (
    <View style={styles.card}>

      <ShopTopper color={shop.color} />

      <View style={styles.content}>

        <View
          style={[
            styles.heading,
            largeText && styles.stackedHeading,
          ]}>

          <Text
            variant={largeText ? 'heading3' : 'bodyBold'}
            style={styles.shopName}
            accessibilityRole="header">
            {shop.name}
          </Text>

          {!largeText && (
            <Text variant="bodyBold">
              {formatRupiah(getShopTotal(shop))}
            </Text>
          )}

        </View>

        <View style={styles.items}>
          {shop.items.map((item) => (
            <ShoppingItemRow
              key={item.id}
              item={item}
              largeText={largeText}
            />
          ))}
        </View>

      </View>

    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.sheet,
    borderRadius: radius.button,
    overflow: 'hidden',
  },

  topper: {
    width: '100%',
    height: 26,
  },

  content: {
    paddingHorizontal: spacing[16],
    paddingTop: spacing[8],
    paddingBottom: spacing[16],
    gap: spacing[8],
  },

  heading: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: spacing[8],
  },

  shopName: {
    flex: 1,
    minWidth: 0,
  },

  items: {
    gap: spacing[8],
  },

  itemRow: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: spacing[12],
  },

  itemImage: {
    width: 28,
    height: 28,
  },

  itemContent: {
    flex: 1,
    minWidth: 0,

    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',

    gap: spacing[8],
  },

  itemName: {
    flexShrink: 1,
    minWidth: 0,
  },

  stackedHeading: {
    flexDirection: 'column',
    alignItems: 'flex-start',
  },

  stackedItem: {
    flexDirection: 'column',
    alignItems: 'flex-start',
    gap: spacing[4],
  },

  largeItemImage: {
    width: 48,
    height: 48,
  },
});
