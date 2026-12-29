export const palette = {
  neutral: {
    white: '#FFFFFF',
    gray: '#E4EBE4',
    border: '#6B8474',
    ear: '#FFC9BE',
  },

  yellow: {
    sun: '#FFD43B',
    butter: '#FFE88A',
    cream: '#FFF8E1',
  },

  green: {
    leaf: '#1B5C3B',
    leafLight: '#236B43',
    matcha: '#6EC682',
    sprout: '#C7EC58',
    mint: '#E2F4E3',
    mintLight: '#F3FAF1',
  },

  blue: {
    sky: '#9ADDF8',
    skyLight: '#E0F5FD',
    sea: '#12607F',
  },

  purple: {
    yam: '#C9B6FF',
    yamLight: '#EEE7FF',
    yamDark: '#4B3391',
  },

  orange: {
    carrot: '#FF9A4D',
    carrotLight: '#FFE3CC',
  },

  red: {
    /** Hanya untuk gambar; teks putih di atasnya cuma 3,5. */
    tomato: '#EF5350',
    tomatoLight: '#FFE1DD',
    emergency: '#B3261E',
    emergencyDark: '#8C1D18',
  },

  ink: {
    1: '#123320',
    2: '#3F5A49',
  },

  /**
   * Warna tambahan dari implementasi sebelumnya.
   * Dipisahkan dari palet utama karena belum semuanya
   * terverifikasi sebagai variabel warna utama Figma.
   */
  extended: {
    emergencyLip: '#F1C9C5',
    lavender: '#B7A6EE',
    forestLight: '#347D50',
    skySoft: '#C7ECF8',
    sproutSoft: '#DFF59A',
    matchaSoft: '#A7DFA9',
    coralSoft: '#FFB2A8',
    mintMuted: '#ADD2BC',
  },

  // Warna transparan
  alpha: {
    ink62: 'rgba(18, 51, 32, 0.62)',
  },

  shop: {
    fish: '#59A8C4',
    vegetable: '#409D60',
    egg: '#F4B900',
    grocery: '#EF5350',
    fruit: '#FF9040',
    meat: '#9C60A5',
  },
} as const;
