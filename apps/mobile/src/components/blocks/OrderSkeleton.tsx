import { StyleSheet, View } from 'react-native';

import { colors, radius, spacing } from '@/theme';

export function OrderSkeleton() {
  return (
    <View
      style={styles.container}
      accessible
      accessibilityLabel="Memuat rincian pesanan">

      <View style={styles.track}>
        <View style={styles.fill} />
      </View>

      <View style={styles.cards}>

        {Array.from({ length: 4 }, (_, index) => (
          <View key={index} style={styles.card}>

            <View style={styles.lines}>
              <View style={styles.longLine} />
              <View style={styles.shortLine} />
            </View>

            <View style={styles.circle} />

          </View>
        ))}

      </View>

    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    gap: 48,
  },

  track: {
    height: 28,
    marginHorizontal: spacing[4],
    backgroundColor: colors.weeklyMenuBudgetTrack,
    borderRadius: radius.input,
    overflow: 'hidden',
  },

  fill: {
    width: '56%',
    height: '100%',
    backgroundColor: colors.weeklyMenuLoadingFill,
    borderRadius: radius.input,
  },

  cards: {
    gap: spacing[12],
  },

  card: {
    minHeight: 96,
    backgroundColor: colors.weeklyMenuSkeletonCard,
    borderRadius: radius.card,

    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',

    paddingHorizontal: spacing[20],
    paddingVertical: spacing[12],
    gap: spacing[16],
  },

  lines: {
    flex: 1,
    gap: spacing[12],
  },

  longLine: {
    width: '80%',
    maxWidth: 150,
    height: 20,
    borderRadius: radius.small,
    backgroundColor: colors.weeklyMenuSkeleton,
  },

  shortLine: {
    width: '45%',
    maxWidth: 80,
    height: 16,
    borderRadius: radius.small,
    backgroundColor: colors.weeklyMenuSkeleton,
  },

  circle: {
    width: 68,
    height: 68,
    borderRadius: 34,
    backgroundColor: colors.weeklyMenuSkeleton,
  },
});
