import { Image } from 'expo-image';
import {
  router,
  useLocalSearchParams,
} from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { useEffect, useState } from 'react';

import {
  Pressable,
  ScrollView,
  StyleSheet,
  View,
} from 'react-native';

import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { MenuDayCard } from '@/components/blocks/MenuDayCard';
import { NutritionSummary } from '@/components/blocks/NutritionSummary';

import { Button } from '@/components/ui/Button';
import { Sheet } from '@/components/ui/Sheet';
import { Text } from '@/components/ui/Text';

import {
  averageDailyCost,
  fallbackMenu,
  nutritionDescription,
  nutritionResults,
  weeklyBudget,
  weeklyMenu,
} from '@/data/weeklyMenu';

import { formatRupiah } from '@/lib/money';

import {
  colors,
  radius,
  sizes,
  spacing,
} from '@/theme';

type WeeklyMenuState =
  | 'ready'
  | 'loading'
  | 'locked'
  | 'incomplete'
  | 'offline'
  | 'empty';

function getPreviewState(
  preview: string | undefined,
): WeeklyMenuState {
  switch (preview) {
    case 'loading':
    case 'locked':
    case 'incomplete':
    case 'offline':
    case 'empty':
      return preview;

    default:
      return 'ready';
  }
}

/**
 * Header utama tab Menu.
 */
function MenuHeader({
  onSickPress,
}: {
  onSickPress: () => void;
}) {
  return (
    <View style={styles.header}>

      <Text
        variant="heading1"
        accessibilityRole="header"
        style={styles.headerTitle}>
        Menu 7 hari
      </Text>

      <Pressable
        accessibilityRole="button"
        onPress={onSickPress}
        style={({ pressed }) => [
          styles.sickButton,
          pressed && styles.pressed,
        ]}>

        <Image
          source={require('@/assets/ilustrasi/icon/termometer.svg')}
          style={styles.sickIcon}
          contentFit="contain"
          accessible={false}
        />

        <Text variant="captionBold">
          Anak sakit?
        </Text>

      </Pressable>
    </View>
  );
}

/**
 * Ringkasan anggaran menu mingguan.
 */
function BudgetOverview() {
  const percentage = Math.min(
    weeklyBudget.total / weeklyBudget.limit,
    1,
  );

  return (
    <View style={styles.budget}>

      <Text variant="number">
        {formatRupiah(averageDailyCost)}
      </Text>

      <View style={styles.budgetRow}>
        <Text variant="captionBold">
          rata-rata per hari
        </Text>

        <Text variant="caption">
          Harga {weeklyBudget.priceDate}
        </Text>
      </View>

      <View
        style={styles.budgetTrack}
        accessibilityRole="progressbar"
        accessibilityValue={{
          min: 0,
          max: weeklyBudget.limit,
          now: weeklyBudget.total,
        }}>

        <View
          style={[
            styles.budgetFill,
            {
              width: `${percentage * 100}%`,
            },
          ]}
        />
      </View>

      <View style={styles.budgetRow}>
        <Text variant="captionBold">
          {formatRupiah(weeklyBudget.total)}
        </Text>

        <Text variant="captionBold">
          Batas {formatRupiah(weeklyBudget.limit)}
        </Text>
      </View>

    </View>
  );
}

/**
 * Skeleton card ketika menu sedang dimuat.
 */
function MenuSkeleton() {
  return (
    <View style={styles.skeletonCard}>

      <View style={styles.skeletonText}>
        <View style={styles.skeletonLineLong} />
        <View style={styles.skeletonLineShort} />
      </View>

      <View style={styles.skeletonCircle} />

    </View>
  );
}

/**
 * Spanduk merah pada kondisi menu ditutup.
 * Status berasal dari state dummy atau backend.
 */
function EmergencyBanner({
  onPress,
}: {
  onPress: () => void;
}) {
  return (
    <Pressable
      accessibilityRole="button"
      onPress={onPress}
      style={styles.emergencyBanner}>

      <Image
        source={require('@/assets/ilustrasi/icon/peringatan.svg')}
        style={styles.emergencyIcon}
        contentFit="contain"
        accessible={false}
      />

      <Text
        variant="bodyBold"
        color="textOnDark"
        style={styles.emergencyText}>
        Anak perlu diperiksa sekarang
      </Text>

      <Image
        source={require('@/assets/ilustrasi/icon/lanjut.svg')}
        style={styles.emergencyArrow}
        contentFit="contain"
        accessible={false}
      />

    </Pressable>
  );
}

/**
 * S-10 Menu 7 hari.
 *
 * Enam variasi UI:
 * ready, loading, locked, incomplete,
 * offline, dan empty.
 *
 * Seluruh status masih menggunakan dummy data.
 */
