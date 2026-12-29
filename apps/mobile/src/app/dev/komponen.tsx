import type { ReactNode } from 'react';
import { ScrollView, StyleSheet, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { InfoRow } from '@/components/blocks/InfoRow';
import { Sheet } from '@/components/ui/Sheet';
import { Mascot } from '@/components/ui/Mascot';
import { Radio } from '@/components/ui/Radio';
import { Text } from '@/components/ui/Text';
import { Button, type ButtonVariant } from '@/components/ui/Button';
import { textStyles, spacing, colors, sizes, palette, type TextVariant } from '@/theme';

/**
 * Katalog komponen tahap 1, hanya untuk pemeriksaan di Expo Web (/dev/komponen).
 * Data di sini contoh. Hapus rute ini sebelum rilis.
 */
const buttonVariants: ButtonVariant[] = ['primary', 'secondary', 'link', 'destructive', 'emergency', 'emergencyOutline'];

export default function ComponentCatalog() {
  const insets = useSafeAreaInsets();
  return (
    <ScrollView style={styles.screen} contentContainerStyle={[styles.content, { paddingTop: insets.top + spacing[24] }]}>
      <Text variant="heading1" accessibilityRole="header">
        Katalog komponen
      </Text>

      <Section title="Warna">
        <View style={styles.swatches}>
          {Object.entries(palette).flatMap(([group, content]) =>
            Object.entries(content).map(([name, hex]) => (
              <View key={`${group}-${name}`} style={styles.swatch}>
                <View style={[styles.swatchColor, { backgroundColor: hex }]} />
                <Text variant="caption">{`${group}/${name}`}</Text>
                <Text variant="caption" color="textMuted">
                  {hex}
                </Text>
              </View>
            )),
          )}
        </View>
      </Section>

      <Section title="Huruf">
        {(Object.keys(textStyles) as TextVariant[]).map((g) => (
          <Text key={g} variant={g} numberOfLines={1}>
            {g} 80 g
          </Text>
        ))}
      </Section>

      <Section title="Tombol">
        <View style={styles.buttonList}>
          {buttonVariants.map((j) => (
            <Button key={j} variant={j} label="Lihat resep" onPress={() => {}} />
          ))}
        </View>
      </Section>

      <Section title="Radio">
        <View style={styles.row}>
          <Radio selected />
          <Radio selected={false} />
        </View>
      </Section>

      <Section title="Baris info di lembar berkuping">
        <View style={styles.sheetBackdrop}>
          <Sheet withEars style={styles.sampleSheet}>
            <InfoRow icon="phone" background="chipMint" text="Data disimpan di HP ini." />
            <InfoRow icon="send" background="chipButter" text="Contoh kalimat yang lebih panjang supaya terlihat membungkus ke baris kedua." />
            <InfoRow icon="people" background="chipSky" text="Diisi orang tua atau wali." />
          </Sheet>
        </View>
      </Section>

      <Section title="Maskot">
        <View style={styles.row}>
          <Mascot pose="motherGreeting" size={160} />
          <Mascot pose="childCheerful" size={120} />
        </View>
      </Section>
    </ScrollView>
  );
}

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <View style={styles.section}>
      <Text variant="heading3" accessibilityRole="header">
        {title}
      </Text>
      {children}
    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: palette.green.mintLight,
  },
  content: {
    alignSelf: 'center',
    width: '100%',
    maxWidth: sizes.maxContentWidth,
    paddingHorizontal: spacing[20],
    paddingBottom: spacing[32],
    gap: spacing[32],
  },
  section: {
    gap: spacing[12],
  },
  swatches: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: spacing[12],
  },
  swatch: {
    width: 128,
    gap: spacing[4],
  },
  swatchColor: {
    height: 40,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: palette.neutral.gray,
  },
  buttonList: {
    gap: spacing[16],
  },
  row: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    gap: spacing[16],
  },
  sheetBackdrop: {
    backgroundColor: colors.startBackground,
    paddingTop: 40,
    borderRadius: 28,
    overflow: 'hidden',
  },
  sampleSheet: {
    paddingBottom: spacing[20],
  },
});
