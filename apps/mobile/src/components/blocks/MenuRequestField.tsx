import { useState } from 'react';

import {
  Platform,
  StyleSheet,
  View,
  type ViewStyle,
} from 'react-native';

import { Text } from '@/components/ui/Text';
import { TextField } from '@/components/ui/TextField';

import { MAX_MENU_REQUEST_LENGTH } from '@/data/menuSuggestion';
import { colors, spacing } from '@/theme';

type MenuRequestFieldProps = {
  value: string;
  onChangeText: (value: string) => void;
  invalid?: boolean;
  editable?: boolean;
  showCounter?: boolean;
  compact?: boolean;
};

/**
 * Menghilangkan outline bawaan browser.
 * Hanya digunakan pada Expo Web.
 */
const webInputStyle = (
  Platform.OS === 'web'
    ? {
        outline: 'none',
        outlineStyle: 'none',
        outlineWidth: 0,
        boxShadow: 'none',
      }
    : {}
) as ViewStyle;

export function MenuRequestField({
  value,
  onChangeText,
  invalid = false,
  editable = true,
  showCounter = true,
  compact = false,
}: MenuRequestFieldProps) {
  const [focused, setFocused] = useState(false);

  return (
    <View
      style={[
        styles.container,
        compact && styles.compact,

        !invalid &&
          (focused || value.length > 0) &&
          styles.filled,

        invalid && styles.invalid,
      ]}>

      <TextField
        value={value}
        onChangeText={onChangeText}
        placeholder="Contoh: ganti ikan hari Kamis"
        multiline
        maxLength={MAX_MENU_REQUEST_LENGTH}
        editable={editable}
        textAlignVertical="top"
        spellCheck={false}
        autoCorrect={false}
        onFocus={() => setFocused(true)}
        onBlur={() => setFocused(false)}
        accessibilityLabel="Permintaan perubahan menu"
        style={[
          styles.input,
          webInputStyle,
        ]}
      />

      {showCounter && (
        <View style={styles.counter}>
          <Text
            variant="caption"
            color="textMuted">
            {value.length} dari {MAX_MENU_REQUEST_LENGTH} huruf
          </Text>
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    minHeight: 196,
    backgroundColor: colors.sheet,
    borderWidth: 2,
    borderColor: colors.inputBorder,

    borderTopLeftRadius: 28,
    borderTopRightRadius: 28,
    borderBottomRightRadius: 28,
    borderBottomLeftRadius: 6,

    overflow: 'hidden',
  },

  compact: {
    minHeight: 160,
  },

  filled: {
    borderWidth: 3,
    borderColor: colors.menuRequestBorder,
  },

  invalid: {
    borderWidth: 3,
    borderColor: colors.emergency,
  },

  input: {
    flex: 1,
    borderWidth: 0,
    borderRadius: 0,
    minHeight: 120,
    paddingHorizontal: spacing[20],
    paddingTop: spacing[20],
    paddingBottom: spacing[12],
  },

  counter: {
    alignItems: 'flex-end',
    paddingHorizontal: spacing[20],
    paddingBottom: spacing[20],
  },
});
