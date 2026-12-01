import { Pressable, StyleSheet, Text, View } from 'react-native';

import type { Org } from '../demo';
import { colors } from '../theme';

/** Top bar: who is signed in, with a button to switch organisation. */
export function Header({ org, onSwitch }: { org: Org; onSwitch: () => void }) {
  return (
    <View style={styles.header}>
      <Text style={styles.avatar}>{org.emoji}</Text>
      <View style={{ flex: 1 }}>
        <Text style={styles.name} numberOfLines={1}>
          {org.name}
        </Text>
        <Text style={styles.sub} numberOfLines={1}>
          {org.subtitle}
        </Text>
      </View>
      <Pressable onPress={onSwitch} style={styles.switch} accessibilityRole="button" accessibilityLabel="Switch organisation">
        <Text style={styles.switchText}>Switch</Text>
      </Pressable>
    </View>
  );
}

export interface Tab<T extends string> {
  key: T;
  label: string;
  icon: string;
  badge?: number;
}

/** Simple bottom tab bar. */
export function TabBar<T extends string>({ tabs, value, onChange }: { tabs: Tab<T>[]; value: T; onChange: (t: T) => void }) {
  return (
    <View style={styles.tabs}>
      {tabs.map((t) => {
        const on = t.key === value;
        return (
          <Pressable
            key={t.key}
            onPress={() => onChange(t.key)}
            style={styles.tab}
            accessibilityRole="tab"
            accessibilityState={{ selected: on }}
          >
            <Text style={[styles.tabIcon, !on && { opacity: 0.5 }]}>{t.icon}</Text>
            <Text style={[styles.tabLabel, on && { color: colors.brand }]}>{t.label}</Text>
            {!!t.badge && (
              <View style={styles.badge}>
                <Text style={styles.badgeText}>{t.badge}</Text>
              </View>
            )}
          </Pressable>
        );
      })}
    </View>
  );
}

/** Small coloured pill. */
export function Pill({ text, color }: { text: string; color: string }) {
  return (
    <View style={[styles.pill, { backgroundColor: color + '22', borderColor: color }]}>
      <Text style={[styles.pillText, { color }]}>{text}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    paddingHorizontal: 16,
    paddingTop: 52,
    paddingBottom: 12,
    backgroundColor: colors.card,
    borderBottomWidth: 1,
    borderBottomColor: colors.line,
  },
  avatar: { fontSize: 28 },
  name: { fontSize: 16, fontWeight: '800', color: colors.ink },
  sub: { fontSize: 12, color: colors.muted },
  switch: { borderWidth: 1.5, borderColor: colors.brand, borderRadius: 16, paddingHorizontal: 12, paddingVertical: 6 },
  switchText: { color: colors.brand, fontWeight: '700', fontSize: 13 },
  tabs: {
    flexDirection: 'row',
    backgroundColor: colors.card,
    borderTopWidth: 1,
    borderTopColor: colors.line,
    paddingBottom: 18,
    paddingTop: 8,
  },
  tab: { flex: 1, alignItems: 'center', gap: 2 },
  tabIcon: { fontSize: 20 },
  tabLabel: { fontSize: 12, fontWeight: '700', color: colors.muted },
  badge: {
    position: 'absolute',
    top: -2,
    right: '28%',
    backgroundColor: colors.danger,
    borderRadius: 9,
    minWidth: 18,
    height: 18,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 4,
  },
  badgeText: { color: '#fff', fontSize: 11, fontWeight: '800' },
  pill: { alignSelf: 'flex-start', borderWidth: 1, borderRadius: 10, paddingHorizontal: 8, paddingVertical: 2 },
  pillText: { fontSize: 12, fontWeight: '700' },
});
