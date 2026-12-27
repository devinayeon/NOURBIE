import {
  Modal,
  Pressable,
  ScrollView,
  StyleSheet,
  View,
} from 'react-native';

import { useSafeAreaInsets } from
  'react-native-safe-area-context';

import { Button } from '@/components/ui/Button';
import { Text } from '@/components/ui/Text';

import type { ReactNode } from 'react';

import {
  colors,
  radius,
  sizes,
  spacing,
} from '@/theme';

type StatusDetailSheetProps = {
  visible: boolean;
  title: string;
  description?: string;
  children: ReactNode;
  onClose: () => void;
  showCloseLink?: boolean;
};

export function StatusDetailSheet({
  visible,
  title,
  description,
  children,
  onClose,
  showCloseLink = false,
}: StatusDetailSheetProps) {
  const insets = useSafeAreaInsets();

  return (
    <Modal
      visible={visible}
      transparent
      animationType="fade"
      statusBarTranslucent
      onRequestClose={onClose}>

      <View
        style={[
          styles.scrim,
          {
            paddingTop: insets.top + spacing[12],
            paddingBottom: insets.bottom + 28,
          },
        ]}>

        <Pressable
          style={StyleSheet.absoluteFill}
          onPress={onClose}
          accessibilityRole="button"
          accessibilityLabel="Tutup rincian"
        />

        <ScrollView
          style={styles.dialog}
          contentContainerStyle={styles.content}
          bounces={false}
          accessibilityViewIsModal
          showsVerticalScrollIndicator={false}>

          <Text
            variant="heading2"
            accessibilityRole="header">
            {title}
          </Text>

          {description && (
            <Text variant="body">
              {description}
            </Text>
          )}

          <View style={styles.actions}>
            {children}

            {showCloseLink && (
              <Button
                label="Tutup"
                variant="link"
                onPress={onClose}
              />
            )}
          </View>

        </ScrollView>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  scrim: {
    flex: 1,
    backgroundColor: colors.scrim,

    justifyContent: 'flex-end',
    alignItems: 'center',

    paddingHorizontal: spacing[12],
  },

  dialog: {
    flexGrow: 0,
    width: '100%',

    maxWidth:
      sizes.maxContentWidth - 2 * spacing[12],

    borderRadius: radius.sheet,
    backgroundColor: colors.sheet,
  },

  content: {
    paddingTop: spacing[24],
    paddingHorizontal: spacing[20],
    paddingBottom: spacing[20],
    gap: spacing[12],
  },

  actions: {
    gap: spacing[12],
    marginTop: spacing[4],
  },
});