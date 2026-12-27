import { Image } from 'expo-image';
import { StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/Text';

import {
  referralSteps,
  type ReferralStatus,
} from '@/data/status';

import {
  colors,
  radius,
  spacing,
} from '@/theme';

type StatusStepsProps = {
  status: ReferralStatus;
};

export function StatusSteps({
  status,
}: StatusStepsProps) {
  const currentIndex = referralSteps.findIndex(
    (step) => step.id === status,
  );

  if (currentIndex === -1) {
    return null;
  }

  return (
    <View style={styles.container}>
      {referralSteps.map((step, index) => {
        const completed = index <= currentIndex;

        return (
          <View
            key={step.id}
            style={styles.step}
            accessible
            accessibilityLabel={
              `${step.label}, ${
                completed ? 'selesai' : 'belum'
              }`
            }>

            <View style={styles.markerRow}>
              {index > 0 && (
                <View
                  style={[
                    styles.connector,
                    styles.leftConnector,
                    completed && styles.doneConnector,
                  ]}
                />
              )}

              {index < referralSteps.length - 1 && (
                <View
                  style={[
                    styles.connector,
                    styles.rightConnector,
                    index < currentIndex &&
                      styles.doneConnector,
                  ]}
                />
              )}

              <View
                style={[
                  styles.marker,
                  completed && styles.completed,
                ]}>
                {completed && (
                  <Image
                    source={require(
                      '@/assets/ilustrasi/icon/centang.svg'
                    )}
                    style={styles.check}
                    tintColor={colors.textOnDark}
                    contentFit="contain"
                    accessible={false}
                  />
                )}
              </View>
            </View>

            <Text
              variant={
                completed ? 'captionBold' : 'caption'
              }
              style={styles.label}>
              {step.label}
            </Text>
          </View>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    marginTop: spacing[4],
  },

  step: {
    flex: 1,
    minWidth: 0,
    alignItems: 'center',
    gap: spacing[4],
  },

  markerRow: {
    width: '100%',
    height: 32,
    alignItems: 'center',
    justifyContent: 'center',
  },

  marker: {
    width: 32,
    height: 32,

    borderWidth: 2,
    borderColor: colors.statusStepPendingBorder,
    borderRadius: radius.small,

    backgroundColor: colors.sheet,

    alignItems: 'center',
    justifyContent: 'center',

    zIndex: 1,
  },

  completed: {
    backgroundColor: colors.statusStepCompleted,
    borderColor: colors.statusStepCompleted,
  },

  connector: {
    position: 'absolute',
    top: 14,
    height: 4,
    width: '50%',
    backgroundColor: colors.statusStepLine,
  },

  leftConnector: {
    left: 0,
  },

  rightConnector: {
    right: 0,
  },

  doneConnector: {
    backgroundColor: colors.statusStepCompleted,
  },

  check: {
    width: 18,
    height: 18,
  },

  label: {
    textAlign: 'center',
  },
});