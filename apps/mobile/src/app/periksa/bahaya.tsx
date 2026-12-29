import { Image } from 'expo-image';
import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { ScrollView, StyleSheet, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { AnswerCard } from '@/components/blocks/AnswerCard';
import { AnswerRow } from '@/components/blocks/AnswerRow';
import { StepProgress } from '@/components/blocks/StepProgress';
import { BackButton } from '@/components/ui/BackButton';
import { IconChip } from '@/components/ui/IconChip';
import { Text } from '@/components/ui/Text';
import {
  dangerQuestions,
  dummyChild,
  type CardOption,
  type DangerAnswer,
  type FootArt,
} from '@/data/danger-signs';
import { colors, sizes, spacing } from '@/theme';

/**
 * S-02 Tanda bahaya (Figma: NOURBIE UI > Draft > 1. Mulai dan isi data,
 * node 107:3315 untuk pertanyaan 1 dan 107:3364 untuk pertanyaan 6).
 * Satu pertanyaan per halaman. Begitu ada tanda bahaya, S-06 dibuka dan sisa
 * pertanyaan tidak ditanyakan.
 */

const footSources: Record<FootArt, number> = {
  swollen: require('@/assets/ilustrasi/gambar/kaki-bengkak.svg'),
  normal: require('@/assets/ilustrasi/gambar/kaki.svg'),
};

const FOOT = { width: 70, height: 88 };
const CUP = { width: 230, height: 190 };

export default function DangerSignsScreen() {
  const insets = useSafeAreaInsets();
  const [step, setStep] = useState(0);
  // Pilihan sementara per pertanyaan (kunci: id pertanyaan, nilai: label opsi yang dipilih).
  // Layar ini tetap terpasang di tumpukan saat S-03 atau S-06 dibuka, jadi pilihan
  // masih ada ketika pengguna kembali.
  const [selections, setSelections] = useState<Record<string, string>>({});

  // S-06 "Perbaiki jawaban" kembali ke sini dengan `ulang` baru: penapisan dimulai
  // lagi dari pertanyaan 1 (plan-dev/05-user-flow.md, "Tombol Kembali").
  const { ulang } = useLocalSearchParams<{ ulang?: string }>();
  const [restartKey, setRestartKey] = useState(ulang);
  if (ulang !== restartKey) {
    setRestartKey(ulang);
    setStep(0);
    setSelections({});
  }

  const question = dangerQuestions[step];
  const total = dangerQuestions.length;
  const selectedLabel = selections[question.id];

  function goBack() {
    if (step > 0) {
      setStep(step - 1);
    } else if (router.canGoBack()) {
      router.back();
    } else {
      router.replace('/');
    }
  }

  function answer(label: string, value: DangerAnswer) {
    // Alur S-02 di plan-dev/05-user-flow.md:
    // - ada tanda atau "Tidak yakin" → S-06; sisa pertanyaan tidak ditanyakan, jadi
    //   pilihan sesudah pertanyaan ini dibuang ("belum ditanya");
    // - selain itu (termasuk "Satu kaki") → pertanyaan berikutnya, lalu S-03 Data anak.
    if (value === 'sign' || value === 'unsure') {
      setSelections((prev) => {
        const kept: Record<string, string> = {};
        for (const q of dangerQuestions.slice(0, step)) {
          if (prev[q.id] !== undefined) kept[q.id] = prev[q.id];
        }
        return { ...kept, [question.id]: label };
      });
      router.push('/darurat');
      return;
    }

    setSelections((prev) => ({ ...prev, [question.id]: label }));
    if (step < total - 1) {
      setStep(step + 1);
    } else {
      router.push('/periksa/anak');
    }
  }

  return (
    <View style={styles.screen}>
      <ScrollView
        contentContainerStyle={[
          styles.scrollContent,
          { paddingTop: insets.top, paddingBottom: Math.max(insets.bottom, spacing[20]) },
        ]}
        bounces={false}>
        <View style={styles.column}>
          <View style={styles.header}>
            <BackButton onPress={goBack} />
            <View style={styles.headerText}>
              <View style={styles.headerRow}>
                <Text variant="captionBold" accessibilityRole="header">
                  Periksa {dummyChild.callName}
                </Text>
                <Text variant="captionBold">
                  {step + 1} dari {total}
                </Text>
              </View>
              <StepProgress current={step + 1} total={total} />
            </View>
          </View>

          {question.layout === 'list' ? (
            <>
              {question.illustration === 'cup' && (
                <View style={styles.illustration}>
                  <Image
                    source={require('@/assets/ilustrasi/gambar/gelas.svg')}
                    style={CUP}
                    contentFit="contain"
                    accessible={false}
                  />
                </View>
              )}
              <View style={[styles.content, styles.listContent]}>
                <Text variant="heading1" accessibilityRole="header" style={styles.listTitle}>
                  {question.title}
                </Text>
                {question.options.map((option) => (
                  <AnswerRow
                    key={option.label}
                    label={option.label}
                    icon={option.icon}
                    background={option.background}
                    selected={selectedLabel === option.label}
                    onPress={() => answer(option.label, option.answer)}
                  />
                ))}
              </View>
            </>
          ) : (
            <View style={[styles.content, styles.gridContent]}>
              <Text variant="display" accessibilityRole="header">
                {question.title}
              </Text>
              <View style={styles.grid}>
                {pairs(question.options).map((row) => (
                  <View key={row[0].label} style={styles.gridRow}>
                    {row.map((option) => (
                      <AnswerCard
                        key={option.label}
                        label={option.label}
                        art={<CardArt option={option} />}
                        selected={selectedLabel === option.label}
                        onPress={() => answer(option.label, option.answer)}
                      />
                    ))}
                  </View>
                ))}
              </View>
            </View>
          )}
        </View>
      </ScrollView>
    </View>
  );
}

/** Gambar kartu: sepasang kaki, atau chip "?" besar untuk "Tidak yakin". */
function CardArt({ option }: { option: CardOption }) {
  if (!option.feet) return <IconChip icon="question" background="chipButter" size="large" />;
  return option.feet.map((foot, i) => (
    <Image key={i} source={footSources[foot]} style={FOOT} contentFit="contain" accessible={false} />
  ));
}

function pairs<T>(items: T[]): T[][] {
  const rows: T[][] = [];
  for (let i = 0; i < items.length; i += 2) rows.push(items.slice(i, i + 2));
  return rows;
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: colors.dangerCheck,
  },
  scrollContent: {
    flexGrow: 1,
    alignItems: 'center',
  },
  column: {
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
  headerText: {
    flex: 1,
    gap: 6,
  },
  headerRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  // Area gambar 236 dp, ilustrasi rata bawah di tengah.
  illustration: {
    height: 236,
    alignItems: 'center',
    justifyContent: 'flex-end',
  },
  content: {
    paddingHorizontal: spacing[20],
  },
  listContent: {
    paddingTop: spacing[20],
    gap: spacing[12],
  },
  listTitle: {
    paddingBottom: spacing[8],
  },
  gridContent: {
    paddingTop: spacing[24],
    gap: spacing[20],
  },
  grid: {
    gap: spacing[12],
  },
  gridRow: {
    flexDirection: 'row',
    gap: spacing[12],
  },
});
