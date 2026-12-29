import { Image } from 'expo-image';

import {
  Pressable,
  StyleSheet,
  View,
  useWindowDimensions,
} from 'react-native';

import Svg, { Path } from 'react-native-svg';

import { Mascot } from '@/components/ui/Mascot';
import { Text } from '@/components/ui/Text';

import {
  type TodayMeal,
  type MealPeriod,
} from '@/data/todayMenu';

import { colors, radius, spacing } from '@/theme';

type MealSunPathProps = {
  meals: readonly TodayMeal[];
  selected: MealPeriod;
  onSelect: (id: MealPeriod) => void;
  largeText?: boolean;
};

const positions = {
  morning: { x: 58, y: 184 },
  snack: { x: 126, y: 76 },
  lunch: { x: 234, y: 76 },
  afternoon: { x: 302, y: 184 },
} as const;

export function MealSunPath({
  meals,
  selected,
  onSelect,
  largeText = false,
}: MealSunPathProps) {
  const { width } = useWindowDimensions();

  const stageWidth = Math.min(width, 360);
  const scale = stageWidth / 360;

  const activeMeal = meals.find(
    (meal) => meal.id === selected,
  );

  // Layout aksesibilitas huruf besar
  if (largeText && activeMeal) {
    return (
      <View style={styles.largeStage}>

        <View style={styles.largeDish}>
          <Image
            source={activeMeal.image}
            style={styles.largeImage}
            contentFit="contain"
            accessible={false}
          />
        </View>

        <View style={styles.selectedLabel}>
          <Text
            variant="heading3"
            color="textOnDark">
            {activeMeal.label}
          </Text>
        </View>

      </View>
    );
  }

  return (
    <View
      style={[
        styles.stage,
        {
          width: stageWidth,
          height: 312 * scale,
        },
      ]}>

      {/* Lingkaran matahari */}
      <View
        style={[
          styles.sun,
          {
            width: 300 * scale,
            height: 300 * scale,
            bottom: -104 * scale,
          },
        ]}
      />

      {/* Jalur titik waktu makan */}
      <Svg
        width={stageWidth}
        height={312 * scale}
        viewBox="0 0 360 312"
        style={StyleSheet.absoluteFill}
        pointerEvents="none"
        accessible={false}>

        <Path
          d="M 16 270 A 164 164 0 0 1 344 270"
          stroke={colors.todayMealPath}
          strokeWidth={5}
          strokeDasharray="1 13"
          strokeLinecap="round"
          fill="none"
        />

      </Svg>

      {/* Maskot di tengah */}
      <Mascot
        pose="mealTime"
        size={200 * scale}
        style={{
          position: 'absolute',
          left: 80 * scale,
          top: 116 * scale,
        }}
      />

      {/* Pilihan waktu makan */}
      {meals.map((meal) => {
        const active = meal.id === selected;

        const position = positions[meal.id];

        const dishSize =
          (active ? 108 : 84) * scale;

        const itemWidth = 108 * scale;

        return (
          <Pressable
            key={meal.id}
            accessibilityRole="radio"
            accessibilityLabel={
              `${meal.label}, ${meal.name}`
            }
            accessibilityState={{
              checked: active,
            }}
            onPress={() => onSelect(meal.id)}
            style={[
              styles.meal,
              {
                width: itemWidth,

                left:
                  position.x * scale -
                  itemWidth / 2,

                top:
                  position.y * scale -
                  dishSize / 2,

                zIndex: active ? 3 : 2,
              },
            ]}>

            {/* Hidangan tanpa border tambahan */}
            <Image
              source={meal.image}
              style={{
                width: dishSize,
                height: dishSize,
              }}
              contentFit="contain"
              accessible={false}
            />

            {/* Label waktu makan */}
            <View
              style={[
                styles.mealLabel,
                active && styles.selectedLabel,
              ]}>

              <Text
                variant="captionBold"
                color={
                  active ? 'textOnDark' : 'text'
                }
                style={styles.labelText}>

                {meal.label}

              </Text>

            </View>

          </Pressable>
        );
      })}

    </View>
  );
}

const styles = StyleSheet.create({
  stage: {
    position: 'relative',
    alignSelf: 'center',
    overflow: 'hidden',
  },

  sun: {
    position: 'absolute',
    alignSelf: 'center',

    borderRadius: 999,

    backgroundColor:
      colors.todayMealCircle,
  },

  meal: {
    position: 'absolute',
    alignItems: 'center',

    gap: spacing[4],
  },

  mealLabel: {
    backgroundColor: colors.sheet,

    borderRadius: radius.small,

    paddingHorizontal: spacing[12],
    paddingVertical: spacing[4],
  },

  selectedLabel: {
    backgroundColor:
      colors.todayMealSelected,

    borderRadius: radius.small,

    paddingHorizontal: spacing[12],
    paddingVertical: spacing[4],
  },

  labelText: {
    textAlign: 'center',
  },

  largeStage: {
    alignItems: 'center',

    paddingVertical: spacing[20],
    paddingBottom: spacing[32],
  },

  largeDish: {
    width: 204,
    height: 204,

    alignItems: 'center',
    justifyContent: 'center',
  },

  largeImage: {
    width: '100%',
    height: '100%',
  },
});