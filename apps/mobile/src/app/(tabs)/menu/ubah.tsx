import { Image } from 'expo-image';

import {
  router,
  useLocalSearchParams,
} from 'expo-router';

import { StatusBar } from 'expo-status-bar';

import {
  useEffect,
  useState,
} from 'react';

import {
  Keyboard,
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  StyleSheet,
  View,
} from 'react-native';

import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { MenuComparisonCard } from '@/components/blocks/MenuComparisonCard';
import { MenuRequestField } from '@/components/blocks/MenuRequestField';
import { QuickMenuSheet } from '@/components/blocks/QuickMenuSheet';
import { UnderstoodChip } from '@/components/blocks/UnderstoodChip';

import { BackButton } from '@/components/ui/BackButton';
import { Button } from '@/components/ui/Button';
import { Text } from '@/components/ui/Text';

import {
  AI_TIMEOUT_MS,
  createPreviewSuggestion,
  createQuickMenuInput,
  currentDailyBudget,
  exampleMenuRequest,
  exampleSuggestion,
  isTextMenuInput,
  menuEditIllustrations,

  type MenuChangeInput,
  type MenuSuggestion,
  type OwnedIngredient,
  type QuickMenuOptionId,
} from '@/data/menuSuggestion';

import { formatRupiah } from '@/lib/money';

import {
  colors,
  radius,
  sizes,
  spacing,
} from '@/theme';

type MenuEditState =
  | 'ready'
  | 'loading'
  | 'error'
  | 'suggestion';

function getPreviewState(
  preview: string | undefined,
): MenuEditState {
  switch (preview) {
    case 'loading':
    case 'error':
    case 'suggestion':
      return preview;

    case 'quick-result':
    case 'cheaper-result':
    case 'stock-result':
      return 'suggestion';

    default:
      return 'ready';
  }
}

function getInitialRequest(
  preview: string | undefined,
): string {
  if (
    preview === 'ready' ||
    preview === 'loading' ||
    preview === 'error' ||
    preview === 'suggestion'
  ) {
    return exampleMenuRequest;
  }

  return '';
}

function getInitialSuggestion(
  preview: string | undefined,
): MenuSuggestion | null {
  switch (preview) {
    case 'suggestion':
      return exampleSuggestion;

    case 'quick-result':
      return createPreviewSuggestion(
        createQuickMenuInput(
          'withoutFish',
          currentDailyBudget,
        ),
      );

    case 'cheaper-result':
      return createPreviewSuggestion(
        createQuickMenuInput(
          'cheaper',
          currentDailyBudget,
        ),
      );

    case 'stock-result':
      return createPreviewSuggestion(
        createQuickMenuInput(
          'ownedIngredients',
          currentDailyBudget,
          [
            {
              ingredientId: 'telur_ayam',
              name: 'Telur',
              amount: 3,
              unit: 'butir',
            },
          ],
        ),
      );

    default:
      return null;
  }
}

/**
 * Header utama S-12.
 */
function MenuEditHeader({
  title,
  onBack,
}: {
  title: string;
  onBack: () => void;
}) {
  return (
    <View style={styles.header}>

      <BackButton onPress={onBack} />

      <Text
        variant="heading1"
        accessibilityRole="header"
        style={styles.headerTitle}>
        {title}
      </Text>

    </View>
  );
}

/**
 * Pemberitahuan privasi AI.
 */
function PrivacyNotice() {
  return (
    <View style={styles.privacyNotice}>

      <Image
        source={require(
          '@/assets/ilustrasi/icon/peringatan.svg'
        )}
        style={styles.privacyIcon}
        tintColor={colors.menuPrivacyWarning}
        contentFit="contain"
        accessible={false}
      />

      <Text
        variant="captionBold"
        color="textOnDark"
        style={styles.privacyText}>
        Tulisan ini dikirim ke layanan AI.
        {'\n'}
        Jangan tulis nama anak.
      </Text>

    </View>
  );
}

/**
 * Ilustrasi tiga hidangan S-12.
 */
