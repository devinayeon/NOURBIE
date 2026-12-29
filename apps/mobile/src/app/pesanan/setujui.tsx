import { Image } from 'expo-image';

import {
  router,
  useLocalSearchParams,
} from 'expo-router';

import { StatusBar } from 'expo-status-bar';

import {
  useEffect,
  useRef,
  useState,
} from 'react';

import {
  ScrollView,
  StyleSheet,
  View,
  useWindowDimensions,
} from 'react-native';

import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { OrderBudget } from '@/components/blocks/OrderBudget';
import { OrderSkeleton } from '@/components/blocks/OrderSkeleton';
import { PriceChangeCard } from '@/components/blocks/PriceChangeCard';
import { ScreenHeader } from '@/components/blocks/ScreenHeader';
import { ShoppingGroup } from '@/components/blocks/ShoppingGroup';
import { SimulationNotice } from '@/components/blocks/SimulationNotice';

import { BackButton } from '@/components/ui/BackButton';
import { Button } from '@/components/ui/Button';
import { Text } from '@/components/ui/Text';

import {
  getOrderTotal,
  getUpdatedShoppingDays,
  orderAllergyNotice,
  orderBudget,
  orderNutritionNotice,
  orderPickupNotice,
  shoppingDays,
  type ShoppingDay,
} from '@/data/order';

import {
  colors,
  radius,
  sizes,
  spacing,
} from '@/theme';

type OrderState =
  | 'ready'
  | 'loading'
  | 'sending'
  | 'error'
  | 'priceChanged'
  | 'expired';

type PendingAction =
  | 'load'
  | 'refresh'
  | 'submit'
  | null;

function getPreviewState(
  preview: string | undefined,
): OrderState {
  switch (preview) {
    case 'loading':
    case 'sending':
    case 'error':
    case 'priceChanged':
    case 'expired':
      return preview;

    default:
      return 'ready';
  }
}

function OrderNotice({
  type,
}: {
  type: 'pickup' | 'nutrition';
}) {
  const isNutrition = type === 'nutrition';

  return (
    <View
      style={[
        styles.notice,
        isNutrition && styles.nutritionNotice,
      ]}>

      <Image
        source={
          isNutrition
            ? require('@/assets/ilustrasi/icon/tetes-darurat.svg')
            : require('@/assets/ilustrasi/icon/dompet.svg')
        }
        style={styles.noticeIcon}
        tintColor={
          isNutrition
            ? colors.emergency
            : colors.actionPrimary
        }
        contentFit="contain"
        accessible={false}
      />

      <Text
        variant="bodyBold"
        style={styles.noticeText}>
        {isNutrition
          ? orderNutritionNotice
          : orderPickupNotice}
      </Text>

    </View>
  );
}

function OrderError({
  expired = false,
}: {
  expired?: boolean;
}) {
  return (
    <View style={styles.errorContent}>

      <View style={styles.errorIconContainer}>

        <Image
          source={
            expired
              ? require('@/assets/ilustrasi/icon/jam.svg')
              : require('@/assets/ilustrasi/icon/sinyal.svg')
          }
          style={styles.errorIcon}
          tintColor={colors.emergency}
          contentFit="contain"
          accessible={false}
        />

      </View>

      <Text
        variant="heading1"
        style={styles.centerText}
        accessibilityLiveRegion="polite">

        {expired
          ? 'Harga perlu diperbarui'
          : 'Belum terkirim'}

      </Text>

      <Text
        variant="body"
        style={styles.centerText}>

        {expired
          ? 'Masa berlaku pesanan sudah habis.'
          : 'Pesanan masih tersimpan di HP ini.'}

      </Text>

    </View>
  );
}

/**
 * S-14 Periksa pesanan.
 *
 * FRONTEND PREVIEW ONLY.
 *
 * Tidak mengirim pesanan sungguhan.
 * Belum membuat snapshot, hash, atau
 * idempotency key dari server.
 */
