import { StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/Text';
import { addDays, shortDayName, type CalendarDate } from '@/lib/date';
import { colors, radius, spacing } from '@/theme';

/**
 * Tujuh kotak hari mulai `from` (S-05 Kuning, "minggu ini"): tinggi 60, lengkung 14, jarak 4.
 * Latar Tinta/1, hari Keterangan putih, tanggal Isi tebal Kuning/Matahari.
 */
export function DayStrip({ from }: { from: CalendarDate }) {
  const days = Array.from({ length: 7 }, (_, i) => addDays(from, i));
  return (
    <View style={styles.row}>
      {days.map((date) => (
        <View key={`${date.month}-${date.day}`} style={styles.tile}>
          <Text variant="caption" color="textOnDark">
            {shortDayName(date)}
          </Text>
          <Text variant="bodyBold" color="dateTileNumber">
            {date.day}
          </Text>
        </View>
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: 'row',
    gap: spacing[4],
  },
  tile: {
    flex: 1,
    minWidth: 0,
    height: 60,
    alignItems: 'center',
    justifyContent: 'center',
    borderRadius: radius.small,
    backgroundColor: colors.dateTile,
  },
});
