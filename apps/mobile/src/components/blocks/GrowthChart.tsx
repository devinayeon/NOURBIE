import {
  ScrollView,
  StyleSheet,
  View,
} from 'react-native';

import { GrowthPlant } from
  '@/components/blocks/GrowthPlant';

import { Text } from '@/components/ui/Text';

import {
  formatWeight,
  formatWeightGain,
  type WeightMeasurement,
} from '@/data/weightHistory';

import {
  colors,
  radius,
  spacing,
} from '@/theme';

type GrowthChartProps = {
  measurements: readonly WeightMeasurement[];
};

export function GrowthChart({
  measurements,
}: GrowthChartProps) {
  // Data diasumsikan sudah berurutan
  // dari pengukuran terlama ke terbaru.
  const visibleMeasurements =
    measurements.slice(-12);

  const maxGrams = Math.max(
    1,
    ...visibleMeasurements.flatMap(
      (measurement) => [
        measurement.gainGrams ?? 0,
        measurement.targetGrams ?? 0,
      ],
    ),
  );

  const accessibilityDescription =
    visibleMeasurements.map(
      (measurement) =>
        `${measurement.dateLabel}: ` +
        `${formatWeight(measurement.weightGrams)} kilogram. ` +
        formatWeightGain(measurement.gainGrams) +
        (
          measurement.targetGrams !== null
            ? `. Target ${measurement.targetGrams} gram`
            : '. Target belum tersedia'
        ),
    ).join('. ');

  const hasTarget =
    visibleMeasurements.some(
      (item) => item.targetGrams !== null,
    );

  return (
    <View style={styles.card}>

      <View
        accessible
        accessibilityRole="image"
        accessibilityLabel={
          `Grafik riwayat berat. ${accessibilityDescription}`
        }>

        <ScrollView
          horizontal
          showsHorizontalScrollIndicator={false}
          contentContainerStyle={
            styles.chartContent
          }>

          <View
            style={styles.plants}
            accessibilityElementsHidden
            importantForAccessibility="no-hide-descendants">

            {visibleMeasurements.map(
              (measurement) => (
                <GrowthPlant
                  key={measurement.id}
                  measurement={measurement}
                  maxGrams={maxGrams}
                  width={52}
                  plotHeight={148}
                />
              ),
            )}

          </View>

        </ScrollView>

      </View>

      {hasTarget && (
        <View style={styles.legend}>

          <View style={styles.legendMarker} />

          <Text
            variant="captionBold"
            style={styles.legendText}>
            Kenaikan paling sedikit di KMS,
            dalam gram
          </Text>

        </View>
      )}

      {visibleMeasurements.length === 1 && (
        <Text variant="caption">
          Timbang lagi untuk melihat kenaikan
          berat anak.
        </Text>
      )}

    </View>
  );
}

export function EmptyGrowthChart() {
  return (
    <View style={styles.emptyPlants}>

      {[250, 300, 350].map((target) => (
        <GrowthPlant
          key={target}
          empty
          emptyTargetGrams={target}
          maxGrams={350}
          width={66}
          plotHeight={132}
        />
      ))}

    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.sheet,
    borderRadius: radius.card,

    paddingHorizontal: spacing[8],
    paddingTop: spacing[20],
    paddingBottom: spacing[12],

    gap: spacing[12],
  },

  chartContent: {
    flexGrow: 1,
    justifyContent: 'center',
  },

  plants: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    gap: spacing[8],
  },

  legend: {
    flexDirection: 'row',
    alignItems: 'center',

    paddingHorizontal: spacing[8],

    gap: spacing[12],
  },

  legendMarker: {
    width: 22,
    height: 20,

    borderWidth: 2,
    borderStyle: 'dashed',
    borderColor: colors.growthPlantTarget,
    borderRadius: 6,
  },

  legendText: {
    flex: 1,
  },

  emptyPlants: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    justifyContent: 'center',

    gap: spacing[24],
  },
});