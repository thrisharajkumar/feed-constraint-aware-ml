import { Image, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';

import type { Destination, RouteResult } from '../api';
import { colors, destinationHint, destinationLabel } from '../theme';

const ORDER: Destination[] = ['donation', 'feed', 'compost', 'biogas'];

interface Props {
  result: RouteResult;
  photoUri: string | null;
  onBack: () => void;
  /** When set, shows a button to send the item to the chosen facility. */
  onConfirm?: () => void;
}

export function ResultScreen({ result, photoUri, onBack, onConfirm }: Props) {
  const c = result.chosen;
  return (
    <ScrollView contentContainerStyle={styles.page}>
      {photoUri && <Image source={{ uri: photoUri }} style={styles.thumb} />}

      <View style={[styles.hero, !c && { backgroundColor: colors.dangerSoft, borderColor: colors.danger }]}>
        <Text style={styles.heroLabel}>{c ? 'Send it to' : 'No safe destination found'}</Text>
        {c ? (
          <>
            <Text style={styles.heroName}>{c.name}</Text>
            <Text style={styles.heroMeta}>
              {destinationLabel[c.kind]} · {c.road_km.toFixed(1)} km · about {Math.round(c.transit_h * 60)} min
            </Text>
          </>
        ) : (
          <Text style={styles.heroMeta}>Every facility is blocked or full. This item would go to landfill.</Text>
        )}
      </View>

      <Text style={styles.h2}>Valid destinations</Text>
      {ORDER.map((d) => {
        const ok = result.destinations[d];
        return (
          <View key={d} style={[styles.dest, ok ? styles.destOk : styles.destNo]}>
            <Text style={[styles.destName, !ok && styles.struck]}>
              {ok ? '✓' : '✕'}  {destinationLabel[d]}
            </Text>
            <Text style={styles.destHint}>
              {ok ? destinationHint[d] : (result.blocked_reasons[d] ?? []).join('; ')}
            </Text>
          </View>
        );
      })}

      <Text style={styles.h2}>Food-safety clock</Text>
      <Text style={styles.body}>
        Already {result.hours_out_at_pickup.toFixed(2)} h out of temperature control. Donation needs it to be
        served within 4 h in total, counting pickup and travel to the specific shelter.
      </Text>
      {result.options
        .filter((o) => o.kind === 'donation' && o.danger_hours !== null)
        .map((o) => {
          const h = o.danger_hours ?? 0;
          const over = h > 4;
          return (
            <View key={o.facility_id} style={styles.clockRow}>
              <Text style={styles.clockName}>{o.name}</Text>
              <View style={styles.track}>
                <View
                  style={[styles.fill, { width: `${Math.min(100, (h / 5) * 100)}%` }, over && { backgroundColor: colors.danger }]}
                />
                <View style={styles.limit} />
              </View>
              <Text style={[styles.clockVal, over && { color: colors.danger }]}>{h.toFixed(2)} h</Text>
            </View>
          );
        })}
      {result.flagged_concepts.length > 0 && (
        <Text style={styles.flag}>Safety concepts flagged: {result.flagged_concepts.join(', ')}</Text>
      )}

      {onConfirm ? (
        <>
          <Pressable style={styles.cta} onPress={onConfirm} accessibilityRole="button">
            <Text style={styles.ctaText}>{c ? `Send to ${c.name}` : 'Record (no safe destination)'}</Text>
          </Pressable>
          <Pressable style={styles.secondary} onPress={onBack} accessibilityRole="button">
            <Text style={styles.secondaryText}>Change the details</Text>
          </Pressable>
        </>
      ) : (
        <Pressable style={styles.cta} onPress={onBack}>
          <Text style={styles.ctaText}>Log another item</Text>
        </Pressable>
      )}
      <Text style={styles.disclaimer}>Prototype with a synthetic demo district. Not for real food-safety decisions.</Text>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  page: { padding: 20, paddingTop: 20, paddingBottom: 48, backgroundColor: colors.bg, gap: 8 },
  thumb: { width: '100%', height: 140, borderRadius: 14 },
  hero: { backgroundColor: colors.brandSoft, borderColor: colors.brand, borderWidth: 2, borderRadius: 16, padding: 18 },
  heroLabel: { color: colors.muted, fontWeight: '600' },
  heroName: { fontSize: 22, fontWeight: '800', color: colors.ink, marginTop: 2 },
  heroMeta: { color: colors.ink, marginTop: 4 },
  h2: { fontSize: 17, fontWeight: '800', color: colors.ink, marginTop: 16 },
  body: { color: colors.muted, fontSize: 14 },
  dest: { borderRadius: 12, padding: 12, borderWidth: 1.5 },
  destOk: { borderColor: colors.brand, backgroundColor: colors.card },
  destNo: { borderColor: colors.line, backgroundColor: '#f4f4f4' },
  destName: { fontSize: 16, fontWeight: '700', color: colors.ink },
  struck: { color: colors.muted, textDecorationLine: 'line-through' },
  destHint: { fontSize: 13, color: colors.muted, marginTop: 2 },
  clockRow: { flexDirection: 'row', alignItems: 'center', gap: 8, marginTop: 6 },
  clockName: { width: 120, fontSize: 12, color: colors.ink },
  track: { flex: 1, height: 12, backgroundColor: colors.line, borderRadius: 6, overflow: 'hidden' },
  fill: { height: '100%', backgroundColor: colors.brand },
  limit: { position: 'absolute', left: '80%', top: 0, bottom: 0, width: 2, backgroundColor: colors.danger },
  clockVal: { width: 52, textAlign: 'right', fontWeight: '700', color: colors.ink },
  flag: { color: colors.danger, fontWeight: '600', marginTop: 8 },
  cta: { marginTop: 24, backgroundColor: colors.brand, borderRadius: 28, paddingVertical: 16, alignItems: 'center' },
  ctaText: { color: '#fff', fontSize: 17, fontWeight: '800', textAlign: 'center', paddingHorizontal: 12 },
  secondary: { marginTop: 10, borderRadius: 28, paddingVertical: 14, alignItems: 'center', borderWidth: 1.5, borderColor: colors.brand },
  secondaryText: { color: colors.brand, fontSize: 16, fontWeight: '700' },
  disclaimer: { textAlign: 'center', color: colors.muted, fontSize: 12, marginTop: 8 },
});
