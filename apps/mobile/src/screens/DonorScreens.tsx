import { useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';

import type { RouteInput, RouteResult } from '../api';
import { Header, TabBar } from '../components/Chrome';
import { DonationCard } from '../components/DonationCard';
import type { Org } from '../demo';
import { KG_PER_MEAL, useStore } from '../store';
import { colors } from '../theme';
import { CaptureScreen } from './CaptureScreen';
import { ResultScreen } from './ResultScreen';

type DonorTab = 'log' | 'mine';

/** Restaurant, hotel, bakery or household: log surplus food and track where it went. */
export function DonorHome({ org, onSwitch }: { org: Org; onSwitch: () => void }) {
  const store = useStore();
  const [tab, setTab] = useState<DonorTab>('log');
  const [pending, setPending] = useState<{ result: RouteResult; photo: string | null; input: RouteInput } | null>(null);
  const [formKey, setFormKey] = useState(0);
  const mine = store.items.filter((d) => d.donorId === org.id);
  const needsAction = mine.filter((d) => d.status === 'declined').length;

  return (
    <View style={styles.fill}>
      <Header org={org} onSwitch={onSwitch} />
      <View style={styles.fill}>
        {tab === 'log' && (
          <>
            {/* Keep the form mounted so "Change the details" returns to the filled-in form. */}
            <View style={[styles.fill, pending && { display: 'none' }]}>
              <CaptureScreen
                key={formKey}
                defaultPlace={org.place?.label}
                remainingKg={store.remaining}
                onResult={(result, photo, input) => setPending({ result, photo, input })}
              />
            </View>
            {pending && (
              <ResultScreen
                result={pending.result}
                photoUri={pending.photo}
                onBack={() => setPending(null)}
                onConfirm={() => {
                  store.add(org.id, org.name, pending.input, pending.result, pending.photo);
                  setPending(null);
                  setFormKey((k) => k + 1);
                  setTab('mine');
                }}
              />
            )}
          </>
        )}
        {tab === 'mine' && <MyDonations orgId={org.id} />}
      </View>
      <TabBar<DonorTab>
        tabs={[
          { key: 'log', label: 'Log food', icon: '📷' },
          { key: 'mine', label: 'My donations', icon: '📦', badge: needsAction },
        ]}
        value={tab}
        onChange={setTab}
      />
    </View>
  );
}

function MyDonations({ orgId }: { orgId: string }) {
  const { items, reroute } = useStore();
  const mine = items.filter((d) => d.donorId === orgId);
  const rescued = mine.filter((d) => d.status !== 'landfill' && d.status !== 'declined');
  const kg = rescued.reduce((s, d) => s + d.input.kg, 0);
  const donatedKg = rescued.filter((d) => d.result.chosen?.kind === 'donation').reduce((s, d) => s + d.input.kg, 0);

  return (
    <ScrollView contentContainerStyle={styles.page}>
      <View style={styles.stats}>
        <Stat value={`${kg}`} unit="kg" label="kept out of landfill" />
        <Stat value={`${Math.round(donatedKg / KG_PER_MEAL)}`} unit="meals" label="to people (0.42 kg each)" />
        <Stat value={`${mine.length}`} unit="items" label="logged" />
      </View>

      {mine.length === 0 && <Text style={styles.empty}>Nothing logged yet. Use “Log food” to add your first item.</Text>}
      {mine.map((d) => (
        <DonationCard key={d.id} d={d} showDestination>
          {d.status === 'declined' && (
            <Pressable style={styles.action} onPress={() => reroute(d.id)} accessibilityRole="button">
              <Text style={styles.actionText}>Find another destination</Text>
            </Pressable>
          )}
        </DonationCard>
      ))}
    </ScrollView>
  );
}

export function Stat({ value, unit, label }: { value: string; unit: string; label: string }) {
  return (
    <View style={styles.stat}>
      <Text style={styles.statValue}>
        {value} <Text style={styles.statUnit}>{unit}</Text>
      </Text>
      <Text style={styles.statLabel}>{label}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  fill: { flex: 1, backgroundColor: colors.bg },
  page: { padding: 16, paddingBottom: 40, gap: 10 },
  stats: { flexDirection: 'row', gap: 8 },
  stat: { flex: 1, backgroundColor: colors.brandSoft, borderRadius: 12, padding: 10 },
  statValue: { fontSize: 22, fontWeight: '900', color: colors.brand },
  statUnit: { fontSize: 13, fontWeight: '700' },
  statLabel: { fontSize: 11, color: colors.ink, marginTop: 2 },
  empty: { color: colors.muted, textAlign: 'center', marginTop: 24 },
  action: { backgroundColor: colors.brand, borderRadius: 20, paddingVertical: 10, alignItems: 'center' },
  actionText: { color: '#fff', fontWeight: '800' },
});
