import { router, useLocalSearchParams } from 'expo-router';
import { useRef, useState } from 'react';
import { ScrollView, StyleSheet, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { ChoiceTile } from '@/components/blocks/ChoiceTile';
import { ErrorMessage } from '@/components/blocks/ErrorMessage';
import { FormField } from '@/components/blocks/FormField';
import { MeasureDateRow } from '@/components/blocks/MeasureDateRow';
import { MeasuringBoard } from '@/components/blocks/MeasuringBoard';
import { ScreenHeader } from '@/components/blocks/ScreenHeader';
import { SegmentedChoice } from '@/components/blocks/SegmentedChoice';
import { Button } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { NumberField, type NumberFieldInput } from '@/components/ui/NumberField';
import { Sheet } from '@/components/ui/Sheet';
import { Text } from '@/components/ui/Text';
import { dummyMeasuring, kmsOptions, positionOptions, type KmsMark, type MeasurePosition } from '@/data/measuring';
import { dummyWeighing } from '@/data/weighing';
import {
  compareDates,
  dateToField,
  fieldToDate,
  isCompleteFieldDate,
  parseIsoDate,
  toCalendarDate,
  type DateFieldValue,
} from '@/lib/date';
import { ARM_RANGE_CM, LENGTH_RANGE_CM, outOfRangeMessage, parseDecimal } from '@/lib/measurement';
import { colors, sizes, spacing } from '@/theme';

/**
 * S-19 Panjang dan KMS (Figma: NOURBIE UI > Draft > 1. Mulai dan isi data, node 107:3965).
 * Tanggal ukur terisi sama dengan tanggal timbang dari S-04 dan bisa diubah.
 * Isian disimpan di state layar ini; belum ada penilaian klinis.
 */

/** Galat panjang: kosong, bukan angka, atau di luar angka yang mungkin. */
function lengthError(raw: string) {
  if (raw.trim() === '') return 'Isi panjangnya.';
  const cm = parseDecimal(raw);
  if (cm === null) return 'Ketik angka, misalnya 70,0.';
  return outOfRangeMessage(cm, LENGTH_RANGE_CM) ?? undefined;
}

/** Lingkar lengan boleh kosong; bila diisi harus angka yang mungkin. */
function armError(raw: string) {
  if (raw.trim() === '') return undefined;
  const cm = parseDecimal(raw);
  if (cm === null) return 'Ketik angka, misalnya 12,5.';
  return outOfRangeMessage(cm, ARM_RANGE_CM) ?? undefined;
}

export default function MeasuringScreen() {
  const insets = useSafeAreaInsets();
  const today = toCalendarDate(new Date());
  const { weighedOn } = useLocalSearchParams<{ weighedOn?: string }>();

  const [position, setPosition] = useState<MeasurePosition | null>(dummyMeasuring.position);
  const [length, setLength] = useState(dummyMeasuring.length);
  const [date, setDate] = useState<DateFieldValue>(() => {
    const weighed = parseIsoDate(weighedOn);
    return weighed ? dateToField(weighed) : dummyWeighing.current.date;
  });
  const [dateOpen, setDateOpen] = useState(false);
  const [kms, setKms] = useState<KmsMark | null>(dummyMeasuring.kms);
  const [arm, setArm] = useState(dummyMeasuring.arm);
  const [submitted, setSubmitted] = useState(false);
  const lengthRef = useRef<NumberFieldInput>(null);
  const armRef = useRef<NumberFieldInput>(null);

  const errors = {
    position: position ? undefined : 'Pilih berbaring atau berdiri.',
    length: lengthError(length),
    date: !isCompleteFieldDate(date)
      ? 'Tanggal belum benar.'
      : compareDates(fieldToDate(date), today) > 0
        ? 'Tanggal sesudah hari ini.'
        : undefined,
    kms: kms ? undefined : 'Pilih salah satu.',
    arm: armError(arm),
  };

  // Angka yang tidak mungkin langsung ditandai; isian kosong ditandai setelah "Lihat hasil".
  const typedLength = parseDecimal(length);
  const typedArm = parseDecimal(arm);
  const visible = {
    position: submitted ? errors.position : undefined,
    length: submitted || typedLength !== null ? errors.length : undefined,
    date: submitted ? errors.date : undefined,
    kms: submitted ? errors.kms : undefined,
    arm: submitted || typedArm !== null ? errors.arm : undefined,
  };

  function goBack() {
    if (router.canGoBack()) router.back();
    else router.replace('/');
  }

  function submit() {
    setSubmitted(true);
    // Tombol tidak mati: fokus pindah ke isian pertama yang belum benar.
    if (errors.position) return;
    if (errors.length) {
      lengthRef.current?.focus();
      return;
    }
    if (errors.date) {
      setDateOpen(true);
      return;
    }
    if (errors.kms) return;
    if (errors.arm) {
      armRef.current?.focus();
      return;
    }
    // Alur pertama: S-19 → S-05 Hasil.
    router.push('/periksa/hasil');
  }

  return (
    <View style={styles.screen}>
      <ScrollView
        contentContainerStyle={[styles.scrollContent, { paddingTop: insets.top }]}
        keyboardShouldPersistTaps="handled"
        bounces={false}>
        <View style={styles.column}>
          <ScreenHeader title="Panjang dan KMS" onBack={goBack} />

          <MeasuringBoard lengthCm={typedLength} />

          <Sheet grow style={[styles.sheet, { paddingBottom: Math.max(insets.bottom, spacing[20]) }]}>
            <View>
              <SegmentedChoice
                options={positionOptions}
                value={position}
                onChange={setPosition}
                accessibilityLabel="Posisi ukur"
              />
              {visible.position && <ErrorMessage text={visible.position} />}
            </View>

            <MeasureDateRow
              label="Panjang"
              valueAccessibilityLabel="Panjang badan"
              unit="cm"
              value={length}
              onChangeValue={setLength}
              valueError={visible.length}
              maxLength={5}
              inputRef={lengthRef}
              dateLabel="Diukur"
              date={date}
              onChangeDate={setDate}
              dateError={visible.date}
              dateOpen={dateOpen}
              onToggleDate={() => setDateOpen((open) => !open)}
            />

            <View style={styles.kmsGroup}>
              <Text variant="caption" color="textMuted">
                Huruf terakhir di KMS
              </Text>
              <View style={styles.kmsRow} accessibilityRole="radiogroup" accessibilityLabel="Huruf terakhir di KMS">
                {kmsOptions.map((option) => (
                  <ChoiceTile
                    key={option.value}
                    label={option.label}
                    accessibilityLabel={option.letter ? `${option.letter}, ${option.label}` : option.label}
                    size="compact"
                    highlight="strong"
                    selected={kms === option.value}
                    onPress={() => setKms(option.value)}
                    art={
                      option.letter ? (
                        <Text variant="number">{option.letter}</Text>
                      ) : (
                        <View style={styles.letterBox}>
                          <Icon name="question" size={32} />
                        </View>
                      )
                    }
                  />
                ))}
              </View>
              {visible.kms && <ErrorMessage text={visible.kms} />}
            </View>

            <FormField label="Lingkar lengan" error={visible.arm}>
              <NumberField
                ref={armRef}
                unit="cm"
                value={arm}
                onChangeText={setArm}
                placeholder="Boleh kosong"
                maxLength={4}
                invalid={!!visible.arm}
                accessibilityLabel="Lingkar lengan, boleh kosong"
              />
            </FormField>

            <View style={styles.spacer} />
            <Button label="Lihat hasil" variant="primary" onPress={submit} />
          </Sheet>
        </View>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: colors.measuring,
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
  // Lembar tanpa kuping, padding atas 20, jarak 16 (Figma "Kolom" di S-19).
  sheet: {
    paddingTop: spacing[20],
    gap: spacing[16],
  },
  kmsGroup: {
    gap: 6,
  },
  kmsRow: {
    flexDirection: 'row',
    gap: spacing[8],
  },
  // Setinggi baris huruf (Angka, 42), agar ikon tanya sejajar dengan N dan T.
  letterBox: {
    height: 42,
    justifyContent: 'center',
  },
  spacer: {
    flexGrow: 1,
    minHeight: 2,
  },
});