export default function WeeklyMenuScreen() {
  const insets = useSafeAreaInsets();

  const { preview } = useLocalSearchParams<{
    preview?: string;
  }>();

  const [screen, setScreen] =
    useState<WeeklyMenuState>(
      () => getPreviewState(preview),
    );

  const [progress, setProgress] =
    useState(56);

  const [previousPreview, setPreviousPreview] = useState(preview);
  if (preview !== previousPreview) {
    setPreviousPreview(preview);
    setScreen(getPreviewState(preview));
    setProgress(56);
  }

  /**
   * Simulasi loading untuk tombol Coba lagi.
   * Preview loading ditahan agar mudah dicocokkan.
   */
  useEffect(() => {
    if (screen !== 'loading') return;

    if (preview === 'loading') return;

    const interval = setInterval(() => {
      setProgress((previous) =>
        Math.min(previous + 8, 100),
      );
    }, 250);

    const timeout = setTimeout(() => {
      // Hasil dummy, bukan hasil API.
      setScreen('offline');
    }, 1800);

    return () => {
      clearInterval(interval);
      clearTimeout(timeout);
    };
  }, [screen, preview]);

  function openSicknessCheck() {
    router.push('/periksa/bahaya');
  }

  function openEmergency() {
    router.push('/darurat');
  }

  function openSummary() {
    router.push('/ringkasan');
  }

  function openChildData() {
    router.push('/periksa/anak');
  }

  function startBuildingMenu() {
    router.push('/susun/makan');
  }

  function retryMenu() {
    setProgress(56);
    setScreen('loading');
  }

  /**
   * S-11 Resep.
   * Membuka detail berdasarkan ID resep.
   */
  function openRecipe(id: string) {
    router.push({
      pathname: '/menu/resep/[id]',
      params: {
        id,
      },
    });
  }

  /**
   * S-12
   */
    function openEditMenu() {
    router.push('/menu/ubah');
    }

  /**
   * S-14
   */
  function openOrder() {
    router.push('/pesanan/setujui');
  }

  const isEmptyState =
    screen === 'locked' ||
    screen === 'incomplete' ||
    screen === 'empty';

  return (
    <View style={styles.screen}>
      <StatusBar style="dark" />

      <View
        style={[
          styles.column,
          { paddingTop: insets.top },
        ]}>

        {/* Spanduk darurat */}
        {screen === 'locked' && (
          <EmergencyBanner
            onPress={openEmergency}
          />
        )}

        {/* Header tetap di bagian atas */}
        <MenuHeader
          onSickPress={openSicknessCheck}
        />

        {/* ================================= */}
        {/* STATE 1: MENU 7 HARI              */}
        {/* ================================= */}

        {screen === 'ready' && (
          <ScrollView
            style={styles.scroll}
            contentContainerStyle={
              styles.readyScrollContent
            }
            showsVerticalScrollIndicator={false}
            bounces={false}>

            <BudgetOverview />

            <Sheet
              grow
              style={styles.menuSheet}>

              <View style={styles.menuList}>
                {weeklyMenu.map((day, index) => (
                  <View
                    key={day.id}
                    style={[
                      styles.menuItem,
                      index > 0 &&
                        styles.overlappingItem,
                    ]}>

                    <MenuDayCard
                      day={day}
                      onPress={() =>
                        openRecipe(day.id)
                      }
                    />

                  </View>
                ))}
              </View>

              <NutritionSummary
                results={nutritionResults}
                description={nutritionDescription}
              />

              <View style={styles.actionRow}>

                <View style={styles.secondaryAction}>
                  <Button
                    label="Ubah menu"
                    variant="secondary"
                    onPress={openEditMenu}
                  />
                </View>

                <View style={styles.primaryAction}>
                  <Button
                    label="Pesan bahan"
                    onPress={openOrder}
                  />
                </View>

              </View>

            </Sheet>
          </ScrollView>
        )}

        {/* ================================= */}
        {/* STATE 2: MENYUSUN MENU            */}
        {/* ================================= */}

        {screen === 'loading' && (
          <ScrollView
            style={styles.scroll}
            contentContainerStyle={
              styles.loadingScrollContent
            }
            bounces={false}
            showsVerticalScrollIndicator={false}>

            <View style={styles.loadingOverview}>

              <View style={styles.loadingHeading}>

                <Image
                  source={require('@/assets/ilustrasi/mascot/masak.svg')}
                  style={styles.loadingMascot}
                  contentFit="contain"
                  accessible={false}
                />

                <Text variant="heading3">
                  Menyusun menu
                </Text>

              </View>

              <View
                style={styles.budgetTrack}
                accessibilityRole="progressbar"
                accessibilityValue={{
                  min: 0,
                  max: 100,
                  now: progress,
                }}>

                <View
                  style={[
                    styles.loadingProgress,
                    {
                      width: `${progress}%`,
                    },
                  ]}
                />

              </View>
            </View>

            <Sheet
              grow
              style={styles.skeletonSheet}>

              {Array.from(
                { length: 4 },
                (_, index) => (
                  <MenuSkeleton key={index} />
                ),
              )}

            </Sheet>

          </ScrollView>
        )}

        {/* ================================= */}
        {/* STATE 3, 4, 6: MENU TIDAK ADA     */}
        {/* ================================= */}

        {isEmptyState && (
          <>
            <ScrollView
              style={styles.scroll}
              contentContainerStyle={
                styles.emptyScrollContent
              }
              bounces={false}>

              <View style={styles.emptyContent}>

                {screen === 'empty' ? (
                  <View style={styles.emptyCircle}>

                    <Image
                      source={require('@/assets/ilustrasi/mascot/cinta-sayur.svg')}
                      style={styles.emptyMascot}
                      contentFit="contain"
                      accessible={false}
                    />

                  </View>
                ) : (
                  <Image
                    source={require('@/assets/ilustrasi/gambar/mangkuk-tertutup.svg')}
                    style={styles.closedBowl}
                    contentFit="contain"
                    accessible={false}
                  />
                )}

                <View style={styles.emptyMessage}>

                  <Text
                    variant="heading1"
                    style={styles.centerText}>

                    {screen === 'locked'
                      ? 'Menu ditutup'
                      : screen === 'incomplete'
                        ? 'Lengkapi data dulu'
                        : 'Belum ada menu'}

                  </Text>

                  {screen === 'locked' && (
                    <Text
                      variant="body"
                      style={styles.centerText}>
                      Periksakan anak dulu.
                    </Text>
                  )}

                </View>

              </View>

            </ScrollView>

            <View style={styles.emptyFooter}>

              {screen === 'locked' && (
                <Button
                  label="Tunjukkan ringkasan"
                  onPress={openSummary}
                />
              )}

              {screen === 'incomplete' && (
                <Button
                  label="Isi data"
                  onPress={openChildData}
                />
              )}

              {screen === 'empty' && (
                <Button
                  label="Susun menu"
                  onPress={startBuildingMenu}
                />
              )}

            </View>
          </>
        )}

        {/* ================================= */}
        {/* STATE 5: MENU CADANGAN            */}
        {/* ================================= */}

        {screen === 'offline' && (
          <ScrollView
            style={styles.scroll}
            contentContainerStyle={
              styles.offlineScrollContent
            }
            showsVerticalScrollIndicator={false}
            bounces={false}>

            <View style={styles.offlineNotice}>

              <View style={styles.offlineNoticeRow}>

                <View style={styles.offlineIconChip}>

                  <Image
                    source={require('@/assets/ilustrasi/icon/sinyal.svg')}
                    style={styles.offlineIcon}
                    contentFit="contain"
                    accessible={false}
                  />

                </View>

                <View style={styles.offlineNoticeText}>

                  <Text variant="heading3">
                    Menu cadangan dipakai
                  </Text>

                  <Text variant="body">
                    Harga {weeklyBudget.priceDate}
                  </Text>

                </View>
              </View>

              <Button
                label="Coba lagi"
                variant="secondary"
                onPress={retryMenu}
              />

            </View>

            <View style={styles.offlineMenuList}>

              {fallbackMenu.map((day) => (
                <MenuDayCard
                  key={day.id}
                  day={day}
                  variant="compact"
                  onPress={() =>
                    openRecipe(day.id)
                  }
                />
              ))}

            </View>

          </ScrollView>
        )}

      </View>
    </View>
  );
}

