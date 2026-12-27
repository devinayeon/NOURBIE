import { Image } from 'expo-image';
import { StyleSheet, View } from 'react-native';

import { formatRupiah } from '@/lib/money';

const COLUMNS = 5;
const MIN_ROWS = 3;

/**
 * Koin S-08 (Figma "Icon" 107:3036, 220 × 124): satu koin satu `coinValue`, lima per baris,
 * minimal tiga baris; tempat kosong bergaris putus. Koin hilang satu saat uang dikurangi
 * satu langkah (plan-dev/12-desain-ui.md, "Koin").
 */
export function CoinStack({ value, coinValue }: { value: number; coinValue: number }) {
  const coins = Math.max(0, Math.floor(value / coinValue));
  const rows = Math.max(MIN_ROWS, Math.ceil(coins / COLUMNS));
  return (
    <View
      style={styles.grid}
      accessible
      accessibilityRole="image"
      accessibilityLabel={`${coins} koin, masing-masing ${formatRupiah(coinValue)}`}>
      {Array.from({ length: rows }, (_, row) => (
        <View key={row} style={styles.row}>
          {Array.from({ length: COLUMNS }, (_, col) => {
            const filled = row * COLUMNS + col < coins;
            return (
              <View key={col} style={styles.cell}>
                <Image
                  source={
                    filled
                      ? require('@/assets/ilustrasi/uang/koin.svg')
                      : require('@/assets/ilustrasi/uang/koin-kosong.svg')
                  }
                  style={styles.coin}
                  contentFit="contain"
                />
              </View>
            );
          })}
        </View>
      ))}
    </View>
  );
}

// Jarak koin di Figma: 44 dp ke samping, 40 dp ke bawah; gambar koin 42 × 42 saling tumpang 2 dp.
const styles = StyleSheet.create({
  grid: {
    paddingTop: 2,
    paddingBottom: 4,
  },
  row: {
    flexDirection: 'row',
    gap: 2,
  },
  cell: {
    width: 42,
    height: 40,
  },
  coin: {
    width: 42,
    height: 42,
  },
});
