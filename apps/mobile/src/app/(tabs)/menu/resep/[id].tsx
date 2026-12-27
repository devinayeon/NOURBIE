import { Image } from 'expo-image';
import { router, useLocalSearchParams } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { useState } from 'react';
import {
  Alert,
  ScrollView,
  StyleSheet,
  View,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { RecipeSteps } from '@/components/blocks/RecipeSteps';
import { BackButton } from '@/components/ui/BackButton';
import { Button } from '@/components/ui/Button';
import { IngredientCard } from '@/components/ui/IngredientCard';
import { Sheet } from '@/components/ui/Sheet';
import { Text } from '@/components/ui/Text';
import { TextureCard } from '@/components/ui/TextureCard';

import {
  getRecipeById,
  textureOptions,
  type Recipe,
} from '@/data/recipes';

import {
  colors,
  sizes,
  spacing,
} from '@/theme';

function RecipeHero({
  recipe,
  topInset,
  onBack,
}: {
  recipe: Recipe;
  topInset: number;
  onBack: () => void;
}) {
  return (
    <View
      style={[
        styles.hero,
        {
          height: 304 + topInset,
        },
      ]}>

      <Image
        source={recipe.image}
        style={styles.heroDish}
        contentFit="contain"
        accessible={false}
      />

      <Image
        source={require('@/assets/ilustrasi/bahan/bayam.svg')}
        style={styles.heroSpinach}
        contentFit="contain"
        accessible={false}
      />

      <Image
        source={require('@/assets/ilustrasi/bahan/wortel.svg')}
        style={styles.heroCarrot}
        contentFit="contain"
        accessible={false}
      />

      <View
        style={[
          styles.backButton,
          {
            top: topInset + spacing[8],
          },
        ]}>
        <BackButton onPress={onBack} />
      </View>
    </View>
  );
}

function RecipeContent({
  recipe,
  cooked,
  onCooked,
  onReaction,
  bottomInset,
}: {
  recipe: Recipe;
  cooked: boolean;
  onCooked: () => void;
  onReaction: () => void;
  bottomInset: number;
}) {
  const ingredientRows = [];

  for (
    let index = 0;
    index < recipe.ingredients.length;
    index += 3
  ) {
    ingredientRows.push(
      recipe.ingredients.slice(index, index + 3),
    );
  }

  return (
    <Sheet
      style={[
        styles.sheet,
        {
          paddingBottom: bottomInset + spacing[16],
        },
      ]}>

      {/* Recipe title */}
      <View style={styles.heading}>
        <Text variant="heading1">
          {recipe.name}
        </Text>

        <Text
          variant="bodyBold"
          color="textMuted">
          {recipe.description}
        </Text>
      </View>

      {/* Ingredients */}
      <View style={styles.ingredientGrid}>
        {ingredientRows.map((row, index) => (
          <View
            key={index}
            style={styles.ingredientRow}>

            {row.map((ingredient) => (
              <IngredientCard
                key={ingredient.id}
                name={ingredient.name}
                amount={ingredient.amount}
                image={ingredient.image}
              />
            ))}

            {Array.from({
              length: 3 - row.length,
            }).map((_, emptyIndex) => (
              <View
                key={`empty-${emptyIndex}`}
                style={styles.emptyIngredient}
              />
            ))}
          </View>
        ))}
      </View>

      {/* Cooking instructions */}
      <RecipeSteps steps={recipe.steps} />

      {/* Recommended texture */}
      <View style={styles.textureSection}>
        <Text variant="heading3">
          Tekstur {recipe.textureAgeLabel}
        </Text>

        <View style={styles.textureRow}>
          {textureOptions.map((texture) => (
            <TextureCard
              key={texture.id}
              label={texture.label}
              image={texture.image}
              recommended={
                texture.id === recipe.texture
              }
            />
          ))}
        </View>
      </View>

      {/* Actions */}
      <View style={styles.actions}>
        <Button
          label={
            cooked
              ? 'Sudah ditandai dimasak'
              : 'Sudah dimasak'
          }
          variant="primary"
          onPress={onCooked}
          disabled={cooked}
        />

        <Button
          label="Gatal atau sesak"
          variant="emergencyOutline"
          onPress={onReaction}
        />
      </View>
    </Sheet>
  );
}

export default function RecipeScreen() {
  const { id } = useLocalSearchParams<{
    id: string;
  }>();

  const insets = useSafeAreaInsets();

  const recipe = getRecipeById(id);

  // Temporary UI state.
  // Replace with the local meal record during integration.
  const [cookedRecipeId, setCookedRecipeId] =
    useState<string | null>(null);

  const cooked = cookedRecipeId === id;

  function handleBack() {
    if (router.canGoBack()) {
      router.back();
      return;
    }

    router.replace('/menu');
  }

  function handleCooked() {
    if (!recipe) {
      return;
    }

    setCookedRecipeId(recipe.id);
  }

  function handleReaction() {
    if (!recipe) {
      return;
    }

    router.push({
      pathname: '/reaksi',
      params: {
        id: recipe.id,
      },
    });
  }

  if (!recipe) {
    return (
      <View
        style={[
          styles.screen,
          {
            paddingTop: insets.top,
          },
        ]}>
        <StatusBar style="dark" />

        <View style={styles.notFound}>
          <BackButton onPress={handleBack} />

          <View style={styles.notFoundContent}>
            <Text variant="heading2">
              Resep belum tersedia
            </Text>

            <Text
              variant="body"
              color="textMuted"
              style={styles.centerText}>
              Rincian resep ini belum tersedia.
            </Text>

            <Button
              label="Kembali"
              variant="primary"
              onPress={handleBack}
            />
          </View>
        </View>
      </View>
    );
  }

  return (
    <View style={styles.screen}>
      <StatusBar style="dark" />

      <ScrollView
        style={styles.scroll}
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}>

        <View style={styles.page}>
          <RecipeHero
            recipe={recipe}
            topInset={insets.top}
            onBack={handleBack}
          />

          <RecipeContent
            recipe={recipe}
            cooked={cooked}
            onCooked={handleCooked}
            onReaction={handleReaction}
            bottomInset={insets.bottom}
          />
        </View>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: colors.recipeBackground,
  },

  scroll: {
    flex: 1,
  },

  scrollContent: {
    flexGrow: 1,
    alignItems: 'center',
  },

  page: {
    flexGrow: 1,
    width: '100%',
    maxWidth: sizes.maxContentWidth,
    backgroundColor: colors.sheet,
  },

  hero: {
    width: '100%',
    position: 'relative',
    overflow: 'hidden',
    backgroundColor: colors.recipeBackground,
  },

  heroDish: {
    position: 'absolute',
    width: 320,
    height: 320,
    right: -18,
    bottom: -4,
  },

  heroSpinach: {
    position: 'absolute',
    width: 64,
    height: 64,
    left: spacing[4],
    bottom: 112,
  },

  heroCarrot: {
    position: 'absolute',
    width: 64,
    height: 64,
    left: spacing[16],
    bottom: spacing[16],
  },

  backButton: {
    position: 'absolute',
    left: spacing[16],
    zIndex: 2,
  },

  sheet: {
    marginTop: -24,
    paddingTop: spacing[24],
    paddingHorizontal: spacing[20],
    gap: spacing[20],
  },

  heading: {
    gap: spacing[4],
  },

  ingredientGrid: {
    gap: spacing[8],
  },

  ingredientRow: {
    flexDirection: 'row',
    gap: spacing[8],
  },

  emptyIngredient: {
    flex: 1,
  },

  textureSection: {
    gap: spacing[8],
  },

  textureRow: {
    flexDirection: 'row',
    alignItems: 'stretch',
    gap: spacing[8],
  },

  actions: {
    gap: spacing[12],
    marginTop: spacing[12],
  },

  notFound: {
    flex: 1,
    width: '100%',
    maxWidth: sizes.maxContentWidth,
    alignSelf: 'center',
    padding: spacing[20],
  },

  notFoundContent: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'stretch',
    gap: spacing[16],
  },

  centerText: {
    textAlign: 'center',
  },
});
