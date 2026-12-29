import { Image } from 'expo-image';

import {
  Pressable,
  StyleSheet,
  View,
} from 'react-native';

import { Text } from '@/components/ui/Text';

import {
  colors,
  radius,
  spacing,
} from '@/theme';

type ChildTabHeaderProps = {
  title: string;
  onSickness: () => void;
};

export function ChildTabHeader({
  title,
  onSickness,
}: ChildTabHeaderProps) {
  return (
    <View style={styles.container}>

      <Text
        variant="heading1"
        accessibilityRole="header"
        style={styles.title}>
        {title}
      </Text>

      <Pressable
        accessibilityRole="button"
        onPress={onSickness}
        style={({ pressed }) => [
          styles.button,
          pressed && styles.pressed,
        ]}>

        <Image
          source={require(
            '@/assets/ilustrasi/icon/termometer.svg'
          )}
          style={styles.icon}
          tintColor={colors.emergency}
          contentFit="contain"
          accessible={false}
        />

        <Text variant="captionBold">
          Anak sakit?
        </Text>

      </Pressable>

    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    flexWrap: 'wrap',

    paddingHorizontal: spacing[20],
    paddingVertical: spacing[8],

    gap: spacing[8],
  },

  title: {
    flexShrink: 1,
  },

  button: {
    minHeight: 48,

    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',

    backgroundColor: colors.sheet,
    borderRadius: radius.input,

    paddingHorizontal: spacing[12],
    paddingVertical: spacing[8],

    gap: spacing[8],
  },

  icon: {
    width: 20,
    height: 20,
  },

  pressed: {
    opacity: 0.75,
  },
});