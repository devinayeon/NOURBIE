import { Image } from 'expo-image';

import {
  StyleSheet,
  useWindowDimensions,
  View,
} from 'react-native';

import { ReferralSummary } from '@/components/blocks/ReferralSummary';
import { Text } from '@/components/ui/Text';

import type {
  ReferralSummaryData,
} from '@/data/referral';

import {
  spacing,
} from '@/theme';

type ReferralEnvelopeProps = {
  data: ReferralSummaryData;
};

export function ReferralEnvelope({
  data,
}: ReferralEnvelopeProps) {
  const { fontScale } =
    useWindowDimensions();

  const largeText = fontScale >= 1.5;

  return (
    <View style={styles.container}>

      {/* Kertas ringkasan */}

      <View style={styles.paperContainer}>
        <ReferralSummary rows={data.rows} />
      </View>

      {/* Amplop bagian depan */}

      <View
        style={[
          styles.envelope,
          largeText && styles.largeEnvelope,
        ]}>

        <Image
          source={require(
            '@/assets/ilustrasi/surat/surat-bawah-pendek.svg'
          )}
          style={styles.envelopeImage}
          contentFit="contain"
          contentPosition="bottom center"
          accessible={false}
        />

        {/* Tujuan pengiriman */}

        <View
          style={[
            styles.destination,
            largeText && styles.largeDestination,
          ]}>

          <Text
            variant="captionBold"
            color="textOnDark"
            style={styles.centerText}>
            {data.destination}
          </Text>

          <Text
            variant="caption"
            color="textOnDark"
            style={styles.centerText}>
            {data.purpose}
          </Text>

        </View>

      </View>

    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    width: '100%',
  },

  paperContainer: {
    marginHorizontal: 14,
  },

  envelope: {
    position: 'relative',

    width: '100%',
    height: 148,

    marginTop: -72,

    justifyContent: 'flex-end',
    alignItems: 'center',
  },

  envelopeImage: {
    position: 'absolute',

    width: '100%',
    height: 320,

    left: 0,
    bottom: 0,
  },

  destination: {
    width: '100%',

    alignItems: 'center',

    paddingHorizontal: spacing[20],
    paddingBottom: spacing[32],

    gap: spacing[4],

    zIndex: 2,
  },

  largeEnvelope: {
    height: 'auto',
    minHeight: 220,
    marginTop: 0,
  },

  largeDestination: {
    paddingTop: 100,
    paddingBottom: spacing[24],
  },

  centerText: {
    textAlign: 'center',
  },
});
