import { ScrollView, StyleSheet, Text, View } from 'react-native';

import type { Destination } from '../api';
import { Header } from '../components/Chrome';
import { DonationCard } from '../components/DonationCard';
import { type Org, kindEmoji } from '../demo';
import { DEMO_NETWORK } from '../offline';
import { KG_PER_MEAL, facilityKind, useStore } from '../store';
import { colors, destinationLabel, kindColor } from '../theme';
import { Stat } from './DonorScreens';

const KINDS: Destination[] = ['donation', 'feed', 'compost', 'biogas'];

/** District view: where every kilogram went, facility capacity and what the safety gate caught. */
export function CoordinatorHome({ org, onSwitch }: { org: Org; onSwitch: () => void }) {
  const { items, remaining } = useStore();
  const live = items.filter((d) => d.status !== 'declined');
  const byKind: Record<string, number> = { donation: 0, feed: 0, compost: 0, biogas: 0, landfill: 0 };
  for (const d of live) byKind[facilityKind(d.facilityId) ?? 'landfill'] += d.input.kg;
  const totalKg = Object.values(byKind).reduce((a, b) => a + b, 0);
  const rescued = totalKg - byKind.landfill;
  const gateCaught = items.filter((d) => !d.result.destinations.donation).length;
  const maxKg = Math.max(1, ...Object.values(byKind));

  return (
    <View style={styles.fill}>
      <Header org={org} onSwitch={onSwitch} />
      <ScrollView contentContainerStyle={styles.page}>
        <View style={styles.stats}>
          <Stat value={`${rescued}`} unit="kg" label="kept out of landfill" />
          <Stat value={`${Math.round(byKind.donation / KG_PER_MEAL)}`} unit="meals" label="to people" />
          <Stat value={`${gateCaught}`} unit="items" label="kept from shelters by the safety gate" />
        </View>

        <Text style={styles.h2}>Where the food went</Text>
        <View style={styles.card}>
          {[...KINDS, 'landfill' as const].map((k) => (
            <View key={k} style={styles.barRow}>
              <Text style={styles.barLabel}>
                {k === 'landfill' ? '🗑️ Landfill' : `${kindEmoji[k]} ${destinationLabel[k]}`}
              </Text>
              <View style={styles.track}>
                <View
                  style={[styles.bar, { width: `${(byKind[k] / maxKg) * 100}%`, backgroundColor: k === 'landfill' ? colors.muted : kindColor[k] }]}
                />
              </View>
              <Text style={styles.barVal}>{byKind[k]} kg</Text>
            </View>
          ))}
          <Text style={styles.hint}>Order of preference follows the US EPA Wasted Food Scale: people first, landfill last.</Text>
        </View>

        <Text style={styles.h2}>Facility capacity</Text>
        <View style={styles.card}>
          {DEMO_NETWORK.map((f) => {
            const used = f.capKg - (remaining[f.id] ?? f.capKg);
            const pct = Math.min(100, (used / f.capKg) * 100);
            return (
              <View key={f.id} style={styles.barRow}>
                <Text style={styles.barLabel} numberOfLines={1}>
                  {kindEmoji[f.kind]} {f.name.split(' (')[0]}
                </Text>
                <View style={styles.track}>
                  <View style={[styles.bar, { width: `${pct}%`, backgroundColor: pct > 90 ? colors.danger : kindColor[f.kind] }]} />
                </View>
                <Text style={styles.barVal}>
                  {used}/{f.capKg}
                </Text>
              </View>
            );
          })}
        </View>

        <Text style={styles.h2}>Latest activity</Text>
        {items.slice(0, 8).map((d) => (
          <DonationCard key={d.id} d={d} showDonor showDestination />
        ))}
        <Text style={styles.footer}>Synthetic demo district. Not for real food-safety decisions.</Text>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  fill: { flex: 1, backgroundColor: colors.bg },
  page: { padding: 16, paddingBottom: 40, gap: 10 },
  stats: { flexDirection: 'row', gap: 8 },
  h2: { fontSize: 17, fontWeight: '800', color: colors.ink, marginTop: 8 },
  card: { backgroundColor: colors.card, borderRadius: 14, borderWidth: 1, borderColor: colors.line, padding: 14, gap: 10 },
  barRow: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  barLabel: { width: 118, fontSize: 13, color: colors.ink },
  track: { flex: 1, height: 12, backgroundColor: colors.line, borderRadius: 6, overflow: 'hidden' },
  bar: { height: '100%', borderRadius: 6 },
  barVal: { width: 58, textAlign: 'right', fontSize: 12, fontWeight: '700', color: colors.ink },
  hint: { fontSize: 11, color: colors.muted },
  footer: { textAlign: 'center', fontSize: 12, color: colors.muted, marginTop: 8 },
});
