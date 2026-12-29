import {
  StyleSheet,
  View,
} from 'react-native';

import { Mascot } from '@/components/ui/Mascot';
import { Text } from '@/components/ui/Text';

import {
  formatWeight,
  formatWeightGain,
  type WeightMeasurement,
} from '@/data/weightHistory';

import { spacing } from '@/theme';

type WeightSummaryProps = {
  measurement: WeightMeasurement;
  showMascot?: boolean;
};

export function WeightSummary({
  measurement,
  showMascot = true,
}: WeightSummaryProps) {
  return (
    <View style={styles.container}>

      <View style={styles.content}>

        <Text
          variant="display"
          style={styles.weight}>
          {formatWeight(measurement.weightGrams)} kg
        </Text>

        <Text variant="bodyBold">
          {formatWeightGain(measurement.gainGrams)},
          {' '}
          {measurement.dateLabel}
        </Text>

      </View>

      {showMascot && (
        <Mascot
          pose="growthWatch"
          size={140}
        />
      )}

    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',

    gap: spacing[8],
  },

  content: {
    flex: 1,
    minWidth: 0,
    gap: spacing[2],
  },

  weight: {
    fontSize: 36,
    lineHeight: 42,
  },
});