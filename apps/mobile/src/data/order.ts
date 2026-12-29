import type { ColorRole } from '@/theme';

import { weeklyBudget } from './weeklyMenu';

export type ShoppingItem = {
  id: string;
  name: string;
  quantity: string;
  price: number;
  image: number;
};

export type ShopOrder = {
  id: string;
  name: string;
  color: ColorRole;
  items: ShoppingItem[];
};

export type ShoppingDay = {
  id: string;
  dateLabel: string;
  shops: ShopOrder[];
};

const images = {
  fish: require('@/assets/ilustrasi/bahan/kembung.svg'),
  spinach: require('@/assets/ilustrasi/bahan/bayam.svg'),
  carrot: require('@/assets/ilustrasi/bahan/wortel.svg'),
  pumpkin: require('@/assets/ilustrasi/bahan/labu.svg'),
  egg: require('@/assets/ilustrasi/bahan/telur.svg'),
  rice: require('@/assets/ilustrasi/bahan/beras.svg'),
  tempe: require('@/assets/ilustrasi/bahan/tempe.svg'),
  oil: require('@/assets/ilustrasi/bahan/minyak.svg'),
  banana: require('@/assets/ilustrasi/bahan/pisang.svg'),
  liver: require('@/assets/ilustrasi/bahan/hati.svg'),
  chicken: require('@/assets/ilustrasi/bahan/ayam.svg'),
  tomato: require('@/assets/ilustrasi/bahan/tomat.svg'),
  tofu: require('@/assets/ilustrasi/bahan/tahu.svg'),
};

/**
 * Data dummy berdasarkan Figma S-14.
 * Bukan snapshot pesanan dari server.
 */
export const shoppingDays: ShoppingDay[] = [
  {
    id: 'pickup-1',
    dateLabel: 'Kam 24 Des',
    shops: [
      {
        id: 'fish',
        name: 'Lapak Ikan Pak Dedi',
        color: 'shopFish',
        items: [
          {
            id: 'kembung',
            name: 'Kembung',
            quantity: '250 g',
            price: 10_500,
            image: images.fish,
          },
        ],
      },
      {
        id: 'vegetable',
        name: 'Warung Sayur Bu Rina',
        color: 'shopVegetable',
        items: [
          {
            id: 'bayam',
            name: 'Bayam',
            quantity: '1 ikat',
            price: 3_000,
            image: images.spinach,
          },
          {
            id: 'wortel',
            name: 'Wortel',
            quantity: '250 g',
            price: 4_000,
            image: images.carrot,
          },
          {
            id: 'labu',
            name: 'Labu kuning',
            quantity: '500 g',
            price: 6_000,
            image: images.pumpkin,
          },
        ],
      },
      {
        id: 'egg',
        name: 'Peternak Telur Barokah',
        color: 'shopEgg',
        items: [
          {
            id: 'telur',
            name: 'Telur ayam',
            quantity: '4 butir',
            price: 8_800,
            image: images.egg,
          },
        ],
      },
      {
        id: 'grocery',
        name: 'Warung Sembako Sari',
        color: 'shopGrocery',
        items: [
          {
            id: 'beras',
            name: 'Beras',
            quantity: '1 kg',
            price: 14_500,
            image: images.rice,
          },
          {
            id: 'tempe',
            name: 'Tempe',
            quantity: '1 papan',
            price: 5_500,
            image: images.tempe,
          },
          {
            id: 'minyak',
            name: 'Minyak sawit',
            quantity: '200 ml',
            price: 4_000,
            image: images.oil,
          },
        ],
      },
      {
        id: 'fruit',
        name: 'Lapak Buah Bu Nining',
        color: 'shopFruit',
        items: [
          {
            id: 'pisang',
            name: 'Pisang',
            quantity: '5 buah',
            price: 7_000,
            image: images.banana,
          },
        ],
      },
    ],
  },
  {
    id: 'pickup-2',
    dateLabel: 'Min 27 Des',
    shops: [
      {
        id: 'meat',
        name: 'Kios Ayam dan Daging Pak Jaya',
        color: 'shopMeat',
        items: [
          {
            id: 'hati',
            name: 'Hati ayam',
            quantity: '250 g',
            price: 10_200,
            image: images.liver,
          },
          {
            id: 'ayam',
            name: 'Ayam potong',
            quantity: '250 g',
            price: 14_000,
            image: images.chicken,
          },
        ],
      },
      {
        id: 'egg',
        name: 'Peternak Telur Barokah',
        color: 'shopEgg',
        items: [
          {
            id: 'telur',
            name: 'Telur ayam',
            quantity: '4 butir',
            price: 8_800,
            image: images.egg,
          },
        ],
      },
      {
        id: 'vegetable',
        name: 'Warung Sayur Bu Rina',
        color: 'shopVegetable',
        items: [
          {
            id: 'bayam',
            name: 'Bayam',
            quantity: '1 ikat',
            price: 3_000,
            image: images.spinach,
          },
          {
            id: 'tomat',
            name: 'Tomat',
            quantity: '250 g',
            price: 5_000,
            image: images.tomato,
          },
        ],
      },
      {
        id: 'grocery',
        name: 'Warung Sembako Sari',
        color: 'shopGrocery',
        items: [
          {
            id: 'tahu',
            name: 'Tahu',
            quantity: '5 potong',
            price: 5_000,
            image: images.tofu,
          },
          {
            id: 'tempe',
            name: 'Tempe',
            quantity: '1 papan',
            price: 5_500,
            image: images.tempe,
          },
        ],
      },
      {
        id: 'fruit',
        name: 'Lapak Buah Bu Nining',
        color: 'shopFruit',
        items: [
          {
            id: 'pisang',
            name: 'Pisang',
            quantity: '5 buah',
            price: 7_000,
            image: images.banana,
          },
        ],
      },
    ],
  },
];

