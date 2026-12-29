import { router } from 'expo-router';
import { useState } from 'react';
import { ScrollView, StyleSheet, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { CheckRow } from '@/components/blocks/CheckRow';
import { ErrorMessage } from '@/components/blocks/ErrorMessage';
import { BackButton } from '@/components/ui/BackButton';
import { Button } from '@/components/ui/Button';
import { Mascot } from '@/components/ui/Mascot';
import { Sheet } from '@/components/ui/Sheet';
import { Text } from '@/components/ui/Text';
import { NO_SICKNESS_LABEL, sicknessOptions, type SicknessId } from '@/data/sickness';
import { colors, sizes, spacing } from '@/theme';

/**
 * S-20 Anak sedang sakit (Figma: NOURBIE UI > Draft > 1. Mulai dan isi data, node 107:3688).
 * Boleh lebih dari satu; "Tidak ada" mengosongkan pilihan lain. Jawaban disimpan di state
 * layar ini, jadi tetap ada saat kembali dari S-04. Belum ada penilaian klinis.
 */

/** Pilihan kosong, beberapa sakit, atau "Tidak ada". */
type Answer = { kind: 'none' } | { kind: 'some'; ids: SicknessId[] };

export default function SicknessScreen() {
  const insets = useSafeAreaInsets();
  const [answer, setAnswer] = useState<Answer>({ kind: 'some', ids: [] });
  const [submitted, setSubmitted] = useState(false);

  const hasAnswer = answer.kind === 'none' || answer.ids.length > 0;

  function toggle(id: SicknessId) {
    setAnswer((current) => {
      const ids = current.kind === 'some' ? current.ids : [];
      return { kind: 'some', ids: ids.includes(id) ? ids.filter((x) => x !== id) : [...ids, id] };
    });
  }

  function toggleNone() {
    setAnswer((current) => (current.kind === 'none' ? { kind: 'some', ids: [] } : { kind: 'none' }));
  }

  function goBack() {
    if (router.canGoBack()) router.back();
    else router.replace('/');
  }

  function submit() {
    setSubmitted(true);
    // Tombol tidak mati: tanpa jawaban, pesannya tampil di atas tombol.
    if (!hasAnswer) return;
    // Alur pertama: S-20 → S-04 Berat, apa pun jawabannya.
    router.push('/periksa/berat');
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
          </View>

          {/* Panggung 148 dp: judul di kiri, maskot Sakit menempel ke kanan dan mencuat 34 dp ke atas. */}
          <View style={styles.stage}>
            <Mascot pose="sick" size={216} style={styles.mascot} />
            <Text variant="heading1" accessibilityRole="header" style={styles.title}>
              Anak sedang sakit?
            </Text>
          </View>

          <Sheet withEars grow style={[styles.sheet, { paddingBottom: Math.max(insets.bottom, spacing[20]) }]}>
            {sicknessOptions.map((option) => (
              <CheckRow
                key={option.id}
                label={option.label}
                icon={option.icon}
                checked={answer.kind === 'some' && answer.ids.includes(option.id)}
                onPress={() => toggle(option.id)}
              />
            ))}
            <CheckRow label={NO_SICKNESS_LABEL} checked={answer.kind === 'none'} onPress={toggleNone} />

            <View style={styles.spacer} />
            {submitted && !hasAnswer && <ErrorMessage text="Centang yang sesuai, atau pilih Tidak ada." />}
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
    backgroundColor: colors.sicknessCheck,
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
    minHeight: 64,
    paddingHorizontal: spacing[16],
    paddingVertical: spacing[8],
    justifyContent: 'center',
  },
  stage: {
    minHeight: 148,
  },
  title: {
    marginLeft: spacing[20],
    marginTop: spacing[24],
    width: 160,
  },
  mascot: {
    position: 'absolute',
    right: 0,
    top: -34,
  },
  // Isi lembar: padding 28 × 16, jarak 8 (Figma "Isi lembar" di S-20).
  sheet: {
    paddingHorizontal: spacing[16],
    gap: spacing[8],
  },
  spacer: {
    flexGrow: 1,
    minHeight: spacing[16],
  },
});
