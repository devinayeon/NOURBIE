import type { ColorRole } from '@/theme';

import { weeklyMenu } from './weeklyMenu';
import { getRecipeById } from './recipes';
import { shoppingDays } from './order';

export type TodayState =
  | 'active'
  | 'empty'
  | 'upcoming'
  | 'locked'
  | 'demo';

export type MealPeriod =
  | 'morning'
  | 'snack'
  | 'lunch'
  | 'afternoon';

export type TodayMeal = {
  id: MealPeriod;
  label: string;
  recipeId: string;
  name: string;
  description: string;
  image: number;
  color: ColorRole;
};

/**
 * FRONTEND PREVIEW ONLY.
 *
 * Data sajian untuk slicing S-18.
 * Bukan hasil solver atau rekomendasi klinis.
 */

const morningMeal = weeklyMenu[0];
const morningRecipe = getRecipeById(morningMeal.id);

export const todayMeals: readonly TodayMeal[] = [
  {
    id: 'morning',
    label: 'Pagi',
    recipeId: morningMeal.id,
    name: morningRecipe?.name ?? morningMeal.name,
    description: 'Cincang lunak, satu porsi',
    image: morningMeal.image,
    color: 'todayMorning',
  },
  {
    id: 'snack',
    label: 'Selingan',
    recipeId: 'pisang-lumat',
    name: 'Pisang lumat',
    description: 'Rincian resep belum tersedia',
    image: require(
      '@/assets/ilustrasi/hidangan/pisang-lumat.svg'
    ),
    color: 'todaySnack',
  },
  {
    id: 'lunch',
    label: 'Siang',
    recipeId: weeklyMenu[1].id,
    name: weeklyMenu[1].name,
    description: 'Rincian resep belum tersedia',
    image: weeklyMenu[1].image,
    color: 'todayLunch',
  },
  {
    id: 'afternoon',
    label: 'Sore',
    recipeId: weeklyMenu[2].id,
    name: weeklyMenu[2].name,
    description: 'Rincian resep belum tersedia',
    image: weeklyMenu[2].image,
    color: 'todayAfternoon',
  },
];

const pickup = shoppingDays[0];

export const todayPickup = {
  shopCount: pickup.shops.length,

  total: pickup.shops.reduce(
    (total, shop) =>
      total +
      shop.items.reduce(
        (subtotal, item) =>
          subtotal + item.price,
        0,
      ),
    0,
  ),
};

export function getTodayState(
  preview?: string,
): TodayState {
  switch (preview) {
    case 'empty':
    case 'upcoming':
    case 'locked':
    case 'demo':
    case 'active':
      return preview;

    default:
      return 'empty';
  }
}