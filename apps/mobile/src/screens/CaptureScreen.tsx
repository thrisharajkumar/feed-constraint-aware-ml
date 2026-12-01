import * as ImagePicker from 'expo-image-picker';
import { useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  Image,
  Pressable,
  ScrollView,
  StyleSheet,
  Switch,
  Text,
  View,
} from 'react-native';

import { type Food, type RouteInput, type RouteResult, type Storage, routeItem } from '../api';
import { ChoiceRow } from '../components/ChoiceRow';
import { Stepper } from '../components/Stepper';
import { colors, foodLabel, storageLabel } from '../theme';

const FOODS = ['cooked_meal', 'bakery', 'produce', 'meat_dairy'] as const;
const STORAGES = ['hot_held', 'chilled', 'ambient'] as const;

// Demo district pick-up points (km east, km north) so the prototype needs no GPS.
const PLACES = {
  'City centre': { x: 4, y: 4 },
  'North market': { x: 6, y: 9 },
  'South station': { x: 5, y: 1.5 },
  'West suburbs': { x: 1, y: 5 },
} as const;
type Place = keyof typeof PLACES;

interface Props {
  onResult: (r: RouteResult, photoUri: string | null, input: RouteInput) => void;
  /** Starting pick-up point, e.g. the signed-in donor's location. */
  defaultPlace?: string;
  /** Spare capacity per facility, so full facilities are skipped. */
  remainingKg?: Record<number, number>;
}

export function CaptureScreen({ onResult, defaultPlace, remainingKg }: Props) {
  const [photo, setPhoto] = useState<string | null>(null);
  const [food, setFood] = useState<Food>('cooked_meal');
  const [storage, setStorage] = useState<Storage>('ambient');
  const [hours, setHours] = useState(2.5);
  const [kg, setKg] = useState(10);
  const [place, setPlace] = useState<Place>(
    defaultPlace && defaultPlace in PLACES ? (defaultPlace as Place) : 'City centre',
  );
  const [mould, setMould] = useState(false);
  const [spoilage, setSpoilage] = useState(false);
  const [busy, setBusy] = useState(false);

  async function takePhoto() {
    const perm = await ImagePicker.requestCameraPermissionsAsync();
    const result = perm.granted
      ? await ImagePicker.launchCameraAsync({ mediaTypes: ['images'], allowsEditing: true, quality: 0.6 })
      : await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], allowsEditing: true, quality: 0.6 });
    if (!result.canceled) setPhoto(result.assets[0].uri);
  }

  async function submit() {
    const input: RouteInput = {
      food,
      storage,
      hours_since_prep: hours,
      kg,
      ...PLACES[place],
      mold_detected: mould ? 1 : 0,
      spoilage_visible: spoilage ? 1 : 0,
    };
    setBusy(true);
    try {
      onResult(await routeItem(input, remainingKg), photo, input);
    } catch (e) {
      Alert.alert('Could not reach FEED', String(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <ScrollView contentContainerStyle={styles.page}>
      <Text style={styles.h1}>Where should this food go?</Text>
      <Text style={styles.sub}>Take a photo, answer a few questions, and FEED finds a safe, useful destination.</Text>

      <Pressable style={styles.photo} onPress={takePhoto} accessibilityRole="button">
        {photo ? (
          <Image source={{ uri: photo }} style={styles.photoImg} />
        ) : (
          <Text style={styles.photoText}>📷  Tap to photograph the food</Text>
        )}
      </Pressable>
      <Text style={styles.note}>The photo stays on this phone. Crop it to the food only.</Text>

      <Section title="What is it?">
        <ChoiceRow options={FOODS} value={food} label={(f) => foodLabel[f]} onChange={setFood} />
      </Section>
      <Section title="How has it been kept?">
        <ChoiceRow options={STORAGES} value={storage} label={(s) => storageLabel[s]} onChange={setStorage} />
      </Section>
      <Section title="Hours since it was prepared">
        <Stepper value={hours} step={0.5} min={0} max={48} unit="h" onChange={setHours} />
      </Section>
      <Section title="Quantity">
        <Stepper value={kg} step={1} min={1} max={500} unit="kg" onChange={setKg} />
      </Section>
      <Section title="Pick-up point">
        <ChoiceRow options={Object.keys(PLACES) as Place[]} value={place} label={(p) => p} onChange={setPlace} />
      </Section>
      <Section title="Safety check">
        <Toggle label="I can see mould" value={mould} onChange={setMould} />
        <Toggle label="It looks or smells spoiled" value={spoilage} onChange={setSpoilage} />
        <Text style={styles.note}>
          Prototype: you answer these. A trained image model will suggest them, and a person can always correct it.
        </Text>
      </Section>

      <Pressable style={[styles.cta, busy && { opacity: 0.6 }]} onPress={submit} disabled={busy}>
        {busy ? <ActivityIndicator color="#fff" /> : <Text style={styles.ctaText}>Find a destination</Text>}
      </Pressable>
    </ScrollView>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <View style={styles.section}>
      <Text style={styles.h2}>{title}</Text>
      {children}
    </View>
  );
}

function Toggle({ label, value, onChange }: { label: string; value: boolean; onChange: (v: boolean) => void }) {
  return (
    <View style={styles.toggle}>
      <Text style={styles.toggleText}>{label}</Text>
      <Switch value={value} onValueChange={onChange} trackColor={{ true: colors.danger }} />
    </View>
  );
}

const styles = StyleSheet.create({
  page: { padding: 20, paddingTop: 20, paddingBottom: 48, backgroundColor: colors.bg, gap: 6 },
  h1: { fontSize: 26, fontWeight: '800', color: colors.ink },
  sub: { fontSize: 15, color: colors.muted, marginBottom: 12 },
  h2: { fontSize: 15, fontWeight: '700', color: colors.ink, marginBottom: 10 },
  section: { backgroundColor: colors.card, borderRadius: 14, padding: 16, marginTop: 12, gap: 6 },
  photo: {
    height: 180,
    borderRadius: 14,
    borderWidth: 2,
    borderStyle: 'dashed',
    borderColor: colors.brand,
    backgroundColor: colors.brandSoft,
    alignItems: 'center',
    justifyContent: 'center',
    overflow: 'hidden',
  },
  photoImg: { width: '100%', height: '100%' },
  photoText: { color: colors.brand, fontWeight: '700', fontSize: 16 },
  note: { fontSize: 12, color: colors.muted, marginTop: 4 },
  toggle: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', paddingVertical: 4 },
  toggleText: { fontSize: 15, color: colors.ink },
  cta: { marginTop: 20, backgroundColor: colors.brand, borderRadius: 28, paddingVertical: 16, alignItems: 'center' },
  ctaText: { color: '#fff', fontSize: 17, fontWeight: '800' },
});
