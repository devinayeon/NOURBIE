import { StyleSheet, View } from 'react-native';

import { ChildAvatar, type ChildSex } from '@/components/ui/ChildAvatar';
import { Text } from '@/components/ui/Text';
import { colors, radius, spacing } from '@/theme';

export type ChildCardProps = {
  name: string;
  ageLabel: string;
  sex: ChildSex;
};

/** "Kartu anak" S-03: kartu putih lengkung 28 dengan alas Kuning/Matahari 10 dp. */
export function ChildCard({ name, ageLabel, sex }: ChildCardProps) {
  return (
    <View style={styles.card} accessible accessibilityLabel={`${name}, ${ageLabel}`}>
      <ChildAvatar sex={sex} />
      <View style={styles.text}>
        <Text variant="heading1" numberOfLines={1}>
          {name}
        </Text>
        <Text variant="bodyBold">{ageLabel}</Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing[16],
    paddingHorizontal: spacing[20],
    paddingVertical: spacing[12],
    borderRadius: radius.card,
    borderBottomWidth: 10,
    borderBottomColor: colors.childCardAccent,
    backgroundColor: colors.sheet,
  },
  text: {
    flex: 1,
    gap: spacing[2],
  },
});
