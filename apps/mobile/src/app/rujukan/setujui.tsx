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
  ActivityIndicator,
  ScrollView,
  StyleSheet,
  View,
  useWindowDimensions,
} from 'react-native';

import {
  useSafeAreaInsets,
} from 'react-native-safe-area-context';

import { ReferralEnvelope } from '@/components/blocks/ReferralEnvelope';
import { ScreenHeader } from '@/components/blocks/ScreenHeader';
import { SimulationNotice } from '@/components/blocks/SimulationNotice';

import { Button } from '@/components/ui/Button';
import { Text } from '@/components/ui/Text';

import {
  getReferralVariant,
  referralSummaries,
  type ReferralMenuPermission,
} from '@/data/referral';

import {
  colors,
  radius,
  sizes,
  spacing,
} from '@/theme';

type ReferralState =
  | 'ready'
  | 'loading'
  | 'sending'
  | 'offline'
  | 'error'
  | 'expired'
  | 'complete';

function getPreviewState(
  preview: string | undefined,
): ReferralState {
  switch (preview) {
    case 'loading':
    case 'sending':
    case 'offline':
    case 'error':
    case 'expired':
    case 'complete':
      return preview;

    default:
      return 'ready';
  }
}

function getStateMessage(
  state: ReferralState,
): string | null {
  switch (state) {
    case 'sending':
      return (
        'Sedang dikirim. Cek di tab Status.'
      );

    case 'offline':
      return (
        'Tanpa sinyal. Pada aplikasi lengkap, rujukan akan dikirim ketika sinyal kembali.'
      );

    case 'error':
      return (
        'Rujukan belum terkirim. Coba lagi atau tunjukkan ringkasan kepada petugas.'
      );

    case 'expired':
      return (
        'Hasil pemeriksaan sudah kedaluwarsa. Periksa anak lagi sebelum mengirim rujukan.'
      );

    case 'complete':
      return (
        'Simulasi pengiriman selesai. Tidak ada data yang dikirim ke Puskesmas.'
      );

    default:
      return null;
  }
}

/**
 * S-13 Kirim rujukan.
 *
 * FRONTEND PREVIEW ONLY.
 *
 * Menampilkan data contoh dan
 * simulasi tindakan persetujuan.
 *
 * Belum:
 * - membuat snapshot persetujuan asli;
 * - menghitung hash SHA-256;
 * - menyimpan idempotency key;
 * - mengirim data ke server;
 * - menyimpan antrean di SQLite.
 */
