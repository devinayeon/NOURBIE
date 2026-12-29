import { Image } from 'expo-image';
import { StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/Text';
import { colors, spacing } from '@/theme';

export type Nutrient =
  | 'energy'
  | 'protein'
  | 'zinc'
  | 'iron';

export type NutritionStatus =
  | 'adequate'
  | 'insufficient';

type NutritionBowlProps = {
  nutrient: Nutrient;
  status: NutritionStatus;
  size?: number;
};

const nutrientLabels: Record<Nutrient, string> = {
  energy: 'Energi',
  protein: 'Protein',
  zinc: 'Seng',
  iron: 'Zat besi',
};

const nutrientColors: Record<Nutrient, string> = {
  energy: colors.nutritionEnergy,
  protein: colors.nutritionProtein,
  zinc: colors.nutritionZinc,
  iron: colors.nutritionIron,
};

const bowlSources = {
  frame: require('../../../assets/ilustrasi/gizi/mangkuk-bingkai.svg'),

  adequate: require('../../../assets/ilustrasi/gizi/mangkuk-cukup.svg'),

  insufficient: require('../../../assets/ilustrasi/gizi/mangkuk-belum-cukup.svg'),
} as const;

const BOWL_WIDTH = 54;
const BOWL_HEIGHT = 35;

/**
 * Indikator kecukupan gizi NOURBIE.
 * Warna mengikuti jenis nutrisi.
 * Isi mangkuk mengikuti status kecukupan.
 * Status diterima dari data, bukan dihitung oleh komponen.
 */
export function NutritionBowl({
  nutrient,
  status,
  size = BOWL_WIDTH,
}: NutritionBowlProps) {
  const isAdequate = status === 'adequate';

  const label = nutrientLabels[nutrient];

  const fillColor = nutrientColors[nutrient];

  const statusLabel = isAdequate
    ? 'Cukup'
    : 'Belum cukup';

  const bowlHeight =
    size * (BOWL_HEIGHT / BOWL_WIDTH);

  return (
    <View
      style={styles.container}
      accessible
      accessibilityLabel={`${label}, ${statusLabel}`}
    >
      <View
        style={[
          styles.bowl,
          {
            width: size,
            height: bowlHeight,
          },
        ]}
      >

        {/* Layer bingkai mangkuk */}
        <Image
          source={bowlSources.frame}
          style={styles.layer}
          contentFit="contain"
          accessible={false}
        />

        {/* Layer isi mangkuk */}
        <Image
        source={bowlSources[status]}
        style={[
            styles.layer,
            isAdequate
            ? styles.adequateFill
            : styles.insufficientFill,
        ]}
        tintColor={fillColor}
        contentFit="contain"
        accessible={false}
        />
      </View>

      <View style={styles.labels}>
        <Text
          variant="captionBold"
          style={styles.label}
        >
          {label}
        </Text>

        <Text
          variant="caption"
          color={
            isAdequate
              ? 'nutritionAdequate'
              : 'nutritionInsufficient'
          }
          style={styles.status}
        >
          {statusLabel}
        </Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    minWidth: 0,
    alignItems: 'center',
    gap: spacing[8],
  },

  bowl: {
    position: 'relative',
    alignItems: 'center',
    justifyContent: 'center',
    flexShrink: 0,
  },

  layer: {
    position: 'absolute',
    top: 0,
    right: 0,
    bottom: 0,
    left: 0,
    width: '100%',
    height: '100%',
  },

    adequateFill: {
    transform: [
        { scaleX: 0.76 },
        { scaleY: 0.82 },
    ],
    },

    insufficientFill: {
    transform: [
        { translateY: 5 },
        { scaleX: 0.70 },
        { scaleY: 0.86 },
    ],
    },

  labels: {
    width: '100%',
    alignItems: 'center',
    gap: spacing[2],
  },

  label: {
    textAlign: 'center',
  },

  status: {
    textAlign: 'center',
  },
});
