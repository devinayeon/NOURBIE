import { router } from 'expo-router';
import { useState } from 'react';
import { ScrollView, StyleSheet, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { FoodTileGrid } from '@/components/blocks/FoodTileGrid';
import { NoticeRow } from '@/components/blocks/NoticeRow';
import { ScreenHeader } from '@/components/blocks/ScreenHeader';
import { SegmentedChoice } from '@/components/blocks/SegmentedChoice';
import { Button } from '@/components/ui/Button';
import { Text } from '@/components/ui/Text';
import { allergenTiles, breastfeedingOptions, reactionNotes, type AllergenId, type Breastfeeding } from '@/data/food';
import { colors, sizes, spacing } from '@/theme';

/**
 * S-07 Makanan anak (Figma: NOURBIE UI > Draft > 4. Susun menu; langkah 1 107:2895,
 * langkah 2 "Pemicu reaksi" 107:2962, galat "Belum dijawab" 116:7031).
 * Langkah 2 wajib dijawab sebelum menu disusun (US-07). Jawaban disimpan di state layar;
 * mesin menu belum ada.
 */

/** Pilihan kosong, beberapa bahan, atau ubin "Belum satu pun" / "Tidak ada". */
type TileAnswer = { kind: 'none' } | { kind: 'some'; ids: AllergenId[] };

const EMPTY: TileAnswer = { kind: 'some', ids: [] };

function toggleId(current: TileAnswer, id: AllergenId): TileAnswer {
  const ids = current.kind === 'some' ? current.ids : [];
  return { kind: 'some', ids: ids.includes(id) ? ids.filter((x) => x !== id) : [...ids, id] };
}

function toggleNone(current: TileAnswer): TileAnswer {
  return current.kind === 'none' ? EMPTY : { kind: 'none' };
}

export default function ChildFoodScreen() {
  const insets = useSafeAreaInsets();
  const [step, setStep] = useState<0 | 1>(0);
  const [breastfeeding, setBreastfeeding] = useState<Breastfeeding | null>(null);
  const [tried, setTried] = useState<TileAnswer>(EMPTY);
  const [reactions, setReactions] = useState<TileAnswer>(EMPTY);
  const [submitted, setSubmitted] = useState(false);

  const reactionIds = reactions.kind === 'some' ? reactions.ids : [];
  const allergyAnswered = reactions.kind === 'none' || reactionIds.length > 0;
  const notes = allergenTiles.flatMap((tile) => {
    const note = reactionIds.includes(tile.id) ? reactionNotes[tile.id] : undefined;
    return note ? [note] : [];
  });

  function goBack() {
    if (step === 1) setStep(0);
    else if (router.canGoBack()) router.back();
    else router.replace('/');
  }

  function next() {
    if (step === 0) {
      setStep(1);
      return;
    }
    setSubmitted(true);
    // Tombol tidak mati: tanpa jawaban alergi, pesannya tampil di bawah ubin.
    if (!allergyAnswered) return;
    router.push('/susun/uang');
  }

  return (
    <View
      style={[
        styles.screen,
        { paddingTop: insets.top, backgroundColor: step === 0 ? colors.foodBackground : colors.allergyBackground },
      ]}>
      <View style={styles.column}>
        <ScreenHeader title="Makanan anak" titleVariant={step === 0 ? 'heading1' : 'captionBold'} onBack={goBack} />
      </View>

      <ScrollView style={styles.scroll} contentContainerStyle={styles.scrollContent} bounces={false}>
        {step === 0 ? (
          <View style={[styles.column, styles.stepOne]}>
            <Text variant="heading3">Masih minum ASI?</Text>
            <SegmentedChoice
              options={breastfeedingOptions}
              value={breastfeeding}
              onChange={setBreastfeeding}
              accessibilityLabel="Masih minum ASI?"
            />
            <Text variant="heading3" style={styles.secondQuestion}>
              Sudah pernah makan apa?
            </Text>
            <FoodTileGrid
              items={allergenTiles}
              selected={tried.kind === 'some' ? tried.ids : []}
              onToggle={(id) => setTried((current) => toggleId(current, id as AllergenId))}
              mark="tried"
              noneLabel="Belum satu pun"
              noneChecked={tried.kind === 'none'}
              onToggleNone={() => setTried(toggleNone)}
              accessibilityLabel="Sudah pernah makan apa?"
            />
          </View>
        ) : (
          <View style={[styles.column, styles.stepTwo]}>
            <Text variant="heading2" accessibilityRole="header">
              Makanan apa yang pernah membuat anak gatal, bengkak, muntah, atau sesak?
            </Text>
            <FoodTileGrid
              items={allergenTiles}
              selected={reactionIds}
              onToggle={(id) => setReactions((current) => toggleId(current, id as AllergenId))}
              mark="reaction"
              noneLabel="Tidak ada"
              noneChecked={reactions.kind === 'none'}
              onToggleNone={() => setReactions(toggleNone)}
              accessibilityLabel="Makanan yang pernah membuat anak gatal, bengkak, muntah, atau sesak"
            />
            {notes.map((note) => (
              <NoticeRow key={note} icon="crossEmergency" text={note} />
            ))}
            {submitted && !allergyAnswered ? (
              <NoticeRow icon="warning" tone="error" text="Jawab dulu pertanyaan alergi." />
            ) : null}
          </View>
        )}
      </ScrollView>

      <View style={[styles.column, styles.actions, { paddingBottom: Math.max(insets.bottom, spacing[20]) }]}>
        <Button label="Lanjut" onPress={next} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
  },
  column: {
    alignSelf: 'center',
    width: '100%',
    maxWidth: sizes.maxContentWidth,
  },
  scroll: {
    flex: 1,
  },
  scrollContent: {
    flexGrow: 1,
  },
  // Langkah 1: padding 8/20, jarak 8; pertanyaan kedua berjarak 16 di atasnya.
  stepOne: {
    gap: spacing[8],
    paddingTop: spacing[8],
    paddingHorizontal: spacing[20],
    paddingBottom: spacing[16],
  },
  secondQuestion: {
    paddingTop: spacing[16],
  },
  // Langkah 2: padding 4/20, jarak 16.
  stepTwo: {
    gap: spacing[16],
    paddingTop: spacing[4],
    paddingHorizontal: spacing[20],
    paddingBottom: spacing[16],
  },
  actions: {
    gap: spacing[8],
    paddingTop: spacing[12],
    paddingHorizontal: spacing[20],
  },
});
