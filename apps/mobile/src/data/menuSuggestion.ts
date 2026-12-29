import { weeklyBudget, weeklyMenu } from './weeklyMenu';

export const MAX_MENU_REQUEST_LENGTH = 300;
export const AI_TIMEOUT_MS = 8_000;

export const exampleMenuRequest =
  'Ganti ikan hari Kamis. Di rumah masih ada bayam.';

export type QuickMenuOptionId =
  | 'withoutFish'
  | 'cheaper'
  | 'ownedIngredients';

export type OwnedIngredient = {
  ingredientId: string;
  name: string;
  amount: number;
  unit: string;
};

/**
 * Subset perubahan yang digunakan S-12.
 * Tipe API final nantinya berasal dari OpenAPI.
 */
export type MenuConstraintChange =
  | {
      jenis: 'HINDARI_BAHAN';
      nilai: string;
    }
  | {
      jenis: 'HINDARI_BAHAN_KELOMPOK';
      nilai: string;
    }
  | {
      jenis: 'UBAH_ANGGARAN';
      nilai: number;
    }
  | {
      jenis: 'SUDAH_PUNYA';
      bahan: string;
      jumlah: number;
      satuan: string;
    };

/**
 * Teks dan perubahan merupakan dua alternatif.
 * Tidak boleh dikirim bersamaan.
 */
export type MenuChangeInput =
  | {
      teks: string;
      perubahan?: never;
    }
  | {
      perubahan: MenuConstraintChange[];
      teks?: never;
    };

export type MenuChangeRequest = {
  rencana_id: string;
  triase_berlaku_sampai: string;
} & MenuChangeInput;

export type UnderstoodChange = {
  id: string;
  label: string;
  change?: MenuConstraintChange;
};

export type ComparisonMeal = {
  id: string;
  label: string;
  name: string;
  price: number;
  image: number;
};

export type MenuComparison = {
  selisih_rp: number;
  hari_hewani: [number, number];
  bahan_keluar: string[];
  bahan_masuk: string[];
};

export type MenuFeasibility =
  | 'CUKUP'
  | 'SEBAGIAN'
  | 'TIDAK_LAYAK'
  | 'KATALOG_KURANG';

/**
 * Subset respons untuk perubahan menu biasa.
 *
 * Respons terkait tanda bahaya dan alergi
 * nantinya ditangani berdasarkan skema final.
 */
export type MenuInterpretationResponse = {
  dipahami: MenuConstraintChange[];
  tidak_dipahami: string[];
  tanda_bahaya: boolean;

  usulan: {
    rencana_id: string;
    status_kelayakan: MenuFeasibility;
    banding: MenuComparison;
  } | null;

  sumber_tafsir: string;
};

/**
 * View model halaman usulan.
 * Digunakan bersama oleh jalur AI dan pilihan cepat.
 */
export type MenuSuggestion = {
  source: 'AI' | 'QUICK';

  understood: UnderstoodChange[];
  notUnderstood: string[];

  previous: ComparisonMeal | null;
  suggested: ComparisonMeal | null;

  weeklyTotal: number | null;
  comparison: MenuComparison | null;
  feasibility: MenuFeasibility | null;

  allergyNotice: string | null;

  isDemo: boolean;
  canApply: boolean;
  unavailableMessage: string | null;
};

export const currentDailyBudget = Math.round(
  weeklyBudget.limit / weeklyMenu.length,
);

export const quickMenuOptions = [
  {
    id: 'withoutFish',
    label: 'Tanpa ikan',
    image: require(
      '@/assets/ilustrasi/bahan/kembung.svg'
    ),
    color: 'menuQuickNoFish',
  },
  {
    id: 'cheaper',
    label: 'Lebih murah',
    image: require(
      '@/assets/ilustrasi/bahan/tahu.svg'
    ),
    color: 'menuQuickCheaper',
  },
  {
    id: 'ownedIngredients',
    label: 'Sudah punya bahan',
    image: require(
      '@/assets/ilustrasi/bahan/bayam.svg'
    ),
    color: 'menuQuickOwned',
  },
] as const;

