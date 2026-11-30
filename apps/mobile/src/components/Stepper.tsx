import { Pressable, StyleSheet, Text, View } from 'react-native';

import { colors } from '../theme';

interface Props {
  value: number;
  step: number;
  min: number;
  max: number;
  unit: string;
  onChange: (v: number) => void;
}

/** Minus / value / plus control that works well with one thumb. */
export function Stepper({ value, step, min, max, unit, onChange }: Props) {
  const set = (v: number) => onChange(Math.min(max, Math.max(min, Math.round(v * 100) / 100)));
  return (
    <View style={styles.row}>
      <Pressable style={styles.btn} onPress={() => set(value - step)} accessibilityLabel="decrease">
        <Text style={styles.btnText}>−</Text>
      </Pressable>
      <Text style={styles.value}>
        {value} {unit}
      </Text>
      <Pressable style={styles.btn} onPress={() => set(value + step)} accessibilityLabel="increase">
        <Text style={styles.btnText}>+</Text>
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: 'row', alignItems: 'center', gap: 14 },
  btn: {
    width: 40,
    height: 40,
    borderRadius: 20,
    borderWidth: 1.5,
    borderColor: colors.brand,
    alignItems: 'center',
    justifyContent: 'center',
  },
  btnText: { fontSize: 22, color: colors.brand, fontWeight: '700' },
  value: { fontSize: 17, fontWeight: '700', color: colors.ink, minWidth: 90, textAlign: 'center' },
});
