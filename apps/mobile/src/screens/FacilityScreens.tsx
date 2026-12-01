import { useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';

import { Header, TabBar } from '../components/Chrome';
import { DonationCard } from '../components/DonationCard';
import type { Org } from '../demo';
import { DEMO_NETWORK } from '../offline';
import { KG_PER_MEAL, useStore } from '../store';
import { colors, destinationHint } from '../theme';
import { Stat } from './DonorScreens';

type FacilityTab = 'inbox' | 'history';

/** Shelter, farm, compost site or biogas plant: accept or decline what FEED routes to you. */
export function FacilityHome({ org, onSwitch }: { org: Org; onSwitch: () => void }) {
  const { items, setStatus, remaining } = useStore();
  const [tab, setTab] = useState<FacilityTab>('inbox');
  const fac = DEMO_NETWORK.find((f) => f.id === org.facilityId)!;
  const mine = items.filter((d) => d.facilityId === fac.id);
  const incoming = mine.filter((d) => d.status === 'sent');
  const onTheWay = mine.filter((d) => d.status === 'accepted');
  const received = mine.filter((d) => d.status === 'received');
  const used = fac.capKg - (remaining[fac.id] ?? fac.capKg);
  const receivedKg = received.reduce((s, d) => s + d.input.kg, 0);

  return (
    <View style={styles.fill}>
      <Header org={org} onSwitch={onSwitch} />
      {tab === 'inbox' ? (
        <ScrollView contentContainerStyle={styles.page}>
          <View style={styles.capCard}>
            <Text style={styles.capTitle}>Capacity today</Text>
            <View style={styles.track}>
              <View style={[styles.bar, { width: `${Math.min(100, (used / fac.capKg) * 100)}%` }, used > fac.capKg * 0.9 && { backgroundColor: colors.danger }]} />
            </View>
            <Text style={styles.capText}>
              {used} of {fac.capKg} kg booked · {Math.max(0, fac.capKg - used)} kg free
            </Text>
            <Text style={styles.capHint}>{destinationHint[fac.kind]}. FEED stops routing here when you are full.</Text>
          </View>

          <Text style={styles.h2}>New offers ({incoming.length})</Text>
          {incoming.length === 0 && <Text style={styles.empty}>No new offers right now.</Text>}
          {incoming.map((d) => (
            <DonationCard key={d.id} d={d} showDonor>
              {fac.kind === 'donation' && d.result.chosen && (
                <Text style={styles.note}>
                  Arrives in about {Math.round(d.result.chosen.transit_h * 60)} min. Serve within 30 min of arrival to stay
                  inside the 4-hour rule.
                </Text>
              )}
              <View style={styles.actions}>
                <Pressable style={[styles.btn, styles.accept]} onPress={() => setStatus(d.id, 'accepted')} accessibilityRole="button">
                  <Text style={styles.btnText}>Accept</Text>
                </Pressable>
                <Pressable style={[styles.btn, styles.decline]} onPress={() => setStatus(d.id, 'declined')} accessibilityRole="button">
                  <Text style={[styles.btnText, { color: colors.danger }]}>Decline</Text>
                </Pressable>
              </View>
            </DonationCard>
          ))}

          <Text style={styles.h2}>On the way ({onTheWay.length})</Text>
          {onTheWay.length === 0 && <Text style={styles.empty}>Nothing on the way.</Text>}
          {onTheWay.map((d) => (
            <DonationCard key={d.id} d={d} showDonor>
              <Pressable style={[styles.btn, styles.accept]} onPress={() => setStatus(d.id, 'received')} accessibilityRole="button">
                <Text style={styles.btnText}>Mark as received</Text>
              </Pressable>
            </DonationCard>
          ))}
        </ScrollView>
      ) : (
        <ScrollView contentContainerStyle={styles.page}>
          <View style={styles.stats}>
            <Stat value={`${receivedKg}`} unit="kg" label="received" />
            {fac.kind === 'donation' ? (
              <Stat value={`${Math.round(receivedKg / KG_PER_MEAL)}`} unit="meals" label="served (0.42 kg each)" />
            ) : (
              <Stat value={`${received.length}`} unit="items" label="received" />
            )}
          </View>
          {received.length === 0 && <Text style={styles.empty}>Received items will appear here.</Text>}
          {received.map((d) => (
            <DonationCard key={d.id} d={d} showDonor />
          ))}
        </ScrollView>
      )}
      <TabBar<FacilityTab>
        tabs={[
          { key: 'inbox', label: 'Incoming', icon: '📥', badge: incoming.length },
          { key: 'history', label: 'Received', icon: '✅' },
        ]}
        value={tab}
        onChange={setTab}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  fill: { flex: 1, backgroundColor: colors.bg },
  page: { padding: 16, paddingBottom: 40, gap: 10 },
  h2: { fontSize: 17, fontWeight: '800', color: colors.ink, marginTop: 8 },
  empty: { color: colors.muted },
  capCard: { backgroundColor: colors.card, borderRadius: 14, borderWidth: 1, borderColor: colors.line, padding: 14, gap: 6 },
  capTitle: { fontSize: 15, fontWeight: '800', color: colors.ink },
  track: { height: 12, backgroundColor: colors.line, borderRadius: 6, overflow: 'hidden' },
  bar: { height: '100%', backgroundColor: colors.brand },
  capText: { fontSize: 13, color: colors.ink, fontWeight: '600' },
  capHint: { fontSize: 12, color: colors.muted },
  note: { fontSize: 12, color: colors.muted },
  actions: { flexDirection: 'row', gap: 8 },
  btn: { flex: 1, borderRadius: 20, paddingVertical: 10, alignItems: 'center' },
  accept: { backgroundColor: colors.brand },
  decline: { backgroundColor: colors.card, borderWidth: 1.5, borderColor: colors.danger },
  btnText: { color: '#fff', fontWeight: '800' },
  stats: { flexDirection: 'row', gap: 8 },
});
