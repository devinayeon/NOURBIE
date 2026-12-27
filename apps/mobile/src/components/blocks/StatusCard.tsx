import { Image } from 'expo-image';
import {
  Pressable,
  StyleSheet,
  View,
} from 'react-native';

import { ShopTopper } from '@/components/blocks/ShopCard';
import { Button } from '@/components/ui/Button';
import { Text } from '@/components/ui/Text';

import { formatRupiah } from '@/lib/money';

import {
  colors,
  radius,
  spacing,
  type ColorRole,
} from '@/theme';

import type { ReactNode } from 'react';

import type {
  OrderStatusData,
  ReferralData,
} from '@/data/status';

const icons = {
  send: require('@/assets/ilustrasi/icon/kirim.svg'),
  bag: require('@/assets/ilustrasi/icon/kantong.svg'),
  clock: require('@/assets/ilustrasi/icon/jam.svg'),
  cross: require('@/assets/ilustrasi/icon/silang.svg'),
  offline: require('@/assets/ilustrasi/icon/sinyal.svg'),
  check: require('@/assets/ilustrasi/icon/centang.svg'),
};

type StatusIcon = keyof typeof icons;

type CardContent = {
  title: string;
  description?: string;
  icon: StatusIcon;
  iconBackground: ColorRole;
};

type StatusCardProps = CardContent & {
  topperColor?: ColorRole;
  children?: ReactNode;
  onPress: () => void;
  onContinue?: () => void;
};

export function getReferralContent(
  referral: ReferralData,
): CardContent {
  const common = {
    icon: 'send',
    iconBackground: 'statusReferralChip',
  } as const;

  switch (referral.status) {
    case 'sent':
      return {
        ...common,
        title: 'Rujukan terkirim (simulasi)',
        description: 'Tetap bawa anak ke Puskesmas',
      };

    case 'opened':
      return {
        ...common,
        title: 'Dibuka petugas',
        description: 'Tetap bawa anak ke Puskesmas',
      };

    case 'followedUp':
      return {
        ...common,
        title: 'Ditindaklanjuti',
        description: 'Tetap bawa anak ke Puskesmas',
      };

    case 'completed':
      return {
        ...common,
        title: 'Rujukan selesai',
      };

    case 'withdrawn':
      return {
        ...common,
        title: 'Rujukan ditarik',
      };

    case 'unsent':
      return {
        title: 'Rujukan belum terkirim',
        description: 'Tunjukkan ringkasan ke petugas',
        icon: 'offline',
        iconBackground: 'statusWaitingChip',
      };
  }
}

export function getOrderContent(
  order: OrderStatusData,
): CardContent {
  switch (order.status) {
    case 'ready':
      return {
        title: `Siap di ${order.shop}`,
        description:
          `${formatRupiah(order.total)}. Kode ${order.code}`,
        icon: 'bag',
        iconBackground: 'statusReadyChip',
      };

    case 'waiting':
      return {
        title: `Menunggu ${order.shop}`,
        description:
          `Dijawab paling lambat ${order.deadline}`,
        icon: 'clock',
        iconBackground: 'statusWaitingChip',
      };

    case 'accepted':
      return {
        title: `${order.shop} menyanggupi`,
        description: 'Tunggu kabar siap',
        icon: 'check',
        iconBackground: 'statusReadyChip',
      };

    case 'outOfStock':
      return {
        title: 'Kembung habis',
        description: 'Bahan lain tetap jalan',
        icon: 'cross',
        iconBackground: 'statusCancelledChip',
      };

    case 'priceIncreased':
      return {
        title:
          `Kembung naik jadi ${formatRupiah(
            order.newPrice ?? order.total,
          )}`,
        description: 'Tidak dibeli',
        icon: 'cross',
        iconBackground: 'statusCancelledChip',
      };

    case 'skipped':
      return {
        title: 'Kembung tidak dibeli',
        description: 'Protein Kamis belum cukup',
        icon: 'cross',
        iconBackground: 'statusCancelledChip',
      };

    case 'cancelled':
      return {
        title: 'Pesanan dibatalkan',
        description:
          order.cancellationReason ??
          'Pakai daftar belanja',
        icon: 'cross',
        iconBackground: 'statusCancelledChip',
      };

    case 'unsent':
      return {
        title: 'Pesanan belum terkirim',
        description: 'Buka lagi saat ada sinyal',
        icon: 'offline',
        iconBackground: 'statusWaitingChip',
      };
  }
}

export function StatusCard({
  title,
  description,
  icon,
  iconBackground,
  topperColor,
  children,
  onPress,
  onContinue,
}: StatusCardProps) {
  return (
    <View style={styles.card}>
      {topperColor && (
        <ShopTopper color={topperColor} />
      )}

      <Pressable
        accessibilityRole="button"
        accessibilityLabel={
          description
            ? `${title}. ${description}`
            : title
        }
        onPress={onPress}
        style={({ pressed }) => [
          styles.main,
          pressed && styles.pressed,
        ]}>

        <View style={styles.row}>
          <View
            style={[
              styles.iconChip,
              {
                backgroundColor:
                  colors[iconBackground],
              },
            ]}>
            <Image
              source={icons[icon]}
              style={styles.icon}
              tintColor={colors.text}
              contentFit="contain"
              accessible={false}
            />
          </View>

          <View style={styles.content}>
            <Text variant="heading3">
              {title}
            </Text>

            {description && (
              <Text variant="body">
                {description}
              </Text>
            )}
          </View>

          <Image
            source={require(
              '@/assets/ilustrasi/icon/lanjut.svg'
            )}
            style={styles.arrow}
            tintColor={colors.text}
            contentFit="contain"
            accessible={false}
          />
        </View>

        {children}
      </Pressable>

      {onContinue && (
        <View style={styles.actions}>
          <Button
            label="Lanjut tanpa ini"
            variant="secondary"
            onPress={onContinue}
          />
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.sheet,
    borderRadius: radius.card,
    overflow: 'hidden',
  },

  main: {
    padding: spacing[12],
    gap: spacing[12],
  },

  row: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: spacing[12],
  },

  iconChip: {
    width: 44,
    height: 44,
    borderRadius: radius.small,

    alignItems: 'center',
    justifyContent: 'center',
  },

  icon: {
    width: 24,
    height: 24,
  },

  content: {
    flex: 1,
    minWidth: 0,
    gap: spacing[2],
  },

  arrow: {
    width: 20,
    height: 20,
    marginTop: spacing[2],
  },

  actions: {
    paddingHorizontal: spacing[12],
    paddingBottom: spacing[16],
  },

  pressed: {
    opacity: 0.75,
  },
});