/**
 * Katalog terbatas untuk preview frontend.
 *
 * Kode telur_ayam mengikuti contoh API.
 * Kode lain masih perlu dicocokkan
 * dengan katalog backend final.
 */
export const stockIngredientOptions = [
  {
    id: 'beras',
    name: 'Beras',
    units: ['gram', 'sdm'],
    image: require(
      '@/assets/ilustrasi/bahan/beras.svg'
    ),
  },
  {
    id: 'telur_ayam',
    name: 'Telur',
    units: ['butir'],
    image: require(
      '@/assets/ilustrasi/bahan/telur.svg'
    ),
  },
  {
    id: 'bayam',
    name: 'Bayam',
    units: ['gram', 'lembar'],
    image: require(
      '@/assets/ilustrasi/bahan/bayam.svg'
    ),
  },
  {
    id: 'wortel',
    name: 'Wortel',
    units: ['gram', 'buah'],
    image: require(
      '@/assets/ilustrasi/bahan/wortel.svg'
    ),
  },
  {
    id: 'tahu',
    name: 'Tahu',
    units: ['gram', 'potong'],
    image: require(
      '@/assets/ilustrasi/bahan/tahu.svg'
    ),
  },
  {
    id: 'tempe',
    name: 'Tempe',
    units: ['gram', 'potong'],
    image: require(
      '@/assets/ilustrasi/bahan/tempe.svg'
    ),
  },
  {
    id: 'kembung',
    name: 'Kembung',
    units: ['gram', 'ekor'],
    image: require(
      '@/assets/ilustrasi/bahan/kembung.svg'
    ),
  },
] as const;

export const menuEditIllustrations = [
  {
    id: 'left',
    image: require(
      '@/assets/ilustrasi/hidangan/nasi-tim-telur-wortel.svg'
    ),
  },
  {
    id: 'center',
    image: require(
      '@/assets/ilustrasi/hidangan/bubur-tempe-labu.svg'
    ),
  },
  {
    id: 'right',
    image: require(
      '@/assets/ilustrasi/hidangan/nasi-tim-tahu-bayam.svg'
    ),
  },
] as const;

const originalMeal = weeklyMenu[0];

export const previousMeal: ComparisonMeal = {
  id: originalMeal.id,
  label: 'Menu lama',
  name: originalMeal.name,
  price: originalMeal.price,
  image: originalMeal.image,
};

export const suggestedMeal: ComparisonMeal = {
  id: 'nasi-tim-tahu-bayam',
  label: originalMeal.dateLabel,
  name: 'Nasi tim tahu bayam',
  price: 15_700,
  image: require(
    '@/assets/ilustrasi/hidangan/nasi-tim-tahu-bayam.svg'
  ),
};

export const suggestedWeeklyTotal =
  weeklyBudget.total -
  previousMeal.price +
  suggestedMeal.price;

export const exampleAllergyNotice =
  'Tetap tanpa udang.';

export const exampleUnderstoodChanges:
  UnderstoodChange[] = [
    {
      id: 'without-fish-thursday',
      label: 'Kamis tanpa ikan',
    },
    {
      id: 'owned-spinach',
      label: 'Bayam di rumah',
    },
  ];

/**
 * Data contoh asli dari Figma.
 * Bukan rencana yang sudah divalidasi.
 */
export const exampleSuggestion: MenuSuggestion = {
  source: 'AI',

  understood: exampleUnderstoodChanges,
  notUnderstood: [],

  previous: previousMeal,
  suggested: suggestedMeal,

  weeklyTotal: suggestedWeeklyTotal,

  comparison: null,
  feasibility: null,

  allergyNotice: exampleAllergyNotice,

  isDemo: true,
  canApply: false,
  unavailableMessage: null,
};

function getIngredientName(
  ingredientId: string,
): string {
  const ingredient =
    stockIngredientOptions.find(
      (item) => item.id === ingredientId,
    );

  return ingredient?.name ?? ingredientId;
}

