import { Image } from 'expo-image';

import {
  StyleSheet,
  View,
} from 'react-native';

import Svg, { Rect } from 'react-native-svg';

import { Text } from '@/components/ui/Text';

import {
  formatWeight,
  type WeightMeasurement,
} from '@/data/weightHistory';

import {
  colors,
  spacing,
} from '@/theme';

type GrowthPlantProps = {
  measurement?: WeightMeasurement;
  maxGrams: number;

  width?: number;
  plotHeight?: number;

  empty?: boolean;
  emptyTargetGrams?: number;
};

const leafSource = require(
  '@/assets/ilustrasi/grafik/daun-tumbuh.svg'
);

const potSource = require(
  '@/assets/ilustrasi/grafik/pot-tanaman.svg'
);

export function GrowthPlant({
  measurement,
  maxGrams,
  width = 56,
  plotHeight = 156,
  empty = false,
  emptyTargetGrams = 300,
}: GrowthPlantProps) {
  const gain =
    measurement?.gainGrams ?? null;

  const target = empty
    ? emptyTargetGrams
    : measurement?.targetGrams ?? null;

  const scale =
    plotHeight / Math.max(maxGrams, 1);

  const plantWidth = width * 0.78;
  const plantX = (width - plantWidth) / 2;

  const gainHeight =
    gain !== null && gain > 0
      ? Math.min(plotHeight, gain * scale)
      : 0;

  const targetHeight =
    target !== null && target > 0
      ? Math.min(plotHeight, target * scale)
      : 0;

  const showPlant =
    !empty && gainHeight > 0;

  const plantColor =
    target === null
      ? colors.growthPlantUnknown
      : gain !== null && gain >= target
        ? colors.growthPlantAdequate
        : colors.growthPlantInsufficient;

  const topSpace = 48;
  const baseline = topSpace + plotHeight;

  const leafWidth = width * 0.56;
  const leafHeight = leafWidth * 0.85;
  const potHeight = width * 0.72;

  const gainLabel =
    gain === null
      ? '—'
      : gain < 0
        ? `Turun ${Math.abs(gain)}`
        : `+${gain}`;

  return (
    <View
      style={[
        styles.container,
        { width },
      ]}>

      <View
        style={{
          width,
          height: baseline,
        }}>

        <Svg
          width={width}
          height={baseline}
          accessible={false}>

          {/* Tinggi kenaikan sebenarnya */}

          {showPlant && (
            <Rect
              x={plantX}
              y={baseline - gainHeight}
              width={plantWidth}
              height={gainHeight}
              rx={Math.min(14, gainHeight / 2)}
              fill={plantColor}
            />
          )}

          {/* Target kenaikan */}

          {targetHeight > 0 && (
            <Rect
              x={plantX}
              y={baseline - targetHeight}
              width={plantWidth}
              height={targetHeight}
              rx={14}
              fill="none"
              stroke={colors.growthPlantTarget}
              strokeWidth={2}
              strokeDasharray="5 5"
            />
          )}

        </Svg>

        {showPlant && (
          <Image
            source={leafSource}
            style={{
              position: 'absolute',

              width: leafWidth,
              height: leafHeight,

              left: (width - leafWidth) / 2,

              top:
                baseline -
                gainHeight -
                leafHeight +
                3,
            }}
            contentFit="contain"
            accessible={false}
          />
        )}

        {!empty && (
          <View
            style={[
              styles.gainLabel,

              {
                top: showPlant
                  ? baseline -
                    gainHeight -
                    leafHeight -
                    22
                  : baseline -
                    targetHeight -
                    28,
              },
            ]}>

            <Text
              variant="captionBold"
              style={styles.centerText}>
              {gainLabel}
            </Text>

          </View>
        )}

      </View>

      {/* Pot menutupi ujung bawah batang */}

      <Image
        source={potSource}
        style={{
          width,
          height: potHeight,
          marginTop: -2,
        }}
        contentFit="contain"
        accessible={false}
      />

      {!empty && measurement && (
        <View style={styles.labels}>

          <Text
            variant="bodyBold"
            style={styles.centerText}>
            {formatWeight(
              measurement.weightGrams,
            )}
          </Text>

          <Text
            variant="caption"
            style={styles.centerText}>
            {measurement.month}
          </Text>

        </View>
      )}

    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    alignItems: 'center',
  },

  gainLabel: {
    position: 'absolute',
    left: 0,
    right: 0,
    alignItems: 'center',
  },

  labels: {
    alignItems: 'center',
    marginTop: spacing[4],
    gap: spacing[2],
  },

  centerText: {
    textAlign: 'center',
  },
});