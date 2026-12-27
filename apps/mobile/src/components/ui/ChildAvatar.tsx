import { Image } from 'expo-image';

/** Kepala beruang anak dari S-03 (Figma 107:3541 dan 107:3560), 72 × 64 dp. */
const avatarSources = {
  female: require('@/assets/ilustrasi/mascot/kepala-perempuan.svg'),
  male: require('@/assets/ilustrasi/mascot/kepala-laki-laki.svg'),
} as const;

export type ChildSex = keyof typeof avatarSources;

const AVATAR = { width: 72, height: 64 };

/** Hiasan: artinya dibawa teks di sebelahnya, jadi disembunyikan dari pembaca layar. */
export function ChildAvatar({ sex }: { sex: ChildSex }) {
  return (
    <Image
      source={avatarSources[sex]}
      style={AVATAR}
      contentFit="contain"
      accessible={false}
      importantForAccessibility="no"
    />
  );
}
