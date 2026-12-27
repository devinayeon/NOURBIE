export type FoodTexture =
  | 'mashed'
  | 'softChopped'
  | 'smallPieces';

export type RecipeIngredient = {
  id: string;
  name: string;
  amount: string;
  image: number;
};

export type Recipe = {
  id: string;
  name: string;
  description: string;
  image: number;
  ingredients: readonly RecipeIngredient[];
  steps: readonly string[];
  texture: FoodTexture;
  textureAgeLabel: string;
};

export type TextureOption = {
  id: FoodTexture;
  label: string;
  image: number;
};

export const textureOptions: readonly TextureOption[] = [
  {
    id: 'mashed',
    label: 'Lumat',
    image: require('@/assets/ilustrasi/tekstur/lumat.svg'),
  },
  {
    id: 'softChopped',
    label: 'Cincang lunak',
    image: require('@/assets/ilustrasi/tekstur/cincang-lunak.svg'),
  },
  {
    id: 'smallPieces',
    label: 'Potong kecil',
    image: require('@/assets/ilustrasi/tekstur/potong-kecil.svg'),
  },
];

/**
 * Data contoh S-11 berdasarkan desain Figma.
 * Bukan hasil mesin klinis atau penyusunan resep.
 */
export const recipes: readonly Recipe[] = [
  {
    id: 'bubur-kembung-bayam',
    name: 'Bubur kembung bayam',
    description: 'Satu porsi, tanpa gula dan garam',

    image: require(
      '@/assets/ilustrasi/hidangan/bubur-kembung-bayam.svg'
    ),

    ingredients: [
      {
        id: 'rice',
        name: 'Beras',
        amount: '2 sdm',
        image: require('@/assets/ilustrasi/bahan/beras.svg'),
      },
      {
        id: 'mackerel',
        name: 'Kembung',
        amount: '1 potong',
        image: require('@/assets/ilustrasi/bahan/kembung.svg'),
      },
      {
        id: 'spinach',
        name: 'Bayam',
        amount: '5 lembar',
        image: require('@/assets/ilustrasi/bahan/bayam.svg'),
      },
      {
        id: 'carrot',
        name: 'Wortel',
        amount: '1 sdm',
        image: require('@/assets/ilustrasi/bahan/wortel.svg'),
      },
      {
        id: 'oil',
        name: 'Minyak',
        amount: '1 sdt',
        image: require('@/assets/ilustrasi/bahan/minyak.svg'),
      },
      {
        id: 'onion',
        name: 'Bawang',
        amount: '1 iris',
        image: require('@/assets/ilustrasi/bahan/bawang.svg'),
      },
    ],

    steps: [
      'Masak beras sampai jadi bubur kental.',
      'Kukus kembung. Buang semua durinya.',
      'Tumis bawang, wortel, dan bayam sampai lunak.',
      'Cincang kembung dan sayur, lalu aduk ke bubur.',
    ],

    texture: 'softChopped',
    textureAgeLabel: '9 sampai 11 bulan',
  },
];

export function getRecipeById(id: string) {
  return recipes.find((recipe) => recipe.id === id);
}