/**
 * Format perubahan untuk chip.
 */
export function getChangeLabel(
  change: MenuConstraintChange,
): string {
  switch (change.jenis) {
    case 'HINDARI_BAHAN':
      return `Tanpa ${getIngredientName(
        change.nilai,
      ).toLowerCase()}`;

    case 'HINDARI_BAHAN_KELOMPOK':
      return `Tanpa ${change.nilai.toLowerCase()}`;

    case 'UBAH_ANGGARAN':
      return `Anggaran Rp${change.nilai.toLocaleString(
        'id-ID',
      )} per hari`;

    case 'SUDAH_PUNYA':
      return `${change.jumlah} ${change.satuan} ${getIngredientName(
        change.bahan,
      ).toLowerCase()} di rumah`;
  }
}

/**
 * Membuat chip dari perubahan terstruktur.
 */
export function createUnderstoodChanges(
  changes: readonly MenuConstraintChange[],
): UnderstoodChange[] {
  return changes.map((change, index) => ({
    id: `${change.jenis}-${index}`,
    label: getChangeLabel(change),
    change,
  }));
}

/**
 * Membentuk input pilihan cepat.
 * Tidak melibatkan teks bebas.
 */
export function createQuickMenuInput(
  option: QuickMenuOptionId,
  dailyBudget: number,
  ingredients: OwnedIngredient[] = [],
): MenuChangeInput {
  switch (option) {
    case 'withoutFish':
      return {
        perubahan: [
          {
            jenis: 'HINDARI_BAHAN_KELOMPOK',
            nilai: 'IKAN',
          },
        ],
      };

    case 'cheaper':
      return {
        perubahan: [
          {
            jenis: 'UBAH_ANGGARAN',
            nilai: Math.round(
              dailyBudget * 0.8,
            ),
          },
        ],
      };

    case 'ownedIngredients':
      return {
        perubahan: ingredients.map(
          (ingredient) => ({
            jenis: 'SUDAH_PUNYA',
            bahan: ingredient.ingredientId,
            jumlah: ingredient.amount,
            satuan: ingredient.unit,
          }),
        ),
      };
  }
}

/**
 * Membentuk payload API.
 * ID rencana dan masa berlaku berasal dari
 * state aplikasi ketika backend terintegrasi.
 */
export function createMenuChangeRequest(
  planId: string,
  triageExpiresAt: string,
  input: MenuChangeInput,
): MenuChangeRequest {
  return {
    rencana_id: planId,
    triase_berlaku_sampai: triageExpiresAt,
    ...input,
  };
}

export function isTextMenuInput(
  input: MenuChangeInput,
): input is { teks: string; perubahan?: never } {
  return typeof input.teks === 'string';
}

/**
 * Simulasi frontend.
 *
 * Tidak menjalankan AI, solver,
 * atlas, maupun pemeriksaan klinis.
 *
 * Permintaan Figma menggunakan fixture asli.
 * Pilihan lain menampilkan perubahan sebenarnya,
 * tetapi tidak mengarang hasil menu atau harga.
 */
export function createPreviewSuggestion(
  input: MenuChangeInput,
): MenuSuggestion | null {
  if (isTextMenuInput(input)) {
    const isExample =
      input.teks.trim().toLowerCase() ===
      exampleMenuRequest.toLowerCase();

    if (isExample) {
      return {
        ...exampleSuggestion,
        understood: [
          ...exampleSuggestion.understood,
        ],
      };
    }

    return null;
  }

  return {
    source: 'QUICK',

    understood: createUnderstoodChanges(
      input.perubahan,
    ),

    notUnderstood: [],

    previous: previousMeal,
    suggested: null,

    weeklyTotal: null,
    comparison: null,
    feasibility: null,

    allergyNotice: null,

    isDemo: true,
    canApply: false,

    unavailableMessage:
      'Menu usulan belum tersedia.',
  };
}