const styles = StyleSheet.create({

  // Layout utama

  screen: {
    flex: 1,
    backgroundColor: colors.weeklyMenuBackground,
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

  pressed: {
    opacity: 0.8,
  },

  centerText: {
    textAlign: 'center',
  },

  // Header

  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingLeft: spacing[20],
    paddingRight: spacing[12],
    paddingVertical: spacing[8],
    minHeight: 64,
    gap: spacing[8],
  },

  headerTitle: {
    flexShrink: 1,
  },

  sickButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: colors.sheet,
    borderRadius: radius.input,
    minHeight: sizes.touchTarget,
    paddingHorizontal: spacing[12],
    gap: spacing[8],
  },

  sickIcon: {
    width: 18,
    height: 22,
    tintColor: colors.emergency,
  },

  // Anggaran

  readyScrollContent: {
    flexGrow: 1,
  },

  budget: {
    paddingHorizontal: spacing[20],
    paddingTop: spacing[4],
    paddingBottom: 28,
    gap: spacing[4],
  },

  budgetRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    flexWrap: 'wrap',
    gap: spacing[4],
  },

  budgetTrack: {
    width: '100%',
    height: 28,
    borderRadius: 14,
    backgroundColor:
      colors.weeklyMenuBudgetTrack,
    overflow: 'hidden',
    marginVertical: spacing[4],
  },

  budgetFill: {
    height: '100%',
    borderRadius: 14,
    backgroundColor:
      colors.weeklyMenuBudgetFill,
  },

  // Menu 7 hari

  menuSheet: {
    paddingTop: spacing[20],
    paddingHorizontal: spacing[16],
    paddingBottom: spacing[12],
    gap: spacing[20],
  },

  menuList: {
    width: '100%',
  },

  menuItem: {
    width: '100%',
  },

  overlappingItem: {
    marginTop: -32,
  },

  actionRow: {
    flexDirection: 'row',
    gap: spacing[8],
  },

  secondaryAction: {
    flex: 0.9,
  },

  primaryAction: {
    flex: 1.1,
  },

  // Loading

  loadingScrollContent: {
    flexGrow: 1,
  },

  loadingOverview: {
    paddingHorizontal: spacing[20],
    paddingBottom: spacing[24],
    gap: spacing[12],
  },

  loadingHeading: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[16],
  },

  loadingMascot: {
    width: 88,
    height: 80,
  },

  loadingProgress: {
    height: '100%',
    borderRadius: 14,
    backgroundColor:
      colors.weeklyMenuLoadingFill,
  },

  skeletonSheet: {
    paddingHorizontal: spacing[16],
    paddingTop: spacing[20],
    paddingBottom: spacing[20],
    gap: spacing[12],
  },

  skeletonCard: {
    minHeight: 96,
    borderRadius: radius.card,
    backgroundColor:
      colors.weeklyMenuSkeletonCard,
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: spacing[20],
    paddingVertical: spacing[12],
    gap: spacing[16],
  },

  skeletonText: {
    flex: 1,
    gap: spacing[8],
  },

  skeletonLineLong: {
    width: '80%',
    height: 20,
    borderRadius: 10,
    backgroundColor:
      colors.weeklyMenuSkeleton,
  },

  skeletonLineShort: {
    width: '43%',
    height: 16,
    borderRadius: 8,
    backgroundColor:
      colors.weeklyMenuSkeleton,
  },

  skeletonCircle: {
    width: 68,
    height: 68,
    borderRadius: 34,
    backgroundColor:
      colors.weeklyMenuSkeleton,
  },

  // Spanduk darurat

  emergencyBanner: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: colors.emergency,
    minHeight: 64,
    paddingHorizontal: spacing[16],
    paddingVertical: spacing[12],
    gap: spacing[12],
  },

  emergencyIcon: {
    width: 36,
    height: 36,
    tintColor: colors.textOnDark,
  },

  emergencyText: {
    flex: 1,
  },

  emergencyArrow: {
    width: 20,
    height: 20,
    tintColor: colors.textOnDark,
  },

  // Menu ditutup, data belum lengkap,
  // dan belum ada menu

  emptyScrollContent: {
    flexGrow: 1,
    justifyContent: 'center',
  },

  emptyContent: {
    flexGrow: 1,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: spacing[20],
    paddingVertical: spacing[32],
    gap: spacing[24],
  },

  closedBowl: {
    width: '100%',
    maxWidth: 188,
    aspectRatio: 188 / 164,
  },

  emptyCircle: {
    width: '100%',
    maxWidth: 244,
    aspectRatio: 1,
    borderRadius: 999,
    backgroundColor:
      colors.weeklyMenuEmptyCircle,
    alignItems: 'center',
    justifyContent: 'center',
  },

  emptyMascot: {
    width: '85%',
    height: '85%',
  },

  emptyMessage: {
    width: '100%',
    alignItems: 'center',
    gap: spacing[8],
  },

  emptyFooter: {
    backgroundColor: colors.sheet,
    paddingHorizontal: spacing[16],
    paddingVertical: spacing[12],
  },

  // Menu cadangan

  offlineScrollContent: {
    flexGrow: 1,
    paddingHorizontal: spacing[16],
    paddingTop: spacing[4],
    paddingBottom: spacing[20],
    gap: spacing[12],
  },

  offlineNotice: {
    backgroundColor: colors.sheet,
    borderRadius: radius.card,
    padding: spacing[16],
    gap: spacing[12],
  },

  offlineNoticeRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[12],
  },

  offlineIconChip: {
    width: 48,
    height: 48,
    borderRadius: radius.input,
    backgroundColor:
      colors.menuOfflineNotice,
    alignItems: 'center',
    justifyContent: 'center',
  },

  offlineIcon: {
    width: 28,
    height: 28,
  },

  offlineNoticeText: {
    flex: 1,
  },

  offlineMenuList: {
    gap: spacing[12],
  },

});
