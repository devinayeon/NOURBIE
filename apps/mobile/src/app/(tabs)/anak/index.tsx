import {
  router,
  useLocalSearchParams,
} from 'expo-router';

import { StatusBar } from 'expo-status-bar';

import {
  Alert,
  ScrollView,
  StyleSheet,
  View,
} from 'react-native';

import { useSafeAreaInsets } from
  'react-native-safe-area-context';

import { ChildTabHeader } from
  '@/components/blocks/ChildTabHeader';

import { EmergencyBanner } from
  '@/components/blocks/EmergencyBanner';

import {
  EmptyGrowthChart,
  GrowthChart,
} from '@/components/blocks/GrowthChart';

import { NavigationRow } from
  '@/components/blocks/NavigationRow';

import { WeightSummary } from
  '@/components/blocks/WeightSummary';

import { Button } from '@/components/ui/Button';
import { Text } from '@/components/ui/Text';

import {
  formatWeight,
  formatWeightGain,
  getWeightHistory,
  getWeightHistoryState,
  type WeightMeasurement,
} from '@/data/weightHistory';

import {
  colors,
  radius,
  sizes,
  spacing,
} from '@/theme';

/**
 * Daftar pengukuran di bawah grafik.
 * Pengukuran terbaru ditampilkan dahulu.
 */
function MeasurementList({
  measurements,
}: {
  measurements: readonly WeightMeasurement[];
}) {
  const sortedMeasurements =
    [...measurements].reverse();

  return (
    <View style={styles.measurementList}>

      <Text variant="heading2">
        Daftar timbang
      </Text>

      {sortedMeasurements.map(
        (measurement, index) => (
          <View
            key={measurement.id}
            style={[
              styles.measurementRow,

              index <
                sortedMeasurements.length - 1 &&
                styles.measurementDivider,
            ]}>

            <View style={styles.measurementInfo}>

              <Text variant="bodyBold">
                {measurement.dateLabel}
              </Text>

              <Text
                variant="caption"
                color="textMuted">
                {formatWeightGain(
                  measurement.gainGrams,
                )}
              </Text>

            </View>

            <Text variant="heading3">
              {formatWeight(
                measurement.weightGrams,
              )} kg
            </Text>

          </View>
        ),
      )}

    </View>
  );
}

/**
 * S-16 Riwayat berat.
 *
 * Frontend preview menggunakan
 * data contoh dari Figma.
 */
export default function ChildScreen() {
  const insets = useSafeAreaInsets();

  const { preview } = useLocalSearchParams<{
    preview?: string;
  }>();

  const state =
    getWeightHistoryState(preview);

  const measurements =
    getWeightHistory(state);

  const latestMeasurement =
    measurements[measurements.length - 1];

  const isEmpty =
    measurements.length === 0;

  const isEmergency =
    state === 'emergency';

  function openEmergency() {
    router.push('/darurat');
  }

  function openSicknessCheck() {
    if (isEmergency) {
      openEmergency();
      return;
    }

    router.push('/periksa/bahaya');
  }

  function startWeighing() {
    if (isEmergency) {
      openEmergency();
      return;
    }

    // Timbang lagi harus melalui
    // penapisan tanda bahaya terlebih dahulu.
    router.push('/periksa/bahaya');
  }

  function editChildData() {
    if (isEmergency) {
      Alert.alert(
        'Anak perlu diperiksa sekarang',
        'Periksakan anak terlebih dahulu.',
        [
          {
            text: 'Tutup',
            style: 'cancel',
          },
          {
            text: 'Lihat arahan',
            onPress: openEmergency,
          },
        ],
      );

      return;
    }

    router.push('/periksa/anak');
  }

    function openPrivacy() {
    router.push('/anak/privasi');
    }

  return (
    <View
      style={[
        styles.screen,
        { paddingTop: insets.top },
      ]}>

      <StatusBar style="dark" />

      <View style={styles.column}>

        {isEmergency && (
          <EmergencyBanner
            onPress={openEmergency}
          />
        )}

        <ChildTabHeader
          title="Riwayat berat"
          onSickness={openSicknessCheck}
        />

        <ScrollView
          style={styles.scroll}
          contentContainerStyle={[
            styles.scrollContent,

            isEmpty &&
              styles.emptyScrollContent,
          ]}
          showsVerticalScrollIndicator={false}
          bounces={false}>

          {/* EMPTY STATE */}

          {isEmpty ? (
            <View style={styles.emptyContent}>

              <EmptyGrowthChart />

              <Text
                variant="heading1"
                style={styles.centerText}>
                Belum ada timbang
              </Text>

            </View>
          ) : (
            <>
              {/* BERAT TERBARU DAN GRAFIK */}

              <View style={styles.historyContent}>

                {latestMeasurement && (
                  <WeightSummary
                    measurement={latestMeasurement}
                    showMascot={!isEmergency}
                  />
                )}

                <GrowthChart
                  measurements={measurements}
                />

              </View>

              {/* PANEL PUTIH */}

              <View style={styles.actionSheet}>

                <Button
                  label="Timbang lagi"
                  onPress={startWeighing}
                />

                <Button
                  label="Ubah data anak"
                  variant="secondary"
                  onPress={editChildData}
                />

                {!isEmergency && (
                  <NavigationRow
                    label="Data dan privasi"
                    icon={require(
                      '@/assets/ilustrasi/icon/gembok.svg'
                    )}
                    iconBackground={
                      'privacyIconBackground'
                    }
                    iconColor="privacyIcon"
                    onPress={openPrivacy}
                  />
                )}

                {/* Daftar timbang setelah
                    bagian utama Figma */}

                {!isEmergency && (
                  <MeasurementList
                    measurements={measurements}
                  />
                )}

              </View>
            </>
          )}

        </ScrollView>

        {/* TOMBOL EMPTY STATE */}

        {isEmpty && (
          <View style={styles.emptyFooter}>

            <Button
              label="Timbang"
              onPress={startWeighing}
            />

          </View>
        )}

      </View>

    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    alignItems: 'center',

    backgroundColor:
      colors.weightHistoryBackground,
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
  },

  historyContent: {
    paddingHorizontal: spacing[20],
    paddingTop: spacing[8],
    paddingBottom: spacing[16],

    gap: spacing[8],
  },

  actionSheet: {
    flexGrow: 1,

    backgroundColor: colors.sheet,

    borderTopLeftRadius: radius.sheet,
    borderTopRightRadius: radius.sheet,

    paddingHorizontal: spacing[20],
    paddingTop: spacing[20],
    paddingBottom: spacing[16],

    gap: spacing[8],
  },

  measurementList: {
    marginTop: spacing[20],
    paddingBottom: spacing[12],

    gap: spacing[12],
  },

  measurementRow: {
    minHeight: 60,

    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',

    paddingVertical: spacing[8],

    gap: spacing[12],
  },

  measurementDivider: {
    borderBottomWidth: 1,
    borderBottomColor: colors.inputBorder,
  },

  measurementInfo: {
    flex: 1,
    gap: spacing[4],
  },

  emptyScrollContent: {
    justifyContent: 'center',
  },

  emptyContent: {
    alignItems: 'center',
    justifyContent: 'center',

    paddingHorizontal: spacing[20],
    paddingBottom: spacing[32],

    gap: spacing[24],
  },

  emptyFooter: {
    backgroundColor: colors.sheet,

    paddingHorizontal: spacing[16],
    paddingTop: spacing[12],
    paddingBottom: spacing[12],
  },

  centerText: {
    textAlign: 'center',
  },
});