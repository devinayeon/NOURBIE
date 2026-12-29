import { StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/Text';
import { colors, fontFamilies, radius, spacing } from '@/theme';

export type DateCardProps = {
  /** Isi kepala kartu: "Hari ini", "Besok", atau nama bulan. */
  header: string;
  day: number;
  /** Baris bawah, misalnya "Rab". Kosong pada kalender S-05 Abu. */
  footer?: string;
  /**
   * day: kartu hari S-05 Oranye (tinggi 152, lengkung 28, kepala Tinta/1 40, angka Raksasa).
   * calendar: kalender S-05 Abu (176 × 160, lengkung 32, kepala Hijau/Daun 52, angka 80).
   */
  variant: 'day' | 'calendar';
};

export function DateCard({ header, day, footer, variant }: DateCardProps) {
  const calendar = variant === 'calendar';
  return (
    <View
      style={[styles.card, calendar ? styles.calendar : styles.day]}
      accessible
      accessibilityLabel={[header, String(day), footer].filter(Boolean).join(' ')}>
      <View style={[styles.header, calendar ? styles.calendarHeader : styles.dayHeader]}>
        <Text variant={calendar ? 'heading3' : 'bodyBold'} color="textOnDark">
          {header}
        </Text>
      </View>
      <Text variant="giant" style={calendar ? styles.calendarNumber : styles.dayNumber}>
        {day}
      </Text>
      {footer ? <Text variant="bodyBold">{footer}</Text> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    alignItems: 'center',
    overflow: 'hidden',
    paddingBottom: spacing[16],
    backgroundColor: colors.sheet,
  },
  day: {
    flex: 1,
    height: 152,
    borderRadius: radius.card,
  },
  calendar: {
    width: 176,
    height: 160,
    borderRadius: radius.sheet,
  },
  header: {
    alignSelf: 'stretch',
    alignItems: 'center',
    justifyContent: 'center',
  },
  dayHeader: {
    height: 40,
    backgroundColor: colors.dateTile,
  },
  calendarHeader: {
    height: 52,
    backgroundColor: colors.calendarHeader,
  },
  dayNumber: {
    paddingTop: spacing[12],
  },
  // Angka kalender 80/92, −4% (Figma S-05 Abu; tidak ada gaya teks bernama untuk ukuran ini).
  calendarNumber: {
    fontFamily: fontFamilies[800],
    fontSize: 80,
    lineHeight: 92,
    letterSpacing: -3.2,
  },
});
