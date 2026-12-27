import {
  StyleSheet,
  View,
  useWindowDimensions,
} from 'react-native';

import { IconChip } from '@/components/ui/IconChip';
import { Text } from '@/components/ui/Text';

import type {
  PrivacySection,
} from '@/data/privacy';

import {
  colors,
  radius,
  spacing,
} from '@/theme';

type PrivacyCardProps = {
  section: PrivacySection;
};

export function PrivacyCard({
  section,
}: PrivacyCardProps) {
  const { fontScale } =
    useWindowDimensions();

  const largeText = fontScale >= 1.5;

  return (
    <View style={styles.card}>

      <View style={styles.header}>

        <IconChip
          icon={section.icon}
          background={section.iconBackground}
          size="medium"
        />

        <Text
          variant="heading2"
          accessibilityRole="header"
          style={styles.title}>
          {section.title}
        </Text>

      </View>

      {section.rows.length > 0 ? (
        <View style={styles.rows}>

          {section.rows.map((row) => (
            <View
              key={row.id}
              style={[
                styles.row,

                largeText &&
                  styles.stackedRow,
              ]}>

              <Text
                variant="bodyBold"
                style={styles.label}>
                {row.label}
              </Text>

              <Text
                variant="body"
                color="textMuted"
                style={[
                  styles.value,

                  largeText &&
                    styles.stackedValue,
                ]}>
                {row.value}
              </Text>

            </View>
          ))}

        </View>
      ) : (
        <Text
          variant="body"
          color="textMuted">
          Belum ada data.
        </Text>
      )}

    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.sheet,
    borderRadius: radius.card,

    padding: spacing[16],

    gap: spacing[12],
  },

  header: {
    flexDirection: 'row',
    alignItems: 'center',

    gap: spacing[12],
  },

  title: {
    flex: 1,
    minWidth: 0,
  },

  rows: {
    gap: spacing[12],
  },

  row: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    justifyContent: 'space-between',

    gap: spacing[12],
  },

  label: {
    flexShrink: 1,
  },

  value: {
    flexShrink: 1,
    textAlign: 'right',
  },

  stackedRow: {
    flexDirection: 'column',
    alignItems: 'flex-start',
    gap: spacing[4],
  },

  stackedValue: {
    textAlign: 'left',
  },
});