function MenuIllustrations() {
  return (
    <View style={styles.illustrations}>

      {menuEditIllustrations.map(
        (illustration) => (
          <Image
            key={illustration.id}
            source={illustration.image}
            style={[
              styles.sideMeal,

              illustration.id === 'center' &&
                styles.centerMeal,

              illustration.id === 'left' &&
                styles.leftMeal,

              illustration.id === 'right' &&
                styles.rightMeal,
            ]}
            contentFit="contain"
            accessible={false}
          />
        ),
      )}

    </View>
  );
}

/**
 * Pesan ketika proses gagal.
 */
function RequestErrorNotice({
  quick,
}: {
  quick: boolean;
}) {
  return (
    <View
      style={styles.errorNotice}
      accessibilityLiveRegion="polite">

      <Image
        source={require(
          '@/assets/ilustrasi/icon/peringatan.svg'
        )}
        style={styles.errorIcon}
        tintColor={colors.emergency}
        contentFit="contain"
        accessible={false}
      />

      <Text
        variant="bodyBold"
        color="emergencyText"
        style={styles.errorText}>

        {quick
          ? 'Menu belum bisa disusun ulang. Coba lagi.'
          : 'AI belum bisa menjawab. Tulisan masih tersimpan.'}

      </Text>

    </View>
  );
}

/**
 * Placeholder kartu perbandingan.
 *
 * Digunakan ketika rincian menu belum tersedia.
 * Tidak menampilkan harga atau makanan palsu.
 */
function EmptyComparisonCard({
  label,
  suggested = false,
}: {
  label: string;
  suggested?: boolean;
}) {
  return (
    <View
      style={[
        styles.emptyCard,

        suggested
          ? styles.emptySuggested
          : styles.emptyPrevious,
      ]}>

      <View
        style={[
          styles.emptyCardLabel,

          suggested &&
            styles.emptySuggestedLabel,
        ]}>

        <Text variant="captionBold">
          {label}
        </Text>

      </View>

      <View style={styles.emptyImageArea}>

        <Image
          source={require(
            '@/assets/ilustrasi/icon/mangkuk.svg'
          )}
          style={styles.emptyBowl}
          tintColor={colors.textMuted}
          contentFit="contain"
          accessible={false}
        />

      </View>

      <Text
        variant="bodyBold"
        style={styles.centerText}>
        Belum tersedia
      </Text>

      <Text variant="heading3">
        Rp —
      </Text>

    </View>
  );
}

/**
 * Perbandingan tambahan sesuai kontrak API.
 */
function ComparisonDetails({
  suggestion,
}: {
  suggestion: MenuSuggestion;
}) {
  const comparison =
    suggestion.comparison;

  if (!comparison) {
    return null;
  }

  const difference =
    comparison.selisih_rp;

  const differenceLabel =
    difference < 0
      ? `Hemat ${formatRupiah(
          Math.abs(difference),
        )}`
      : difference > 0
        ? `Bertambah ${formatRupiah(
            difference,
          )}`
        : 'Biaya tetap';

  return (
    <View style={styles.comparisonDetails}>

      <Text variant="heading3">
        {differenceLabel}
      </Text>

      <View style={styles.detailDivider} />

      <Text variant="captionBold">
        Hari dengan protein hewani
      </Text>

      <View style={styles.detailRow}>

        <Text variant="body">
          {comparison.hari_hewani[0]} hari
        </Text>

        <Text variant="body">
          →
        </Text>

        <Text variant="bodyBold">
          {comparison.hari_hewani[1]} hari
        </Text>

      </View>

      {comparison.bahan_keluar.length > 0 && (
        <View style={styles.detailSection}>

          <Text variant="captionBold">
            Bahan keluar
          </Text>

          <Text variant="body">
            {comparison.bahan_keluar.join(', ')}
          </Text>

        </View>
      )}

      {comparison.bahan_masuk.length > 0 && (
        <View style={styles.detailSection}>

          <Text variant="captionBold">
            Bahan masuk
          </Text>

          <Text variant="body">
            {comparison.bahan_masuk.join(', ')}
          </Text>

        </View>
      )}

    </View>
  );
}

/**
 * Satu tampilan usulan untuk
 * jalur AI dan pilihan cepat.
 */
