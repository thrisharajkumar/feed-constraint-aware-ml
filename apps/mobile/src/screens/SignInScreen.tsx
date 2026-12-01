import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';

import { COORDINATOR, DONORS, RECEIVERS, type Org } from '../demo';
import { colors } from '../theme';

interface Props {
  onSignIn: (org: Org) => void;
}

/** Demo sign-in: choose an organisation. No passwords, nothing leaves the phone. */
export function SignInScreen({ onSignIn }: Props) {
  return (
    <ScrollView contentContainerStyle={styles.page}>
      <Text style={styles.logo}>FEED</Text>
      <Text style={styles.tag}>Every meal deserves a destination. Never methane.</Text>

      <View style={styles.demo}>
        <Text style={styles.demoText}>
          Demo sign-in: pick an organisation to see its screens. No password and no personal data. Everything stays on
          this phone.
        </Text>
      </View>

      <Group title="I have surplus food" hint="Restaurants, hotels, bakeries and homes log food and get a safe destination.">
        {DONORS.map((o) => (
          <OrgRow key={o.id} org={o} onPress={() => onSignIn(o)} />
        ))}
      </Group>

      <Group title="I receive food" hint="Shelters, farms, compost sites and biogas plants accept incoming items.">
        {RECEIVERS.map((o) => (
          <OrgRow key={o.id} org={o} onPress={() => onSignIn(o)} />
        ))}
      </Group>

      <Group title="I run the network" hint="See every item, capacity and impact across the district.">
        <OrgRow org={COORDINATOR} onPress={() => onSignIn(COORDINATOR)} />
      </Group>

      <Text style={styles.footer}>Prototype · synthetic 10 × 10 km demo district · NeurIPS 2026 TCCML</Text>
    </ScrollView>
  );
}

function Group({ title, hint, children }: { title: string; hint: string; children: React.ReactNode }) {
  return (
    <View style={styles.group}>
      <Text style={styles.h2}>{title}</Text>
      <Text style={styles.hint}>{hint}</Text>
      <View style={{ gap: 8, marginTop: 8 }}>{children}</View>
    </View>
  );
}

function OrgRow({ org, onPress }: { org: Org; onPress: () => void }) {
  return (
    <Pressable style={styles.row} onPress={onPress} accessibilityRole="button" accessibilityLabel={`Sign in as ${org.name}`}>
      <Text style={styles.emoji}>{org.emoji}</Text>
      <View style={{ flex: 1 }}>
        <Text style={styles.name}>{org.name}</Text>
        <Text style={styles.sub}>{org.subtitle}</Text>
      </View>
      <Text style={styles.chev}>›</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  page: { padding: 20, paddingTop: 64, paddingBottom: 48, backgroundColor: colors.bg },
  logo: { fontSize: 44, fontWeight: '900', color: colors.brand, letterSpacing: 2 },
  tag: { fontSize: 15, color: colors.muted, marginTop: 2 },
  demo: { backgroundColor: colors.brandSoft, borderRadius: 12, padding: 12, marginTop: 16 },
  demoText: { color: colors.ink, fontSize: 13 },
  group: { marginTop: 22 },
  h2: { fontSize: 18, fontWeight: '800', color: colors.ink },
  hint: { fontSize: 13, color: colors.muted, marginTop: 2 },
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    backgroundColor: colors.card,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: colors.line,
    padding: 14,
  },
  emoji: { fontSize: 26 },
  name: { fontSize: 15, fontWeight: '700', color: colors.ink },
  sub: { fontSize: 12, color: colors.muted, marginTop: 1 },
  chev: { fontSize: 26, color: colors.muted },
  footer: { textAlign: 'center', fontSize: 12, color: colors.muted, marginTop: 28 },
});
