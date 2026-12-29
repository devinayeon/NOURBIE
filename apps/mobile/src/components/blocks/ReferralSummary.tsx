import {
  StyleSheet,
  useWindowDimensions,
  View,
} from 'react-native';

import { Text } from '@/components/ui/Text';

import type {
  ReferralRow,
} from '@/data/referral';

import {
  colors,
  radius,
  spacing,
} from '@/theme';

type ReferralSummaryProps = {
  rows: readonly ReferralRow[];
};

export function ReferralSummary({
  rows,
}: ReferralSummaryProps) {
  const { fontScale } =
    useWindowDimensions();

  /**
   * Pada ukuran huruf besar,
   * label dan nilai ditumpuk agar
   * semua informasi tetap terbaca.
   */
  const stacked = fontScale >= 1.5;

  return (
    <View style={styles.paper}>

      {rows.map((row) => (
        <View
          key={row.id}
          style={[
            styles.row,

            stacked &&
              styles.stackedRow,
          ]}>

          <Text
            variant="caption"
            color="textMuted"
            style={[
              styles.label,

              stacked &&
                styles.stackedLabel,
            ]}>
            {row.label}
          </Text>

          <Text
            variant="bodyBold"
            style={[
              styles.value,

              stacked &&
                styles.stackedValue,
            ]}>
            {row.value}
          </Text>

        </View>
      ))}

    </View>
  );
}

const styles = StyleSheet.create({
    paper: {
    backgroundColor: colors.referralPaper,

    borderTopLeftRadius: radius.button,
    borderTopRightRadius: radius.button,

    paddingHorizontal: spacing[20],
    paddingTop: spacing[20],

    paddingBottom: 130,

    gap: spacing[12],
    },

  row: {
    flexDirection: 'row',
    alignItems: 'flex-start',

    gap: spacing[12],
  },

  label: {
    width: 84,
    paddingTop: spacing[2],
  },

  value: {
    flex: 1,
    minWidth: 0,
  },

  stackedRow: {
    flexDirection: 'column',
    gap: spacing[4],
  },

  stackedLabel: {
    width: '100%',
    paddingTop: 0,
  },

  stackedValue: {
    flex: 0,
    width: '100%',
  },
});