function SuggestionContent({
  suggestion,
  onRemoveChange,
}: {
  suggestion: MenuSuggestion;
  onRemoveChange: (id: string) => void;
}) {
  return (
    <View style={styles.suggestionContent}>

      {/* YANG SAYA PAHAMI */}

      <View style={styles.understoodSection}>

        <Text variant="bodyBold">
          Yang saya pahami
        </Text>

        <View style={styles.chips}>

          {suggestion.understood.map(
            (change) => (
              <UnderstoodChip
                key={change.id}
                label={change.label}
                onRemove={() =>
                  onRemoveChange(change.id)
                }
              />
            ),
          )}

        </View>

      </View>

      {/* BAGIAN YANG TIDAK DIPAHAMI */}

      {suggestion.notUnderstood.length > 0 && (
        <View style={styles.notUnderstood}>

          <Text variant="captionBold">
            Belum saya pahami
          </Text>

          {suggestion.notUnderstood.map(
            (item, index) => (
              <Text
                key={`${item}-${index}`}
                variant="body">
                {item}
              </Text>
            ),
          )}

        </View>
      )}

      {/* PERBANDINGAN MENU */}

      <View style={styles.comparisonRow}>

        {suggestion.previous ? (
          <MenuComparisonCard
            meal={suggestion.previous}
            variant="previous"
          />
        ) : (
          <EmptyComparisonCard
            label="Menu lama"
          />
        )}

        {suggestion.suggested ? (
          <MenuComparisonCard
            meal={suggestion.suggested}
            variant="suggested"
          />
        ) : (
          <EmptyComparisonCard
            label="Menu usulan"
            suggested
          />
        )}

      </View>

      {/* TOTAL MINGGUAN */}

      <View style={styles.weeklyTotal}>

        <Text variant="bodyBold">
          Seminggu jadi
        </Text>

        <Text variant="heading3">

          {suggestion.weeklyTotal !== null
            ? formatRupiah(
                suggestion.weeklyTotal,
              )
            : 'Rp —'}

        </Text>

      </View>

      {/* PERBANDINGAN TAMBAHAN */}

      <ComparisonDetails
        suggestion={suggestion}
      />

      {/* INFORMASI ALERGI */}

      {suggestion.allergyNotice && (
        <View style={styles.allergyNotice}>

          <Image
            source={require(
              '@/assets/ilustrasi/icon/silang.svg'
            )}
            style={styles.allergyIcon}
            tintColor={colors.emergency}
            contentFit="contain"
            accessible={false}
          />

          <Text variant="captionBold">
            {suggestion.allergyNotice}
          </Text>

        </View>
      )}

      {/* DATA USULAN BELUM TERSEDIA */}

      {suggestion.unavailableMessage && (
        <Text
          variant="caption"
          color="textMuted">
          {suggestion.unavailableMessage}
          {' '}
          Penyusun menu belum terhubung.
        </Text>
      )}

    </View>
  );
}

/**
 * S-12 Ubah menu.
 *
 * FRONTEND PREVIEW ONLY.
 *
 * - Teks atau perubahan terstruktur.
 * - Pilihan cepat tidak memakai LLM.
 * - Semua jalur menggunakan tampilan
 *   usulan yang sama.
 *
 * Belum mengaktifkan menu baru karena
 * solver dan verifikasi belum terintegrasi.
 */
