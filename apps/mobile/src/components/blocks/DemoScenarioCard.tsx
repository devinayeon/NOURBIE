import { Image } from 'expo-image';

import {
  Pressable,
  StyleSheet,
  View,
} from 'react-native';

import {
  Mascot,
  type MascotPose,
} from '@/components/ui/Mascot';

import { Text } from '@/components/ui/Text';

import {
  colors,
  radius,
  sizes,
  spacing,
  type ColorRole,
} from '@/theme';

type DemoScenarioCardProps = {
  title: string;
  description: string;
  background: ColorRole;
  circleBackground: ColorRole;
  mascot?: MascotPose;
  image?: number;
  onPress: () => void;
};

export function DemoScenarioCard({
  title,
  description,
  background,
  circleBackground,
  mascot,
  image,
  onPress,
}: DemoScenarioCardProps) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={`${title}. ${description}`}
      onPress={onPress}
      style={({ pressed }) => [
        styles.card,
        {
          backgroundColor: colors[background],
        },
        pressed && styles.pressed,
      ]}>

      {/* Lingkaran dekoratif */}
      <View
        accessible={false}
        style={[
          styles.circle,
          {
            backgroundColor: colors[circleBackground],
          },
        ]}
      />

      {/* Ilustrasi skenario */}
      <View
        style={styles.illustration}
        pointerEvents="none"
        importantForAccessibility="no-hide-descendants"
        accessibilityElementsHidden>

        {/* Maskot skenario A dan B */}
        {mascot && (
          <Mascot
            pose={mascot}
            size={180}
          />
        )}

        {/* Dua kaki bengkak pada skenario C */}
        {image !== undefined && (
          <View style={styles.feetRow}>

            <Image
              source={image}
              style={styles.footImage}
              contentFit="contain"
              accessible={false}
            />

            <Image
              source={image}
              style={[
                styles.footImage,
              ]}
              contentFit="contain"
              accessible={false}
            />

          </View>
        )}

      </View>

      {/* Informasi skenario */}
      <View style={styles.content}>

        <View style={styles.textContent}>

          <Text variant="heading2">
            {title}
          </Text>

          <Text variant="bodyBold">
            {description}
          </Text>

        </View>

        {/* Indikator lanjut */}
        <View style={styles.arrowButton}>

          <Image
            source={require(
              '@/assets/ilustrasi/icon/lanjut.svg'
            )}
            style={styles.arrow}
            tintColor={colors.text}
            contentFit="contain"
            accessible={false}
          />

        </View>

      </View>

    </Pressable>
  );
}

const styles = StyleSheet.create({
  card: {
    position: 'relative',

    minHeight: 196,

    borderRadius: radius.sheet,

    overflow: 'hidden',

    padding: spacing[20],
  },

  circle: {
    position: 'absolute',

    width: 224,
    height: 224,

    borderRadius: 112,

    right: -38,
    top: 20,

    opacity: 0.65,
  },

  illustration: {
    position: 'absolute',

    right: 0,
    bottom: 0,

    width: '52%',

    alignItems: 'center',
    justifyContent: 'flex-end',
  },

  feetRow: {
    flexDirection: 'row',

    alignItems: 'center',
    justifyContent: 'center',

    width: '100%',

    gap: 0,

    paddingBottom: spacing[24],
  },

  footImage: {
    width: '46%',
    height: 112,
    marginHorizontal: -9,
  },

  mirroredFoot: {
    transform: [{ scaleX: -1 }],
  },

  content: {
    flexGrow: 1,

    width: '56%',

    justifyContent: 'space-between',

    gap: spacing[24],
  },

  textContent: {
    gap: spacing[4],
  },

  arrowButton: {
    width: sizes.touchTarget,
    height: sizes.touchTarget,

    borderRadius: radius.input,

    backgroundColor: colors.sheet,

    alignItems: 'center',
    justifyContent: 'center',
  },

  arrow: {
    width: 24,
    height: 24,
  },

  pressed: {
    opacity: 0.85,
  },
});