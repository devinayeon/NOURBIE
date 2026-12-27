import { useState } from 'react';
import { Pressable, StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/Text';
import { TextField } from '@/components/ui/TextField';
import { monthNames } from '@/lib/date';
import { colors, radius, sizes, spacing } from '@/theme';

export type BirthDateValue = {
  /** Teks isian tanggal (boleh kosong saat diketik). */
  day: string;
  /** Indeks bulan, 0 = Januari. */
  month: number;
  /** Teks isian tahun. */
  year: string;
};

export type BirthDateFieldProps = {
  value: BirthDateValue;
  onChange: (value: BirthDateValue) => void;
  invalid?: boolean;
};

/**
 * Tanggal lahir S-03: tanggal (76 dp), bulan (mengisi sisa), tahun (88 dp), jarak 8.
 * Bulan dipilih dari daftar yang terbuka di bawah baris saat kotak bulan diketuk.
 */
export function BirthDateField({ value, onChange, invalid = false }: BirthDateFieldProps) {
  const [monthOpen, setMonthOpen] = useState(false);

  return (
    <View style={styles.wrap}>
      <View style={styles.row}>
        <TextField
          value={value.day}
          onChangeText={(day) => onChange({ ...value, day: day.replace(/\D/g, '') })}
          keyboardType="number-pad"
          maxLength={2}
          centered
          invalid={invalid}
          accessibilityLabel="Tanggal"
          style={styles.day}
        />
        <Pressable
          onPress={() => setMonthOpen((open) => !open)}
          accessibilityRole="button"
          accessibilityLabel={`Bulan, ${monthNames[value.month]}`}
          accessibilityState={{ expanded: monthOpen }}
          style={[styles.box, styles.month, invalid && styles.invalid]}>
          <Text variant="heading3">{monthNames[value.month]}</Text>
        </Pressable>
        <TextField
          value={value.year}
          onChangeText={(year) => onChange({ ...value, year: year.replace(/\D/g, '') })}
          keyboardType="number-pad"
          maxLength={4}
          centered
          invalid={invalid}
          accessibilityLabel="Tahun"
          style={styles.year}
        />
      </View>

      {monthOpen && (
        <View style={styles.monthList} accessibilityRole="radiogroup">
          {monthNames.map((name, index) => {
            const selected = index === value.month;
            return (
              <Pressable
                key={name}
                onPress={() => {
                  onChange({ ...value, month: index });
                  setMonthOpen(false);
                }}
                accessibilityRole="radio"
                accessibilityState={{ checked: selected }}
                style={[styles.box, styles.monthOption, selected && styles.monthSelected]}>
                <Text variant="captionBold">{name}</Text>
              </Pressable>
            );
          })}
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: {
    gap: spacing[8],
  },
  row: {
    flexDirection: 'row',
    gap: spacing[8],
  },
  day: {
    width: 76,
  },
  year: {
    width: 88,
  },
  box: {
    minHeight: sizes.buttonHeight,
    borderWidth: sizes.buttonBorder,
    borderColor: colors.inputBorder,
    borderRadius: radius.input,
    backgroundColor: colors.sheet,
    alignItems: 'center',
    justifyContent: 'center',
  },
  month: {
    flex: 1,
  },
  invalid: {
    borderColor: colors.emergency,
  },
  monthList: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: spacing[8],
  },
  // Tiga kolom: (lebar - 2 jarak) / 3.
  monthOption: {
    flexBasis: '30%',
    flexGrow: 1,
    minHeight: sizes.touchTarget,
  },
  monthSelected: {
    backgroundColor: colors.choiceSelected,
    borderColor: colors.choiceSelectedBorder,
  },
});