export function getShopTotal(shop: ShopOrder) {
  return shop.items.reduce(
    (total, item) => total + item.price,
    0,
  );
}

export function getShoppingDayTotal(day: ShoppingDay) {
  return day.shops.reduce(
    (total, shop) => total + getShopTotal(shop),
    0,
  );
}

export function getOrderTotal(
  days: readonly ShoppingDay[],
) {
  return days.reduce(
    (total, day) => total + getShoppingDayTotal(day),
    0,
  );
}

export const orderBudget = {
  total: getOrderTotal(shoppingDays),
  limit: weeklyBudget.limit,
  expiresAtLabel: '14.15',
};

export const orderAllergyNotice = 'Tanpa udang';

export const orderNutritionNotice =
  'Zat besi belum cukup';

export const orderPickupNotice =
  'Ambil sendiri, bayar di warung';

/**
 * Fixture perubahan harga dari Figma.
 */
export const priceChange = {
  dayId: 'pickup-1',
  shopId: 'fish',
  itemId: 'kembung',

  name: 'Kembung 250 g',
  shopName: 'Lapak Ikan Pak Dedi',

  previousPrice: shoppingDays[0].shops[0].items[0].price,
  currentPrice: 12_000,

  image: images.fish,
  color: 'shopFish' as const,
};

export const changedOrderTotal =
  orderBudget.total -
  priceChange.previousPrice +
  priceChange.currentPrice;

/**
 * Simulasi data harga baru.
 * Integrasi sebenarnya harus meminta
 * rencana dan snapshot baru dari server.
 */
export function getUpdatedShoppingDays(): ShoppingDay[] {
  return shoppingDays.map((day) => ({
    ...day,
    shops: day.shops.map((shop) => ({
      ...shop,
      items: shop.items.map((item) => ({
        ...item,
        price:
          day.id === priceChange.dayId &&
          shop.id === priceChange.shopId &&
          item.id === priceChange.itemId
            ? priceChange.currentPrice
            : item.price,
      })),
    })),
  }));
}
