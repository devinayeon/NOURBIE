import { Stack } from 'expo-router';

export const unstable_settings = {
  initialRouteName: 'index',
};

export default function MenuLayout() {
  return (
    <Stack
      screenOptions={{
        headerShown: false,
      }}>

      <Stack.Screen
        name="index"
      />

      <Stack.Screen
        name="resep/[id]"
      />

      <Stack.Screen
        name="ubah"
      />

    </Stack>
  );
}
