import { Image } from 'expo-image';
import { router } from 'expo-router';
import { ScrollView, StyleSheet, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { InfoRow, type InfoRowProps } from '@/components/blocks/InfoRow';
import { Sheet } from '@/components/ui/Sheet';
import { Mascot } from '@/components/ui/Mascot';
import { Text } from '@/components/ui/Text';
import { Button } from '@/components/ui/Button';
import { spacing, colors, sizes } from '@/theme';

/**
 * S-01 Mulai (Figma: NOURBIE UI > Draft > 1. Mulai dan isi data, node 107:3186).
 * Satu pertanyaan, persetujuan langsung terlihat, maskot menyambut.
 */

/** Tiga baris persetujuan. Teks dari Figma; nanti dipindah ke naskah layar (05-user-flow.md). */
const consentRows: InfoRowProps[] = [
  { icon: 'phone', background: 'chipMint', text: 'Data disimpan di HP ini.' },
  {
    icon: 'send',
    background: 'chipButter',
    text: 'Untuk menyusun menu, usia, ASI, alergi, uang belanja, kulkas, dan bahan di rumah dikirim tanpa nama.',
  },
  { icon: 'people', background: 'chipSky', text: 'Diisi orang tua atau wali.' },
];

/** Ukuran panggung di Figma: lebar 360, tinggi 396 (di bawah bilah sistem). */
const STAGE = { width: sizes.screenWidth, height: 396 };

export default function StartScreen() {
  const insets = useSafeAreaInsets();

  return (
    <View style={styles.screen}>
      <ScrollView
        style={styles.scroll}
        contentContainerStyle={[styles.scrollContent, { paddingTop: insets.top }]}
        bounces={false}>
        <View style={styles.column}>
          <Image
            source={require('@/assets/ilustrasi/background/sinar-matahari.svg')}
            style={[styles.sunRays, { top: -insets.top }]}
            contentFit="cover"
            accessible={false}
          />

          <View style={styles.stage}>
            <Image
              source={require('@/assets/ilustrasi/background/bukit.svg')}
              style={styles.hill}
              contentFit="contain"
              accessible={false}
            />
            <View style={styles.scene} importantForAccessibility="no-hide-descendants" accessibilityElementsHidden>
              <Mascot pose="motherGreeting" size={250} style={styles.mother} />
              <Mascot pose="childCheerful" size={176} style={styles.child} />
              <Text variant="captionBold" style={styles.greeting}>
                Halo!
              </Text>
            </View>
            <Text variant="display" accessibilityRole="header" style={styles.title}>
              Berat anak tidak naik?
            </Text>
          </View>

          <Sheet withEars style={{ paddingBottom: Math.max(insets.bottom, spacing[20]) }}>
            {consentRows.map((row) => (
              <InfoRow key={row.icon} {...row} />
            ))}
            <View style={styles.spacer} />
            <View style={styles.button}>
              <Button label="Setuju, isi data" variant="primary" onPress={() => router.push('/periksa/bahaya')} />
              <Button
                label="Coba contoh"
                variant="secondary"
                onPress={() => router.push('/contoh')}
              />
            </View>
          </Sheet>
        </View>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: colors.startBackground,
  },
  scroll: {
    flex: 1,
  },
  scrollContent: {
    flexGrow: 1,
    alignItems: 'center',
  },
  column: {
    flexGrow: 1,
    width: '100%',
    maxWidth: sizes.maxContentWidth,
  },
  sunRays: {
    position: 'absolute',
    left: 0,
    right: 0,
    // 470/360 di Figma; ikut lebar layar supaya sinar tidak terpotong di HP yang lebih lebar.
    aspectRatio: 360 / 470,
  },
  // Area hero mengambil sisa tinggi layar; di layar pendek minimal setinggi panggung Figma
  // sehingga isi menjadi bisa digulir.
  stage: {
    flexGrow: 1,
    minHeight: STAGE.height,
  },
  // Bukit dan adegan menempel ke bawah hero, tepat di atas lembar (posisi Figma: bukit 54 dp
  // masuk ke balik lembar, adegan setinggi panggung).
  hill: {
    position: 'absolute',
    bottom: -54,
    left: 0,
    right: 0,
    aspectRatio: 360 / 120,
  },
  scene: {
    position: 'absolute',
    bottom: 0,
    alignSelf: 'center',
    width: STAGE.width,
    height: STAGE.height,
  },
  mother: {
    position: 'absolute',
    left: 8,
    top: 138,
  },
  child: {
    position: 'absolute',
    left: 178,
    top: 208,
  },
  greeting: {
    position: 'absolute',
    left: 194,
    top: 150,
  },
  title: {
    marginTop: spacing[12],
    marginHorizontal: spacing[24],
    maxWidth: 300,
  },
  // Celah tetap 2 dp antara baris info dan tombol (frame "Kotak" di Figma).
  spacer: {
    height: 2,
  },
  button: {
    gap: spacing[8],
  },
});
