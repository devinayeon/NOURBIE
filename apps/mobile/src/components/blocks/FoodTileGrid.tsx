import { Image } from 'expo-image';
import { Pressable, StyleSheet, View } from 'react-native';

import { Checkbox } from '@/components/ui/Checkbox';
import { Icon } from '@/components/ui/Icon';
import { Text } from '@/components/ui/Text';
import { colors, spacing } from '@/theme';

/** tried = "Sudah pernah makan" (centang hijau), reaction = pernah memicu reaksi (silang merah). */
export type FoodMark = 'tried' | 'reaction';

export type FoodTileItem = { id: string; label: string; art: number };

export type FoodTileGridProps = {
  items: readonly FoodTileItem[];
  selected: readonly string[];
  onToggle: (id: string) => void;
  mark: FoodMark;
  /** Ubin lebar terakhir: "Belum satu pun" atau "Tidak ada". */
  noneLabel: string;
  noneChecked: boolean;
  onToggleNone: () => void;
  /** Nama pertanyaan untuk pembaca layar. */
  accessibilityLabel: string;
};

const COLUMNS = 3;
const GAP = spacing[8];

/**
 * Ubin bahan S-07 (Figma "Ubin bahan", komponen `PilihanAlergen` di plan-dev/12-desain-ui.md):
 * tiga kolom berjarak 8, ubin lengkung 24 tinggi minimal 108, gambar 56 dan Keterangan tebal.
 * Dipilih: garis 3 dan lencana 28 di pojok kanan atas. Ubin terakhir selebar dua kolom
 * berisi kotak centang; memilihnya mengosongkan pilihan lain (`DaftarCentang`).
 */
export function FoodTileGrid({
  items,
  selected,
  onToggle,
  mark,
  noneLabel,
  noneChecked,
  onToggleNone,
  accessibilityLabel,
}: FoodTileGridProps) {
  // Baris berisi tiga ubin; ubin "tidak ada" mengisi sisa baris terakhir.
  const rows: FoodTileItem[][] = [];
  for (let i = 0; i < items.length; i += COLUMNS) rows.push(items.slice(i, i + COLUMNS));
  const last = rows[rows.length - 1];
  const noneOnOwnRow = last.length === COLUMNS;
  const noneSpan = noneOnOwnRow ? COLUMNS : COLUMNS - last.length;

  const noneTile = (
    <Pressable
      key="none"
      onPress={onToggleNone}
      accessibilityRole="checkbox"
      accessibilityLabel={noneLabel}
      accessibilityState={{ checked: noneChecked }}
      style={[styles.tile, styles.noneTile, spanStyle(noneSpan), noneChecked ? styles.triedTile : styles.idleTile]}>
      <Text variant="heading3" style={styles.noneLabel}>
        {noneLabel}
      </Text>
      <Checkbox checked={noneChecked} />
    </Pressable>
  );

  return (
    <View style={styles.grid} accessibilityLabel={accessibilityLabel}>
      {rows.map((row, index) => (
        <View key={row[0].id} style={styles.row}>
          {row.map((item) => (
            <FoodTile
              key={item.id}
              item={item}
              mark={mark}
              checked={selected.includes(item.id)}
              onPress={() => onToggle(item.id)}
            />
          ))}
          {index === rows.length - 1 && !noneOnOwnRow ? noneTile : null}
        </View>
      ))}
      {noneOnOwnRow ? <View style={styles.row}>{noneTile}</View> : null}
    </View>
  );
}

function FoodTile({ item, mark, checked, onPress }: { item: FoodTileItem; mark: FoodMark; checked: boolean; onPress: () => void }) {
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="checkbox"
      accessibilityLabel={item.label}
      accessibilityState={{ checked }}
      style={[styles.tile, styles.foodTile, spanStyle(1), checked ? markTile[mark] : styles.idleTile]}>
      <Image source={item.art} style={styles.art} contentFit="contain" accessible={false} />
      <Text variant="captionBold" style={styles.foodLabel}>
        {item.label}
      </Text>
      {checked ? (
        <View style={[styles.badge, mark === 'reaction' ? styles.reactionBadge : styles.triedBadge]}>
          <Icon name={mark === 'reaction' ? 'crossOnDark' : 'checkOnDark'} size={16} />
        </View>
      ) : null}
    </Pressable>
  );
}

/**
 * Ubin selebar `span` kolom. Basis lentur 0 untuk satu kolom; ubin lebar membawa jarak antarkolom
 * di basisnya, jadi tepinya tetap sejajar dengan kolom di baris atas.
 */
function spanStyle(span: number) {
  return { flexGrow: span, flexBasis: (span - 1) * GAP };
}

const BADGE = 28;

const styles = StyleSheet.create({
  grid: {
    gap: GAP,
  },
  row: {
    flexDirection: 'row',
    gap: GAP,
  },
  tile: {
    minWidth: 0,
    minHeight: 108,
    borderRadius: 24,
  },
  foodTile: {
    alignItems: 'center',
    justifyContent: 'center',
    gap: spacing[4],
    paddingHorizontal: spacing[4],
    paddingVertical: spacing[8],
  },
  noneTile: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[12],
    paddingHorizontal: spacing[16],
    paddingVertical: spacing[12],
  },
  idleTile: {
    borderWidth: 2,
    borderColor: colors.inputBorder,
    backgroundColor: colors.sheet,
  },
  triedTile: {
    borderWidth: 3,
    borderColor: colors.choiceSelectedBorder,
    backgroundColor: colors.choiceSelected,
  },
  art: {
    width: 56,
    height: 56,
  },
  foodLabel: {
    textAlign: 'center',
  },
  noneLabel: {
    flex: 1,
  },
  // Lencana di Figma: 28 dp, 2 dp dari tepi kanan, 6 dp di atas tepi atas (tepi luar ubin).
  badge: {
    position: 'absolute',
    top: -6 - 3,
    right: 2 - 3,
    width: BADGE,
    height: BADGE,
    borderRadius: 14,
    alignItems: 'center',
    justifyContent: 'center',
  },
  triedBadge: {
    backgroundColor: colors.actionPrimary,
  },
  reactionBadge: {
    backgroundColor: colors.emergency,
  },
});

const markTile = StyleSheet.create({
  tried: styles.triedTile,
  reaction: {
    borderWidth: 3,
    borderColor: colors.reactionTileBorder,
    backgroundColor: colors.reactionTile,
  },
});
