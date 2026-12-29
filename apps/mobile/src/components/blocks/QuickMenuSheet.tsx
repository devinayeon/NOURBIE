import { Image } from 'expo-image';
import { useState } from 'react';

import {
  Modal,
  Pressable,
  ScrollView,
  StyleSheet,
  View,
} from 'react-native';

import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { BackButton } from '@/components/ui/BackButton';
import { Button } from '@/components/ui/Button';
import { Text } from '@/components/ui/Text';
import { TextField } from '@/components/ui/TextField';

import {
  quickMenuOptions,
  stockIngredientOptions,
  type OwnedIngredient,
  type QuickMenuOptionId,
} from '@/data/menuSuggestion';

import {
  colors,
  radius,
  sizes,
  spacing,
} from '@/theme';

type QuickMenuSheetProps = {
  visible: boolean;

  onClose: () => void;

  onSelect: (
    option: QuickMenuOptionId,
  ) => void;

  onSubmitIngredients: (
    ingredients: OwnedIngredient[],
  ) => void;
};

type StockDraft = {
  ingredientId: string;
  name: string;
  amount: string;
  unit: string;
};

type SheetScreen =
  | 'options'
  | 'ingredients';

export function QuickMenuSheet({
  visible,
  onClose,
  onSelect,
  onSubmitIngredients,
}: QuickMenuSheetProps) {
  const insets = useSafeAreaInsets();

  const [screen, setScreen] =
    useState<SheetScreen>('options');

  const [ingredients, setIngredients] =
    useState<StockDraft[]>([]);

  const [validation, setValidation] =
    useState('');

  const [previousVisible, setPreviousVisible] = useState(visible);
  if (visible !== previousVisible) {
    setPreviousVisible(visible);
    if (visible) {
      setScreen('options');
      setValidation('');
    }
  }

  function handleOptionPress(
    option: QuickMenuOptionId,
  ) {
    setValidation('');

    if (option === 'ownedIngredients') {
      setScreen('ingredients');
      return;
    }

    onSelect(option);
  }

  function toggleIngredient(
    ingredientId: string,
    name: string,
    defaultUnit: string,
  ) {
    setValidation('');

    setIngredients((previous) => {
      const exists = previous.some(
        (item) =>
          item.ingredientId === ingredientId,
      );

      if (exists) {
        return previous.filter(
          (item) =>
            item.ingredientId !== ingredientId,
        );
      }

      return [
        ...previous,
        {
          ingredientId,
          name,
          amount: '',
          unit: defaultUnit,
        },
      ];
    });
  }

  function updateAmount(
    ingredientId: string,
    amount: string,
  ) {
    setValidation('');

    setIngredients((previous) =>
      previous.map((item) =>
        item.ingredientId === ingredientId
          ? {
              ...item,
              amount,
            }
          : item,
      ),
    );
  }

  function updateUnit(
    ingredientId: string,
    unit: string,
  ) {
    setIngredients((previous) =>
      previous.map((item) =>
        item.ingredientId === ingredientId
          ? {
              ...item,
              unit,
            }
          : item,
      ),
    );
  }

  function parseAmount(
    value: string,
  ): number {
    const normalized =
      value.trim().replace(',', '.');

    if (!/^\d+(?:\.\d+)?$/.test(normalized)) {
      return NaN;
    }

    return Number(normalized);
  }

  function submitIngredients() {
    if (ingredients.length === 0) {
      setValidation(
        'Pilih dulu bahan yang tersedia.',
      );

      return;
    }

    const invalid = ingredients.some(
      (item) => {
        const amount =
          parseAmount(item.amount);

        return (
          !Number.isFinite(amount) ||
          amount <= 0
        );
      },
    );

    if (invalid) {
      setValidation(
        'Isi jumlah setiap bahan dengan benar.',
      );

      return;
    }

    const result: OwnedIngredient[] =
      ingredients.map((item) => ({
        ingredientId: item.ingredientId,
        name: item.name,
        amount: parseAmount(item.amount),
        unit: item.unit,
      }));

    setValidation('');

    onSubmitIngredients(result);
  }

  function handleBack() {
    if (screen === 'ingredients') {
      setScreen('options');
      setValidation('');
      return;
    }

    onClose();
  }

  return (
    <Modal
      visible={visible}
      transparent
      animationType="fade"
      statusBarTranslucent
      onRequestClose={handleBack}>

      <View
        style={[
          styles.scrim,
          {
            paddingTop:
              insets.top + spacing[12],

            paddingBottom:
              Math.max(insets.bottom, 28),
          },
        ]}>

        <Pressable
          style={StyleSheet.absoluteFill}
          onPress={onClose}
          accessibilityRole="button"
          accessibilityLabel="Tutup pilihan cepat"
        />

        <ScrollView
          style={styles.sheet}
          contentContainerStyle={styles.content}
          accessibilityViewIsModal
          keyboardShouldPersistTaps="handled"
          showsVerticalScrollIndicator={false}
          bounces={false}>

          {/* PILIHAN CEPAT */}

          {screen === 'options' && (
            <>
              <Text
                variant="heading2"
                accessibilityRole="header">
                Pilihan cepat
              </Text>

              <View style={styles.options}>

                {quickMenuOptions.map((option) => (
                  <Pressable
                    key={option.id}
                    accessibilityRole="button"
                    onPress={() =>
                      handleOptionPress(option.id)
                    }
                    style={({ pressed }) => [
                      styles.option,
                      {
                        backgroundColor:
                          colors[option.color],
                      },
                      pressed &&
                        styles.pressed,
                    ]}>

                    <Image
                      source={option.image}
                      style={styles.optionImage}
                      contentFit="contain"
                      accessible={false}
                    />

                    <Text
                      variant="heading3"
                      style={styles.optionLabel}>
                      {option.label}
                    </Text>

                    <Image
                      source={require(
                        '@/assets/ilustrasi/icon/lanjut.svg'
                      )}
                      style={styles.optionIcon}
                      tintColor={colors.text}
                      contentFit="contain"
                      accessible={false}
                    />

                  </Pressable>
                ))}

              </View>

              <Button
                label="Tutup"
                variant="link"
                onPress={onClose}
              />

            </>
          )}

          {/* BAHAN DI RUMAH */}

          {screen === 'ingredients' && (
            <>
              <View style={styles.header}>

                <BackButton
                  onPress={handleBack}
                />

                <Text
                  variant="heading2"
                  style={styles.headerTitle}>
                  Bahan di rumah
                </Text>

              </View>

              <Text variant="body">
                Pilih bahan yang masih tersedia
                dan isi jumlahnya.
              </Text>

              <View style={styles.ingredientGrid}>

                {stockIngredientOptions.map(
                  (ingredient) => {
                    const checked =
                      ingredients.some(
                        (item) =>
                          item.ingredientId ===
                          ingredient.id,
                      );

                    return (
                      <Pressable
                        key={ingredient.id}
                        accessibilityRole="checkbox"
                        accessibilityLabel={
                          ingredient.name
                        }
                        accessibilityState={{
                          checked,
                        }}
                        onPress={() =>
                          toggleIngredient(
                            ingredient.id,
                            ingredient.name,
                            ingredient.units[0],
                          )
                        }
                        style={[
                          styles.ingredientCard,

                          checked &&
                            styles.selectedIngredient,
                        ]}>

                        <Image
                          source={ingredient.image}
                          style={
                            styles.ingredientImage
                          }
                          contentFit="contain"
                          accessible={false}
                        />

                        <Text
                          variant="captionBold"
                          style={styles.centerText}>
                          {ingredient.name}
                        </Text>

                        {checked && (
                          <View style={styles.checkBadge}>

                            <Image
                              source={require(
                                '@/assets/ilustrasi/icon/centang.svg'
                              )}
                              style={styles.checkIcon}
                              tintColor={
                                colors.textOnDark
                              }
                              contentFit="contain"
                              accessible={false}
                            />

                          </View>
                        )}

                      </Pressable>
                    );
                  },
                )}

              </View>

              {/* JUMLAH DAN SATUAN */}

              {ingredients.length > 0 && (
                <View style={styles.amountList}>

                  <Text variant="heading3">
                    Jumlah bahan
                  </Text>

                  {ingredients.map((ingredient) => {
                    const option =
                      stockIngredientOptions.find(
                        (item) =>
                          item.id ===
                          ingredient.ingredientId,
                      );

                    return (
                      <View
                        key={
                          ingredient.ingredientId
                        }
                        style={styles.amountCard}>

                        <Text variant="bodyBold">
                          {ingredient.name}
                        </Text>

                        <View style={styles.amountRow}>

                          <View style={styles.amountField}>

                            <TextField
                              value={
                                ingredient.amount
                              }
                              onChangeText={(value) =>
                                updateAmount(
                                  ingredient.ingredientId,
                                  value,
                                )
                              }
                              keyboardType="decimal-pad"
                              placeholder="Jumlah"
                              maxLength={10}
                              accessibilityLabel={
                                `Jumlah ${ingredient.name}`
                              }
                              style={
                                styles.amountInput
                              }
                            />

                          </View>

                          <View style={styles.unitOptions}>

                            {option?.units.map(
                              (unit) => {
                                const selected =
                                  ingredient.unit === unit;

                                return (
                                  <Pressable
                                    key={unit}
                                    accessibilityRole="radio"
                                    accessibilityState={{
                                      checked: selected,
                                    }}
                                    onPress={() =>
                                      updateUnit(
                                        ingredient.ingredientId,
                                        unit,
                                      )
                                    }
                                    style={[
                                      styles.unitOption,

                                      selected &&
                                        styles.selectedUnit,
                                    ]}>

                                    <Text variant="captionBold">
                                      {unit}
                                    </Text>

                                  </Pressable>
                                );
                              },
                            )}

                          </View>

                        </View>

                      </View>
                    );
                  })}

                </View>
              )}

              {validation.length > 0 && (
                <Text
                  variant="captionBold"
                  color="emergencyText"
                  accessibilityLiveRegion="polite">
                  {validation}
                </Text>
              )}

              <Button
                label="Lihat usulan"
                onPress={submitIngredients}
              />

              <Button
                label="Batal"
                variant="secondary"
                onPress={handleBack}
              />

            </>
          )}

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

  sheet: {
    flexGrow: 0,

    width: '100%',

    maxWidth:
      sizes.maxContentWidth -
      2 * spacing[12],

    backgroundColor: colors.sheet,
    borderRadius: radius.sheet,
  },

  content: {
    paddingTop: spacing[24],
    paddingHorizontal: spacing[20],
    paddingBottom: spacing[20],

    gap: spacing[12],
  },

  header: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[8],
  },

  headerTitle: {
    flex: 1,
  },

  options: {
    gap: spacing[12],
  },

  option: {
    minHeight: 64,

    flexDirection: 'row',
    alignItems: 'center',

    borderRadius: radius.button,

    paddingHorizontal: spacing[12],
    paddingVertical: spacing[8],

    gap: spacing[12],
  },

  optionLabel: {
    flex: 1,
  },

  optionImage: {
    width: 42,
    height: 42,
  },

  optionIcon: {
    width: 20,
    height: 20,
  },

  pressed: {
    opacity: 0.8,
  },

  ingredientGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',

    gap: spacing[8],
  },

  ingredientCard: {
    width: '31%',
    minHeight: 100,

    borderRadius: radius.input,

    borderWidth: 2,
    borderColor: colors.inputBorder,

    backgroundColor: colors.sheet,

    alignItems: 'center',
    justifyContent: 'center',

    padding: spacing[4],
    gap: spacing[4],
  },

  selectedIngredient: {
    backgroundColor:
      colors.choiceSelected,

    borderColor:
      colors.choiceSelectedBorder,

    borderWidth: 3,
  },

  ingredientImage: {
    width: 48,
    height: 48,
  },

  checkBadge: {
    position: 'absolute',

    right: -2,
    top: -4,

    width: 24,
    height: 24,
    borderRadius: 12,

    backgroundColor:
      colors.actionPrimary,

    alignItems: 'center',
    justifyContent: 'center',
  },

  checkIcon: {
    width: 14,
    height: 14,
  },

  amountList: {
    gap: spacing[8],
  },

  amountCard: {
    backgroundColor:
      colors.recipeIngredientBackground,

    borderRadius: radius.input,

    padding: spacing[12],
    gap: spacing[8],
  },

  amountRow: {
    flexDirection: 'row',
    alignItems: 'center',

    gap: spacing[8],
  },

  amountField: {
    flex: 1,
    minWidth: 0,
  },

  amountInput: {
    minHeight: 48,
  },

  unitOptions: {
    flexDirection: 'row',
    flexWrap: 'wrap',

    gap: spacing[4],
  },

  unitOption: {
    minHeight: 48,

    alignItems: 'center',
    justifyContent: 'center',

    borderRadius: radius.small,
    borderWidth: 2,
    borderColor: colors.inputBorder,

    backgroundColor: colors.sheet,

    paddingHorizontal: spacing[8],
    paddingVertical: spacing[4],
  },

  selectedUnit: {
    backgroundColor:
      colors.choiceSelected,

    borderColor:
      colors.choiceSelectedBorder,
  },

  centerText: {
    textAlign: 'center',
  },
});
