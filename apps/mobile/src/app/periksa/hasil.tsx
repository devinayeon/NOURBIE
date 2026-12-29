import { Image } from 'expo-image';
import { router, useLocalSearchParams } from 'expo-router';
import { ScrollView, StyleSheet, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { DateCard } from '@/components/blocks/DateCard';
import { DayStrip } from '@/components/blocks/DayStrip';
import { InfoChipRow } from '@/components/blocks/InfoChip';
import { ReasonCard } from '@/components/blocks/ReasonCard';
import { WeightGainArc } from '@/components/blocks/WeightGainArc';
import { BackButton } from '@/components/ui/BackButton';
import { Button } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { Mascot } from '@/components/ui/Mascot';
import { Sheet } from '@/components/ui/Sheet';
import { StatusShape } from '@/components/ui/StatusShape';
import { Text } from '@/components/ui/Text';
import {
  dummyResults,
  demoWeightLossResult,
  tierParams,
  type ResultAction,
  type ResultBody,
  type ResultTier,
} from '@/data/result';
import { addDays, monthNames, shortDayName, toCalendarDate, type CalendarDate } from '@/lib/date';
import { colors, sizes, spacing } from '@/theme';

/**
 * S-05 Hasil (Figma: NOURBIE UI > Draft > 2. Hasil; Kuning 107:2346, Oranye 107:2453,
 * Hijau 107:2543, Abu 107:2506, Di luar usia 107:2583).
 * Belum ada mesin klinis: hasilnya data dummy Kuning, sesuai isian dummy S-04 dan S-19.
 * Varian lain bisa dilihat lewat `/periksa/hasil?tingkat=oranye|hijau|abu|luar`.
 */

/** Latar layar mengikuti warna tingkat (`colors.status`). */
const tierBackgrounds: Record<ResultTier, string> = {
  yellow: colors.status.yellow,
  orange: colors.status.orange,
  green: colors.status.green,
  gray: colors.status.gray,
  outOfAge: colors.status.outOfRange,
};

export default function ResultScreen() {
  const insets = useSafeAreaInsets();
  const { tingkat, demo } =
    useLocalSearchParams<{
      tingkat?: string;
      demo?: string;
    }>();

  const result =
    demo === 'B'
      ? demoWeightLossResult
      : dummyResults[
          tierParams[tingkat ?? ''] ?? 'yellow'
        ];
  const today = toCalendarDate(new Date());

  function goBack() {
    if (router.canGoBack()) router.back();
    else router.replace('/');
  }

  function open(action: ResultAction) {
    if (
      action.href === '/rujukan/setujui'
    ) {
      router.push({
        pathname: '/rujukan/setujui',

        params: {
          variant:
            result.tier === 'orange'
              ? 'urgent'
              : 'regular',

          menu:
            result.tier === 'orange'
              ? 'held'
              : 'open',
        },
      });

      return;
    }

    if (
      action.href === '/periksa/anak'
    ) {
      router.navigate(
        action.href,
      );

      return;
    }

    router.push(action.href);
  }

  return (
    <View style={[styles.screen, { backgroundColor: tierBackgrounds[result.tier] }]}>
      <ScrollView
        contentContainerStyle={[styles.scrollContent, { paddingTop: insets.top }]}
        bounces={false}>
        <View style={styles.column}>
          <View style={styles.header}>
            <BackButton onPress={goBack} />
            <StatusShape tier={result.tier} accessibilityLabel={result.tierLabel} />
          </View>

          <View style={styles.body}>
            <Text variant="heading1" accessibilityRole="header">
              {result.title}
            </Text>
            <ResultBodyView body={result.body} today={today} />
          </View>

          <Sheet withEars style={[styles.sheet, { paddingBottom: Math.max(insets.bottom, spacing[20]) }]}>
            {result.actions.map((action) => (
              <Button key={action.label} label={action.label} variant={action.variant} onPress={() => open(action)} />
            ))}
          </Sheet>
        </View>
      </ScrollView>
    </View>
  );
}

/** Isi di bawah judul, berbeda per tingkat. */
function ResultBodyView({ body, today }: { body: ResultBody; today: CalendarDate }) {
  switch (body.kind) {
    case 'weightGain':
      return (
        <>
          <WeightGainArc value={body.value} caption={body.caption} targetLabel={body.targetLabel} />
          <DayStrip from={today} />
          <InfoChipRow labels={body.chips} />
        </>
      );
    case 'visitDays': {
      const tomorrow = addDays(today, 1);
      return (
        <>
          <View style={styles.dayCards}>
            <DateCard variant="day" header="Hari ini" day={today.day} footer={shortDayName(today)} />
            <DateCard variant="day" header="Besok" day={tomorrow.day} footer={shortDayName(tomorrow)} />
          </View>
          <ReasonCard items={body.reasons} />
        </>
      );
    }
    case 'growthWatch':
      return (
        <>
          <View style={styles.growthStage} importantForAccessibility="no-hide-descendants" accessibilityElementsHidden>
            <Image source={require('@/assets/ilustrasi/hasil/panggung.svg')} style={styles.growthBackdrop} contentFit="contain" />
            <Mascot pose="growthWatch" size={250} style={styles.growthMascot} />
          </View>
          <InfoChipRow labels={body.chips} />
          <View style={styles.note}>
            <Icon name="calendar" size={24} />
            <Text variant="bodyBold" style={styles.noteText}>
              {body.note}
            </Text>
          </View>
        </>
      );
    case 'reweigh':
      return (
        <>
          <Text variant="heading3">{body.subtitle}</Text>
          <View style={styles.centered}>
            <DateCard variant="calendar" header={monthNames[body.nextDate.month]} day={body.nextDate.day} />
          </View>
          <InfoChipRow labels={body.chips} />
        </>
      );
    case 'outOfAge':
      return (
        <>
          <Text variant="heading3">{body.subtitle}</Text>
          <View style={styles.ageRibbon} accessible accessibilityLabel="Usia anak 4 bulan, di luar rentang 6 sampai 23 bulan">
            <Image source={require('@/assets/ilustrasi/hasil/pita-usia.svg')} style={styles.ageRibbonImage} contentFit="contain" />
            <Text variant="captionBold" style={[styles.ageLabel, { left: 32, top: 122 }]}>
              4 bulan
            </Text>
            <Text variant="captionBold" style={[styles.ageLabel, { left: 80, top: 92 }]}>
              6
            </Text>
            <Text variant="captionBold" style={[styles.ageLabel, { left: 303, top: 92 }]}>
              23
            </Text>
          </View>
        </>
      );
  }
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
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
    justifyContent: 'space-between',
    minHeight: 64,
    paddingHorizontal: spacing[16],
    paddingVertical: spacing[8],
  },
  // Kolom isi: padding 4 / 20 / 44, jarak 20; mengisi sisa tinggi agar lembar menempel di bawah.
  body: {
    flexGrow: 1,
    gap: spacing[20],
    paddingTop: spacing[4],
    paddingHorizontal: spacing[20],
    paddingBottom: 44,
  },
  // Isi lembar: padding atas 28, jarak 8 (Figma "Isi lembar" di S-05).
  sheet: {
    gap: spacing[8],
  },
  dayCards: {
    flexDirection: 'row',
    gap: spacing[12],
  },
  growthStage: {
    alignSelf: 'center',
    width: 320,
    height: 216,
  },
  growthBackdrop: {
    position: 'absolute',
    left: 12,
    top: 0,
    width: 296,
    height: 216,
  },
  growthMascot: {
    position: 'absolute',
    left: 36,
    top: 0,
  },
  note: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[12],
  },
  noteText: {
    flex: 1,
  },
  centered: {
    alignItems: 'center',
  },
  ageRibbon: {
    alignSelf: 'center',
    width: 320,
    height: 150,
  },
  ageRibbonImage: {
    width: 320,
    height: 130,
  },
  ageLabel: {
    position: 'absolute',
  },
});
