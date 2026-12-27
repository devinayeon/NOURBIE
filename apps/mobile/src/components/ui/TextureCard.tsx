import { Image } from 'expo-image';
import { StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/Text';
import { colors, spacing, sizes } from '@/theme';

type TextureCardProps = {
  label: string;
  image: number;
  recommended: boolean;
};

/**
 * Menampilkan tekstur sesuai rekomendasi pada data resep.
 * Tidak mengubah atau menghitung rekomendasi tekstur.
 */
export function TextureCard({
  label,
  image,
  recommended,
}: TextureCardProps) {
  return (
    <View
      accessible
      accessibilityLabel={
        recommended
          ? `${label}, tekstur sesuai usia`
          : label
      }
      style={[
        styles.card,
        recommended
          ? styles.recommended
          : styles.idle,
      ]}>

      <Image
        source={image}
        style={styles.image}
        contentFit="contain"
        accessible={false}
      />

      <Text
        variant="captionBold"
        style={styles.label}>
        {label}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    flex: 1,
    minWidth: 0,
    minHeight: 114,
    borderRadius: 22,
    alignItems: 'center',
    paddingHorizontal: spacing[4],
    paddingVertical: spacing[12],
    gap: spacing[8],
  },

  idle: {
    backgroundColor: colors.sheet,
    borderColor: colors.inputBorder,
    borderWidth: sizes.buttonBorder,
  },

  recommended: {
    backgroundColor: colors.choiceSelected,
    borderColor: colors.choiceSelectedBorder,
    borderWidth: 3,
  },

  image: {
    width: 58,
    height: 40,
  },

  label: {
    textAlign: 'center',
  },
});
