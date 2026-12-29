import { Image } from 'expo-image';

import {
  Pressable,
  StyleSheet,
  View,
} from 'react-native';

import { Button } from '@/components/ui/Button';
import { Sheet } from '@/components/ui/Sheet';
import { Text } from '@/components/ui/Text';

import {
  todayPickup,
  type TodayMeal,
  type MealPeriod,
} from '@/data/todayMenu';

import { formatRupiah } from '@/lib/money';

import { colors, radius, spacing } from '@/theme';

type TodayMealCardProps = {
  meal: TodayMeal;
  meals: readonly TodayMeal[];
  onRecipe: () => void;
  onPickup: () => void;
  onSelect: (id: MealPeriod) => void;
  largeText?: boolean;
};

const arrow = require(
  '@/assets/ilustrasi/icon/lanjut.svg'
);

export function TodayMealCard({
  meal,
  meals,
  onRecipe,
  onPickup,
  onSelect,
  largeText = false,
}: TodayMealCardProps) {
  return (
    <Sheet
      withEars
      grow
      style={styles.sheet}>

      {/* Informasi hidangan terpilih */}
      <Pressable
        accessibilityRole="button"
        accessibilityLabel={
          `Lihat resep ${meal.name}`
        }
        onPress={onRecipe}
        style={styles.headingRow}>

        <View style={styles.headingContent}>

          <Text
            variant="heading2"
            accessibilityRole="header">
            {meal.name}
          </Text>

          <Text
            variant="bodyBold"
            color="textMuted">
            {meal.description}
          </Text>

        </View>

        {!largeText && (
          <Image
            source={arrow}
            style={styles.arrow}
            tintColor={colors.text}
            contentFit="contain"
            accessible={false}
          />
        )}

      </Pressable>

      <Button
        label="Lihat resep"
        onPress={onRecipe}
      />

      {/* Layout aksesibilitas huruf besar */}
      {largeText ? (
        <View style={styles.mealList}>

          {meals
            .filter((item) => item.id !== meal.id)
            .map((item) => (
              <Pressable
                key={item.id}
                accessibilityRole="button"
                accessibilityLabel={
                  `${item.label}, ${item.name}`
                }
                onPress={() => onSelect(item.id)}
                style={styles.mealRow}>

                <Image
                    source={item.image}
                    style={styles.mealImage}
                    contentFit="contain"
                    accessible={false}
                />

                <Text
                  variant="heading3"
                  style={styles.mealName}>
                  {item.label}
                </Text>

                <Image
                  source={arrow}
                  style={styles.arrow}
                  tintColor={colors.text}
                  contentFit="contain"
                  accessible={false}
                />

              </Pressable>
            ))}

        </View>
      ) : (
        /* Ringkasan pengambilan belanja */
        <Pressable
          accessibilityRole="button"
          onPress={onPickup}
          style={({ pressed }) => [
            styles.pickupCard,
            pressed && styles.pressed,
          ]}>

          <View style={styles.pickupIconBox}>
            <Image
              source={require(
                '@/assets/ilustrasi/icon/kantong.svg'
              )}
              style={styles.pickupIcon}
              tintColor={colors.text}
              contentFit="contain"
              accessible={false}
            />
          </View>

          <View style={styles.pickupContent}>

            <Text variant="bodyBold">
              Ambil di {todayPickup.shopCount} warung
            </Text>

            <Text variant="caption">
              Hari ini. {formatRupiah(todayPickup.total)}
            </Text>

          </View>

          <Image
            source={arrow}
            style={styles.arrow}
            tintColor={colors.text}
            contentFit="contain"
            accessible={false}
          />

        </Pressable>
      )}

    </Sheet>
  );
}

const styles = StyleSheet.create({
  sheet: {
    paddingTop: 28,
    paddingBottom: spacing[16],
    paddingHorizontal: spacing[20],
    gap: spacing[12],
  },

  headingRow: {
    flexDirection: 'row',
    alignItems: 'center',
    minHeight: 48,
    gap: spacing[8],
  },

  headingContent: {
    flex: 1,
    gap: spacing[4],
  },

  arrow: {
    width: 24,
    height: 24,
  },

  pickupCard: {
    minHeight: 64,

    flexDirection: 'row',
    alignItems: 'center',

    padding: spacing[12],
    gap: spacing[12],

    borderRadius: radius.button,

    backgroundColor:
      colors.todayPickupBackground,
  },

  pickupIconBox: {
    width: 44,
    height: 44,

    borderRadius: radius.small,

    backgroundColor:
      colors.todayPickupIcon,

    alignItems: 'center',
    justifyContent: 'center',
  },

  pickupIcon: {
    width: 24,
    height: 24,
  },

  pickupContent: {
    flex: 1,
  },

  pressed: {
    opacity: 0.8,
  },

  mealList: {
    gap: spacing[20],
    paddingTop: spacing[8],
  },

  mealRow: {
    minHeight: 72,

    flexDirection: 'row',
    alignItems: 'center',

    gap: spacing[16],
  },

    mealImage: {
        width: 72,
        height: 72,
    },

  mealName: {
    flex: 1,
  },
});