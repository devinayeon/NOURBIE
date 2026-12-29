import { Image } from 'expo-image';
import {
  Pressable,
  StyleSheet,
  View,
} from 'react-native';

import { Text } from '@/components/ui/Text';

import {
  colors,
  radius,
  spacing,
} from '@/theme';

type UnderstoodChipProps = {
  label: string;
  onRemove: () => void;
  showRemoveIcon?: boolean;
};

export function UnderstoodChip({
  label,
  onRemove,
  showRemoveIcon = false,
}: UnderstoodChipProps) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={`Hapus perubahan ${label}`}
      accessibilityHint="Tekan untuk menghapus perubahan ini"
      onPress={onRemove}
      style={({ pressed }) => [
        styles.chip,
        pressed && styles.pressed,
      ]}>

      <Image
        source={require(
          '@/assets/ilustrasi/icon/centang.svg'
        )}
        style={styles.checkIcon}
        tintColor={colors.menuUnderstoodIcon}
        contentFit="contain"
        accessible={false}
      />

      <View style={styles.labelContainer}>

        <Text variant="captionBold">
          {label}
        </Text>

      </View>

      {showRemoveIcon && (
        <Image
          source={require(
            '@/assets/ilustrasi/icon/silang.svg'
          )}
          style={styles.removeIcon}
          tintColor={colors.textMuted}
          contentFit="contain"
          accessible={false}
        />
      )}

    </Pressable>
  );
}

const styles = StyleSheet.create({
  chip: {
    alignSelf: 'flex-start',
    flexDirection: 'row',
    alignItems: 'center',
    maxWidth: '100%',

    backgroundColor: colors.sheet,
    minHeight: 40,

    borderRadius: radius.small,

    paddingHorizontal: spacing[12],
    paddingVertical: spacing[8],

    gap: spacing[8],
  },

  labelContainer: {
    flexShrink: 1,
    minWidth: 0,
  },

  checkIcon: {
    width: 16,
    height: 16,
  },

  removeIcon: {
    width: 16,
    height: 16,
  },

  pressed: {
    opacity: 0.75,
  },
});
