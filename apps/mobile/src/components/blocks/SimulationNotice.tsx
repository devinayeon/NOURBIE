import { Image } from 'expo-image';

import {
  StyleSheet,
  View,
} from 'react-native';

import { Text } from '@/components/ui/Text';

import {
  colors,
  radius,
  spacing,
} from '@/theme';

type SimulationNoticeProps = {
  message?: string;
};

export function SimulationNotice({
  message =
    'Simulasi. Tidak ada petugas sungguhan.',
}: SimulationNoticeProps) {
  return (
    <View style={styles.container}>

      <Image
        source={require(
          '@/assets/ilustrasi/icon/peringatan.svg'
        )}
        style={styles.icon}
        tintColor={colors.simulationText}
        contentFit="contain"
        accessible={false}
      />

      <Text
        variant="captionBold"
        color="simulationText"
        style={styles.message}>
        {message}
      </Text>

    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    minHeight: 40,

    flexDirection: 'row',
    alignItems: 'center',

    backgroundColor:
      colors.simulationBackground,

    borderRadius: radius.small,

    paddingHorizontal: spacing[12],
    paddingVertical: spacing[8],

    gap: spacing[8],
  },

  icon: {
    width: 20,
    height: 20,
  },

  message: {
    flex: 1,
  },
});
