import {
  router,
  Tabs,
  useSegments,
} from 'expo-router';

import { TabIcon } from '@/components/ui/TabIcon';

import {
  colors,
  fontFamilies,
  radius,
  sizes,
  spacing,
} from '@/theme';

export default function TabsLayout() {
  const segments = useSegments();

  const hideTabBar =
    segments.some(
      (segment) =>
        segment === 'resep' ||
        segment === 'ubah'||
        segment === 'privasi',
    );

  return (
    <Tabs
      screenOptions={{
        headerShown: false,

        tabBarActiveTintColor:
          colors.tabBarActiveText,

        tabBarInactiveTintColor:
          colors.tabBarInactiveText,

        tabBarLabelPosition: 'below-icon',

        tabBarHideOnKeyboard: true,

        tabBarStyle: {
          display: hideTabBar
            ? 'none'
            : 'flex',

          backgroundColor:
            colors.tabBarBackground,

          borderTopWidth: 0,

          borderTopLeftRadius: radius.card,
          borderTopRightRadius: radius.card,

          minHeight: 100,
          paddingTop: spacing[8],

          width: '100%',
          maxWidth: sizes.maxContentWidth,
          alignSelf: 'center',

          elevation: 0,
          shadowOpacity: 0,
        },

        tabBarItemStyle: {
          minHeight: 76,
        },

        tabBarIconStyle: {
          width: 56,
          height: 48,
        },

        tabBarLabelStyle: {
          fontFamily: fontFamilies[600],
          fontSize: 14,
          lineHeight: 20,
        },
      }}>

      <Tabs.Screen
        name="hari-ini"
        options={{
          title: 'Hari ini',

          tabBarIcon: ({ focused }) => (
            <TabIcon
              name="today"
              focused={focused}
            />
          ),
        }}
      />

      <Tabs.Screen
        name="menu"
        options={{
          title: 'Menu',

          popToTopOnBlur: true,

          tabBarIcon: ({ focused }) => (
            <TabIcon
              name="menu"
              focused={focused}
            />
          ),
        }}
        listeners={{
          tabPress: (event) => {
            event.preventDefault();

            router.navigate('/menu');
          },
        }}
      />

      <Tabs.Screen
        name="status"
        options={{
          title: 'Status',

          tabBarIcon: ({ focused }) => (
            <TabIcon
              name="status"
              focused={focused}
            />
          ),
        }}
      />

      <Tabs.Screen
        name="anak"
        options={{
            title: 'Anak',

            popToTopOnBlur: true,

            tabBarIcon: ({ focused }) => (
            <TabIcon
                name="child"
                focused={focused}
            />
            ),
        }}
        listeners={{
            tabPress: (event) => {
            event.preventDefault();

            router.navigate('/anak');
            },
        }}
        />

    </Tabs>
  );
}