export default function EditMenuScreen() {
  const insets = useSafeAreaInsets();

  const { preview } =
    useLocalSearchParams<{
      preview?: string;
    }>();

  const [screen, setScreen] =
    useState<MenuEditState>(
      () => getPreviewState(preview),
    );

  const [request, setRequest] =
    useState(
      () => getInitialRequest(preview),
    );

  const [quickVisible, setQuickVisible] =
    useState(preview === 'quick');

  const [submission, setSubmission] =
    useState<MenuChangeInput | null>(
      null,
    );

  const [suggestion, setSuggestion] =
    useState<MenuSuggestion | null>(
      () => getInitialSuggestion(preview),
    );

  const [validation, setValidation] =
    useState('');

  const [feedback, setFeedback] =
    useState('');

  const [failureCount, setFailureCount] =
    useState(
      preview === 'error' ? 1 : 0,
    );

  const [pending, setPending] =
    useState(false);

  /**
   * Preview state untuk pengujian UI.
   */
  const [previousPreview, setPreviousPreview] = useState(preview);
  if (preview !== previousPreview) {
    setPreviousPreview(preview);
    setScreen(getPreviewState(preview));

    setRequest(
      getInitialRequest(preview),
    );

    setSuggestion(
      getInitialSuggestion(preview),
    );

    setQuickVisible(
      preview === 'quick',
    );

    setSubmission(null);
    setValidation('');
    setFeedback('');
    setPending(false);

    setFailureCount(
      preview === 'error' ? 1 : 0,
    );
  }

  /**
   * Simulasi proses.
   *
   * Untuk integrasi sebenarnya,
   * blok ini diganti dengan pemanggilan
   * API dan pencarian atlas.
   */
  useEffect(() => {
    if (
      screen !== 'loading' ||
      !pending ||
      !submission
    ) {
      return;
    }

    const textInput =
      isTextMenuInput(submission);

    const resultDelay =
      textInput ? 1_800 : 700;

    const resultTimer = setTimeout(() => {
      const result =
        createPreviewSuggestion(
          submission,
        );

      setPending(false);

      if (!result) {
        setSuggestion(null);
        setScreen('error');

        if (textInput) {
          setFailureCount(
            (previous) => previous + 1,
          );
        }

        return;
      }

      setSuggestion(result);
      setScreen('suggestion');

    }, resultDelay);

    const timeoutTimer = setTimeout(() => {
      clearTimeout(resultTimer);

      setPending(false);
      setSuggestion(null);
      setScreen('error');

      if (textInput) {
        setFailureCount(
          (previous) => previous + 1,
        );
      }

    }, AI_TIMEOUT_MS);

    return () => {
      clearTimeout(resultTimer);
      clearTimeout(timeoutTimer);
    };

  }, [
    screen,
    pending,
    submission,
  ]);

  /**
   * Selalu kembali ke S-10.
   */
  function returnToMenu() {
    Keyboard.dismiss();

    setPending(false);
    setSuggestion(null);
    setSubmission(null);

    router.dismissTo('/menu');
  }

  /**
   * Membatalkan loading.
   * Draft teks tetap disimpan.
   */
  function cancelReading() {
    setPending(false);
    setSubmission(null);
    setSuggestion(null);
    setFeedback('');

    setScreen('ready');
  }

  /**
   * Membatalkan usulan.
   * Menu aktif tidak berubah.
   */
  function cancelSuggestion() {
    setSuggestion(null);
    setSubmission(null);
    setFeedback('');

    setScreen('ready');
  }

  function handleBack() {
    if (screen === 'loading') {
      cancelReading();
      return;
    }

    if (screen === 'suggestion') {
      cancelSuggestion();
      return;
    }

    returnToMenu();
  }

  function handleRequestChange(
    value: string,
  ) {
    setRequest(value);

    setValidation('');
    setFeedback('');

    setSuggestion(null);
    setSubmission(null);

    if (screen === 'error') {
      setScreen('ready');
    }
  }

  /**
   * Satu entry point pemrosesan.
   *
   * Input berupa teks atau perubahan.
   * Keduanya tidak pernah digabung.
   */
  function submitInput(
    input: MenuChangeInput,
  ) {
    Keyboard.dismiss();

    setValidation('');
    setFeedback('');

    setQuickVisible(false);
    setSuggestion(null);

    setSubmission(input);
    setPending(true);

    setScreen('loading');
  }

  /**
   * Jalur teks bebas.
   */
  function submitText() {
    const text =
      request.trim();

    if (!text) {
      setValidation(
        'Tulis permintaan atau gunakan pilihan cepat.',
      );

      return;
    }

    submitInput({
      teks: text,
    });
  }

  function openQuickMenu() {
    Keyboard.dismiss();

    setValidation('');
    setQuickVisible(true);
  }

  /**
   * Tanpa ikan / Lebih murah.
   *
   * Langsung diproses.
   * Tidak membutuhkan isi textarea.
   */
  function handleQuickSelect(
    option: QuickMenuOptionId,
  ) {
    if (option === 'ownedIngredients') {
      return;
    }

    const input =
      createQuickMenuInput(
        option,
        currentDailyBudget,
      );

    submitInput(input);
  }

  /**
   * Stok rumah.
   *
   * Diproses sebagai SUDAH_PUNYA.
   */
  function handleSubmitIngredients(
    ingredients: OwnedIngredient[],
  ) {
    if (ingredients.length === 0) {
      return;
    }

    const input =
      createQuickMenuInput(
        'ownedIngredients',
        currentDailyBudget,
        ingredients,
      );

    submitInput(input);
  }

  /**
   * Mencoba ulang input yang sama.
   */
  function retrySubmission() {
    if (submission) {
      submitInput(submission);
      return;
    }

    submitText();
  }

  /**
   * Menghapus interpretasi.
   *
   * Usulan lama dibatalkan.
   * Perubahan yang tersisa diproses ulang.
   */
  function removeSuggestionChange(
    id: string,
  ) {
    if (!suggestion) {
      return;
    }

    const removed =
      suggestion.understood.find(
        (item) => item.id === id,
      );

    if (!removed) {
      return;
    }

    const remaining =
      suggestion.understood.filter(
        (item) => item.id !== id,
      );

    if (
      suggestion.source === 'QUICK'
    ) {
      const changes =
        remaining.flatMap(
          (item) =>
            item.change
              ? [item.change]
              : [],
        );

      if (changes.length > 0) {
        submitInput({
          perubahan: changes,
        });

        return;
      }

      cancelSuggestion();
      return;
    }

    /**
     * Fixture teks asli Figma.
     *
     * Belum memiliki interpretasi
     * terstruktur yang lengkap.
     */
    if (
      id === 'without-fish-thursday'
    ) {
      setRequest(
        'Di rumah masih ada bayam.',
      );
    }

    if (id === 'owned-spinach') {
      setRequest(
        'Ganti ikan hari Kamis.',
      );
    }

    cancelSuggestion();

    setFeedback(
      'Perubahan dihapus. Lihat usulan kembali.',
    );
  }

  /**
   * Belum mengaktifkan rencana dummy.
   *
   * Saat integrasi:
   * periksa izin menu, verifikasi hasil,
   * simpan rencana aktif, kembali ke S-10.
   */
  function applySuggestion() {
    if (!suggestion?.canApply) {
      setFeedback(
        suggestion?.suggested
          ? 'Ini menu contoh. Menu aktif belum diubah.'
          : 'Menu usulan belum tersedia.',
      );

      return;
    }

    /**
     * Penyimpanan rencana aktif belum
     * terintegrasi pada frontend ini.
     */
    setFeedback(
      'Penyimpanan menu belum terhubung.',
    );
  }

  const isLoading =
    screen === 'loading';

  const isError =
    screen === 'error';

  const isSuggestion =
    screen === 'suggestion';

  const isQuickSubmission =
    submission !== null &&
    !isTextMenuInput(submission);

  const headerTitle =
    isSuggestion
      ? suggestion?.source === 'QUICK'
        ? 'Usulan menu'
        : 'Usulan AI'
      : 'Ubah menu';

  return (
    <KeyboardAvoidingView
      style={styles.screen}
      behavior={
        Platform.OS === 'ios'
          ? 'padding'
          : undefined
      }>

      <StatusBar style="dark" />

      <View
        style={[
          styles.column,
          {
            paddingTop: insets.top,
          },
        ]}>

        <MenuEditHeader
          title={headerTitle}
          onBack={handleBack}
        />

        <ScrollView
          style={styles.scroll}
          contentContainerStyle={[
            styles.scrollContent,

            isSuggestion &&
              styles.suggestionScrollContent,
          ]}
          showsVerticalScrollIndicator={false}
          keyboardShouldPersistTaps="handled"
          bounces={false}>

          {/* INPUT */}

          {!isSuggestion && (
            <>
              {!(
                isLoading &&
                isQuickSubmission
              ) && (
                <MenuRequestField
                  value={request}
                  onChangeText={
                    handleRequestChange
                  }
                  invalid={
                    (isError &&
                      !isQuickSubmission) ||
                    validation.length > 0
                  }
                  editable={!isLoading}
                  showCounter={
                    screen === 'ready'
                  }
                  compact={
                    isLoading || isError
                  }
                />
              )}

              {validation.length > 0 && (
                <Text
                  variant="captionBold"
                  color="emergencyText"
                  accessibilityLiveRegion="polite">
                  {validation}
                </Text>
              )}

              {/* READY */}

              {screen === 'ready' && (
                <>
                  <PrivacyNotice />

                  <MenuIllustrations />
                </>
              )}

              {/* LOADING */}

              {isLoading && (
                <View style={styles.loadingArea}>

                  <Image
                    source={
                      isQuickSubmission
                        ? require(
                            '@/assets/ilustrasi/mascot/masak.svg'
                          )
                        : require(
                            '@/assets/ilustrasi/mascot/pantau-tumbuh.svg'
                          )
                    }
                    style={styles.loadingMascot}
                    contentFit="contain"
                    accessible={false}
                  />

                  <Text
                    variant="heading1"
                    style={styles.centerText}
                    accessibilityLiveRegion="polite">

                    {isQuickSubmission
                      ? 'Menyiapkan usulan'
                      : 'Membaca permintaan'}

                  </Text>

                </View>
              )}

              {/* ERROR */}

              {isError && (
                <>
                  <RequestErrorNotice
                    quick={isQuickSubmission}
                  />

                  {failureCount >= 2 && (
                    <Text
                      variant="captionBold"
                      color="textMuted">
                      Gunakan Pilihan cepat
                      untuk mengubah menu.
                    </Text>
                  )}

                  <View style={styles.errorArea}>

                    <Image
                      source={require(
                        '@/assets/ilustrasi/mascot/anak-maaf.svg'
                      )}
                      style={styles.errorMascot}
                      contentFit="contain"
                      accessible={false}
                    />

                  </View>
                </>
              )}
            </>
          )}

          {/* USULAN BERSAMA */}

          {isSuggestion && suggestion && (
            <SuggestionContent
              suggestion={suggestion}
              onRemoveChange={
                removeSuggestionChange
              }
            />
          )}

          {/* FEEDBACK */}

          {feedback.length > 0 && (
            <View style={styles.feedback}>

              <Text
                variant="caption"
                accessibilityLiveRegion="polite">
                {feedback}
              </Text>

            </View>
          )}

        </ScrollView>

        {/* FOOTER */}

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

          {screen === 'ready' && (
            <>
              <Button
                label="Lihat usulan"
                onPress={submitText}
              />

              <Button
                label="Pilihan cepat"
                variant="secondary"
                onPress={openQuickMenu}
              />
            </>
          )}

          {isLoading && (
            <Button
              label="Batal"
              variant="secondary"
              onPress={cancelReading}
            />
          )}

          {isError && (
            <>
              <Button
                label="Coba lagi"
                onPress={retrySubmission}
              />

              <Button
                label="Pilihan cepat"
                variant="secondary"
                onPress={openQuickMenu}
              />
            </>
          )}

          {isSuggestion && (
            <>
              <Button
                label="Pakai"
                onPress={applySuggestion}
              />

              <Button
                label="Batal"
                variant="secondary"
                onPress={cancelSuggestion}
              />
            </>
          )}

        </View>
      </View>

      <QuickMenuSheet
        visible={quickVisible}
        onClose={() =>
          setQuickVisible(false)
        }
        onSelect={handleQuickSelect}
        onSubmitIngredients={
          handleSubmitIngredients
        }
      />

    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  // Layout

  screen: {
    flex: 1,
    alignItems: 'center',

    backgroundColor:
      colors.menuEditBackground,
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
    paddingTop: spacing[12],
    paddingBottom: spacing[20],

    gap: spacing[16],
  },

  suggestionScrollContent: {
    paddingTop: spacing[8],
  },

  centerText: {
    textAlign: 'center',
  },

  // Header

  header: {
    flexDirection: 'row',
    alignItems: 'center',

    paddingHorizontal: spacing[16],
    paddingVertical: spacing[8],

    gap: spacing[12],
  },

  headerTitle: {
    flex: 1,
  },

  // Privacy notice

  privacyNotice: {
    minHeight: 64,

    flexDirection: 'row',
    alignItems: 'center',

    backgroundColor:
      colors.menuPrivacyNotice,

    borderRadius: radius.button,

    paddingHorizontal: spacing[16],
    paddingVertical: spacing[12],

    gap: spacing[12],
  },

  privacyIcon: {
    width: 22,
    height: 22,
  },

  privacyText: {
    flex: 1,
  },

  // Illustrations

  illustrations: {
    minHeight: 120,

    flexDirection: 'row',
    alignItems: 'flex-end',
    justifyContent: 'center',

    marginTop: -6,
  },

  sideMeal: {
    width: 94,
    height: 94,
  },

  centerMeal: {
    width: 114,
    height: 114,

    zIndex: 2,
  },

  leftMeal: {
    marginRight: -5,
  },

  rightMeal: {
    marginLeft: -5,
  },

  // Loading

  loadingArea: {
    flexGrow: 1,
    minHeight: 270,

    alignItems: 'center',
    justifyContent: 'center',

    gap: spacing[24],
  },

  loadingMascot: {
    width: 224,
    height: 170,
  },

  // Error

  errorNotice: {
    flexDirection: 'row',
    alignItems: 'flex-start',

    gap: spacing[12],
  },

  errorIcon: {
    width: 22,
    height: 22,

    marginTop: spacing[2],
  },

  errorText: {
    flex: 1,
  },

  errorArea: {
    flexGrow: 1,
    minHeight: 200,

    alignItems: 'center',
    justifyContent: 'center',
  },

  errorMascot: {
    width: 154,
    height: 184,
  },

  // Suggestion

  suggestionContent: {
    gap: spacing[16],
  },

  understoodSection: {
    gap: spacing[8],
  },

  chips: {
    alignItems: 'flex-start',

    gap: spacing[8],
  },

  notUnderstood: {
    borderRadius: radius.input,

    backgroundColor: colors.sheet,

    padding: spacing[12],
    gap: spacing[4],
  },

  comparisonRow: {
    flexDirection: 'row',
    alignItems: 'stretch',

    gap: spacing[8],
  },

  weeklyTotal: {
    minHeight: 48,

    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    flexWrap: 'wrap',

    gap: spacing[8],

    paddingHorizontal: spacing[16],
    paddingVertical: spacing[8],

    backgroundColor: colors.sheet,

    borderRadius: radius.button,
  },

  allergyNotice: {
    flexDirection: 'row',
    alignItems: 'center',

    gap: spacing[8],
  },

  allergyIcon: {
    width: 20,
    height: 20,
  },

  // Empty comparison card

  emptyCard: {
    flex: 1,
    minWidth: 0,
    minHeight: 274,

    alignItems: 'center',

    borderRadius: radius.card,
    borderWidth: 3,

    paddingHorizontal: spacing[8],
    paddingTop: spacing[12],
    paddingBottom: spacing[16],

    gap: spacing[8],
  },

  emptyPrevious: {
    backgroundColor:
      colors.menuPreviousCard,

    borderColor:
      colors.menuPreviousCard,
  },

  emptySuggested: {
    backgroundColor: colors.sheet,

    borderColor:
      colors.menuSuggestedBorder,
  },

  emptyCardLabel: {
    backgroundColor: colors.sheet,

    borderRadius: radius.small,

    paddingHorizontal: spacing[8],
    paddingVertical: spacing[4],

    alignItems: 'center',
  },

  emptySuggestedLabel: {
    backgroundColor:
      colors.menuSuggestedDate,
  },

  emptyImageArea: {
    flexGrow: 1,
    minHeight: 114,

    alignItems: 'center',
    justifyContent: 'center',
  },

  emptyBowl: {
    width: 76,
    height: 76,

    opacity: 0.45,
  },

  // Comparison details

  comparisonDetails: {
    backgroundColor: colors.sheet,

    borderRadius: radius.input,

    padding: spacing[16],
    gap: spacing[12],
  },

  detailDivider: {
    height: 1,
    backgroundColor:
      colors.inputBorder,

    opacity: 0.35,
  },

  detailRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',

    gap: spacing[8],
  },

  detailSection: {
    gap: spacing[4],
  },

  // Feedback

  feedback: {
    backgroundColor: colors.sheet,

    borderRadius: radius.input,

    padding: spacing[12],
  },

  // Footer

  footer: {
    paddingHorizontal: spacing[20],
    paddingTop: spacing[8],

    backgroundColor:
      colors.menuEditBackground,

    gap: spacing[8],
  },
});
