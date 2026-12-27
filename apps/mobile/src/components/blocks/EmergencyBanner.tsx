import { Image } from 'expo-image';

import {
  Pressable,
  StyleSheet,
} from 'react-native';

import { Text } from '@/components/ui/Text';

import {
  colors,
  spacing,
} from '@/theme';

type EmergencyBannerProps = {
  onPress: () => void;
};

export function EmergencyBanner({
  onPress,
}: EmergencyBannerProps) {
  return (
    <Pressable
      accessibilityRole="button"
      onPress={onPress}
      style={({ pressed }) => [
        styles.container,
        pressed && styles.pressed,
      ]}>

      <Image
        source={require(
          '@/assets/ilustrasi/icon/peringatan.svg'
        )}
        style={styles.icon}
        tintColor={colors.textOnDark}
        contentFit="contain"
        accessible={false}
      />

      <Text
        variant="bodyBold"
        color="textOnDark"
        style={styles.message}>
        Anak perlu diperiksa sekarang
      </Text>

      <Image
        source={require(
          '@/assets/ilustrasi/icon/lanjut.svg'
        )}
        style={styles.arrow}
        tintColor={colors.textOnDark}
        contentFit="contain"
        accessible={false}
      />

    </Pressable>
  );
}

const styles = StyleSheet.create({
  container: {
    minHeight: 64,

    flexDirection: 'row',
    alignItems: 'center',

    backgroundColor: colors.emergency,

    paddingHorizontal: spacing[16],
    paddingVertical: spacing[12],

    gap: spacing[12],
  },

  icon: {
    width: 34,
    height: 34,
  },

  message: {
    flex: 1,
  },

  arrow: {
    width: 20,
    height: 20,
  },

  pressed: {
    opacity: 0.85,
  },
});