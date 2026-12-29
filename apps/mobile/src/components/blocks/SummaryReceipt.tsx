import { Image } from 'expo-image';
import { StyleSheet, View } from 'react-native';

import { StatusShape, type StatusTier } from '@/components/ui/StatusShape';
import { Text } from '@/components/ui/Text';
import { colors, spacing } from '@/theme';

/** "safe" = jawaban tanpa tanda, "sign" = tanda bahaya, "notAsked" = pertanyaan tidak sempat ditanyakan. */
export type SummaryAnswerTone = 'safe' | 'sign' | 'notAsked';

export type SummaryAnswer = { question: string; answer: string; tone: SummaryAnswerTone };

export type SummaryReceiptProps = {
  tier: StatusTier;
  tierLabel: string;
  /** Alasan utama, misalnya "Kejang". */
  headline: string;
  /** Waktu jawaban, misalnya "Rabu 23 Des 2026, 09.10". */
  answeredAt: string;
  /** Baris anak: kiri tebal ("Naya, perempuan"), kanan tebal ("10 bulan"). */
  child: { name: string; age: string };
  /** Ukuran yang sudah ada; kosong bila belum ditimbang. */
  measurements: readonly { label: string; value: string }[];
  answers: readonly SummaryAnswer[];
};

/**
 * Kertas nota ringkasan petugas (Figma S-21 "Kertas ringkasan", komponen `RingkasanPetugas`
 * di plan-dev/12-desain-ui.md). Tepi atas dan bawah bergerigi, isi putih padding 12/20/16,
 * jarak 12, dibagi garis putus-putus. "Belum ditanya" ditulis apa adanya.
 */
export function SummaryReceipt({ tier, tierLabel, headline, answeredAt, child, measurements, answers }: SummaryReceiptProps) {
  return (
    <View>
      <Image source={require('@/assets/ilustrasi/ringkasan/tepi-atas.svg')} style={styles.edge} contentFit="fill" />
      <View style={styles.paper}>
        <View style={styles.headlineRow}>
          <StatusShape tier={tier} size={56} accessibilityLabel={tierLabel} />
          <View style={styles.fill}>
            <Text variant="heading2">{headline}</Text>
            <Text variant="bodyBold">{answeredAt}</Text>
          </View>
        </View>

        <Divider />

        <View style={styles.spreadRow}>
          <Text variant="bodyBold" style={styles.fill}>
            {child.name}
          </Text>
          <Text variant="bodyBold">{child.age}</Text>
        </View>
        {measurements.map((m) => (
          <View key={m.label} style={styles.spreadRow}>
            <Text variant="body" style={styles.fill}>
              {m.label}
            </Text>
            <Text variant="heading3">{m.value}</Text>
          </View>
        ))}

        <Divider />

        {answers.map((a) => (
          <View key={a.question} style={styles.answerRow}>
            <Text variant="body" style={styles.fill}>
              {a.question}
            </Text>
            <View style={[styles.tag, tagStyles[a.tone]]}>
              <Text variant="captionBold" color={a.tone === 'sign' ? 'textOnDark' : 'text'}>
                {a.answer}
              </Text>
            </View>
          </View>
        ))}
      </View>
      <Image source={require('@/assets/ilustrasi/ringkasan/tepi-bawah.svg')} style={styles.edge} contentFit="fill" />
    </View>
  );
}

function Divider() {
  return (
    <Image
      source={require('@/assets/ilustrasi/ringkasan/garis-putus.svg')}
      style={styles.divider}
      contentFit="fill"
      accessible={false}
    />
  );
}

const tagStyles = StyleSheet.create({
  safe: { backgroundColor: colors.answerSafe },
  sign: { backgroundColor: colors.answerSign },
  notAsked: {
    backgroundColor: colors.receipt,
    borderWidth: 2,
    borderStyle: 'dashed',
    borderColor: colors.answerNotAskedBorder,
  },
});

const styles = StyleSheet.create({
  // Gerigi 328 × 10 di Figma, direntangkan selebar kertas.
  edge: {
    width: '100%',
    height: 10,
  },
  paper: {
    gap: spacing[12],
    paddingTop: spacing[12],
    paddingHorizontal: spacing[20],
    paddingBottom: spacing[16],
    backgroundColor: colors.receipt,
  },
  headlineRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 14,
  },
  fill: {
    flex: 1,
  },
  divider: {
    width: '100%',
    height: 2,
  },
  spreadRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[12],
  },
  answerRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[12],
    minHeight: 40,
  },
  tag: {
    paddingHorizontal: spacing[12],
    paddingVertical: 6,
    borderRadius: 12,
  },
});
