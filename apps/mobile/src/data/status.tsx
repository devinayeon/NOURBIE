import type { ColorRole } from '@/theme';

export type ReferralStatus =
  | 'sent'
  | 'opened'
  | 'followedUp'
  | 'completed'
  | 'unsent'
  | 'withdrawn';

export type OrderStatus =
  | 'ready'
  | 'waiting'
  | 'accepted'
  | 'outOfStock'
  | 'priceIncreased'
  | 'skipped'
  | 'cancelled'
  | 'unsent';

export type StatusWarning =
  | 'emergency'
  | 'reaction'
  | null;

export type ReferralData = {
  code: string;
  status: ReferralStatus;
};

export type OrderStatusData = {
  id: string;
  shop: string;
  color: ColorRole;
  status: OrderStatus;
  dateLabel: string;
  item: string;
  total: number;
  code?: string;
  deadline?: string;
  cancellationReason?: string;
  newPrice?: number;
};

export type StatusData = {
  referral: ReferralData | null;
  orders: OrderStatusData[];
  warning: StatusWarning;
  lastUpdated: string | null;
};

export type StatusDetail =
  | { type: 'referral' }
  | { type: 'order'; id: string }
  | null;

export const referralSteps = [
  { id: 'sent', label: 'Terkirim' },
  { id: 'opened', label: 'Dibuka' },
  { id: 'followedUp', label: 'Ditindak-\nlanjuti' },
  { id: 'completed', label: 'Selesai' },
] as const;

const vegetableOrder: OrderStatusData = {
  id: 'vegetable',
  shop: 'Warung Sayur Bu Rina',
  color: 'shopVegetable',
  status: 'ready',
  dateLabel: 'Kam 24 Des',
  item: 'Bayam 1 ikat, wortel 250 g, labu kuning 500 g',
  total: 13_000,
  code: 'NB-7K2M',
};

const eggOrder: OrderStatusData = {
  id: 'egg',
  shop: 'Peternak Telur Barokah',
  color: 'shopEgg',
  status: 'waiting',
  dateLabel: 'Kam 24 Des',
  item: 'Telur ayam 4 butir',
  total: 8_800,
  deadline: '16.05',
};

const fishOrder: OrderStatusData = {
  id: 'fish',
  shop: 'Lapak Ikan Pak Dedi',
  color: 'shopFish',
  status: 'outOfStock',
  dateLabel: 'Kam 24 Des',
  item: 'Kembung 250 g',
  total: 10_500,
};

export function createStatusData(
  preview?: string,
): StatusData {
  const base: StatusData = {
    referral: {
      code: 'RJ-3F9Q',
      status: 'sent',
    },
    orders: [
      { ...vegetableOrder },
      { ...eggOrder },
      { ...fishOrder },
    ],
    warning: null,
    lastUpdated: null,
  };

  switch (preview) {
    case 'empty':
      return {
        referral: null,
        orders: [],
        warning: null,
        lastUpdated: null,
      };

    case 'emergency':
      return {
        referral: {
          code: 'RJ-3F9Q',
          status: 'unsent',
        },
        orders: [
          {
            ...fishOrder,
            status: 'cancelled',
            cancellationReason: 'Periksakan anak dulu',
          },
        ],
        warning: 'emergency',
        lastUpdated: '09.10',
      };

    case 'reaction':
      return {
        referral: null,
        orders: [
          {
            ...fishOrder,
            status: 'cancelled',
            cancellationReason: 'Jangan beli kembung',
          },
          {
            ...vegetableOrder,
            status: 'unsent',
          },
        ],
        warning: 'reaction',
        lastUpdated: '09.10',
      };

    case 'referral-withdrawn':
      return {
        ...base,
        referral: {
          code: 'RJ-3F9Q',
          status: 'withdrawn',
        },
        orders: [
          { ...vegetableOrder },
          { ...eggOrder },
        ],
      };

    case 'order-cancelled':
      return {
        ...base,
        orders: [
          { ...vegetableOrder },
          {
            ...eggOrder,
            status: 'cancelled',
            cancellationReason: 'Pakai daftar belanja',
          },
        ],
      };

    case 'continue-without':
      return {
        ...base,
        orders: [
          { ...vegetableOrder },
          { ...eggOrder },
          {
            ...fishOrder,
            status: 'skipped',
          },
        ],
      };

    case 'price-increased':
      return {
        ...base,
        orders: [
          { ...vegetableOrder },
          { ...eggOrder },
          {
            ...fishOrder,
            status: 'priceIncreased',
            newPrice: 12_000,
          },
        ],
      };

    default:
      return base;
  }
}

export function getInitialDetail(
  preview?: string,
): StatusDetail {
  if (preview === 'referral-detail') {
    return { type: 'referral' };
  }

  if (preview === 'order-detail') {
    return {
      type: 'order',
      id: 'egg',
    };
  }

  return null;
}