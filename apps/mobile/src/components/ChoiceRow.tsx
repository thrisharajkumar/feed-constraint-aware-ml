import { Pressable, StyleSheet, Text, View } from 'react-native';

import { colors } from '../theme';

interface Props<T extends string> {
  options: readonly T[];
  value: T;
  label: (v: T) => string;
  onChange: (v: T) => void;
}

/** A row of tappable chips; exactly one is selected. */
export function ChoiceRow<T extends string>({ options, value, label, onChange }: Props<T>) {
  return (
    <View style={styles.row}>
      {options.map((o) => {
        const selected = o === value;
        return (
          <Pressable
            key={o}
            onPress={() => onChange(o)}
            accessibilityRole="button"
            accessibilityState={{ selected }}
            style={[styles.chip, selected && styles.selected]}
          >
            <Text style={[styles.text, selected && styles.selectedText]}>{label(o)}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  chip: {
    paddingVertical: 8,
    paddingHorizontal: 14,
    borderRadius: 18,
    borderWidth: 1.5,
    borderColor: colors.line,
    backgroundColor: colors.card,
  },
  selected: { borderColor: colors.brand, backgroundColor: colors.brandSoft },
  text: { color: colors.muted, fontWeight: '600' },
  selectedText: { color: colors.brand },
});
