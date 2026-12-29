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
  type ColorRole,
} from '@/theme';

type NavigationRowProps = {
  label: string;
  icon: number;

  iconBackground: ColorRole;
  iconColor: ColorRole;

  onPress: () => void;
};

export function NavigationRow({
  label,
  icon,
  iconBackground,
  iconColor,
  onPress,
}: NavigationRowProps) {
  return (
    <Pressable
      accessibilityRole="button"
      onPress={onPress}
      style={({ pressed }) => [
        styles.container,
        pressed && styles.pressed,
      ]}>

      <View
        style={[
          styles.iconChip,
          {
            backgroundColor:
              colors[iconBackground],
          },
        ]}>

        <Image
          source={icon}
          style={styles.icon}
          tintColor={colors[iconColor]}
          contentFit="contain"
          accessible={false}
        />

      </View>

      <Text
        variant="bodyBold"
        style={styles.label}>
        {label}
      </Text>

      <Image
        source={require(
          '@/assets/ilustrasi/icon/lanjut.svg'
        )}
        style={styles.arrow}
        tintColor={colors.text}
        contentFit="contain"
        accessible={false}
      />

    </Pressable>
  );
}

const styles = StyleSheet.create({
  container: {
    minHeight: 48,

    flexDirection: 'row',
    alignItems: 'center',

    gap: spacing[12],
  },

  iconChip: {
    width: 44,
    height: 44,

    borderRadius: radius.small,

    alignItems: 'center',
    justifyContent: 'center',
  },

  icon: {
    width: 22,
    height: 22,
  },

  label: {
    flex: 1,
  },

  arrow: {
    width: 20,
    height: 20,
  },

  pressed: {
    opacity: 0.75,
  },
});