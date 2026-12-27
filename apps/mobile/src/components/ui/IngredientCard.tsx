import { Image } from 'expo-image';
import { StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/Text';
import { colors, spacing } from '@/theme';

type IngredientCardProps = {
  name: string;
  amount: string;
  image: number;
};

export function IngredientCard({
  name,
  amount,
  image,
}: IngredientCardProps) {
  return (
    <View
      style={styles.card}
      accessible
      accessibilityLabel={`${amount} ${name}`}>

      <Image
        source={image}
        style={styles.image}
        contentFit="contain"
        accessible={false}
      />

      <Text
        variant="bodyBold"
        style={styles.label}>
        {amount}
      </Text>

      <Text
        variant="caption"
        style={styles.label}>
        {name}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    flex: 1,
    minWidth: 0,
    minHeight: 116,
    borderRadius: 24,
    backgroundColor: colors.recipeIngredientBackground,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: spacing[4],
    paddingVertical: spacing[8],
    gap: spacing[2],
  },

  image: {
    width: 48,
    height: 48,
    marginBottom: spacing[4],
  },

  label: {
    textAlign: 'center',
  },
});
