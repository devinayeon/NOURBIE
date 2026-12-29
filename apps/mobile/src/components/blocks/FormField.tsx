import type { ReactNode } from 'react';
import { StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/Text';
import { spacing } from '@/theme';

import { ErrorMessage } from './ErrorMessage';

export type FormFieldProps = {
  label: string;
  /** Pesan bila isian belum benar. */
  error?: string;
  children: ReactNode;
};

/** Label Keterangan di atas isian (jarak 4), pesan galat di bawahnya. */
export function FormField({ label, error, children }: FormFieldProps) {
  return (
    <View style={styles.field}>
      <Text variant="caption" color="textMuted">
        {label}
      </Text>
      {children}
      {error ? <ErrorMessage text={error} /> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  field: {
    gap: spacing[4],
  },
});
