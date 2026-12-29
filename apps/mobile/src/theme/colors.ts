import { palette } from './palette';

/**
 * Warna menurut tugasnya
 * (variabel `Peran/` di plan-dev/12-desain-ui.md).
 *
 * Komponen dan layar hanya memakai objek ini,
 * sehingga perubahan warna cukup dilakukan di satu tempat.
 */
export const colors = {
  // Teks
  text: palette.ink[1],
  textMuted: palette.ink[2],
  textOnDark: palette.neutral.white,

  // Permukaan
  sheet: palette.neutral.white,
  inputBorder: palette.neutral.border,

  // Tindakan
  actionPrimary: palette.green.leaf,
  actionPrimaryLip: palette.ink[1],
  actionDestructive: palette.red.emergency,
  emergency: palette.red.emergency,
  emergencyText: palette.red.emergencyDark,

  /** Bibir tombol Darurat. */
  emergencyLip: palette.extended.emergencyLip,

  /** Bagian bawah S-06 di bawah gambar. */
  emergencyPanel: palette.red.emergencyDark,

  /** Tirai dialog dengan keburaman 62%. */
  scrim: palette.alpha.ink62,

  // Latar tempat
  startBackground: palette.yellow.sun,
  tabToday: palette.yellow.sun,
  tabMenu: palette.green.sprout,
  tabStatus: palette.blue.sky,
  tabChild: palette.purple.yam,
  aiSuggestion: palette.purple.yam,
  sick: palette.red.tomatoLight,

  /** Latar S-02 Tanda bahaya. */
  dangerCheck: palette.blue.sky,

  /** Latar S-20 Anak sedang sakit. */
  sicknessCheck: palette.blue.sky,

  /** Latar S-04 Berat anak. */
  weighing: palette.yellow.sun,

  // Dacin S-04
  scaleNeedle: palette.red.tomato,
  scaleHub: palette.ink[1],

  // Panjang dan KMS S-19
  measuring: palette.green.matcha,
  boardLabel: palette.neutral.white,

  // Penanda langkah
  stepDone: palette.ink[1],
  stepTodo: palette.neutral.white,

  // Pilihan
  choiceSelected: palette.yellow.butter,
  choiceSelectedBorder: palette.green.leaf,
  choiceSelectedStrong: palette.yellow.sun,
  segmentSelected: palette.green.leaf,
  checkRow: palette.green.mintLight,

  // Uang belanja S-08
  moneyBackground: palette.yellow.sun,

  // Makanan anak S-07
  foodBackground: palette.green.sprout,
  allergyBackground: palette.red.tomatoLight,
  reactionTile: palette.red.tomatoLight,
  reactionTileBorder: palette.red.emergency,

  // Ringkasan petugas S-21
  summaryBackground: palette.red.tomatoLight,
  receipt: palette.neutral.white,
  answerSafe: palette.green.mint,
  answerSign: palette.red.emergency,
  answerNotAskedBorder: palette.neutral.border,

  // Hasil S-05
  dateTile: palette.ink[1],
  dateTileNumber: palette.yellow.sun,
  calendarHeader: palette.green.leaf,

  // Kartu anak S-03
  childCardAccent: palette.yellow.sun,

  // Manik minggu kehamilan S-03
  weekDone: palette.purple.yamDark,
  weekTodoBorder: palette.extended.lavender,
  weekTerm: palette.green.leaf,

  // Ilustrasi
  mascotBubble: palette.blue.sky,

  // Latar chip ikon
  chipMint: palette.green.mint,
  chipButter: palette.yellow.butter,
  chipSky: palette.blue.skyLight,
  chipTomato: palette.red.tomatoLight,
  chipCarrot: palette.orange.carrotLight,

  // Status triase
  status: {
    red: palette.red.emergency,
    orange: palette.orange.carrot,
    yellow: palette.yellow.sun,
    green: palette.green.matcha,
    gray: palette.neutral.gray,
    outOfRange: palette.blue.sky,
  },

  // Menyusun menu S-09
  menuBuildingBackground: palette.green.leaf,
  menuBudgetBackground: palette.yellow.sun,
  menuUnavailableBackground: palette.green.sprout,
  menuOfflineBackground: palette.blue.sky,
  menuCounselorBackground: palette.yellow.sun,

  // Ilustrasi dapur S-09
  menuKitchenOuterCircle: palette.green.leafLight,
  menuKitchenInnerCircle: palette.extended.forestLight,
  menuOfflineCircle: palette.extended.skySoft,

  // Perbandingan uang belanja S-09
  menuCurrentBudget: palette.orange.carrot,
  menuRequiredBudget: palette.neutral.white,
  menuBudgetBorder: palette.ink[1],

  // Tahapan penyusunan menu S-09
  menuStepCompleted: palette.green.leaf,
  menuStepActive: palette.yellow.sun,
  menuStepPending: palette.neutral.gray,
  menuStepPendingIcon: palette.neutral.border,

  // Indikator kecukupan gizi S-10
  nutritionBackground: palette.green.mintLight,
  nutritionEnergy: palette.orange.carrot,
  nutritionProtein: palette.yellow.sun,
  nutritionZinc: palette.green.matcha,
  nutritionIron: palette.red.tomato,
  nutritionAdequate: palette.ink[2],
  nutritionInsufficient: palette.red.emergency,

  // Menu 7 hari S-10
  weeklyMenuBackground: palette.green.sprout,
  weeklyMenuBudgetTrack: palette.neutral.white,
  weeklyMenuBudgetFill: palette.green.leaf,
  weeklyMenuLoadingFill: palette.green.matcha,
  weeklyMenuSkeleton: palette.neutral.gray,
  weeklyMenuSkeletonCard: palette.green.mintLight,
  weeklyMenuEmptyCircle: palette.extended.sproutSoft,

  // Warna kartu menu harian S-10
  menuDayBlue: palette.blue.sky,
  menuDayYellow: palette.yellow.sun,
  menuDayGreen: palette.extended.matchaSoft,
  menuDayPink: palette.extended.coralSoft,
  menuDayLime: palette.green.sprout,
  menuDayOrange: palette.orange.carrot,
  menuDayPurple: palette.purple.yam,

  // Menu cadangan S-10
  menuOfflineNotice: palette.yellow.butter,

  // Bottom navigation
  tabBarBackground: palette.ink[1],
  tabBarActiveText: palette.neutral.white,
  tabBarInactiveText: palette.extended.mintMuted,

  // Resep S-11
  recipeBackground: palette.blue.sky,
  recipeIngredientBackground: palette.green.mintLight,
  recipeStepBackground: palette.yellow.sun,
  recipeStepConnector: palette.yellow.sun,

  // Ubah menu S-12
  menuEditBackground: palette.purple.yam,
  menuRequestBorder: palette.purple.yamDark,
  menuPrivacyNotice: palette.purple.yamDark,
  menuPrivacyWarning: palette.yellow.sun,
  menuPreviousCard: palette.purple.yamLight,
  menuSuggestedBorder: palette.green.leaf,
  menuSuggestedDate: palette.yellow.sun,
  menuUnderstoodIcon: palette.purple.yamDark,

  // Pilihan cepat S-12
  menuQuickNoFish: palette.blue.skyLight,
  menuQuickCheaper: palette.yellow.butter,
  menuQuickOwned: palette.green.mint,

  // Kirim rujukan S-13
  referralBackground: palette.blue.sky,
  referralPaper: palette.neutral.white,
  referralEnvelope: palette.blue.sea,

  // Pemberitahuan simulasi S-13, S-14, S-15
  simulationBackground: palette.purple.yamLight,
  simulationText: palette.purple.yamDark,

  // Periksa pesanan S-14
  orderBackground: palette.green.sprout,
  orderSheet: palette.yellow.cream,
  orderPreviousPrice: palette.neutral.gray,
  orderChangedPrice: palette.orange.carrot,
  orderAllergyBackground: palette.red.tomatoLight,
  orderAllergyBorder: palette.red.emergency,
  orderAllergyText: palette.red.emergencyDark,

  // Tenda warung S-14 dan S-15
  shopFish: palette.shop.fish,
  shopVegetable: palette.shop.vegetable,
  shopEgg: palette.shop.egg,
  shopGrocery: palette.shop.grocery,
  shopFruit: palette.shop.fruit,
  shopMeat: palette.shop.meat,

  // Status S-15
  statusBackground: palette.blue.sky,
  statusReadyChip: palette.extended.matchaSoft,
  statusWaitingChip: palette.yellow.butter,
  statusCancelledChip: palette.red.tomatoLight,
  statusReferralChip: palette.blue.sky,
  statusStepLine: palette.neutral.gray,
  statusStepCompleted: palette.green.leaf,
  statusStepPendingBorder: palette.neutral.border,
  statusReactionBanner: palette.ink[1],
  statusReactionIcon: palette.extended.coralSoft,

  // Riwayat berat S-16
  weightHistoryBackground: palette.purple.yam,
  growthPlantAdequate: palette.green.matcha,
  growthPlantInsufficient: palette.orange.carrot,
  growthPlantTarget: palette.ink[1],
  growthPlantUnknown: palette.neutral.gray,

  // Navigasi data dan privasi
  privacyIconBackground: palette.purple.yamLight,
  privacyIcon: palette.purple.yamDark,

  // Data dan privasi S-17
  privacyBackground: palette.purple.yam,
  privacyLocalChip: palette.purple.yam,
  privacySentChip: palette.blue.sky,

  // Hari ini S-18
  todayBackground: palette.yellow.sun,
  todayLockedBackground: palette.yellow.cream,
  todayEmptyCircle: palette.extended.sproutSoft,
  todayUpcomingCircle: palette.yellow.butter,
  todayMealCircle: palette.yellow.butter,
  todayMealPath: palette.ink[1],
  todayMealSelected: palette.ink[1],
  todayMorning: palette.shop.fish,
  todaySnack: palette.yellow.sun,
  todayLunch: palette.green.matcha,
  todayAfternoon: palette.orange.carrot,
  todayPickupBackground: palette.blue.skyLight,
  todayPickupIcon: palette.blue.sky,
  todayDemoBackground: palette.purple.yamDark,

  // Pilih contoh S-22
  demoBackground: palette.yellow.cream,

  demoWeightGain: palette.yellow.sun,
  demoWeightGainCircle: palette.yellow.butter,

  demoWeightLoss: palette.orange.carrot,
  demoWeightLossCircle: palette.orange.carrotLight,

  demoSwollenFeet: palette.red.tomatoLight,
  demoSwollenFeetCircle: palette.extended.coralSoft,

  // Reaksi setelah makan S-23
  reactionBackground: palette.red.tomatoLight,
  reactionCard: palette.neutral.white,
  reactionSelected: palette.yellow.butter,
  reactionSelectedBorder: palette.green.leaf,
  reactionSymptomIcon: palette.red.emergency,
} as const;

export type ColorRole = {
  [K in keyof typeof colors]:
    (typeof colors)[K] extends string
      ? K
      : never;
}[keyof typeof colors];
