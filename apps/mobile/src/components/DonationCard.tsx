import type { ReactNode } from 'react';
import { Image, StyleSheet, Text, View } from 'react-native';

import { kindEmoji } from '../demo';
import { DEMO_NETWORK } from '../offline';
import { type Donation, statusLabel, timeAgo } from '../store';
import { colors, foodLabel, statusColor, storageLabel } from '../theme';
import { Pill } from './Chrome';

/** One donation, as seen by a donor, a facility or the coordinator. */
export function DonationCard({ d, showDonor, showDestination, children }: {
  d: Donation;
  showDonor?: boolean;
  showDestination?: boolean;
  children?: ReactNode;
}) {
  const f = DEMO_NETWORK.find((x) => x.id === d.facilityId);
  const opt = d.result.chosen;
  const margin = opt?.danger_hours != null ? Math.round((4 - opt.danger_hours) * 60) : null;
  return (
    <View style={styles.card}>
      <View style={styles.top}>
        {d.photoUri ? <Image source={{ uri: d.photoUri }} style={styles.thumb} /> : <Text style={styles.foodEmoji}>{foodEmoji(d)}</Text>}
        <View style={{ flex: 1 }}>
          <Text style={styles.title}>
            {d.input.kg} kg · {foodLabel[d.input.food]}
          </Text>
          <Text style={styles.meta}>
            {storageLabel[d.input.storage]} · {d.input.hours_since_prep} h since prep · {timeAgo(d.createdAt)}
          </Text>
          {showDonor && <Text style={styles.meta}>From {d.donorName}</Text>}
        </View>
      </View>

      {showDestination && (
        <Text style={styles.dest}>
          {f ? `${kindEmoji[f.kind]}  ${f.name} · ${opt?.road_km.toFixed(1)} km` : '🗑️  Landfill: no safe destination'}
        </Text>
      )}

      <View style={styles.row}>
        <Pill text={statusLabel[d.status]} color={statusColor[d.status]} />
        {margin !== null && d.status !== 'received' && (
          <Pill text={`Safety margin ${margin} min`} color={margin < 45 ? colors.danger : colors.brand} />
        )}
        {d.result.flagged_concepts.length > 0 && <Pill text="Spoilage flagged" color={colors.danger} />}
      </View>
      {children}
    </View>
  );
}

function foodEmoji(d: Donation): string {
  return { cooked_meal: '🍛', bakery: '🥖', produce: '🥬', meat_dairy: '🧀' }[d.input.food];
}

const styles = StyleSheet.create({
  card: { backgroundColor: colors.card, borderRadius: 14, borderWidth: 1, borderColor: colors.line, padding: 14, gap: 8 },
  top: { flexDirection: 'row', gap: 12, alignItems: 'center' },
  thumb: { width: 48, height: 48, borderRadius: 10 },
  foodEmoji: { fontSize: 34, width: 48, textAlign: 'center' },
  title: { fontSize: 16, fontWeight: '800', color: colors.ink },
  meta: { fontSize: 12, color: colors.muted, marginTop: 1 },
  dest: { fontSize: 14, fontWeight: '600', color: colors.ink },
  row: { flexDirection: 'row', flexWrap: 'wrap', gap: 6 },
});
