import { StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/Text';
import { colors, radius, spacing } from '@/theme';

type RecipeStepsProps = {
  steps: readonly string[];
};

export function RecipeSteps({
  steps,
}: RecipeStepsProps) {
  return (
    <View style={styles.container}>
      {steps.map((step, index) => {
        const isLast = index === steps.length - 1;

        return (
          <View
            key={index}
            style={styles.row}>

            <View style={styles.timeline}>
              <View style={styles.number}>
                <Text variant="heading3">
                  {index + 1}
                </Text>
              </View>

              {!isLast && (
                <View style={styles.connector} />
              )}
            </View>

            <View
              style={[
                styles.content,
                isLast && styles.lastContent,
              ]}>
              <Text variant="body">
                {step}
              </Text>
            </View>
          </View>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    width: '100%',
  },

  row: {
    flexDirection: 'row',
    alignItems: 'stretch',
    gap: spacing[12],
  },

  timeline: {
    width: 40,
    alignItems: 'center',
  },

  number: {
    width: 40,
    height: 40,
    borderRadius: radius.small,
    backgroundColor: colors.recipeStepBackground,
    alignItems: 'center',
    justifyContent: 'center',
  },

  connector: {
    flex: 1,
    minHeight: 16,
    width: 4,
    borderRadius: 2,
    backgroundColor: colors.recipeStepConnector,
    marginVertical: spacing[4],
  },

  content: {
    flex: 1,
    paddingTop: spacing[8],
    paddingBottom: spacing[12],
    minHeight: 68,
  },

  lastContent: {
    paddingBottom: 0,
    minHeight: 40,
  },
});
