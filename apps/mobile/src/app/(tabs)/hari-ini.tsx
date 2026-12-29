import { Image } from 'expo-image';

import {
  router,
  useLocalSearchParams,
} from 'expo-router';

import { StatusBar } from 'expo-status-bar';

import { useState } from 'react';

import {
  Pressable,
  ScrollView,
  StyleSheet,
  View,
  useWindowDimensions,
} from 'react-native';

import {
  useSafeAreaInsets,
} from 'react-native-safe-area-context';

import {
  ChildTabHeader,
} from '@/components/blocks/ChildTabHeader';

import {
  EmergencyBanner,
} from '@/components/blocks/EmergencyBanner';

import {
  MealSunPath,
} from '@/components/blocks/MealSunPath';

import {
  TodayMealCard,
} from '@/components/blocks/TodayMealCard';

import { Button } from '@/components/ui/Button';
import { Mascot } from '@/components/ui/Mascot';
import { Text } from '@/components/ui/Text';

import {
  getTodayState,
  todayMeals,
  type MealPeriod,
  type TodayState,
} from '@/data/todayMenu';

import {
  colors,
  radius,
  sizes,
  spacing,
} from '@/theme';

/**
 * S-18 Hari ini.
 *
 * FRONTEND PREVIEW ONLY.
 *
 * Kondisi menu menggunakan parameter preview.
 * Belum terhubung dengan SQLite, mesin klinis,
 * solver, atau sesi server.
 */

function TodayEmptyContent({
  state,
}: {
  state: TodayState;
}) {
  const { width } = useWindowDimensions();

  const circleSize = Math.min(244, width - 64);

  const locked = state === 'locked';
  const upcoming = state === 'upcoming';

  if (locked) {
    return (
      <View style={styles.emptyContent}>

        <Image
          source={require(
            '@/assets/ilustrasi/gambar/mangkuk-tertutup.svg'
          )}
          style={styles.lockedImage}
          contentFit="contain"
          accessible={false}
        />

        <View style={styles.emptyText}>

          <Text
            variant="heading1"
            style={styles.centerText}>
            Menu ditutup
          </Text>

          <Text
            variant="body"
            style={styles.centerText}>
            Periksakan anak dulu.
          </Text>

        </View>

      </View>
    );
  }

  return (
    <View style={styles.emptyContent}>

      <View
        style={[
          styles.mascotCircle,

          {
            width: circleSize,
            height: circleSize,
            borderRadius: circleSize / 2,

            backgroundColor: upcoming
              ? colors.todayUpcomingCircle
              : colors.todayEmptyCircle,
          },
        ]}>

        <Mascot
          pose={
            upcoming
              ? 'motherResting'
              : 'childRefusing'
          }
          size={circleSize * 0.88}
        />

      </View>

      <Text
        variant="heading1"
        style={styles.centerText}>

        {upcoming
          ? 'Menu mulai besok'
          : 'Belum ada menu'}

      </Text>

    </View>
  );
}

/**
 * Pita ungu mode contoh.
 * Keluar masih berupa navigasi preview,
 * bukan penghapusan data sesi.
 */
function DemoBanner({
  onExit,
}: {
  onExit: () => void;
}) {
  return (
    <View style={styles.demoBanner}>

      <Text
        variant="captionBold"
        color="textOnDark">
        Data contoh
      </Text>

      <Pressable
        accessibilityRole="button"
        onPress={onExit}
        style={styles.demoExit}>

        <Text
          variant="captionBold"
          color="textOnDark">
          Keluar
        </Text>

      </Pressable>

    </View>
  );
}

/**
 * Header alternatif ketika huruf diperbesar.
 */
function LargeTodayHeader({
  onSickness,
}: {
  onSickness: () => void;
}) {
  return (
    <View style={styles.largeHeader}>

      <Text
        variant="heading1"
        accessibilityRole="header">
        Hari ini
      </Text>

      <Pressable
        accessibilityRole="button"
        onPress={onSickness}
        style={styles.largeSicknessButton}>

        <Image
          source={require(
            '@/assets/ilustrasi/icon/termometer.svg'
          )}
          style={styles.sicknessIcon}
          tintColor={colors.emergency}
          contentFit="contain"
          accessible={false}
        />

        <Text variant="bodyBold">
          Anak sakit?
        </Text>

      </Pressable>

    </View>
  );
}

