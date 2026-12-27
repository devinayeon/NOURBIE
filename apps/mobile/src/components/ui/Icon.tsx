import { Image } from 'expo-image';

import { sizes } from '@/theme';

/**
 * Ikon dari Figma (`Ikon/*`), satu SVG per berkas di assets/ilustrasi/ikon.
 * Tahap 1 baru memuat ikon yang dipakai S-01; tambahkan entri di sini saat ikon lain diekspor.
 */
const iconSources = {
  phone: require('@/assets/ilustrasi/icon/hp.svg'),
  send: require('@/assets/ilustrasi/icon/kirim.svg'),
  people: require('@/assets/ilustrasi/icon/orang.svg'),
  back: require('@/assets/ilustrasi/icon/kembali.svg'),
  check: require('@/assets/ilustrasi/icon/centang.svg'),
  checkOnDark: require('@/assets/ilustrasi/icon/centang-putih.svg'),
  cross: require('@/assets/ilustrasi/icon/silang.svg'),
  question: require('@/assets/ilustrasi/icon/tanya.svg'),
  minus: require('@/assets/ilustrasi/icon/kurang.svg'),
  plus: require('@/assets/ilustrasi/icon/tambah.svg'),
  book: require('@/assets/ilustrasi/icon/buku.svg'),
  warning: require('@/assets/ilustrasi/icon/peringatan.svg'),
  thermometer: require('@/assets/ilustrasi/icon/termometer.svg'),
  blood: require('@/assets/ilustrasi/icon/darah.svg'),
  drop: require('@/assets/ilustrasi/icon/tetes.svg'),
  cough: require('@/assets/ilustrasi/icon/batuk.svg'),
  house: require('@/assets/ilustrasi/icon/rumah.svg'),
  swallow: require('@/assets/ilustrasi/icon/telan.svg'),
  heart: require('@/assets/ilustrasi/icon/jantung.svg'),
  bowl: require('@/assets/ilustrasi/icon/mangkuk.svg'),
  calendar: require('@/assets/ilustrasi/icon/kalender.svg'),
  pinOnEmergency: require('@/assets/ilustrasi/icon/pin-darurat.svg'),
  bowlOnEmergency: require('@/assets/ilustrasi/icon/mangkuk-darurat.svg'),
  dropOnEmergency: require('@/assets/ilustrasi/icon/tetes-darurat.svg'),
  crossOnDark: require('@/assets/ilustrasi/icon/silang-putih.svg'),
  crossEmergency: require('@/assets/ilustrasi/icon/silang-darurat.svg'),
  stove: require('@/assets/ilustrasi/icon/kompor.svg'),

} as const;

export type IconName = keyof typeof iconSources;

export type IconProps = {
  name: IconName;
  /** Sisi ikon dalam dp. Bawaan 22, sesuai ikon di baris info. */
  size?: number;
};

/** Ikon hiasan: disembunyikan dari pembaca layar; artinya dibawa teks di sebelahnya. */
export function Icon({ name, size: side = sizes.iconSmall }: IconProps) {
  return (
    <Image
      source={iconSources[name]}
      style={{ width: side, height: side }}
      contentFit="contain"
      accessible={false}
      importantForAccessibility="no"
    />
  );
}
