import {
  router,
  useLocalSearchParams,
} from 'expo-router';

import { StatusBar } from 'expo-status-bar';

import {
  useState,
} from 'react';

import {
  ScrollView,
  StyleSheet,
  View,
} from 'react-native';

import { useSafeAreaInsets } from
  'react-native-safe-area-context';

import { ScreenHeader } from
  '@/components/blocks/ScreenHeader';

import { ConfirmDialog } from
  '@/components/blocks/ConfirmDialog';

import { PrivacyCard } from
  '@/components/blocks/PrivacyCard';

import { Button } from '@/components/ui/Button';
import { Text } from '@/components/ui/Text';

import {
  deleteDialog,
  emptyPrivacySections,
  getPrivacyState,
  offlineDeleteMessage,
  privacySections,
} from '@/data/privacy';

import {
  colors,
  radius,
  sizes,
  spacing,
} from '@/theme';

/**
 * S-17 Data dan privasi.
 *
 * FRONTEND PREVIEW ONLY.
 *
 * Penghapusan masih berupa simulasi.
 * Tidak menghapus SQLite, SecureStore,
 * sesi server, atau data pengguna asli.
 */
export default function PrivacyScreen() {
  const insets = useSafeAreaInsets();

  const { preview } =
    useLocalSearchParams<{
      preview?: string;
    }>();

  const initialState =
    getPrivacyState(preview);

  const [showDeleteDialog, setShowDeleteDialog] =
    useState(
      initialState === 'confirm-delete',
    );

  const [deleted, setDeleted] =
    useState(
      initialState === 'empty' ||
      initialState === 'offline-delete',
    );

  const [offlineDelete, setOfflineDelete] =
    useState(
      initialState === 'offline-delete',
    );

  const [previousPreview, setPreviousPreview] = useState(preview);
  if (preview !== previousPreview) {
    setPreviousPreview(preview);
    const state = getPrivacyState(preview);

    setShowDeleteDialog(
      state === 'confirm-delete',
    );

    setDeleted(
      state === 'empty' ||
      state === 'offline-delete',
    );

    setOfflineDelete(
      state === 'offline-delete',
    );
  }

  const sections = deleted
    ? emptyPrivacySections
    : privacySections;

  function goBack() {
    router.dismissTo('/anak');
  }

  function openDeleteDialog() {
    setShowDeleteDialog(true);
  }

  function closeDeleteDialog() {
    setShowDeleteDialog(false);
  }

  /**
   * Simulasi penghapusan lokal.
   *
   * Integrasi sebenarnya ditangani
   * oleh pengelola sesi di root aplikasi.
   */
  function deleteAllData() {
    setShowDeleteDialog(false);

    setDeleted(true);
    setOfflineDelete(false);
  }

  function returnToStart() {
    router.dismissAll();
    router.replace('/');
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
          title="Data dan privasi"
          titleVariant="heading1"
          onBack={
            deleted ? returnToStart : goBack
          }
        />

        <ScrollView
          style={styles.scroll}
          contentContainerStyle={
            styles.scrollContent
          }
          showsVerticalScrollIndicator={false}
          bounces={false}>

          {sections.map((section) => (
            <PrivacyCard
              key={section.id}
              section={section}
            />
          ))}

          {deleted && (
            <View
              style={styles.messageCard}
              accessibilityLiveRegion="polite">

              <Text variant="heading3">
                Simulasi penghapusan
              </Text>

              <Text variant="body">
                {offlineDelete
                  ? `Contoh pesan saat tanpa sinyal: ${offlineDeleteMessage}`
                  : 'Data contoh pada halaman ini telah dikosongkan. Tidak ada database atau data asli yang dihapus.'}
              </Text>

            </View>
          )}

        </ScrollView>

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

          {deleted ? (
            <Button
              label="Kembali ke awal"
              onPress={returnToStart}
            />
          ) : (
            <Button
              label="Hapus semua data"
              variant="emergencyOutline"
              onPress={openDeleteDialog}
            />
          )}

        </View>

      </View>

      <ConfirmDialog
        visible={showDeleteDialog}

        title={deleteDialog.title}
        description={deleteDialog.description}

        confirmLabel={deleteDialog.safeLabel}
        onConfirm={closeDeleteDialog}

        cancelLabel={deleteDialog.deleteLabel}
        onCancel={deleteAllData}

        cancelVariant="emergencyOutline"
      />

    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    alignItems: 'center',

    backgroundColor:
      colors.privacyBackground,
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

    paddingHorizontal: spacing[16],
    paddingTop: spacing[12],
    paddingBottom: spacing[20],

    gap: spacing[12],
  },

  footer: {
    paddingHorizontal: spacing[20],
    paddingTop: spacing[12],

    backgroundColor:
      colors.privacyBackground,
  },

  messageCard: {
    backgroundColor: colors.sheet,
    borderRadius: radius.button,

    padding: spacing[16],
    gap: spacing[8],
  },
});
