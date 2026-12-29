import { Image } from 'expo-image';

import {
  StyleSheet,
  View,
  useWindowDimensions,
} from 'react-native';

import { Text } from '@/components/ui/Text';
import { formatRupiah } from '@/lib/money';

import { colors, radius, spacing } from '@/theme';

type OrderBudgetProps = {
  total: number;
  limit: number;
  allergyNotice: string;
  expiresAtLabel: string;
};

export function OrderBudget({
  total,
  limit,
  allergyNotice,
  expiresAtLabel,
}: OrderBudgetProps) {
  const { fontScale } = useWindowDimensions();

  const largeText = fontScale >= 1.5;

  const ratio =
    limit > 0
      ? Math.min(1, Math.max(0, total / limit))
      : 0;

  const fillWidth = `${ratio * 100}%` as const;

  return (
    <View style={styles.container}>

      <View
        style={[
          styles.topRow,
          largeText && styles.stackedRow,
        ]}>

        <Text
          variant="display"
          style={styles.total}>
          {formatRupiah(total)}
        </Text>

        {!largeText && (
          <View style={styles.allergyChip}>
            <Image
              source={require('@/assets/ilustrasi/icon/silang.svg')}
              style={styles.allergyIcon}
              tintColor={colors.orderAllergyText}
              contentFit="contain"
              accessible={false}
            />

            <Text
              variant="captionBold"
              color="orderAllergyText">
              {allergyNotice}
            </Text>
          </View>
        )}

      </View>

      {!largeText && (
        <View
          accessible
          accessibilityLabel={
            `Total ${formatRupiah(total)} dari batas ${formatRupiah(limit)}`
          }
          style={styles.track}>

          <View
            style={[
              styles.fill,
              {
                width: fillWidth,
                backgroundColor:
                  total > limit
                    ? colors.emergency
                    : colors.weeklyMenuBudgetFill,
              },
            ]}
          />

          {ratio < 1 && (
            <View
              style={[
                styles.remaining,
                {
                  width: `${(1 - ratio) * 100}%`,
                },
              ]}>
              {Array.from({ length: 40 }, (_, index) => (
                <View
                  key={index}
                  style={[
                    styles.stripe,
                    { left: index * 10 - 10 },
                  ]}
                />
              ))}
            </View>
          )}

        </View>
      )}

      <View
        style={[
          styles.bottomRow,
          largeText && styles.stackedRow,
        ]}>

        <Text
          variant={
            largeText ? 'bodyBold' : 'captionBold'
          }>
          Batas {formatRupiah(limit)}
        </Text>

        {!largeText && (
          <View style={styles.timeRow}>
            <Image
              source={require('@/assets/ilustrasi/icon/jam.svg')}
              style={styles.timeIcon}
              tintColor={colors.text}
              contentFit="contain"
              accessible={false}
            />

            <Text variant="captionBold">
              Sampai {expiresAtLabel}
            </Text>
          </View>
        )}

      </View>

      {largeText && (
        <>
          <View
            style={[
              styles.allergyChip,
              styles.largeAllergyChip,
            ]}>
            <Image
              source={require('@/assets/ilustrasi/icon/silang.svg')}
              style={styles.allergyIcon}
              tintColor={colors.orderAllergyText}
              contentFit="contain"
              accessible={false}
            />

            <Text
              variant="bodyBold"
              color="orderAllergyText"
              style={styles.largeAllergyText}>
              {allergyNotice}
            </Text>
          </View>

          <Text variant="captionBold">
            Berlaku sampai {expiresAtLabel}
          </Text>
        </>
      )}

    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    paddingHorizontal: spacing[20],
    paddingTop: spacing[4],
    paddingBottom: spacing[24],
    gap: spacing[8],
  },

  topRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: spacing[8],
    flexWrap: 'wrap',
  },

  total: {
    fontSize: 36,
    lineHeight: 44,
  },

  allergyChip: {
    flexDirection: 'row',
    alignItems: 'center',
    alignSelf: 'flex-start',

    borderWidth: 2,
    borderColor: colors.orderAllergyBorder,
    backgroundColor: colors.orderAllergyBackground,
    borderRadius: radius.small,

    paddingHorizontal: spacing[8],
    paddingVertical: spacing[4],

    gap: spacing[4],
    transform: [{ rotate: '3deg' }],
  },

  allergyIcon: {
    width: 16,
    height: 16,
  },

  track: {
    height: 28,
    backgroundColor: colors.weeklyMenuBudgetTrack,
    borderRadius: radius.input,
    overflow: 'hidden',
    flexDirection: 'row',
  },

  fill: {
    height: '100%',
    borderRadius: radius.input,
    zIndex: 1,
  },

  remaining: {
    height: '100%',
    overflow: 'hidden',
  },

  stripe: {
    position: 'absolute',
    top: -10,
    width: 3,
    height: 50,
    backgroundColor: colors.inputBorder,
    transform: [{ rotate: '35deg' }],
  },

  bottomRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: spacing[8],
    flexWrap: 'wrap',
  },

  timeRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[4],
  },

  timeIcon: {
    width: 16,
    height: 16,
  },

  stackedRow: {
    flexDirection: 'column',
    alignItems: 'flex-start',
  },

  largeAllergyChip: {
    width: '100%',
    transform: [{ rotate: '0deg' }],
    padding: spacing[12],
    gap: spacing[12],
  },

  largeAllergyText: {
    flex: 1,
  },
});
