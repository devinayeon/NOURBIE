import { Image } from 'expo-image';
import {
  Pressable,
  StyleSheet,
  View,
} from 'react-native';

import { Text } from '@/components/ui/Text';
import type { MenuDay } from '@/data/weeklyMenu';
import { formatRupiah } from '@/lib/money';
import { colors, radius, spacing } from '@/theme';

type MenuDayCardProps = {
  day: MenuDay;
  variant?: 'default' | 'compact';
  onPress: () => void;
};

export function MenuDayCard({
  day,
  variant = 'default',
  onPress,
}: MenuDayCardProps) {
  const backgroundColor = colors[day.color];
  const isCompact = variant === 'compact';

  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={`${day.dateLabel}, ${day.name}`}
      style={({ pressed }) => [
        styles.container,
        !isCompact && styles.folderContainer,
        pressed && styles.pressed,
      ]}>

      {!isCompact && (
        <View
          style={[
            styles.dateTab,
            { backgroundColor },

            day.tabPosition === 'left' &&
              styles.tabLeft,

            day.tabPosition === 'center' &&
              styles.tabCenter,

            day.tabPosition === 'right' &&
              styles.tabRight,
          ]}>

          <Text variant="captionBold">
            {day.dateLabel}
          </Text>
        </View>
      )}

      <View
        style={[
          styles.card,
          { backgroundColor },
          isCompact && styles.compactCard,
        ]}>

        <View style={styles.content}>

          {isCompact && (
            <Text variant="captionBold">
              {day.dateLabel}
            </Text>
          )}

          <Text variant="heading3">
            {day.name}
          </Text>

          {!isCompact && (
            <View style={styles.priceRow}>

              <Text variant="bodyBold">
                {formatRupiah(day.price)}
              </Text>

              {day.shoppingDay && (
                <View style={styles.shoppingBadge}>

                  <Image
                    source={require('@/assets/ilustrasi/icon/kantong.svg')}
                    style={styles.shoppingIcon}
                    contentFit="contain"
                    accessible={false}
                  />

                  <Text variant="captionBold">
                    Belanja
                  </Text>

                </View>
              )}
            </View>
          )}
        </View>

        <Image
          source={day.image}
          style={[
            styles.foodImage,
            isCompact && styles.compactImage,
          ]}
          contentFit="contain"
          accessible={false}
        />

      </View>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  container: {
    width: '100%',
  },

  folderContainer: {
    paddingTop: 24,
  },

  dateTab: {
    position: 'absolute',
    top: 0,
    minWidth: 108,
    height: 34,
    paddingHorizontal: spacing[16],
    paddingTop: spacing[8],
    borderTopLeftRadius: 18,
    borderTopRightRadius: 18,
    alignItems: 'center',
  },

  tabLeft: {
    left: spacing[8],
  },

  tabCenter: {
    alignSelf: 'center',
  },

  tabRight: {
    right: spacing[8],
  },

  card: {
    minHeight: 132,
    borderRadius: radius.card,
    paddingLeft: spacing[20],
    paddingRight: 92,
    paddingVertical: spacing[16],
    position: 'relative',
    justifyContent: 'flex-start',
  },

  compactCard: {
    minHeight: 112,
    justifyContent: 'center',
    overflow: 'hidden',
  },

  content: {
    flex: 1,
    gap: spacing[4],
  },

  priceRow: {
    flexDirection: 'row',
    alignItems: 'center',
    flexWrap: 'wrap',
    gap: spacing[8],
  },

  shoppingBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: colors.sheet,
    borderRadius: 10,
    paddingHorizontal: spacing[8],
    gap: spacing[4],
  },

  shoppingIcon: {
    width: 14,
    height: 14,
  },

  foodImage: {
    position: 'absolute',
    width: 104,
    height: 104,
    right: -24,
    top: 12,
  },

  compactImage: {
    right: -18,
    top: 4,
  },

  pressed: {
    opacity: 0.85,
  },
});