export default function ReferralApprovalScreen() {
  const insets =
    useSafeAreaInsets();

  const { fontScale } =
    useWindowDimensions();

  const {
    preview,
    variant,
    menu,
  } = useLocalSearchParams<{
    preview?: string;
    variant?: string;
    menu?: string;
  }>();

  const referralVariant =
    getReferralVariant(
      variant ??
        (
          preview === 'emergency' ||
          preview === 'urgent'
            ? preview
            : undefined
        ),
    );

  const referral =
    referralSummaries[
      referralVariant
    ];

  /**
   * Kondisi ORANYE dan MERAH
   * selalu tertahan.
   *
   * Parameter menu hanya untuk
   * menguji varian KUNING.
   */
  const menuPermission:
    ReferralMenuPermission =
      referralVariant !== 'regular'
        ? 'held'
        : menu === 'held'
          ? 'held'
          : referral.menuPermission;

  const [state, setState] =
    useState<ReferralState>(
      () => getPreviewState(preview),
    );

  const [pending, setPending] =
    useState(false);

  /**
   * Mencegah tombol diklik dua kali
   * sebelum React menyelesaikan render.
   *
   * Bukan pengganti idempotency server.
   */
  const sendingRef =
    useRef(false);

  const largeText =
    fontScale >= 1.5;

  const [previousParams, setPreviousParams] = useState({ preview, variant, menu });
  if (preview !== previousParams.preview || variant !== previousParams.variant || menu !== previousParams.menu) {
    setPreviousParams({ preview, variant, menu });
    setState(
      getPreviewState(preview),
    );

    setPending(false);
  }

  useEffect(() => {
    sendingRef.current = false;
  }, [preview, variant, menu]);

  /**
   * Simulasi pengiriman.
   *
   * Tidak melakukan request HTTP.
   */
  useEffect(() => {
    if (
      state !== 'sending' ||
      !pending
    ) {
      return;
    }

    const timeout = setTimeout(() => {
      sendingRef.current = false;

      setPending(false);
      setState('complete');
    }, 1500);

    return () => {
      clearTimeout(timeout);
    };
  }, [
    state,
    pending,
  ]);

  /**
   * Keluar tanpa mengirim rujukan.
   *
   * Sesuai user flow:
   * MERAH -> S-21
   * lainnya -> S-05.
   */
  function declineReferral() {
    if (
      state === 'sending'
    ) {
      return;
    }

    if (
      referralVariant === 'emergency'
    ) {
      router.dismissTo(
        '/ringkasan',
      );

      return;
    }

    if (
      referralVariant === 'urgent'
    ) {
      router.dismissTo({
        pathname: '/periksa/hasil',

        params: {
          tingkat: 'oranye',
        },
      });

      return;
    }

    router.dismissTo(
      '/periksa/hasil',
    );
  }

  /**
   * Sesudah simulasi pengiriman.
   *
   * Screen persetujuan diganti,
   * bukan ditambahkan ke stack.
   */
  function continueAfterApproval() {
    if (
      referralVariant === 'emergency'
    ) {
      router.dismissTo(
        '/ringkasan',
      );

      return;
    }

    if (
      menuPermission === 'open'
    ) {
      router.replace(
        '/susun/makan',
      );

      return;
    }

    if (
      referralVariant === 'urgent'
    ) {
      router.dismissTo({
        pathname: '/periksa/hasil',

        params: {
          tingkat: 'oranye',
        },
      });

      return;
    }

    router.dismissTo(
      '/periksa/hasil',
    );
  }

  function handleBack() {
    if (
      state === 'sending'
    ) {
      return;
    }

    if (
      state === 'complete'
    ) {
      continueAfterApproval();
      return;
    }

    declineReferral();
  }

  /**
   * Tombol Kirim.
   *
   * Tahap ini hanya simulasi UI.
   */
  function sendReferral() {
    if (
      sendingRef.current ||
      state === 'sending' ||
      state === 'loading' ||
      state === 'expired' ||
      state === 'complete'
    ) {
      return;
    }

    sendingRef.current = true;

    setPending(true);
    setState('sending');
  }

  function recheckChild() {
    router.replace(
      '/periksa/bahaya',
    );
  }

  const message =
    getStateMessage(state);

  const isLoading =
    state === 'loading';

  const isSending =
    state === 'sending';

  const isComplete =
    state === 'complete';

  /**
   * Tombol utama mengikuti
   * status persetujuan.
   */
  function renderActions() {
    if (isLoading) {
      return (
        <Button
          label="Jangan kirim"
          variant="secondary"
          onPress={declineReferral}
        />
      );
    }

    if (isSending) {
      return (
        <Button
          label="Sedang dikirim"
          disabled
          onPress={sendReferral}
        />
      );
    }

    if (isComplete) {
      return (
        <Button
          label="Lanjut"
          onPress={
            continueAfterApproval
          }
        />
      );
    }

    if (state === 'expired') {
      return (
        <>
          <Button
            label="Periksa anak lagi"
            onPress={recheckChild}
          />

          <Button
            label="Jangan kirim"
            variant="secondary"
            onPress={declineReferral}
          />
        </>
      );
    }

    if (state === 'offline') {
      return (
        <>
          <Button
            label="Tutup"
            onPress={declineReferral}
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
              : 'Kirim'
          }
          onPress={sendReferral}
        />

        <Button
          label="Jangan kirim"
          variant="secondary"
          onPress={declineReferral}
        />
      </>
    );
  }

  return (
    <View
      style={[
        styles.screen,

        {
          paddingTop:
            insets.top,
        },
      ]}>

      <StatusBar style="dark" />

      <View style={styles.column}>

        {/* HEADER */}

        <ScreenHeader
          title="Kirim ke Puskesmas?"
          titleVariant="heading2"
          onBack={handleBack}
        />

        {/* ISI RUJUKAN */}

        <ScrollView
          style={styles.scroll}
          contentContainerStyle={[
            styles.scrollContent,

            largeText && {
              paddingBottom:
                Math.max(
                  insets.bottom,
                  spacing[24],
                ),
            },
          ]}
          showsVerticalScrollIndicator={false}
          bounces={false}>

          {isLoading ? (
            <View style={styles.loading}>

              <ActivityIndicator
                size="large"
                color={
                  colors.actionPrimary
                }
              />

              <Text
                variant="bodyBold"
                style={
                  styles.centerText
                }
                accessibilityLiveRegion="polite">
                Menyiapkan ringkasan
              </Text>

            </View>
          ) : (
            <>
              <ReferralEnvelope
                data={referral}
              />

              {referral.isSimulation && (
                <SimulationNotice />
              )}

              {message && (
                <View
                  style={styles.messageCard}
                  accessibilityLiveRegion="polite">

                  {isSending && (
                    <ActivityIndicator
                      color={
                        colors.actionPrimary
                      }
                    />
                  )}

                  <Text
                    variant="captionBold"
                    color={
                      state === 'error' ||
                      state === 'expired'
                        ? 'emergencyText'
                        : 'text'
                    }
                    style={
                      styles.messageText
                    }>
                    {message}
                  </Text>

                </View>
              )}
            </>
          )}

          {largeText && (
            <View style={styles.inlineActions}>
              {renderActions()}
            </View>
          )}

        </ScrollView>

        {/* FOOTER NORMAL */}

        {!largeText && (
          <View
            style={[
              styles.actions,

              {
                paddingBottom:
                  Math.max(
                    insets.bottom,
                    spacing[24],
                  ),
              },
            ]}>

            {renderActions()}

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

    backgroundColor:
      colors.referralBackground,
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

    paddingHorizontal:
      spacing[16],

    paddingTop:
      spacing[4],

    paddingBottom:
      spacing[12],

    gap:
      spacing[12],
  },

  loading: {
    flexGrow: 1,

    minHeight: 240,

    alignItems: 'center',
    justifyContent: 'center',

    gap: spacing[16],
  },

  centerText: {
    textAlign: 'center',
  },

  messageCard: {
    flexDirection: 'row',
    alignItems: 'center',

    backgroundColor:
      colors.sheet,

    borderRadius:
      radius.input,

    padding:
      spacing[12],

    gap:
      spacing[8],
  },

  messageText: {
    flex: 1,
  },

  actions: {
    backgroundColor:
      colors.referralBackground,

    paddingHorizontal:
      spacing[20],

    paddingTop:
      spacing[12],

    gap:
      spacing[8],
  },

  inlineActions: {
    paddingTop:
      spacing[12],

    paddingHorizontal:
      spacing[4],

    gap:
      spacing[8],
  },
});
