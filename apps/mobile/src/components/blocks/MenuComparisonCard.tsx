import { Image } from 'expo-image';
import { StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/Text';
import type { ComparisonMeal } from '@/data/menuSuggestion';
import { formatRupiah } from '@/lib/money';
import { colors, radius, spacing } from '@/theme';

type MenuComparisonCardProps = {
  meal: ComparisonMeal;
  variant: 'previous' | 'suggested';
};

export function MenuComparisonCard({
  meal,
  variant,
}: MenuComparisonCardProps) {
  const isSuggested = variant === 'suggested';

  return (
    <View
      style={[
        styles.card,
        isSuggested
          ? styles.suggested
          : styles.previous,
      ]}>

      <View
        style={[
          styles.label,
          isSuggested && styles.suggestedLabel,
        ]}>

        <Text variant="captionBold">
          {meal.label}
        </Text>

      </View>

      <Image
        source={meal.image}
        style={styles.image}
        contentFit="contain"
        accessible={false}
      />

      <View style={styles.description}>

        <Text
          variant="bodyBold"
          style={styles.centerText}>
          {meal.name}
        </Text>

        <Text
          variant="heading3"
          style={styles.centerText}>
          {formatRupiah(meal.price)}
        </Text>

      </View>

    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    flex: 1,
    minWidth: 0,
    minHeight: 274,
    borderRadius: radius.card,
    borderWidth: 3,
    alignItems: 'center',
    paddingHorizontal: spacing[8],
    paddingTop: spacing[12],
    paddingBottom: spacing[16],
    gap: spacing[8],
  },

  previous: {
    backgroundColor: colors.menuPreviousCard,
    borderColor: colors.menuPreviousCard,
  },

  suggested: {
    backgroundColor: colors.sheet,
    borderColor: colors.menuSuggestedBorder,
  },

  label: {
    backgroundColor: colors.sheet,
    borderRadius: radius.small,
    paddingHorizontal: spacing[12],
    paddingVertical: spacing[4],
    alignItems: 'center',
    justifyContent: 'center',
  },

  suggestedLabel: {
    backgroundColor: colors.menuSuggestedDate,
  },

  image: {
    width: '100%',
    maxWidth: 114,
    aspectRatio: 1,
  },

  description: {
    flexGrow: 1,
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: spacing[4],
  },

  centerText: {
    textAlign: 'center',
  },
});
