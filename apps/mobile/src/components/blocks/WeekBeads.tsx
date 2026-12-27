import { StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/Text';
import { colors, spacing } from '@/theme';

/** Minggu cukup bulan ditandai cincin hijau (Figma: "Minggu 37 sampai 40"). */
export const TERM_WEEK_START = 37;
export const TOTAL_WEEKS = 40;

const COLUMNS = 10;

export type WeekBeadsProps = {
  /** Banyak minggu yang sudah dilalui (manik ungu penuh). */
  filledWeeks: number;
};

/**
 * "Manik minggu" S-03: 40 manik dalam 10 kolom × 4 baris (320 × 136 dp).
 * Penuh: minggu yang dilalui. Garis ungu muda: belum dilalui. Cincin hijau: minggu 37–40.
 * Gambar hiasan; angka minggu dibacakan oleh penghitung di bawahnya.
 */
export function WeekBeads({ filledWeeks }: WeekBeadsProps) {
  const rows = Array.from({ length: TOTAL_WEEKS / COLUMNS }, (_, r) =>
    Array.from({ length: COLUMNS }, (_, c) => r * COLUMNS + c + 1),
  );

  return (
    <View style={styles.wrap}>
      <View style={styles.grid} importantForAccessibility="no-hide-descendants" accessibilityElementsHidden>
        {rows.map((row) => (
          <View key={row[0]} style={styles.row}>
            {row.map((week) => (
              <View key={week} style={styles.cell}>
                <View style={beadStyle(week, filledWeeks)} />
              </View>
            ))}
          </View>
        ))}
      </View>
      <View style={styles.legend}>
        <View style={styles.legendRing} />
        <Text variant="captionBold">Minggu 37 sampai 40</Text>
      </View>
    </View>
  );
}

function beadStyle(week: number, filledWeeks: number) {
  if (week <= filledWeeks) return styles.done;
  if (week >= TERM_WEEK_START) return styles.term;
  return styles.todo;
}

const styles = StyleSheet.create({
  wrap: {
    gap: spacing[20],
  },
  grid: {
    height: 136,
    gap: 2,
  },
  row: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  cell: {
    width: 28,
    height: 32,
    alignItems: 'center',
    justifyContent: 'center',
  },
  done: {
    width: 24,
    height: 24,
    borderRadius: 12,
    backgroundColor: colors.weekDone,
  },
  todo: {
    width: 22,
    height: 22,
    borderRadius: 11,
    borderWidth: 2,
    borderColor: colors.weekTodoBorder,
    backgroundColor: colors.sheet,
  },
  term: {
    width: 24,
    height: 24,
    borderRadius: 12,
    borderWidth: 4,
    borderColor: colors.weekTerm,
    backgroundColor: colors.sheet,
  },
  legend: {
    flexDirection: 'row',
    justifyContent: 'flex-end',
    alignItems: 'center',
    gap: spacing[8],
  },
  // Ikon keterangan 24 dp: lingkaran 18 dengan garis 4 (garis di tengah tepi).
  legendRing: {
    width: 22,
    height: 22,
    margin: 1,
    borderRadius: 11,
    borderWidth: 4,
    borderColor: colors.weekTerm,
    backgroundColor: colors.sheet,
  },
});
