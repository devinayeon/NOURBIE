import { Image } from 'expo-image';

import {
  Pressable,
  StyleSheet,
  View,
} from 'react-native';

import { Checkbox } from '@/components/ui/Checkbox';
import { Text } from '@/components/ui/Text';

import type {
  ReactionSymptom,
} from '@/data/reaction';

import {
  colors,
  radius,
  spacing,
} from '@/theme';

type ReactionSymptomCardProps = {
  symptom: ReactionSymptom;
  checked: boolean;
  onPress: () => void;
  horizontal?: boolean;
};

export function ReactionSymptomCard({
  symptom,
  checked,
  onPress,
  horizontal = false,
}: ReactionSymptomCardProps) {
  return (
    <Pressable
      accessibilityRole="checkbox"
      accessibilityLabel={symptom.label}
      accessibilityState={{ checked }}
      onPress={onPress}
      style={({ pressed }) => [
        styles.card,

        horizontal
          ? styles.horizontalCard
          : styles.gridCard,

        checked && styles.selected,

        pressed && styles.pressed,
      ]}>

      {horizontal ? (
        <>
          <Image
            source={symptom.image}
            style={styles.icon}
            tintColor={colors.reactionSymptomIcon}
            contentFit="contain"
            accessible={false}
          />

          <Text
            variant="heading3"
            style={styles.horizontalLabel}>
            {symptom.label}
          </Text>

          <Checkbox checked={checked} />
        </>
      ) : (
        <>
          <View style={styles.topRow}>

            <Image
              source={symptom.image}
              style={styles.icon}
              tintColor={colors.reactionSymptomIcon}
              contentFit="contain"
              accessible={false}
            />

            <Checkbox checked={checked} />

          </View>

          <Text variant="heading3">
            {symptom.label}
          </Text>
        </>
      )}

    </Pressable>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.reactionCard,

    borderRadius: radius.card,

    borderWidth: 3,
    borderColor: 'transparent',

    padding: spacing[12],
  },

  gridCard: {
    flex: 1,

    minHeight: 128,

    justifyContent: 'space-between',

    gap: spacing[8],
  },

  horizontalCard: {
    minHeight: 72,

    flexDirection: 'row',
    alignItems: 'center',

    gap: spacing[12],
  },

  selected: {
    backgroundColor: colors.reactionSelected,

    borderColor: colors.reactionSelectedBorder,
  },

  topRow: {
    flexDirection: 'row',

    alignItems: 'flex-start',
    justifyContent: 'space-between',

    gap: spacing[8],
  },

  icon: {
    width: 36,
    height: 36,
  },

  horizontalLabel: {
    flex: 1,
  },

  pressed: {
    opacity: 0.85,
  },
});