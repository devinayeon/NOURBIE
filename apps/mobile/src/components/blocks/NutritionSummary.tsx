import { StyleSheet, View } from 'react-native';

import {
  NutritionBowl,
  type Nutrient,
  type NutritionStatus,
} from '@/components/ui/NutritionBowl';

import { Text } from '@/components/ui/Text';
import { colors, radius, spacing } from '@/theme';

export type NutritionResult = Record<
  Nutrient,
  NutritionStatus
>;

type NutritionSummaryProps = {
  results: NutritionResult;
  description?: string;
};

const nutrientOrder: Nutrient[] = [
  'energy',
  'protein',
  'zinc',
  'iron',
];

/**
 * Ringkasan kecukupan gizi pada Menu 7 hari (S-10).
 * Seluruh hasil dan keterangan diterima melalui props.
 */
export function NutritionSummary({
  results,
  description,
}: NutritionSummaryProps) {
  return (
    <View style={styles.container}>
      <View style={styles.nutrients}>
        {nutrientOrder.map((nutrient) => (
          <NutritionBowl
            key={nutrient}
            nutrient={nutrient}
            status={results[nutrient]}
            size={54}
          />
        ))}
      </View>

      {description ? (
        <Text
          variant="captionBold"
          style={styles.description}
        >
          {description}
        </Text>
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    backgroundColor: colors.nutritionBackground,
    borderRadius: radius.card,
    paddingHorizontal: spacing[12],
    paddingVertical: spacing[16],
    gap: spacing[16],
  },

  nutrients: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    justifyContent: 'space-between',
    gap: spacing[4],
  },

  description: {
    textAlign: 'left',
  },
});
