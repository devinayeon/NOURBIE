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

import {
  colors,
  radius,
  sizes,
  spacing,
} from '@/theme';

export type ConfirmDialogProps = {
  visible: boolean;
  title: string;
  description?: string;

  confirmLabel: string;
  onConfirm: () => void;

  cancelLabel: string;
  onCancel: () => void;

  cancelVariant?:
    | 'secondary'
    | 'emergencyOutline';
};

export function ConfirmDialog({
  visible,
  title,
  description,
  confirmLabel,
  onConfirm,
  cancelLabel,
  onCancel,
  cancelVariant = 'secondary',
}: ConfirmDialogProps) {
  const insets = useSafeAreaInsets();

  return (
    <Modal
      visible={visible}
      transparent
      animationType="fade"
      statusBarTranslucent
      onRequestClose={onConfirm}>

      <View
        style={[
          styles.scrim,
          {
            paddingTop:
              spacing[12] + insets.top,

            paddingBottom:
              28 + insets.bottom,
          },
        ]}>

        <Pressable
          style={StyleSheet.absoluteFill}
          onPress={onConfirm}
          accessibilityRole="button"
          accessibilityLabel={`Tutup. ${confirmLabel}`}
        />

        <ScrollView
          style={styles.dialog}
          contentContainerStyle={styles.dialogContent}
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

          <View style={styles.gap} />

          <Button
            label={confirmLabel}
            onPress={onConfirm}
          />

          <Button
            label={cancelLabel}
            variant={cancelVariant}
            onPress={onCancel}
          />

        </ScrollView>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  scrim: {
    flex: 1,
    justifyContent: 'flex-end',
    alignItems: 'center',
    paddingHorizontal: spacing[12],
    backgroundColor: colors.scrim,
  },

  dialog: {
    flexGrow: 0,
    width: '100%',

    maxWidth:
      sizes.maxContentWidth -
      2 * spacing[12],

    borderRadius: radius.sheet,
    backgroundColor: colors.sheet,
  },

  dialogContent: {
    gap: spacing[12],

    paddingTop: spacing[24],
    paddingHorizontal: spacing[20],
    paddingBottom: spacing[20],
  },

  gap: {
    height: spacing[4],
  },
});
