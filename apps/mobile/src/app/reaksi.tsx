import { Image } from 'expo-image';

import {
  router,
  useLocalSearchParams,
} from 'expo-router';

import { StatusBar } from 'expo-status-bar';

import { useState } from 'react';

import {
  ScrollView,
  StyleSheet,
  View,
  useWindowDimensions,
} from 'react-native';

import {
  useSafeAreaInsets,
} from 'react-native-safe-area-context';

import {
  ScreenHeader,
} from '@/components/blocks/ScreenHeader';

import {
  ReactionSymptomCard,
} from '@/components/blocks/ReactionSymptomCard';

import { Button } from '@/components/ui/Button';
import { Text } from '@/components/ui/Text';

import {
  reactionSymptoms,
  type ReactionSymptomId,
} from '@/data/reaction';

import {
  getRecipeById,
} from '@/data/recipes';

import {
  colors,
  sizes,
  spacing,
} from '@/theme';

/**
 * S-23 Reaksi setelah makan.
 *
 * FRONTEND PREVIEW ONLY.
 *
 * Pilihan gejala masih menggunakan
 * state lokal.
 *
 * Belum menyimpan bahan curiga,
 * mencabut menu, membatalkan pesanan,
 * atau mengirim data ke server.
 */
export default function ReactionScreen() {
  const insets = useSafeAreaInsets();

  const { width, fontScale } =
    useWindowDimensions();

  const { id, preview } =
    useLocalSearchParams<{
      id?: string;
      preview?: string;
    }>();

  const recipe = getRecipeById(
    id ?? 'bubur-kembung-bayam',
  );

  const [selected, setSelected] =
    useState<ReactionSymptomId[]>(
      preview === 'rash' ? ['rash'] : [],
    );

  const [showError, setShowError] =
    useState(false);

  const largeText =
    fontScale >= 1.5 || width < 320;

  const mainSymptoms =
    reactionSymptoms.filter(
      (symptom) => symptom.urgent,
    );

  const rashSymptom =
    reactionSymptoms.find(
      (symptom) => symptom.id === 'rash',
    );

  function goBack() {
    if (router.canGoBack()) {
      router.back();
      return;
    }

    router.replace('/menu');
  }

  function toggleSymptom(
    symptomId: ReactionSymptomId,
  ) {
    setShowError(false);

    setSelected((previous) =>
      previous.includes(symptomId)
        ? previous.filter(
            (item) => item !== symptomId,
          )
        : [...previous, symptomId],
    );
  }

  function handleContinue() {
    if (selected.length === 0) {
      setShowError(true);
      return;
    }

    const hasUrgentSymptom =
      reactionSymptoms.some(
        (symptom) =>
          symptom.urgent &&
          selected.includes(symptom.id),
      );

    /*
     * Navigasi preview mengikuti
     * alur dalam dokumentasi NOURBIE.
     *
     * Penyimpanan hasil reaksi dan
     * penguncian menu ditangani
     * pada tahap integrasi.
     */

    if (hasUrgentSymptom) {
      router.replace('/darurat');
      return;
    }

    router.replace('/periksa/bahaya');
  }

  return (
    <View
      style={[
        styles.screen,
        {
          paddingTop: insets.top,
        },
      ]}>

      <StatusBar style="dark" />

      <View style={styles.column}>

        <ScreenHeader
          title="Reaksi setelah makan"
          titleVariant="heading2"
          onBack={goBack}
        />

        <ScrollView
          style={styles.scroll}
          contentContainerStyle={
            styles.scrollContent
          }
          showsVerticalScrollIndicator={false}
          bounces={false}>

          {/* Hidangan yang dilaporkan */}
          {recipe ? (
            <View style={styles.recipeRow}>

              <Image
                source={recipe.image}
                style={styles.recipeImage}
                contentFit="contain"
                accessible={false}
              />

              <Text
                variant="heading3"
                style={styles.recipeName}>
                {recipe.name}
              </Text>

            </View>
          ) : (
            <Text variant="heading3">
              Data hidangan belum tersedia
            </Text>
          )}

          {/* Pilihan empat gejala utama */}
          <View style={styles.symptomGrid}>

            {largeText ? (
              mainSymptoms.map((symptom) => (
                <ReactionSymptomCard
                  key={symptom.id}
                  symptom={symptom}
                  checked={
                    selected.includes(
                      symptom.id,
                    )
                  }
                  onPress={() =>
                    toggleSymptom(symptom.id)
                  }
                  horizontal
                />
              ))
            ) : (
              <>
                <View style={styles.symptomRow}>

                  {mainSymptoms
                    .slice(0, 2)
                    .map((symptom) => (
                      <ReactionSymptomCard
                        key={symptom.id}
                        symptom={symptom}
                        checked={
                          selected.includes(
                            symptom.id,
                          )
                        }
                        onPress={() =>
                          toggleSymptom(
                            symptom.id,
                          )
                        }
                      />
                    ))}

                </View>

                <View style={styles.symptomRow}>

                  {mainSymptoms
                    .slice(2, 4)
                    .map((symptom) => (
                      <ReactionSymptomCard
                        key={symptom.id}
                        symptom={symptom}
                        checked={
                          selected.includes(
                            symptom.id,
                          )
                        }
                        onPress={() =>
                          toggleSymptom(
                            symptom.id,
                          )
                        }
                      />
                    ))}

                </View>
              </>
            )}

            {/* Ruam atau gatal */}
            {rashSymptom && (
              <ReactionSymptomCard
                symptom={rashSymptom}
                checked={
                  selected.includes('rash')
                }
                onPress={() =>
                  toggleSymptom('rash')
                }
                horizontal
              />
            )}

          </View>

          {/* Catatan privasi */}
          <View style={styles.privacyRow}>

            <Image
              source={require(
                '@/assets/ilustrasi/icon/hp.svg'
              )}
              style={styles.privacyIcon}
              tintColor={colors.text}
              contentFit="contain"
              accessible={false}
            />

            <Text
              variant="caption"
              style={styles.privacyText}>
              Catatan ini hanya ada di HP ini.
              Beri tahu pengasuh lain.
            </Text>

          </View>

          {/* Validasi pilihan */}
          {showError && (
            <Text
              variant="bodyBold"
              color="emergency"
              accessibilityLiveRegion="polite">
              Pilih gejala yang dialami anak.
            </Text>
          )}

        </ScrollView>

        {/* Tombol lanjut */}
        <View
          style={[
            styles.footer,
            {
              paddingBottom: Math.max(
                insets.bottom,
                spacing[24],
              ),
            },
          ]}>

          <Button
            label="Lanjut"
            onPress={handleContinue}
          />

        </View>

      </View>

    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,

    alignItems: 'center',

    backgroundColor:
      colors.reactionBackground,
  },

  column: {
    flex: 1,

    width: '100%',
    maxWidth: sizes.maxContentWidth,
  },

  scroll: {
    flex: 1,
  },

  scrollContent: {
    flexGrow: 1,

    paddingHorizontal: spacing[20],
    paddingTop: spacing[8],
    paddingBottom: spacing[24],

    gap: spacing[16],
  },

  recipeRow: {
    flexDirection: 'row',

    alignItems: 'center',

    gap: spacing[12],
  },

  recipeImage: {
    width: 72,
    height: 72,
  },

  recipeName: {
    flex: 1,
  },

  symptomGrid: {
    gap: spacing[12],
  },

  symptomRow: {
    flexDirection: 'row',
    alignItems: 'stretch',

    gap: spacing[12],
  },

  privacyRow: {
    flexDirection: 'row',

    alignItems: 'flex-start',

    gap: spacing[12],
  },

  privacyIcon: {
    width: 22,
    height: 22,
  },

  privacyText: {
    flex: 1,
  },

  footer: {
    paddingTop: spacing[12],

    paddingHorizontal: spacing[20],

    backgroundColor:
      colors.reactionBackground,
  },
});