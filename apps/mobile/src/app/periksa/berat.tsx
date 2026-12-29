import { router } from 'expo-router';
import { useRef, useState } from 'react';
import { ScrollView, StyleSheet, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { ConfirmBanner } from '@/components/blocks/ConfirmBanner';
import { MeasureDateRow } from '@/components/blocks/MeasureDateRow';
import { Scale } from '@/components/blocks/Scale';
import { ScreenHeader } from '@/components/blocks/ScreenHeader';
import { Button } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { type NumberFieldInput } from '@/components/ui/NumberField';
import { Sheet } from '@/components/ui/Sheet';
import { Text } from '@/components/ui/Text';
import { dummyChildForm } from '@/data/child-data';
import { TWO_MONTH_GAP_AFTER_MONTHS, dummyWeighing } from '@/data/weighing';
import {
  compareDates,
  fieldToDate as toDate,
  isCompleteFieldDate as isCompleteDate,
  monthsBetween,
  toCalendarDate,
  toIsoDate,
  type DateFieldValue,
} from '@/lib/date';
import { commaWarning, parseWeightKg, weightInWords } from '@/lib/weight';
import { colors, sizes, spacing } from '@/theme';

/**
 * S-04 Berat anak (Figma: NOURBIE UI > Draft > 1. Mulai dan isi data, node 107:3764;
 * keadaan galat "Salah koma" node 107:3864). Isian disimpan di state layar ini.
 */

type Slot = 'previous' | 'current';

/** Galat berat: kosong, bukan angka, atau koma bergeser. */
function weightError(raw: string) {
  if (raw.trim() === '') return 'Isi beratnya.';
  const kg = parseWeightKg(raw);
  if (kg === null) return 'Ketik angka, misalnya 7,68.';
  return commaWarning(kg) ?? undefined;
}

export default function WeighingScreen() {
  const insets = useSafeAreaInsets();
  const today = toCalendarDate(new Date());

  const [weights, setWeights] = useState<Record<Slot, string>>({
    previous: dummyWeighing.previous.weight,
    current: dummyWeighing.current.weight,
  });
  const [dates, setDates] = useState<Record<Slot, DateFieldValue>>({
    previous: dummyWeighing.previous.date,
    current: dummyWeighing.current.date,
  });
  const [openDate, setOpenDate] = useState<Slot | null>(null);
  const [submitted, setSubmitted] = useState(false);
  // Hook dipanggil di tingkat atas, bukan di dalam objek literal: React Compiler bisa memasukkan
  // objek itu ke blok memo yang hanya jalan sekali, sehingga jumlah hook berubah antar-render.
  const previousRef = useRef<NumberFieldInput>(null);
  const currentRef = useRef<NumberFieldInput>(null);
  const inputRefs = { previous: previousRef, current: currentRef };

  // Anak di atas 12 bulan ditanya berat dua bulan lalu. Umur dari data dummy S-03.
  const ageMonths = monthsBetween(toDate(dummyChildForm.birthDate), today);
  const previousLabel = ageMonths > TWO_MONTH_GAP_AFTER_MONTHS ? 'Dua bulan lalu' : 'Bulan lalu';

  // Galat berat koma bergeser langsung tampil (dibacakan ulang); galat kosong setelah "Lanjut".
  const weightErrors: Record<Slot, string | undefined> = {
    previous: weightError(weights.previous),
    current: weightError(weights.current),
  };
  const visibleWeightError = (slot: Slot) => {
    const error = weightErrors[slot];
    if (!error) return undefined;
    const kg = parseWeightKg(weights[slot]);
    return submitted || (kg !== null && commaWarning(kg)) ? error : undefined;
  };

  function dateError(slot: Slot): string | undefined {
    const value = dates[slot];
    if (!isCompleteDate(value)) return 'Tanggal belum benar.';
    if (compareDates(toDate(value), today) > 0) return 'Tanggal sesudah hari ini.';
    if (slot === 'current' && isCompleteDate(dates.previous) && compareDates(toDate(value), toDate(dates.previous)) < 0) {
      return 'Lebih awal dari tanggal pertama.';
    }
    return undefined;
  }
  const dateErrors: Record<Slot, string | undefined> = { previous: dateError('previous'), current: dateError('current') };

  const currentKg = parseWeightKg(weights.current);
  const confirmText = currentKg !== null && !commaWarning(currentKg) ? `${weightInWords(currentKg)}. Betul?` : null;

  function goBack() {
    if (router.canGoBack()) router.back();
    else router.replace('/');
  }

  function submit() {
    setSubmitted(true);
    // Tombol tidak mati: fokus pindah ke isian pertama yang belum benar.
    for (const slot of ['previous', 'current'] as const) {
      if (weightErrors[slot]) {
        inputRefs[slot].current?.focus();
        return;
      }
      if (dateErrors[slot]) {
        setOpenDate(slot);
        return;
      }
    }
    // Alur pertama: S-04 → S-19 Panjang dan KMS. Tanggal ukur S-19 terisi sama dengan tanggal timbang.
    router.push({ pathname: '/periksa/panjang', params: { weighedOn: toIsoDate(toDate(dates.current)) } });
  }

  function renderRow(slot: Slot, weightLabel: string) {
    const showDateError = submitted || (slot === 'current' && dateErrors.current === 'Lebih awal dari tanggal pertama.');
    return (
      <MeasureDateRow
        label={weightLabel}
        valueAccessibilityLabel={`Berat ${weightLabel.toLowerCase()}`}
        unit="kg"
        value={weights[slot]}
        onChangeValue={(text) => setWeights((w) => ({ ...w, [slot]: text }))}
        valueError={visibleWeightError(slot)}
        maxLength={6}
        inputRef={inputRefs[slot]}
        dateLabel="Ditimbang"
        date={dates[slot]}
        onChangeDate={(value) => setDates((d) => ({ ...d, [slot]: value }))}
        dateError={showDateError ? dateErrors[slot] : undefined}
        dateOpen={openDate === slot}
        onToggleDate={() => setOpenDate((open) => (open === slot ? null : slot))}
      />
    );
  }

  return (
    <View style={styles.screen}>
      <ScrollView
        contentContainerStyle={[styles.scrollContent, { paddingTop: insets.top }]}
        keyboardShouldPersistTaps="handled"
        bounces={false}>
        <View style={styles.column}>
          <ScreenHeader title="Berat anak" onBack={goBack} />

          <Scale weightKg={currentKg} />

          <Sheet grow style={[styles.sheet, { paddingBottom: Math.max(insets.bottom, spacing[20]) }]}>
            {renderRow('previous', previousLabel)}
            {renderRow('current', 'Sekarang')}
            {confirmText && <ConfirmBanner text={confirmText} />}

            <View style={styles.spacer} />
            <View style={styles.hint}>
              <Icon name="book" size={20} />
              <Text variant="caption">Salin dari Buku KIA</Text>
            </View>
            <Button label="Lanjut" variant="primary" onPress={submit} />
          </Sheet>
        </View>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: colors.weighing,
  },
  scrollContent: {
    flexGrow: 1,
    alignItems: 'center',
  },
  column: {
    flexGrow: 1,
    width: '100%',
    maxWidth: sizes.maxContentWidth,
  },
  // Lembar tanpa kuping, padding atas 20 (Figma "Kolom" di S-04).
  sheet: {
    paddingTop: spacing[20],
    gap: spacing[12],
  },
  spacer: {
    flexGrow: 1,
    minHeight: 2,
  },
  hint: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: spacing[8],
  },
});
