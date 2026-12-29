import { Image } from 'expo-image';
import { router, usePreventRemove } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { useState } from 'react';
import { ScrollView, StyleSheet, View, useWindowDimensions } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { ConfirmDialog } from '@/components/blocks/ConfirmDialog';
import { Button } from '@/components/ui/Button';
import { IconChip } from '@/components/ui/IconChip';
import { Text } from '@/components/ui/Text';
import { emergencySteps } from '@/data/emergency';
import { colors, sizes, spacing } from '@/theme';

/**
 * S-06 Darurat (Figma: NOURBIE UI > Draft > 3. Darurat dan rujukan; 107:2643, dialog 107:2690).
 * Tidak ada tombol Kembali di layar. Kembali (tombol HP, gestur, atau Kembali di browser)
 * membuka dialog "Jawaban tadi salah tekan?" (plan-dev/05-user-flow.md, "Tombol Kembali").
 * Saat ini S-06 hanya dibuka dari S-02, jadi "Perbaiki jawaban" selalu kembali ke S-02.
 */

const ILLUSTRATION = { width: 360, height: 214 };
/** Tinggi puncak bukit di tepi kiri dan kanan gambar (y 156 dari 214). */
const HILL_EDGE = 156 / ILLUSTRATION.height;

export default function EmergencyScreen() {
  const insets = useSafeAreaInsets();
  const { width: windowWidth } = useWindowDimensions();
  const [askMistap, setAskMistap] = useState(false);

  // Lebar 360 di Figma; mengecil di layar sempit dan membesar sampai lebar kolom di layar lebar.
  const artWidth = Math.min(windowWidth, sizes.maxContentWidth);
  const art = { width: artWidth, height: (artWidth * ILLUSTRATION.height) / ILLUSTRATION.width };

  const allowLeave = usePreventRemove(true, () => setAskMistap(true));

  function fixAnswers() {
    setAskMistap(false);
    allowLeave();
    // Penapisan baru dari pertanyaan 1. Mencatat `SALAH_TEKAN` dan menarik rujukan
    // adalah tugas penyimpanan data, belum ada di tahap ini.
    router.dismissTo({ pathname: '/periksa/bahaya', params: { ulang: String(Date.now()) } });
  }

  return (
    <View style={styles.screen}>
      <StatusBar style="light" />
      <ScrollView
        style={styles.scroll}
        contentContainerStyle={[styles.scrollContent, { paddingTop: insets.top }]}
        bounces={false}>
        <View style={styles.column}>
          <View style={styles.titleBox}>
            <Text variant="display" color="textOnDark" accessibilityRole="header">
              Anak perlu diperiksa sekarang
            </Text>
          </View>
        </View>

        {/* Gambar mengikuti lebar kolom. Pita merah tua di belakangnya menyambung bukit
            sampai tepi layar bila layar lebih lebar dari kolom. */}
        <View style={[styles.illustrationRow, { height: art.height + spacing[4] }]}>
          <View style={[styles.hillBand, { top: spacing[4] + art.height * HILL_EDGE }]} />
          <Image
            source={require('@/assets/ilustrasi/gambar/darurat.svg')}
            style={{ width: art.width, height: art.height }}
            contentFit="contain"
            accessible={false}
          />
        </View>

        <View style={styles.panel}>
          <View style={[styles.column, styles.panelContent, { paddingBottom: Math.max(insets.bottom, spacing[20]) }]}>
            {emergencySteps.map((step) => (
              <View key={step.text} style={styles.row}>
                <IconChip icon={step.icon} background="sheet" size="medium" />
                <Text variant="heading3" color="textOnDark" style={styles.rowText}>
                  {step.text}
                </Text>
              </View>
            ))}
            <View style={styles.spacer} />
            <Button label="Tunjukkan ringkasan" variant="emergency" onPress={() => router.push('/ringkasan')} />
            <Button label="Lihat status" variant="emergencyOutline" onPress={() => router.push('/status')} />
          </View>
        </View>
      </ScrollView>

      <ConfirmDialog
        visible={askMistap}
        title="Jawaban tadi salah tekan?"
        confirmLabel="Tetap darurat"
        onConfirm={() => setAskMistap(false)}
        cancelLabel="Perbaiki jawaban"
        onCancel={fixAnswers}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: colors.emergency,
  },
  scroll: {
    flex: 1,
  },
  // Isi bisa digulir di layar pendek; di layar tinggi panel merah tua mengisi sisa tinggi.
  scrollContent: {
    flexGrow: 1,
  },
  column: {
    alignSelf: 'center',
    width: '100%',
    maxWidth: sizes.maxContentWidth,
  },
  titleBox: {
    paddingTop: spacing[16],
    paddingHorizontal: spacing[20],
  },
  illustrationRow: {
    justifyContent: 'flex-end',
    alignItems: 'center',
    overflow: 'hidden',
  },
  hillBand: {
    position: 'absolute',
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: colors.emergencyPanel,
  },
  // "Isi": Merah/Darurat tua selebar layar, padding 4/20, jarak 12; mengisi sisa tinggi.
  panel: {
    flexGrow: 1,
    backgroundColor: colors.emergencyPanel,
  },
  panelContent: {
    flexGrow: 1,
    gap: spacing[12],
    paddingTop: spacing[4],
    paddingHorizontal: spacing[20],
  },
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 14,
    minHeight: sizes.touchTarget,
  },
  rowText: {
    flex: 1,
  },
  // Jarak lentur sebelum tombol (Figma "Kotak", 44 di layar 800); minimal 24 di layar pendek.
  spacer: {
    flexGrow: 1,
    minHeight: spacing[24],
  },
});
