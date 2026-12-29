import { Image } from 'expo-image';

import {
  router,
  useLocalSearchParams,
} from 'expo-router';

import { StatusBar } from 'expo-status-bar';

import {
  useState,
} from 'react';

import {
  Alert,
  Pressable,
  ScrollView,
  StyleSheet,
  View,
} from 'react-native';

import {
  useSafeAreaInsets,
} from 'react-native-safe-area-context';

import {
  StatusCard,
  getOrderContent,
  getReferralContent,
} from '@/components/blocks/StatusCard';

import {
  StatusDetailSheet,
} from '@/components/blocks/StatusDetailSheet';

import {
  StatusSteps,
} from '@/components/blocks/StatusSteps';

import {
  SimulationNotice,
} from '@/components/blocks/SimulationNotice';

import { Button } from '@/components/ui/Button';
import { Text } from '@/components/ui/Text';

import {
  createStatusData,
  getInitialDetail,
  type StatusData,
  type StatusDetail,
  type StatusWarning,
  type OrderStatusData,
} from '@/data/status';

import { formatRupiah } from '@/lib/money';

import {
  colors,
  radius,
  sizes,
  spacing,
} from '@/theme';

/**
 * Header tab Status.
 */
function StatusHeader({
  onSickness,
}: {
  onSickness: () => void;
}) {
  return (
    <View style={styles.header}>
      <Text
        variant="heading1"
        accessibilityRole="header">
        Status
      </Text>

      <Pressable
        onPress={onSickness}
        accessibilityRole="button"
        style={styles.sicknessButton}>

        <Image
          source={require(
            '@/assets/ilustrasi/icon/termometer.svg'
          )}
          style={styles.sicknessIcon}
          tintColor={colors.emergency}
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
 * Peringatan MERAH atau reaksi makanan.
 */
function StatusWarningBanner({
  warning,
}: {
  warning: StatusWarning;
}) {
  if (!warning) {
    return null;
  }

  if (warning === 'reaction') {
    return (
      <View style={styles.reactionBanner}>
        <Image
          source={require(
            '@/assets/ilustrasi/icon/silang.svg'
          )}
          style={styles.warningIcon}
          tintColor={colors.statusReactionIcon}
          contentFit="contain"
          accessible={false}
        />

        <Text
          variant="bodyBold"
          color="textOnDark"
          style={styles.warningText}>
          Jangan berikan kembung kepada anak.
        </Text>
      </View>
    );
  }

  return (
    <Pressable
      accessibilityRole="button"
      onPress={() => router.push('/darurat')}
      style={styles.emergencyBanner}>

      <Image
        source={require(
          '@/assets/ilustrasi/icon/peringatan.svg'
        )}
        style={styles.warningIcon}
        tintColor={colors.textOnDark}
        contentFit="contain"
        accessible={false}
      />

      <Text
        variant="bodyBold"
        color="textOnDark"
        style={styles.warningText}>
        Anak perlu diperiksa sekarang
      </Text>

      <Image
        source={require(
          '@/assets/ilustrasi/icon/lanjut.svg'
        )}
        style={styles.warningArrow}
        tintColor={colors.textOnDark}
        contentFit="contain"
        accessible={false}
      />
    </Pressable>
  );
}

function LastUpdated({
  time,
}: {
  time: string;
}) {
  return (
    <View style={styles.updatedRow}>
      <Image
        source={require(
          '@/assets/ilustrasi/icon/jam.svg'
        )}
        style={styles.updatedIcon}
        tintColor={colors.text}
        contentFit="contain"
        accessible={false}
      />

      <Text variant="captionBold">
        Diperbarui pukul {time}
      </Text>
    </View>
  );
}

/**
 * Empty state S-15.
 */
function EmptyStatus() {
  return (
    <View style={styles.emptyContainer}>
      <Image
        source={require(
          '@/assets/ilustrasi/gambar/belum-ada-pesanan.svg'
        )}
        style={styles.emptyImage}
        contentFit="contain"
        accessible={false}
      />

      <Text
        variant="heading1"
        style={styles.centerText}>
        Belum ada pesanan
      </Text>
    </View>
  );
}

/**
 * Kelompokkan pesanan berdasarkan
 * tanggal pengambilan.
 */
function groupOrders(
  orders: OrderStatusData[],
) {
  const groups: {
    dateLabel: string;
    orders: OrderStatusData[];
  }[] = [];

  for (const order of orders) {
    const existing = groups.find(
      (group) =>
        group.dateLabel === order.dateLabel,
    );

    if (existing) {
      existing.orders.push(order);
    } else {
      groups.push({
        dateLabel: order.dateLabel,
        orders: [order],
      });
    }
  }

  return groups;
}

/**
 * S-15 Status.
 *
 * FRONTEND PREVIEW ONLY.
 *
 * Semua perubahan status di layar
 * merupakan simulasi lokal.
 */
export default function StatusScreen() {
  const insets = useSafeAreaInsets();

  const { preview } = useLocalSearchParams<{
    preview?: string;
  }>();

  const [data, setData] = useState<StatusData>(
    () => createStatusData(preview ?? 'empty'),
  );

  const [detail, setDetail] = useState<StatusDetail>(
    () => getInitialDetail(preview),
  );

  const [previousPreview, setPreviousPreview] = useState(preview);
  if (preview !== previousPreview) {
    setPreviousPreview(preview);
    setData(
      createStatusData(preview ?? 'empty'),
    );

    setDetail(
      getInitialDetail(preview),
    );
  }

  const isEmpty =
    !data.referral &&
    data.orders.length === 0;

  const hasWarning = data.warning !== null;

  const selectedOrder =
    detail?.type === 'order'
      ? data.orders.find(
          (order) => order.id === detail.id,
        )
      : undefined;

  const groups = groupOrders(data.orders);

  function closeDetail() {
    setDetail(null);
  }

  function openSicknessCheck() {
    if (data.warning === 'emergency') {
      router.push('/darurat');
      return;
    }

    router.push('/periksa/bahaya');
  }

  function openSummary() {
    closeDetail();

    router.push('/ringkasan');
  }

  function openMenu() {
    router.navigate('/menu');
  }

  /**
   * Simulasi penarikan rujukan.
   *
   * Tidak memanggil API.
   */
  function withdrawReferral() {
    setData((previous) => ({
      ...previous,

      referral: previous.referral
        ? {
            ...previous.referral,
            status: 'withdrawn',
          }
        : null,
    }));

    closeDetail();
  }

  /**
   * Pesanan siap tidak dapat
   * dibatalkan langsung.
   */
  function cancelOrder(id: string) {
    const order = data.orders.find(
      (item) => item.id === id,
    );

    if (!order) {
      return;
    }

    if (order.status === 'ready') {
      Alert.alert(
        'Sudah disiapkan',
        'Datang ke warung untuk membatalkan.',
      );

      return;
    }

    if (
      order.status !== 'waiting' &&
      order.status !== 'accepted'
    ) {
      return;
    }

    setData((previous) => ({
      ...previous,

      orders: previous.orders.map((item) =>
        item.id === id
          ? {
              ...item,
              status: 'cancelled',
              cancellationReason:
                'Pakai daftar belanja',
            }
          : item,
      ),
    }));

    closeDetail();
  }

  /**
   * Lewati bahan habis atau harga naik.
   * Pesanan warung lain tetap berjalan.
   */
  function continueWithout(id: string) {
    setData((previous) => ({
      ...previous,

      orders: previous.orders.map((order) =>
        order.id === id &&
        (
          order.status === 'outOfStock' ||
          order.status === 'priceIncreased'
        )
          ? {
              ...order,
              status: 'skipped',
            }
          : order,
      ),
    }));

    closeDetail();
  }

  function renderReferral() {
    const referral = data.referral;

    if (!referral) {
      return null;
    }

    return (
      <StatusCard
        {...getReferralContent(referral)}
        onPress={() =>
          setDetail({ type: 'referral' })
        }>

        <StatusSteps status={referral.status} />

      </StatusCard>
    );
  }

  function renderOrder(order: OrderStatusData) {
    const canSkip =
      order.status === 'outOfStock' ||
      order.status === 'priceIncreased';

    return (
      <StatusCard
        key={order.id}
        {...getOrderContent(order)}
        topperColor={order.color}
        onPress={() =>
          setDetail({
            type: 'order',
            id: order.id,
          })
        }
        onContinue={
          canSkip
            ? () => continueWithout(order.id)
            : undefined
        }
      />
    );
  }

  function renderReferralDetail() {
    const referral = data.referral;

    if (
      detail?.type !== 'referral' ||
      !referral
    ) {
      return null;
    }

    const content =
      getReferralContent(referral);

    const withdrawn =
      referral.status === 'withdrawn';

    const description =
      referral.status === 'unsent'
        ? 'Tunjukkan ringkasan kepada petugas.'
        : withdrawn
          ? 'Ringkasan tetap tersedia di HP ini.'
          : `Kode ${referral.code}. ${
              content.description ?? ''
            }`;

    return (
      <StatusDetailSheet
        visible
        title={content.title}
        description={description}
        onClose={closeDetail}
        showCloseLink>

        <Button
          label="Tunjukkan ringkasan"
          onPress={openSummary}
        />

        {!withdrawn && (
          <Button
            label="Tarik rujukan"
            variant="emergencyOutline"
            onPress={withdrawReferral}
          />
        )}

      </StatusDetailSheet>
    );
  }

  function renderOrderDetail() {
    if (!selectedOrder) {
      return null;
    }

    const order = selectedOrder;
    const content = getOrderContent(order);

    const canCancel =
      order.status === 'waiting' ||
      order.status === 'accepted';

    const canSkip =
      order.status === 'outOfStock' ||
      order.status === 'priceIncreased';

    let description =
      `${order.item}, ${formatRupiah(order.total)}.`;

    if (order.status === 'waiting') {
      description +=
        ` Dijawab paling lambat ${order.deadline}.`;
    }

    if (order.status === 'ready') {
      description +=
        ` Kode ${order.code}. Ambil ${order.dateLabel}.`;
    }

    if (
      order.status === 'cancelled' ||
      order.status === 'skipped' ||
      order.status === 'unsent' ||
      canSkip
    ) {
      description +=
        ` ${content.description ?? ''}.`;
    }

    return (
      <StatusDetailSheet
        visible
        title={content.title}
        description={description}
        onClose={closeDetail}>

        <Button
          label="Tutup"
          onPress={closeDetail}
        />

        {canCancel && (
          <Button
            label="Batalkan pesanan"
            variant="emergencyOutline"
            onPress={() => cancelOrder(order.id)}
          />
        )}

        {canSkip && (
          <Button
            label="Lanjut tanpa ini"
            variant="secondary"
            onPress={() =>
              continueWithout(order.id)
            }
          />
        )}

      </StatusDetailSheet>
    );
  }

  return (
    <View
      style={[
        styles.screen,
        { paddingTop: insets.top },
      ]}>

      <StatusBar style="dark" />

      <View style={styles.column}>

        {/* Peringatan tetap berada di atas */}

        <StatusWarningBanner
          warning={data.warning}
        />

        <StatusHeader
          onSickness={openSicknessCheck}
        />

        <ScrollView
          style={styles.scroll}
          contentContainerStyle={[
            styles.scrollContent,
            isEmpty && styles.emptyScrollContent,
          ]}
          showsVerticalScrollIndicator={false}
          bounces={false}>

          {/* Kosong */}

          {isEmpty ? (
            <EmptyStatus />
          ) : (
            <>
              {data.lastUpdated && (
                <LastUpdated
                  time={data.lastUpdated}
                />
              )}

              {/* Darurat dan sesudah reaksi */}

              {hasWarning ? (
                <>
                  {data.orders.map(renderOrder)}

                  {renderReferral()}
                </>
              ) : (
                <>
                  {/* Rujukan normal di atas */}

                  {renderReferral()}

                  {/* Pesanan per tanggal */}

                  {groups.map((group) => (
                    <View
                      key={group.dateLabel}
                      style={styles.group}>

                      <Text variant="heading3">
                        Ambil {group.dateLabel}
                      </Text>

                      <View style={styles.orders}>
                        {group.orders.map(renderOrder)}
                      </View>

                    </View>
                  ))}

                  {data.orders.length > 0 && (
                    <SimulationNotice
                      message={
                        'Simulasi. Tidak ada warung sungguhan.'
                      }
                    />
                  )}
                </>
              )}
            </>
          )}

        </ScrollView>

        {/* Tombol empty state di atas bottom nav */}

        {isEmpty && (
          <View style={styles.emptyFooter}>
            <Button
              label="Lihat menu"
              onPress={openMenu}
            />
          </View>
        )}

      </View>

      {renderReferralDetail()}
      {renderOrderDetail()}

    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    alignItems: 'center',
    backgroundColor: colors.statusBackground,
  },

  column: {
    flex: 1,
    width: '100%',
    maxWidth: sizes.maxContentWidth,
  },

  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',

    paddingHorizontal: spacing[20],
    paddingVertical: spacing[8],

    gap: spacing[8],
  },

  sicknessButton: {
    minHeight: 48,

    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',

    backgroundColor: colors.sheet,
    borderRadius: radius.input,

    paddingHorizontal: spacing[12],
    paddingVertical: spacing[8],

    gap: spacing[8],
  },

  sicknessIcon: {
    width: 20,
    height: 20,
  },

  scroll: {
    flex: 1,
  },

  scrollContent: {
    flexGrow: 1,

    paddingHorizontal: spacing[16],
    paddingTop: spacing[8],
    paddingBottom: spacing[20],

    gap: spacing[12],
  },

  group: {
    gap: spacing[12],
    marginTop: spacing[8],
  },

  orders: {
    gap: spacing[12],
  },

  emergencyBanner: {
    minHeight: 64,

    flexDirection: 'row',
    alignItems: 'center',

    backgroundColor: colors.emergency,

    paddingHorizontal: spacing[16],
    paddingVertical: spacing[12],

    gap: spacing[12],
  },

  reactionBanner: {
    minHeight: 64,

    flexDirection: 'row',
    alignItems: 'center',

    backgroundColor: colors.statusReactionBanner,

    paddingHorizontal: spacing[16],
    paddingVertical: spacing[8],

    gap: spacing[12],
  },

  warningIcon: {
    width: 32,
    height: 32,
  },

  warningText: {
    flex: 1,
  },

  warningArrow: {
    width: 20,
    height: 20,
  },

  updatedRow: {
    flexDirection: 'row',
    alignItems: 'center',

    gap: spacing[8],
  },

  updatedIcon: {
    width: 18,
    height: 18,
  },

  emptyScrollContent: {
    justifyContent: 'center',
  },

  emptyContainer: {
    alignItems: 'center',
    justifyContent: 'center',

    gap: spacing[24],

    paddingBottom: spacing[24],
  },

  emptyImage: {
    width: 264,
    height: 206,
  },

  emptyFooter: {
    backgroundColor: colors.sheet,

    paddingHorizontal: spacing[16],
    paddingTop: spacing[12],
    paddingBottom: spacing[12],
  },

  centerText: {
    textAlign: 'center',
  },
});