export default function TodayScreen() {
  const insets = useSafeAreaInsets();

  const { fontScale } = useWindowDimensions();

  const { preview } =
    useLocalSearchParams<{
      preview?: string;
    }>();

  const state = getTodayState(preview);

  const [selected, setSelected] =
    useState<MealPeriod>('morning');

  const [previousPreview, setPreviousPreview] = useState(preview);
  if (preview !== previousPreview) {
    setPreviousPreview(preview);
    setSelected('morning');
  }

  const locked = state === 'locked';

  const demo = state === 'demo';

  const active =
    state === 'active' || demo;

  const largeText =
    fontScale >= 1.5 ||
    preview === 'large';

  const currentMeal =
    todayMeals.find(
      (meal) => meal.id === selected,
    ) ?? todayMeals[0];

  function openEmergency() {
    router.push('/darurat');
  }

  function openSicknessCheck() {
    if (locked) {
      openEmergency();
      return;
    }

    router.push('/periksa/bahaya');
  }

  function startMenu() {
    // Pemeriksaan ulang izin menu dilakukan
    // saat integrasi mesin klinis.
    router.push('/periksa/bahaya');
  }

  function openMenu() {
    router.navigate('/menu');
  }

  function openSummary() {
    router.push('/ringkasan');
  }

  function openRecipe() {
    if (locked) return;

    router.push({
      pathname: '/menu/resep/[id]',
      params: {
        id: currentMeal.recipeId,
      },
    });
  }

  function openPickup() {
    if (locked) return;

    router.push({
      pathname: '/status',
      params: {
        preview: 'ready',
      },
    });
  }

  function exitDemo() {
    // Preview lokal saja.
    router.dismissAll();
    router.replace('/');
  }

  const showMenu = active || preview === 'large';

  return (
    <View
      style={[
        styles.screen,
        {
          paddingTop: insets.top,

          backgroundColor: locked
            ? colors.todayLockedBackground
            : colors.todayBackground,
        },
      ]}>

      <StatusBar style="dark" />

      <View style={styles.column}>

        {/* Peringatan MERAH */}
        {locked && (
          <EmergencyBanner
            onPress={openEmergency}
          />
        )}

        {/* Mode contoh */}
        {demo && (
          <DemoBanner onExit={exitDemo} />
        )}

        {/* Header */}
        {largeText ? (
          <LargeTodayHeader
            onSickness={openSicknessCheck}
          />
        ) : (
          <ChildTabHeader
            title="Hari ini"
            onSickness={openSicknessCheck}
          />
        )}

        <ScrollView
          style={styles.scroll}
          contentContainerStyle={[
            styles.scrollContent,

            !showMenu &&
              styles.emptyScrollContent,
          ]}
          showsVerticalScrollIndicator={false}
          bounces={false}>

          {showMenu ? (
            <>
              <MealSunPath
                meals={todayMeals}
                selected={selected}
                onSelect={setSelected}
                largeText={largeText}
              />

              <TodayMealCard
                meal={currentMeal}
                meals={todayMeals}
                onRecipe={openRecipe}
                onPickup={openPickup}
                onSelect={setSelected}
                largeText={largeText}
              />
            </>
          ) : (
            <TodayEmptyContent state={state} />
          )}

        </ScrollView>

        {/* Tombol kondisi kosong */}
        {!showMenu && (
          <View style={styles.footer}>

            {locked ? (
              <Button
                label="Tunjukkan ringkasan"
                onPress={openSummary}
              />
            ) : state === 'upcoming' ? (
              <Button
                label="Lihat menu"
                variant="secondary"
                onPress={openMenu}
              />
            ) : (
              <Button
                label="Susun menu"
                onPress={startMenu}
              />
            )}

          </View>
        )}

      </View>

    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    alignItems: 'center',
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
  },

  emptyScrollContent: {
    justifyContent: 'center',
  },

  emptyContent: {
    alignItems: 'center',
    justifyContent: 'center',

    paddingHorizontal: spacing[20],
    paddingVertical: spacing[24],

    gap: spacing[24],
  },

  mascotCircle: {
    alignItems: 'center',
    justifyContent: 'center',
  },

  lockedImage: {
    width: 200,
    height: 180,
  },

  emptyText: {
    alignItems: 'center',
    gap: spacing[8],
  },

  centerText: {
    textAlign: 'center',
  },

  footer: {
    backgroundColor: colors.sheet,

    paddingHorizontal: spacing[16],
    paddingVertical: spacing[12],
  },

  demoBanner: {
    minHeight: 48,

    backgroundColor:
      colors.todayDemoBackground,

    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',

    paddingHorizontal: spacing[16],
  },

  demoExit: {
    minHeight: 48,
    justifyContent: 'center',
    paddingHorizontal: spacing[4],
  },

  largeHeader: {
    paddingHorizontal: spacing[20],
    paddingVertical: spacing[8],
    gap: spacing[12],
  },

  largeSicknessButton: {
    minHeight: 64,

    flexDirection: 'row',
    alignItems: 'center',

    backgroundColor: colors.sheet,

    borderRadius: radius.button,

    paddingHorizontal: spacing[20],
    paddingVertical: spacing[8],

    gap: spacing[12],
  },

  sicknessIcon: {
    width: 28,
    height: 28,
  },
});