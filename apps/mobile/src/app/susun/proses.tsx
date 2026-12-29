import { Image } from 'expo-image';
import { router, useLocalSearchParams } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { useEffect, useState } from 'react';
import {
  BackHandler,
  ScrollView,
  StyleSheet,
  View,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { ScreenHeader } from '@/components/blocks/ScreenHeader';
import { BackButton } from '@/components/ui/BackButton';
import { Button } from '@/components/ui/Button';
import { IconChip } from '@/components/ui/IconChip';
import { Mascot } from '@/components/ui/Mascot';
import { Sheet } from '@/components/ui/Sheet';
import { Text } from '@/components/ui/Text';

import { formatRupiah } from '@/lib/money';
import { colors, radius, sizes, spacing } from '@/theme';

type MenuFailure =
  | 'insufficientBudget'
  | 'unavailableIngredients'
  | 'offline';

type MenuBuildingState =
  | 'loading'
  | MenuFailure
  | 'askCounselor';

type MenuStepStatus =
  | 'completed'
  | 'active'
  | 'pending';

type MenuStepProps = {
  title: string;
  description?: string;
  status: MenuStepStatus;
};

type PreviewMode =
  | 'loading'
  | 'budget'
  | 'ingredients'
  | 'offline'
  | 'counselor';

/**
 * Data DUMMY untuk slicing S-09.
 * Bukan hasil solver atau pemeriksaan klinis.
 * Nilai mengikuti screenshot Figma.
 */
const dummyMenu = {
  currentBudget: 12_000,
  requiredBudget: 15_500,
  allergyDescription: 'Tanpa udang',
  priceDescription: 'Harga 21 Des',
  unavailableDescription:
    'Ikan, telur, dan ayam sedang habis.',
};

const menuBackgrounds: Record<MenuBuildingState, string> = {
  loading: colors.menuBuildingBackground,
  insufficientBudget: colors.menuBudgetBackground,
  unavailableIngredients: colors.menuUnavailableBackground,
  offline: colors.menuOfflineBackground,
  askCounselor: colors.menuCounselorBackground,
};

/** Aset bahan makanan pada ilustrasi dapur. */
const ingredientSources = {
  carrot: require('@/assets/ilustrasi/bahan/wortel.svg'),
  pumpkin: require('@/assets/ilustrasi/bahan/labu.svg'),
  egg: require('@/assets/ilustrasi/bahan/telur.svg'),
  tempeh: require('@/assets/ilustrasi/bahan/tempe.svg'),
  spinach: require('@/assets/ilustrasi/bahan/bayam.svg'),
  fish: require('@/assets/ilustrasi/bahan/kembung.svg'),
} as const;

function getPreviewState(
  preview: string | undefined,
): MenuBuildingState {
  switch (preview) {
    case 'budget':
      return 'insufficientBudget';

    case 'ingredients':
      return 'unavailableIngredients';

    case 'offline':
      return 'offline';

    case 'counselor':
      return 'askCounselor';

    default:
      return 'loading';
  }
}

function getStepStatus(
  index: number,
  activeStep: number,
): MenuStepStatus {
  if (index < activeStep) return 'completed';
  if (index === activeStep) return 'active';
  return 'pending';
}

/**
 * Ilustrasi dapur.
 * Maskot dan bahan makanan memakai aset SVG Figma.
 */
function KitchenIllustration() {
  return (
    <View style={styles.kitchenIllustration}>
      <View style={styles.kitchenOuterCircle} />
      <View style={styles.kitchenInnerCircle} />

      <Mascot
        pose="cooking"
        size={216}
        style={styles.cookingMascot}
      />

      <Image
        source={ingredientSources.carrot}
        style={[styles.ingredient, styles.carrot]}
        contentFit="contain"
        accessible={false}
      />

      <Image
        source={ingredientSources.pumpkin}
        style={[styles.ingredient, styles.pumpkin]}
        contentFit="contain"
        accessible={false}
      />

      <Image
        source={ingredientSources.egg}
        style={[styles.ingredient, styles.egg]}
        contentFit="contain"
        accessible={false}
      />

      <Image
        source={ingredientSources.tempeh}
        style={[styles.ingredient, styles.tempeh]}
        contentFit="contain"
        accessible={false}
      />

      <Image
        source={ingredientSources.spinach}
        style={[styles.ingredient, styles.spinach]}
        contentFit="contain"
        accessible={false}
      />

      <Image
        source={ingredientSources.fish}
        style={[styles.ingredient, styles.fish]}
        contentFit="contain"
        accessible={false}
      />
    </View>
  );
}

/**
 * Satu baris indikator proses.
 * IconChip existing dipakai untuk status selesai dan aktif.
 */
function MenuStep({
  title,
  description,
  status,
}: MenuStepProps) {
  const statusLabel = {
    completed: 'Selesai',
    active: 'Sedang diproses',
    pending: 'Menunggu',
  }[status];

  return (
    <View
      style={styles.stepRow}
      accessible
      accessibilityLabel={[
        title,
        description,
        statusLabel,
      ]
        .filter(Boolean)
        .join(', ')}>

      {status === 'completed' && (
        <IconChip
          icon="checkOnDark"
          background="menuStepCompleted"
          size="reason"
        />
      )}

      {status === 'active' && (
        <IconChip
          icon="stove"
          background="menuStepActive"
          size="reason"
        />
      )}

      {status === 'pending' && (
        <View style={styles.pendingChip}>
          <View style={styles.pendingDot} />
        </View>
      )}

      <View style={styles.stepText}>
        <Text variant="heading3">
          {title}
        </Text>

        {description ? (
          <Text variant="caption" color="textMuted">
            {description}
          </Text>
        ) : null}
      </View>
    </View>
  );
}

/**
 * Perbandingan nominal uang pada kondisi TIDAK_LAYAK.
 * Tinggi kartu mengikuti komposisi Figma,
 * bukan skala grafik perhitungan gizi.
 */
function BudgetComparison() {
  return (
    <View style={styles.budgetComparison}>
      <View style={styles.budgetColumn}>
        <View style={styles.currentBudgetCard}>
          <Text
            variant="heading2"
            style={styles.budgetValue}>
            {formatRupiah(dummyMenu.currentBudget)}
          </Text>
        </View>

        <Text
          variant="bodyBold"
          style={styles.centerText}>
          Sekarang
        </Text>
      </View>

      <View style={styles.budgetColumn}>
        <View style={styles.requiredBudgetCard}>
          <Text
            variant="heading2"
            style={styles.budgetValue}>
            {formatRupiah(dummyMenu.requiredBudget)}
          </Text>
        </View>

        <Text
          variant="bodyBold"
          style={styles.centerText}>
          Perlu
        </Text>
      </View>
    </View>
  );
}

/**
 * S-09 Menyusun menu.
 *
 * Lima variasi:
 * - Menyusun menu
 * - Uang belanja belum cukup
 * - Bahan yang cocok belum tersedia
 * - Tanpa sinyal
 * - Tunjukkan ke kader
 */
export default function MenuBuildingScreen() {
  const insets = useSafeAreaInsets();

  const { preview } = useLocalSearchParams<{
    preview?: PreviewMode;
  }>();

  const [screen, setScreen] =
    useState<MenuBuildingState>(
      () => getPreviewState(preview),
    );

  const [activeStep, setActiveStep] = useState(1);

  const [counselorReturn, setCounselorReturn] =
    useState<MenuFailure>('insufficientBudget');

  const [mockResult, setMockResult] =
    useState<MenuFailure>(() => {
      const initialScreen = getPreviewState(preview);
      return initialScreen === 'insufficientBudget' || initialScreen === 'unavailableIngredients' || initialScreen === 'offline'
        ? initialScreen
        : 'insufficientBudget';
    });

  /**
   * Membuka variasi layar tertentu melalui URL
   * untuk keperluan preview Expo Web.
   */
  const [previousPreview, setPreviousPreview] = useState(preview);
  if (preview !== previousPreview) {
    setPreviousPreview(preview);
    const initialScreen = getPreviewState(preview);

    setScreen(initialScreen);
    setActiveStep(1);

    if (
      initialScreen === 'insufficientBudget' ||
      initialScreen === 'unavailableIngredients' ||
      initialScreen === 'offline'
    ) {
      setMockResult(initialScreen);
    } else {
      setMockResult('insufficientBudget');
    }

    setCounselorReturn('insufficientBudget');
  }

  /**
   * Simulasi frontend sementara.
   * Belum memanggil API solver atau atlas.
   */
  useEffect(() => {
    if (screen !== 'loading') return;

    // Menahan loading ketika sedang mencocokkan UI Figma.
    if (preview === 'loading') return;

    const timers = [
      setTimeout(() => {
        setActiveStep(2);
      }, 1500),

      setTimeout(() => {
        setActiveStep(3);
      }, 3000),

      setTimeout(() => {
        setScreen(mockResult);
      }, 4000),
    ];

    return () => {
      timers.forEach((timer) => clearTimeout(timer));
    };
  }, [screen, preview, mockResult]);

  function goToMoney() {
    router.dismissTo('/susun/uang');
  }

  function goToFood() {
    router.dismissTo('/susun/makan');
  }

  function goBack() {
    if (screen === 'askCounselor') {
      setScreen(counselorReturn);
      return;
    }

    goToMoney();
  }

  function openCounselor() {
    if (
      screen === 'insufficientBudget' ||
      screen === 'unavailableIngredients'
    ) {
      setCounselorReturn(screen);
      setScreen('askCounselor');
    }
  }

  function closeCounselor() {
    setScreen(counselorReturn);
  }

  function retryBuilding() {
    setActiveStep(0);
    setScreen('loading');
  }

  /**
   * Tombol kembali Android pada halaman Tanya kader
   * harus menutup state tersebut terlebih dahulu.
   */
  useEffect(() => {
    if (screen !== 'askCounselor') return;

    const subscription = BackHandler.addEventListener(
      'hardwareBackPress',
      () => {
        setScreen(counselorReturn);
        return true;
      },
    );

    return () => subscription.remove();
  }, [screen, counselorReturn]);

  const backgroundColor = menuBackgrounds[screen];

  const bottomPadding = Math.max(
    insets.bottom,
    spacing[24],
  );

  /**
   * STATE 1: MENYUSUN MENU
   */
  if (screen === 'loading') {
    return (
      <View style={[styles.screen, { backgroundColor }]}>
        <StatusBar style="light" />

        <ScrollView
          bounces={false}
          contentContainerStyle={[
            styles.scrollContent,
            { paddingTop: insets.top },
          ]}>

          <View style={styles.column}>
            <View style={styles.loadingHero}>
              <Text
                variant="display"
                color="textOnDark"
                accessibilityRole="header"
                style={styles.loadingTitle}>
                Menyusun menu
              </Text>

              <View style={styles.kitchenArea}>
                <KitchenIllustration />
              </View>
            </View>

            <Sheet
              withEars
              grow
              style={[
                styles.loadingSheet,
                { paddingBottom: bottomPadding },
              ]}>

              <View style={styles.steps}>
                <MenuStep
                  title="Memeriksa alergi"
                  description={dummyMenu.allergyDescription}
                  status={getStepStatus(0, activeStep)}
                />

                <MenuStep
                  title="Mencocokkan harga"
                  description={dummyMenu.priceDescription}
                  status={getStepStatus(1, activeStep)}
                />

                <MenuStep
                  title="Memeriksa gizi"
                  status={getStepStatus(2, activeStep)}
                />
              </View>

              <View style={styles.loadingSpacer} />

              <Button
                label="Batal"
                variant="secondary"
                onPress={goToMoney}
              />
            </Sheet>
          </View>
        </ScrollView>
      </View>
    );
  }

  /**
   * STATE 2–5:
   * Uang belum cukup, bahan belum tersedia,
   * tanpa sinyal, dan Tanya kader.
   */
  return (
    <View style={[styles.screen, { backgroundColor }]}>
      <StatusBar style="dark" />

      <ScrollView
        bounces={false}
        contentContainerStyle={[
          styles.scrollContent,
          { paddingTop: insets.top },
        ]}>

        <View style={styles.column}>

          {/* HEADER */}
          {screen === 'askCounselor' ? (
            <ScreenHeader
              title="Tunjukkan ke kader"
              onBack={closeCounselor}
            />
          ) : (
            <View style={styles.backHeader}>
              <BackButton onPress={goBack} />
            </View>
          )}

          {/* STATE 2: UANG BELUM CUKUP */}
          {screen === 'insufficientBudget' && (
            <>
              <View style={styles.failureContent}>
                <BudgetComparison />

                <View style={styles.messageGroup}>
                  <Text
                    variant="heading1"
                    accessibilityRole="header"
                    style={styles.messageTitle}>
                    Uang belanja belum cukup
                  </Text>

                  <Text
                    variant="body"
                    style={styles.centerText}>
                    Perlu sekitar{' '}
                    {formatRupiah(dummyMenu.requiredBudget)}
                    {' '}per hari.
                  </Text>
                </View>
              </View>

              <View
                style={[
                  styles.footer,
                  { paddingBottom: bottomPadding },
                ]}>
                <Button
                  label="Ubah uang"
                  onPress={goToMoney}
                />

                <Button
                  label="Tanya kader"
                  variant="secondary"
                  onPress={openCounselor}
                />
              </View>
            </>
          )}

          {/* STATE 3: BAHAN BELUM TERSEDIA */}
          {screen === 'unavailableIngredients' && (
            <>
              <View style={styles.failureContent}>
                <Image
                  source={require('@/assets/ilustrasi/gambar/warung-kosong.svg')}
                  style={styles.emptyShop}
                  contentFit="contain"
                  accessible={false}
                />

                <View style={styles.messageGroup}>
                  <Text
                    variant="heading1"
                    accessibilityRole="header"
                    style={styles.messageTitle}>
                    Bahan yang cocok belum tersedia
                  </Text>

                  <Text
                    variant="body"
                    style={styles.centerText}>
                    {dummyMenu.unavailableDescription}
                  </Text>
                </View>
              </View>

              <View
                style={[
                  styles.footer,
                  { paddingBottom: bottomPadding },
                ]}>
                <Button
                  label="Ubah makanan"
                  onPress={goToFood}
                />

                <Button
                  label="Tanya kader"
                  variant="secondary"
                  onPress={openCounselor}
                />
              </View>
            </>
          )}

          {/* STATE 4: TANPA SINYAL */}
          {screen === 'offline' && (
            <>
              <View style={styles.failureContent}>
                <View style={styles.offlineIllustration}>
                  <Mascot
                    pose="childSorry"
                    size={188}
                  />
                </View>

                <View style={styles.messageGroup}>
                  <Text
                    variant="heading1"
                    accessibilityRole="header"
                    style={styles.messageTitle}>
                    Belum bisa menyusun menu tanpa sinyal
                  </Text>
                </View>
              </View>

              <View
                style={[
                  styles.footer,
                  { paddingBottom: bottomPadding },
                ]}>
                <Button
                  label="Coba lagi"
                  onPress={retryBuilding}
                />
              </View>
            </>
          )}

          {/* STATE 5: TUNJUKKAN KE KADER */}
          {screen === 'askCounselor' && (
            <>
              <View style={styles.counselorContent}>
                <View style={styles.speechBubbleWrapper}>
                  <View style={styles.speechBubble}>
                    <Text variant="heading1">
                      {counselorReturn ===
                      'unavailableIngredients'
                        ? 'Bahan makanan yang cocok untuk anak belum tersedia.'
                        : 'Uang belanja belum cukup untuk makan anak.'}
                    </Text>

                    <Text
                      variant="heading1"
                      color="actionPrimary">
                      Ada PMT, makanan tambahan, di Posyandu?
                    </Text>
                  </View>

                  <View style={styles.speechTail} />
                </View>

                <Text
                  variant="body"
                  style={styles.centerText}>
                  Tidak ada yang dikirim dari HP ini.
                </Text>
              </View>

              <View
                style={[
                  styles.footer,
                  { paddingBottom: bottomPadding },
                ]}>
                <Button
                  label="Tutup"
                  onPress={closeCounselor}
                />
              </View>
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

  // Menyusun menu

  loadingHero: {
    flexGrow: 1,
    paddingHorizontal: spacing[20],
    paddingTop: spacing[24],
    paddingBottom: spacing[32],
    minHeight: 440,
  },

  loadingTitle: {
    textAlign: 'left',
  },

  kitchenArea: {
    flexGrow: 1,
    alignItems: 'center',
    justifyContent: 'flex-end',
    paddingTop: spacing[24],
  },

  kitchenIllustration: {
    position: 'relative',
    width: '100%',
    maxWidth: 320,
    aspectRatio: 320 / 290,
    alignSelf: 'center',
  },

  kitchenOuterCircle: {
    position: 'absolute',
    width: '91%',
    aspectRatio: 1,
    borderRadius: 999,
    top: 0,
    alignSelf: 'center',
    backgroundColor: colors.menuKitchenOuterCircle,
  },

  kitchenInnerCircle: {
    position: 'absolute',
    width: '69%',
    aspectRatio: 1,
    borderRadius: 999,
    top: '14%',
    alignSelf: 'center',
    backgroundColor: colors.menuKitchenInnerCircle,
  },

  cookingMascot: {
    position: 'absolute',
    width: '62%',
    height: '76%',
    left: '19%',
    top: '18%',
  },

  ingredient: {
    position: 'absolute',
    width: '12%',
    aspectRatio: 1,
  },

  carrot: {
    left: '23%',
    top: '0%',
  },

  pumpkin: {
    right: '23%',
    top: '1%',
  },

  egg: {
    left: '4%',
    top: '20%',
  },

  tempeh: {
    right: '5%',
    top: '21%',
  },

  spinach: {
    left: '0%',
    top: '47%',
  },

  fish: {
    right: '0%',
    top: '47%',
  },

  // Sheet dan tahapan proses

  loadingSheet: {
    gap: spacing[16],
  },

  steps: {
    gap: spacing[16],
  },

  stepRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 14,
    minHeight: 44,
  },

  stepText: {
    flex: 1,
    gap: spacing[2],
  },

  pendingChip: {
    width: 44,
    height: 44,
    borderRadius: 15,
    backgroundColor: colors.menuStepPending,
    alignItems: 'center',
    justifyContent: 'center',
  },

  pendingDot: {
    width: 12,
    height: 12,
    borderRadius: 6,
    backgroundColor: colors.menuStepPendingIcon,
  },

  loadingSpacer: {
    flexGrow: 1,
    minHeight: spacing[4],
  },

  // Header kondisi gagal

  backHeader: {
    minHeight: 64,
    paddingHorizontal: spacing[16],
    paddingVertical: spacing[8],
    alignItems: 'flex-start',
  },

  // Konten kondisi gagal

  failureContent: {
    flexGrow: 1,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: spacing[20],
    paddingVertical: spacing[32],
    gap: spacing[24],
  },

  messageGroup: {
    width: '100%',
    gap: spacing[8],
  },

  messageTitle: {
    textAlign: 'center',
  },

  centerText: {
    textAlign: 'center',
  },

  // Perbandingan uang

  budgetComparison: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    justifyContent: 'center',
    gap: spacing[16],
    width: '100%',
    maxWidth: 280,
  },

  budgetColumn: {
    flex: 1,
    minWidth: 0,
    gap: spacing[8],
  },

  currentBudgetCard: {
    minHeight: 130,
    paddingHorizontal: spacing[4],
    paddingVertical: spacing[16],
    backgroundColor: colors.menuCurrentBudget,
    borderRadius: radius.card,
    justifyContent: 'center',
    alignItems: 'center',
  },

  requiredBudgetCard: {
    minHeight: 172,
    paddingHorizontal: spacing[4],
    paddingVertical: spacing[16],
    backgroundColor: colors.menuRequiredBudget,
    borderRadius: radius.card,
    borderWidth: 3,
    borderStyle: 'dashed',
    borderColor: colors.menuBudgetBorder,
    justifyContent: 'center',
    alignItems: 'center',
  },

  budgetValue: {
    textAlign: 'center',
    fontVariant: ['tabular-nums'],
  },

  // Bahan belum tersedia

  emptyShop: {
    width: '100%',
    maxWidth: 264,
    aspectRatio: 264 / 185,
  },

  // Tanpa sinyal

  offlineIllustration: {
    width: '100%',
    maxWidth: 244,
    aspectRatio: 1,
    borderRadius: 999,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: colors.menuOfflineCircle,
  },

  // Tanya kader

  counselorContent: {
    flexGrow: 1,
    justifyContent: 'center',
    paddingHorizontal: spacing[20],
    paddingVertical: spacing[32],
    gap: spacing[20],
  },

  speechBubbleWrapper: {
    width: '100%',
  },

  speechBubble: {
    backgroundColor: colors.sheet,
    borderRadius: radius.sheet,
    padding: spacing[24],
    gap: spacing[16],
  },

  speechTail: {
    width: 0,
    height: 0,
    marginLeft: 44,
    marginTop: -1,
    borderTopWidth: 34,
    borderTopColor: colors.sheet,
    borderRightWidth: 44,
    borderRightColor: 'transparent',
  },

  // Tombol bawah

  footer: {
    paddingHorizontal: spacing[20],
    paddingTop: spacing[8],
    gap: spacing[8],
  },
});
