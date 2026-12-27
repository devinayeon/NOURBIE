import { Image } from 'expo-image';
import { StyleSheet, View } from 'react-native';

import { colors } from '@/theme';

const activeBackground = require(
  '../../../assets/ilustrasi/navigation/beruang-aktif.svg'
);

const tabConfig = {
  today: {
    icon: require(
      '../../../assets/ilustrasi/icon/matahari.svg'
    ),
    backgroundColor: colors.tabToday,
  },

  menu: {
    icon: require(
      '../../../assets/ilustrasi/icon/mangkuk.svg'
    ),
    backgroundColor: colors.tabMenu,
  },

  status: {
    icon: require(
      '../../../assets/ilustrasi/icon/kantong.svg'
    ),
    backgroundColor: colors.tabStatus,
  },

  child: {
    icon: require(
      '../../../assets/ilustrasi/icon/beruang.svg'
    ),
    backgroundColor: colors.tabChild,
  },
} as const;

export type TabIconName = keyof typeof tabConfig;

export type TabIconProps = {
  name: TabIconName;
  focused: boolean;
};

export function TabIcon({
  name,
  focused,
}: TabIconProps) {
  const config = tabConfig[name];

  return (
    <View style={styles.container}>
      {/* Background beruang ketika tab aktif */}
      {focused && (
        <Image
          source={activeBackground}
          style={styles.background}
          tintColor={config.backgroundColor}
          contentFit="contain"
          accessible={false}
        />
      )}

      {/* Ikon navigasi */}
      <Image
        source={config.icon}
        style={styles.icon}
        tintColor={
          focused
            ? colors.text
            : colors.tabBarInactiveText
        }
        contentFit="contain"
        accessible={false}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    width: 56,
    height: 48,
    position: 'relative',
    alignItems: 'center',
    justifyContent: 'center',
  },

  background: {
    position: 'absolute',
    width: 56,
    height: 48,
  },

  icon: {
    width: 24,
    height: 24,
  },
});
