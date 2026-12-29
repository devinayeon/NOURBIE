import type { ColorRole } from '@/theme';
import type { NutritionResult } from '@/components/blocks/NutritionSummary';

export type DateTabPosition =
  | 'left'
  | 'center'
  | 'right';

export type MenuDay = {
  id: string;
  dateLabel: string;
  name: string;
  price: number;
  shoppingDay: boolean;
  color: ColorRole;
  tabPosition: DateTabPosition;
  image: number;
};

/**
 * Data DUMMY S-10 berdasarkan desain Figma.
 * Bukan hasil penyusunan menu atau pemeriksaan gizi.
 */
export const weeklyMenu: MenuDay[] = [
  {
    id: 'bubur-kembung-bayam',
    dateLabel: 'Kam 24',
    name: 'Bubur kembung bayam',
    price: 19_200,
    shoppingDay: true,
    color: 'menuDayBlue',
    tabPosition: 'left',
    image: require('@/assets/ilustrasi/hidangan/bubur-kembung-bayam.svg'),
  },
  {
    id: 'nasi-tim-telur-wortel',
    dateLabel: 'Jum 25',
    name: 'Nasi tim telur wortel',
    price: 16_500,
    shoppingDay: false,
    color: 'menuDayYellow',
    tabPosition: 'center',
    image: require('@/assets/ilustrasi/hidangan/nasi-tim-telur-wortel.svg'),
  },
  {
    id: 'bubur-tempe-labu',
    dateLabel: 'Sab 26',
    name: 'Bubur tempe labu kuning',
    price: 15_900,
    shoppingDay: false,
    color: 'menuDayGreen',
    tabPosition: 'right',
    image: require('@/assets/ilustrasi/hidangan/bubur-tempe-labu.svg'),
  },
  {
    id: 'nasi-tim-hati-ayam',
    dateLabel: 'Min 27',
    name: 'Nasi tim hati ayam telur wortel',
    price: 20_100,
    shoppingDay: true,
    color: 'menuDayPink',
    tabPosition: 'left',
    image: require('@/assets/ilustrasi/hidangan/nasi-tim-hati-ayam.svg'),
  },
  {
    id: 'nasi-tim-tahu-bayam',
    dateLabel: 'Sen 28',
    name: 'Nasi tim tahu bayam',
    price: 17_000,
    shoppingDay: false,
    color: 'menuDayLime',
    tabPosition: 'center',
    image: require('@/assets/ilustrasi/hidangan/nasi-tim-tahu-bayam.svg'),
  },
  {
    id: 'nasi-tim-telur-tempe',
    dateLabel: 'Sel 29',
    name: 'Nasi tim telur tempe tomat',
    price: 16_800,
    shoppingDay: false,
    color: 'menuDayOrange',
    tabPosition: 'right',
    image: require('@/assets/ilustrasi/hidangan/nasi-tim-telur-tempe.svg'),
  },
  {
    id: 'bubur-tahu-labu',
    dateLabel: 'Rab 30',
    name: 'Bubur tahu labu kuning',
    price: 16_300,
    shoppingDay: false,
    color: 'menuDayPurple',
    tabPosition: 'left',
    image: require('@/assets/ilustrasi/hidangan/bubur-tahu-labu.svg'),
  },
];

export const weeklyBudget = {
  limit: 126_000,
  priceDate: '21 Des',
  total: weeklyMenu.reduce(
    (total, day) => total + day.price,
    0,
  ),
};

export const averageDailyCost = Math.round(
  weeklyBudget.total / weeklyMenu.length,
);

export const nutritionResults: NutritionResult = {
  energy: 'adequate',
  protein: 'adequate',
  zinc: 'adequate',
  iron: 'insufficient',
};

export const nutritionDescription =
  'Zat besi belum cukup. Tanyakan ke petugas gizi, termasuk soal Taburia atau makanan terfortifikasi.';

export const fallbackMenu = weeklyMenu.slice(0, 3);
