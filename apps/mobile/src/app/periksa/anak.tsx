import { router } from 'expo-router';
import { useState } from 'react';
import { ScrollView, StyleSheet, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { BirthDateField, type BirthDateValue } from '@/components/blocks/BirthDateField';
import { ChildCard } from '@/components/blocks/ChildCard';
import { ChoiceTile } from '@/components/blocks/ChoiceTile';
import { FormField } from '@/components/blocks/FormField';
import { NumberStepper } from '@/components/blocks/NumberStepper';
import { RadioRow } from '@/components/blocks/RadioRow';
import { TERM_WEEK_START, WeekBeads } from '@/components/blocks/WeekBeads';
import { BackButton } from '@/components/ui/BackButton';
import { Button } from '@/components/ui/Button';
import { ChildAvatar, type ChildSex } from '@/components/ui/ChildAvatar';
import { Sheet } from '@/components/ui/Sheet';
import { Text } from '@/components/ui/Text';
import { TextField } from '@/components/ui/TextField';
import {
  dummyChildForm,
  pretermWeekRange,
  sexOptions,
  termOptions,
  type TermAnswer,
} from '@/data/child-data';
import {
  compareDates,
  formatAge,
  isValidCalendarDate,
  toCalendarDate,
  type CalendarDate,
} from '@/lib/date';
import { colors, sizes, spacing } from '@/theme';

/**
 * S-03 Data anak (Figma: NOURBIE UI > Draft > 1. Mulai dan isi data).
 * Halaman 1 "Data anak" (node 107:3490), halaman 2 "Lahir cukup bulan?" (node 107:3594).
 * Isian disimpan di state layar ini; belum ada penyimpanan atau API.
 */

type Errors = { name?: string; birthDate?: string; term?: string };

function parseBirthDate(value: BirthDateValue): CalendarDate {
  return { day: Number(value.day), month: value.month, year: Number(value.year) };
}

/** Validasi halaman 1. Kosong berarti semua isian benar. */
function validateChild(name: string, birthDate: BirthDateValue, today: CalendarDate): Errors {
  const errors: Errors = {};
  if (name.trim() === '') errors.name = 'Isi nama panggilan.';

  const date = parseBirthDate(birthDate);
  if (birthDate.day === '' || birthDate.year.length !== 4 || !isValidCalendarDate(date)) {
    errors.birthDate = 'Tanggal lahir belum benar.';
  } else if (compareDates(date, today) > 0) {
    errors.birthDate = 'Tanggal lahir tidak boleh sesudah hari ini.';
  }
  return errors;
}

export default function ChildDataScreen() {
  const insets = useSafeAreaInsets();
  const today = toCalendarDate(new Date());

  const [page, setPage] = useState<1 | 2>(1);
  const [name, setName] = useState(dummyChildForm.name);
  const [sex, setSex] = useState<ChildSex>(dummyChildForm.sex);
  const [birthDate, setBirthDate] = useState<BirthDateValue>(dummyChildForm.birthDate);
  const [term, setTerm] = useState<TermAnswer | null>(null);
  const [week, setWeek] = useState(pretermWeekRange.initial);
  // Galat baru tampil setelah "Lanjut" ditekan, lalu diperbarui setiap isian berubah.
  const [submitted, setSubmitted] = useState<{ 1: boolean; 2: boolean }>({ 1: false, 2: false });

  const childErrors = validateChild(name, birthDate, today);
  const termError = term === null ? 'Pilih salah satu.' : undefined;
  const errors: Errors = {
    ...(submitted[1] ? childErrors : {}),
    ...(submitted[2] && termError ? { term: termError } : {}),
  };

  const parsedBirth = parseBirthDate(birthDate);
  const ageLabel = childErrors.birthDate ? 'Umur belum terhitung' : formatAge(parsedBirth, today);

  function goBack() {
    if (page === 2) setPage(1);
    else if (router.canGoBack()) router.back();
    else router.replace('/');
  }

  function submitChild() {
    setSubmitted((s) => ({ ...s, 1: true }));
    if (Object.keys(childErrors).length === 0) setPage(2);
  }

  function submitTerm() {
    setSubmitted((s) => ({ ...s, 2: true }));
    // Alur pertama: S-03 → S-20 Sakit lain.
    if (!termError) router.push('/periksa/sakit');
  }

  return (
    <View style={styles.screen}>
      <ScrollView
        contentContainerStyle={[styles.scrollContent, { paddingTop: insets.top }]}
        keyboardShouldPersistTaps="handled"
        bounces={false}>
        <View style={styles.column}>
          <View style={styles.header}>
            <BackButton onPress={goBack} />
            {page === 1 && (
              <Text variant="heading1" accessibilityRole="header">
                Data anak
              </Text>
            )}
          </View>

          {page === 1 ? (
            <>
              <View style={styles.cardWrap}>
                <ChildCard name={name.trim() || 'Anak'} ageLabel={ageLabel} sex={sex} />
              </View>

              <Sheet
                withEars
                grow
                style={[styles.sheet, styles.sheetChild, { paddingBottom: Math.max(insets.bottom, spacing[20]) }]}>
                <FormField label="Nama panggilan" error={errors.name}>
                  <TextField
                    value={name}
                    onChangeText={setName}
                    maxLength={20}
                    autoCapitalize="words"
                    autoCorrect={false}
                    returnKeyType="done"
                    invalid={!!errors.name}
                    accessibilityLabel="Nama panggilan"
                  />
                </FormField>

                <FormField label="Kelamin">
                  <View style={styles.tiles} accessibilityRole="radiogroup">
                    {sexOptions.map((option) => (
                      <ChoiceTile
                        key={option.value}
                        label={option.label}
                        art={<ChildAvatar sex={option.value} />}
                        selected={sex === option.value}
                        onPress={() => setSex(option.value)}
                      />
                    ))}
                  </View>
                </FormField>

                <FormField label="Tanggal lahir" error={errors.birthDate}>
                  <BirthDateField value={birthDate} onChange={setBirthDate} invalid={!!errors.birthDate} />
                </FormField>

                <View style={styles.spacer} />
                <Button label="Lanjut" variant="primary" onPress={submitChild} />
              </Sheet>
            </>
          ) : (
            <>
              <View style={styles.termIntro}>
                <Text variant="heading1" accessibilityRole="header">
                  Lahir cukup bulan?
                </Text>
                {/* Manik penuh sampai minggu lahir bila "Tidak"; selain itu sampai sebelum minggu 37. */}
                <WeekBeads filledWeeks={term === 'no' ? week : TERM_WEEK_START - 1} />
              </View>

              <Sheet
                withEars
                grow
                style={[styles.sheet, { paddingBottom: Math.max(insets.bottom, spacing[20]) }]}>
                <View style={styles.options} accessibilityRole="radiogroup">
                  {termOptions.map((option) => (
                    <View key={option.value} style={styles.options}>
                      <RadioRow
                        label={option.label}
                        selected={term === option.value}
                        onPress={() => setTerm(option.value)}
                      />
                      {option.value === 'no' && term === 'no' && (
                        <View style={styles.weekRow}>
                          <Text variant="bodyBold" style={styles.weekLabel}>
                            Lahir minggu ke berapa?
                          </Text>
                          <NumberStepper
                            value={week}
                            min={pretermWeekRange.min}
                            max={pretermWeekRange.max}
                            onChange={setWeek}
                            unit="minggu"
                          />
                        </View>
                      )}
                    </View>
                  ))}
                </View>
                {errors.term ? (
                  <Text variant="captionBold" color="emergencyText" accessibilityLiveRegion="polite">
                    {errors.term}
                  </Text>
                ) : null}

                <View style={styles.spacer} />
                <Button label="Lanjut" variant="primary" onPress={submitTerm} />
              </Sheet>
            </>
          )}
        </View>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: colors.tabChild,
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
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[12],
    minHeight: 64,
    paddingHorizontal: spacing[16],
    paddingVertical: spacing[8],
  },
  cardWrap: {
    paddingTop: spacing[8],
    paddingBottom: 36,
    paddingHorizontal: spacing[24],
  },
  termIntro: {
    paddingTop: spacing[4],
    paddingBottom: 28,
    paddingHorizontal: spacing[20],
    gap: spacing[20],
  },
  sheet: {
    gap: spacing[12],
  },
  sheetChild: {
    gap: spacing[16],
  },
  tiles: {
    flexDirection: 'row',
    gap: spacing[8],
  },
  options: {
    gap: spacing[12],
  },
  weekRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[12],
    paddingLeft: spacing[16],
    paddingVertical: spacing[4],
  },
  weekLabel: {
    flex: 1,
  },
  // Ruang lentur di atas tombol agar tombol berada di dasar lembar.
  spacer: {
    flexGrow: 1,
    minHeight: 2,
  },
});