export default function OrderApprovalScreen() {
  const insets = useSafeAreaInsets();

  const { fontScale } = useWindowDimensions();

  const { preview } = useLocalSearchParams<{
    preview?: string;
  }>();

  const largeText = fontScale >= 1.5;

  const [state, setState] = useState<OrderState>(
    () => preview ? getPreviewState(preview) : 'loading',
  );

  const [days, setDays] = useState<ShoppingDay[]>(
    shoppingDays,
  );

  const [pending, setPending] = useState<PendingAction>(
    preview ? null : 'load',
  );

  const submittingRef = useRef(false);

  const total = getOrderTotal(days);

  const [previousPreview, setPreviousPreview] = useState(preview);
  if (preview !== previousPreview) {
    setPreviousPreview(preview);
    setState(
      preview ? getPreviewState(preview) : 'loading',
    );

    setDays(shoppingDays);
    setPending(preview ? null : 'load');

  }

  useEffect(() => {
    submittingRef.current = false;
  }, [preview]);

  /**
   * Simulasi proses memuat, memperbarui harga,
   * dan menyetujui pesanan.
   */
  useEffect(() => {
    if (!pending) {
      return;
    }

    const timeout = setTimeout(() => {
      if (pending === 'load') {
        setPending(null);
        setState('ready');
        return;
      }

      if (pending === 'refresh') {
        setDays(getUpdatedShoppingDays());

        setPending(null);
        setState('ready');
        return;
      }

      if (pending === 'submit') {
        submittingRef.current = false;
        setPending(null);

        router.replace({
          pathname: '/status',
          params: {
            preview: 'ready',
          },
        });
      }
    }, pending === 'submit' ? 1500 : 900);

    return () => clearTimeout(timeout);
  }, [pending]);

  function returnToMenu() {
    if (pending === 'submit') {
      return;
    }

    setPending(null);

    router.dismissTo('/menu');
  }

  function submitOrder() {
    if (
      submittingRef.current ||
      pending !== null ||
      (state !== 'ready' && state !== 'error') ||
      total > orderBudget.limit
    ) {
      return;
    }

    submittingRef.current = true;

    setState('sending');
    setPending('submit');
  }

  function refreshPrices() {
    if (pending !== null) {
      return;
    }

    /**
     * Pada backend asli:
     * POST /v1/rencana, lalu buat snapshot baru.
     *
     * Untuk preview, gunakan fixture harga baru.
     * Pengguna tetap harus menyetujui ulang.
     */
    setState('loading');
    setPending('refresh');
  }

  const isLoading = state === 'loading';

  const isSending = state === 'sending';

  const showOrder =
    state === 'ready' || isSending;

  const title =
    state === 'priceChanged'
      ? 'Harga berubah'
      : 'Periksa pesanan';

  function renderHeader() {
    if (largeText) {
      return (
        <View style={styles.largeHeader}>

          <BackButton onPress={returnToMenu} />

          <Text
            variant="heading1"
            accessibilityRole="header">
            {title}
          </Text>

        </View>
      );
    }

    return (
      <ScreenHeader
        title={title}
        titleVariant="heading1"
        onBack={returnToMenu}
      />
    );
  }

  function renderOrderBudget() {
    return (
      <OrderBudget
        total={total}
        limit={orderBudget.limit}
        expiresAtLabel={orderBudget.expiresAtLabel}
        allergyNotice={orderAllergyNotice}
      />
    );
  }

  function renderActions() {
    if (isSending) {
      return (
        <>
          <Text
            variant="captionBold"
            style={styles.centerText}
            accessibilityLiveRegion="polite">
            Sedang dikirim. Cek di tab Status.
          </Text>

          <Button
            label="Sedang dikirim"
            disabled
            onPress={submitOrder}
          />
        </>
      );
    }

    if (
      state === 'priceChanged' ||
      state === 'expired'
    ) {
      return (
        <>
          <Button
            label="Perbarui harga"
            onPress={refreshPrices}
          />

          <Button
            label="Jangan pesan"
            variant="secondary"
            onPress={returnToMenu}
          />
        </>
      );
    }

    return (
      <>
        <Button
          label={
            state === 'error'
              ? 'Coba lagi'
              : 'Pesan bahan'
          }
          disabled={total > orderBudget.limit}
          onPress={submitOrder}
        />

        <Button
          label="Jangan pesan"
          variant="secondary"
          onPress={returnToMenu}
        />
      </>
    );
  }

  return (
    <View
      style={[
        styles.screen,
        { paddingTop: insets.top },
      ]}>

      <StatusBar style="dark" />

      <ScrollView
        style={styles.scroll}
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}
        bounces={false}>

        <View style={styles.column}>

          {renderHeader()}

          {/* STATE LOADING */}

          {isLoading && (
            <View style={styles.loading}>
              <OrderSkeleton />
            </View>
          )}

          {/* STATE READY DAN SENDING */}

          {showOrder && (
            <>
              {renderOrderBudget()}

              <View
                style={[
                  styles.sheet,
                  {
                    paddingBottom: Math.max(
                      insets.bottom,
                      spacing[24],
                    ),
                  },
                ]}>

                <View style={styles.shoppingGroups}>

                  {days.map((day) => (
                    <ShoppingGroup
                      key={day.id}
                      day={day}
                    />
                  ))}

                </View>

                <View style={styles.notices}>

                  <OrderNotice type="pickup" />

                  <OrderNotice type="nutrition" />

                  <SimulationNotice
                    message="Simulasi. Tidak ada warung sungguhan."
                  />

                </View>

                {/* Tombol ikut bergulir di akhir daftar */}

                <View style={styles.actions}>
                  {renderActions()}
                </View>

              </View>
            </>
          )}

          {/* STATE BELUM TERKIRIM / KEDALUWARSA */}

          {(state === 'error' ||
            state === 'expired') && (
            <>
              {renderOrderBudget()}

              <View
                style={[
                  styles.shortContent,
                  {
                    paddingBottom: Math.max(
                      insets.bottom,
                      spacing[24],
                    ),
                  },
                ]}>

                <OrderError
                  expired={state === 'expired'}
                />

                <View style={styles.actions}>
                  {renderActions()}
                </View>

              </View>
            </>
          )}

          {/* STATE HARGA BERUBAH */}

          {state === 'priceChanged' && (
            <View
              style={[
                styles.priceContent,
                {
                  paddingBottom: Math.max(
                    insets.bottom,
                    spacing[24],
                  ),
                },
              ]}>

              <PriceChangeCard />

              <View style={styles.spacer} />

              <View style={styles.actions}>
                {renderActions()}
              </View>

            </View>
          )}

        </View>

      </ScrollView>

    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: colors.orderBackground,
    alignItems: 'center',
  },

  scroll: {
    flex: 1,
    width: '100%',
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

  largeHeader: {
    paddingHorizontal: spacing[20],
    paddingVertical: spacing[8],
    gap: spacing[16],
  },

  loading: {
    paddingHorizontal: spacing[16],
    paddingTop: spacing[4],
    paddingBottom: spacing[24],
  },

  sheet: {
    flexGrow: 1,

    backgroundColor: colors.orderSheet,

    borderTopLeftRadius: radius.sheet,
    borderTopRightRadius: radius.sheet,

    paddingHorizontal: spacing[16],
    paddingTop: spacing[24],

    gap: spacing[16],
  },

  shoppingGroups: {
    gap: spacing[24],
  },

  notices: {
    gap: spacing[12],
  },

  notice: {
    minHeight: 48,

    backgroundColor: colors.sheet,
    borderRadius: radius.button,

    flexDirection: 'row',
    alignItems: 'center',

    paddingHorizontal: spacing[16],
    paddingVertical: spacing[12],

    gap: spacing[12],
  },

  nutritionNotice: {
    backgroundColor: colors.orderAllergyBackground,
  },

  noticeIcon: {
    width: 24,
    height: 24,
  },

  noticeText: {
    flex: 1,
  },

  actions: {
    paddingHorizontal: spacing[4],
    paddingTop: spacing[12],
    gap: spacing[8],
  },

  shortContent: {
    flexGrow: 1,
    paddingHorizontal: spacing[16],
  },

  errorContent: {
    flexGrow: 1,
    minHeight: 300,

    alignItems: 'center',
    justifyContent: 'center',

    paddingVertical: spacing[24],
    gap: spacing[12],
  },

  errorIconContainer: {
    width: 132,
    height: 132,
    borderRadius: 44,

    backgroundColor: colors.sheet,

    alignItems: 'center',
    justifyContent: 'center',

    marginBottom: spacing[8],
  },

  errorIcon: {
    width: 68,
    height: 68,
  },

  centerText: {
    textAlign: 'center',
  },

  priceContent: {
    flexGrow: 1,
    paddingHorizontal: spacing[20],
    paddingTop: spacing[12],
    gap: spacing[16],
  },

  spacer: {
    flexGrow: 1,
    minHeight: 32,
  },
});
