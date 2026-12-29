import { Image } from 'expo-image';
import { useState } from 'react';
import { StyleSheet, View, useWindowDimensions } from 'react-native';

import { Mascot } from '@/components/ui/Mascot';
import { Text } from '@/components/ui/Text';
import { formatCm } from '@/lib/measurement';
import { colors, radius, sizes, spacing } from '@/theme';

/**
 * Papan ukur S-19 (Figma "Papan ukur", 360 × 252 dp): penggaris, papan kepala, maskot
 * Anak Tegak yang berbaring, dan papan kaki merah yang bergeser mengikuti panjang
 * (plan-dev/12-desain-ui.md: "Panjang tampil sebagai geseran papan").
 * Seluruh adegan diperkecil bila layar < 360 dp.
 */

const STAGE = { width: sizes.screenWidth, height: 252 };
const RULER = { left: 12, top: 172, width: 336, height: 64 };
const HEAD = { left: 12, top: 36, width: 16, height: 148 };
const FOOT = { top: 44, width: 12, height: 170 };
const MASCOT_CLIP = { left: 26, top: 10, width: 221, height: 166 };
const MASCOT = { left: -14, top: -56, size: 274 };

/**
 * Letak papan kaki diturunkan dari Figma: nol di sisi dalam papan kepala (x 28),
 * 70,0 cm di x 249 (tengah papan kaki), sehingga garis skala terakhir (x 344) = 100 cm.
 * Hanya gambar; angka yang dipakai tetap angka yang diketik.
 */
const ZERO_X = HEAD.left + HEAD.width;
const PX_PER_CM = (249 - ZERO_X) / 70;
const MAX_X = RULER.left + 332;

export function MeasuringBoard({ lengthCm }: { lengthCm: number | null }) {
  const { width } = useWindowDimensions();
  const scale = Math.min(1, Math.min(width, sizes.maxContentWidth) / STAGE.width);
  const [labelWidth, setLabelWidth] = useState(97);

  const footX = lengthCm === null ? null : Math.min(MAX_X, ZERO_X + lengthCm * PX_PER_CM);
  // Kaki maskot terpotong di papan kaki, seperti di Figma (bingkai berakhir 2 dp sebelum garis tengahnya).
  const clipWidth = footX === null ? MASCOT_CLIP.width : Math.max(0, Math.min(MASCOT_CLIP.width, footX - 2 - MASCOT_CLIP.left));
  const labelLeft =
    footX === null ? 0 : Math.max(0, Math.min(STAGE.width - labelWidth, footX - labelWidth / 2));

  return (
    <View
      style={[styles.frame, { height: STAGE.height * scale }]}
      importantForAccessibility="no-hide-descendants"
      accessibilityElementsHidden>
      <View style={[styles.stage, { transform: [{ scale }] }]}>
        <Image source={require('@/assets/ilustrasi/papan-ukur/penggaris.svg')} style={styles.ruler} contentFit="contain" />
        <View style={[styles.mascotClip, { width: clipWidth }]}>
          <Mascot pose="childStanding" size={MASCOT.size} style={styles.mascot} />
        </View>
        <Image source={require('@/assets/ilustrasi/papan-ukur/papan-kepala.svg')} style={styles.head} contentFit="contain" />
        {footX !== null && (
          <>
            <Image
              source={require('@/assets/ilustrasi/papan-ukur/papan-kaki.svg')}
              style={[styles.foot, { left: footX - FOOT.width / 2 }]}
              contentFit="contain"
            />
            <View
              style={[styles.label, { left: labelLeft }]}
              onLayout={(event) => setLabelWidth(event.nativeEvent.layout.width)}>
              <Text variant="heading3" numberOfLines={1}>
                {formatCm(lengthCm ?? 0)} cm
              </Text>
            </View>
          </>
        )}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  frame: {
    width: '100%',
    alignItems: 'center',
    overflow: 'hidden',
  },
  stage: {
    width: STAGE.width,
    height: STAGE.height,
    transformOrigin: 'top',
  },
  ruler: {
    position: 'absolute',
    left: RULER.left,
    top: RULER.top,
    width: RULER.width,
    height: RULER.height,
  },
  mascotClip: {
    position: 'absolute',
    left: MASCOT_CLIP.left,
    top: MASCOT_CLIP.top,
    height: MASCOT_CLIP.height,
    overflow: 'hidden',
  },
  // Pose Anak Tegak diputar −90° agar berbaring dengan kepala di papan kepala.
  mascot: {
    position: 'absolute',
    left: MASCOT.left,
    top: MASCOT.top,
    transform: [{ rotate: '-90deg' }],
  },
  head: {
    position: 'absolute',
    left: HEAD.left,
    top: HEAD.top,
    width: HEAD.width,
    height: HEAD.height,
  },
  foot: {
    position: 'absolute',
    top: FOOT.top,
    width: FOOT.width,
    height: FOOT.height,
  },
  label: {
    position: 'absolute',
    top: 4,
    paddingHorizontal: spacing[12],
    paddingVertical: spacing[4],
    borderRadius: radius.input,
    backgroundColor: colors.boardLabel,
  },
});
