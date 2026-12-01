// Typed client for the FEED API (apps/api/main.py), with an on-device fallback.
// Set EXPO_PUBLIC_API_URL in apps/mobile/.env, e.g. http://192.168.1.20:8000 when the
// phone and laptop share Wi-Fi, to use the Python API. With no URL set (the default for the
// installable APK), or if the API can't be reached, the app routes on the phone instead
// (src/offline.ts), so the demo works with no server or Wi-Fi.

import { routeItemOffline } from './offline';

export const API_URL = process.env.EXPO_PUBLIC_API_URL ?? '';
const API_TIMEOUT_MS = 3000;

export type Food = 'cooked_meal' | 'bakery' | 'produce' | 'meat_dairy';
export type Storage = 'hot_held' | 'chilled' | 'ambient';
export type Destination = 'donation' | 'feed' | 'compost' | 'biogas';

export interface RouteInput {
  food: Food;
  storage: Storage;
  hours_since_prep: number;
  kg: number;
  x: number;
  y: number;
  mold_detected: number;
  spoilage_visible: number;
}

export interface FacilityOption {
  facility_id: number;
  name: string;
  kind: Destination;
  road_km: number;
  transit_h: number;
  allowed: boolean;
  reasons: string[];
  danger_hours: number | null;
  value: number;
  spare_kg: number;
}

export interface RouteResult {
  destinations: Record<Destination, boolean>;
  blocked_reasons: Partial<Record<Destination, string[]>>;
  options: FacilityOption[];
  chosen: FacilityOption | null;
  hours_out_at_pickup: number;
  flagged_concepts: string[];
}

// Privacy: only metadata and the concept answers are sent. The photo never leaves the phone.
// remainingKg (spare capacity per facility) is used by the on-device router; the Python API
// keeps its own capacity, so it is ignored there.
export async function routeItem(input: RouteInput, remainingKg?: Record<number, number>): Promise<RouteResult> {
  if (!API_URL) return routeItemOffline(input, remainingKg);
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), API_TIMEOUT_MS);
  try {
    const res = await fetch(`${API_URL}/v1/route`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(input),
      signal: ctrl.signal,
    });
    if (!res.ok) {
      throw new Error(`FEED API error ${res.status}: ${await res.text()}`);
    }
    return (await res.json()) as RouteResult;
  } catch {
    // Server unreachable or failing: same logic, computed on the phone.
    return routeItemOffline(input, remainingKg);
  } finally {
    clearTimeout(timer);
  }
}
