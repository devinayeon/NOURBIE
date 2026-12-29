import type { Ref } from 'react';
import { StyleSheet, View } from 'react-native';

import { NumberField, type NumberFieldInput } from '@/components/ui/NumberField';
import { formatShortDate, fieldToDate, isCompleteFieldDate, type DateFieldValue } from '@/lib/date';
import { spacing } from '@/theme';

import { BirthDateField } from './BirthDateField';
import { DateField } from './DateField';
import { FormField } from './FormField';

export type MeasureDateRowProps = {
  /** Label angka, misalnya "Sekarang" atau "Panjang". */
  label: string;
  /** Nama isian angka untuk pembaca layar bila berbeda dari label, misalnya "Berat sekarang". */
  valueAccessibilityLabel?: string;
  unit: string;
  value: string;
  onChangeValue: (text: string) => void;
  valueError?: string;
  maxLength: number;
  inputRef?: Ref<NumberFieldInput>;
  /** Label tanggal, misalnya "Ditimbang" atau "Diukur". */
  dateLabel: string;
  date: DateFieldValue;
  onChangeDate: (value: DateFieldValue) => void;
  dateError?: string;
  dateOpen: boolean;
  onToggleDate: () => void;
};

/**
 * Satu ukuran dan tanggalnya (S-04 berat, S-19 panjang): dua kolom sama lebar, jarak 8.
 * Kotak tanggal diketuk untuk membuka isian tanggal di bawah baris.
 */
export function MeasureDateRow({
  label,
  valueAccessibilityLabel,
  unit,
  value,
  onChangeValue,
  valueError,
  maxLength,
  inputRef,
  dateLabel,
  date,
  onChangeDate,
  dateError,
  dateOpen,
  onToggleDate,
}: MeasureDateRowProps) {
  const name = (valueAccessibilityLabel ?? label).toLowerCase();
  return (
    <>
      <View style={styles.row}>
        <View style={styles.cell}>
          <FormField label={label} error={valueError}>
            <NumberField
              ref={inputRef}
              unit={unit}
              value={value}
              onChangeText={onChangeValue}
              maxLength={maxLength}
              invalid={!!valueError}
              accessibilityLabel={valueAccessibilityLabel ?? label}
            />
          </FormField>
        </View>
        <View style={styles.cell}>
          <FormField label={dateLabel} error={dateError}>
            <DateField
              label={isCompleteFieldDate(date) ? formatShortDate(fieldToDate(date)) : 'Pilih tanggal'}
              accessibilityLabel={`${dateLabel}, ${name}`}
              expanded={dateOpen}
              invalid={!!dateError}
              onPress={onToggleDate}
            />
          </FormField>
        </View>
      </View>
      {dateOpen && <BirthDateField value={date} onChange={onChangeDate} invalid={!!dateError} />}
    </>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: spacing[8],
  },
  cell: {
    flex: 1,
    minWidth: 0,
  },
});
