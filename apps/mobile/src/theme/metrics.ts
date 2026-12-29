/** Jarak (variabel `Jarak/*` di Figma). */
export const spacing = {
  2: 2,
  4: 4,
  8: 8,
  12: 12,
  16: 16,
  20: 20,
  24: 24,
  32: 32,
} as const;

/** Lengkung sudut (variabel `Lengkung/*` di Figma). */
export const radius = {
  small: 14,
  input: 16,
  button: 20,
  card: 28,
  sheet: 32,
} as const;

/** Ukuran tetap dari plan-dev/12-desain-ui.md dan komponen Figma. */
export const sizes = {
  /** Target sentuh minimal, dp. */
  touchTarget: 48,
  buttonHeight: 56,
  /** Bibir gelap di bawah tombol utama. */
  buttonLip: 5,
  buttonBorder: 2,
  iconChip: 40,
  iconSmall: 22,
  icon: 24,
  /** Lebar layar acuan di Figma. */
  screenWidth: 360,
  /** Batas lebar isi saat dipreview di web atau tablet. */
  maxContentWidth: 480,
} as const;
