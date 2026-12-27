import {
  router,
} from 'expo-router';

import { StatusBar } from 'expo-status-bar';

import {
  ScrollView,
  StyleSheet,
  View,
  Alert,
} from 'react-native';

import {
  useSafeAreaInsets,
} from 'react-native-safe-area-context';

import {
  ScreenHeader,
} from '@/components/blocks/ScreenHeader';

import {
  DemoScenarioCard,
} from '@/components/blocks/DemoScenarioCard';

import {
  colors,
  sizes,
  spacing,
} from '@/theme';

type DemoScenario = 'A' | 'B' | 'C';

/**
 * S-22 Pilih contoh.
 *
 * FRONTEND PREVIEW ONLY.
 *
 * Skenario berdasarkan dokumentasi
 * plan-dev/15-rencana-bangun.md.
 *
 * Belum membuat sesi demo,
 * menyimpan data anak ke SQLite,
 * atau menjalankan mesin klinis.
 */

export default function DemoScreen() {
  const insets = useSafeAreaInsets();

  function goBack() {
    if (router.canGoBack()) {
      router.back();
      return;
    }

    router.replace('/');
  }

  function selectScenario(
    scenario: DemoScenario,
  ) {
    switch (scenario) {
      case 'A':
        router.push({
          pathname: '/periksa/hasil',
          params: {
            tingkat: 'kuning',
            demo: 'A',
          },
        });
        break;

      case 'B':
        router.push({
            pathname: '/periksa/hasil',
            params: {
            demo: 'B',
            },
        });
        break;

      case 'C':
        router.push({
          pathname: '/darurat',
          params: {
            demo: 'C',
          },
        });
        break;
    }
  }

  return (
    <View
      style={[
        styles.screen,
        {
          paddingTop: insets.top,
        },
      ]}>

      <StatusBar style="dark" />

      <View style={styles.column}>

        <ScreenHeader
          title="Pilih contoh"
          onBack={goBack}
        />

        <ScrollView
          style={styles.scroll}
          contentContainerStyle={[
            styles.scrollContent,
            {
              paddingBottom: Math.max(
                insets.bottom,
                spacing[24],
              ),
            },
          ]}
          showsVerticalScrollIndicator={false}
          bounces={false}>

          {/* Skenario A */}
          <DemoScenarioCard
            title="Berat naik sedikit"
            description="7,60 jadi 7,68 kg"
            background="demoWeightGain"
            circleBackground="demoWeightGainCircle"
            mascot="childCheerful"
            onPress={() =>
              selectScenario('A')
            }
          />

          {/* Skenario B */}
          <DemoScenarioCard
            title="Berat turun"
            description="7,60 jadi 7,50 kg"
            background="demoWeightLoss"
            circleBackground="demoWeightLossCircle"
            mascot="childSorry"
            onPress={() =>
              selectScenario('B')
            }
          />

          {/* Skenario C */}
          <DemoScenarioCard
            title="Kaki bengkak"
            description="Dua kaki bengkak"
            background="demoSwollenFeet"
            circleBackground="demoSwollenFeetCircle"
            image={require(
              '@/assets/ilustrasi/gambar/kaki-bengkak.svg'
            )}
            onPress={() =>
              selectScenario('C')
            }
          />

        </ScrollView>

      </View>

    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,

    alignItems: 'center',

    backgroundColor:
      colors.demoBackground,
  },

  column: {
    flex: 1,

    width: '100%',
    maxWidth: sizes.maxContentWidth,
  },

  scroll: {
    flex: 1,
  },

  scrollContent: {
    flexGrow: 1,

    paddingHorizontal: spacing[16],
    paddingTop: spacing[12],

    gap: spacing[12],
  },
});