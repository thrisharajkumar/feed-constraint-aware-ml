// Shared demo state: every donation logged by a donor shows up in the chosen facility's inbox
// and on the coordinator dashboard. Kept in memory, so restarting the app resets the demo.

import { createContext, createElement, useCallback, useContext, useMemo, useState, type ReactNode } from 'react';

import type { Destination, RouteInput, RouteResult } from './api';
import { DONORS } from './demo';
import { DEMO_NETWORK, routeItemOffline } from './offline';

export type Status = 'sent' | 'accepted' | 'received' | 'declined' | 'landfill';

export interface Donation {
  id: string;
  donorId: string;
  donorName: string;
  createdAt: number;
  input: RouteInput;
  result: RouteResult;
  facilityId: number | null;
  status: Status;
  photoUri: string | null;
  declinedBy: number[];
}

/** Statuses that hold capacity at a facility. */
const HOLDS_CAPACITY: Status[] = ['sent', 'accepted', 'received'];

/** WRAP / FareShare convention: 420 g of food = 1 meal. */
export const KG_PER_MEAL = 0.42;

export function remainingCapacity(items: Donation[], exclude: number[] = []): Record<number, number> {
  const rem: Record<number, number> = {};
  for (const f of DEMO_NETWORK) rem[f.id] = exclude.includes(f.id) ? 0 : f.capKg;
  for (const d of items) {
    if (d.facilityId !== null && HOLDS_CAPACITY.includes(d.status)) rem[d.facilityId] -= d.input.kg;
  }
  return rem;
}

export function facilityKind(id: number | null): Destination | null {
  return id === null ? null : DEMO_NETWORK.find((f) => f.id === id)?.kind ?? null;
}

let counter = 0;
const newId = () => `d${Date.now().toString(36)}${(counter++).toString(36)}`;

function seed(): Donation[] {
  const now = Date.now();
  const samples: Array<[string, number, RouteInput, Status]> = [
    ['spice-garden', 95, { food: 'cooked_meal', storage: 'hot_held', hours_since_prep: 1, kg: 12, x: 4, y: 4, mold_detected: 0, spoilage_visible: 0 }, 'received'],
    ['station-bakery', 70, { food: 'bakery', storage: 'ambient', hours_since_prep: 6, kg: 8, x: 5, y: 1.5, mold_detected: 0, spoilage_visible: 0 }, 'accepted'],
    ['harbour-hotel', 50, { food: 'produce', storage: 'chilled', hours_since_prep: 3, kg: 25, x: 6, y: 9, mold_detected: 0, spoilage_visible: 0 }, 'sent'],
    ['home-kitchen', 35, { food: 'cooked_meal', storage: 'ambient', hours_since_prep: 3.5, kg: 2, x: 1, y: 5, mold_detected: 0, spoilage_visible: 0 }, 'sent'],
    ['harbour-hotel', 20, { food: 'meat_dairy', storage: 'chilled', hours_since_prep: 2, kg: 15, x: 6, y: 9, mold_detected: 1, spoilage_visible: 0 }, 'sent'],
    ['spice-garden', 10, { food: 'cooked_meal', storage: 'ambient', hours_since_prep: 1.5, kg: 6, x: 4, y: 4, mold_detected: 0, spoilage_visible: 0 }, 'sent'],
  ];
  const items: Donation[] = [];
  for (const [donorId, minsAgo, input, status] of samples) {
    const result = routeItemOffline(input, remainingCapacity(items));
    const facilityId = result.chosen?.facility_id ?? null;
    items.push({
      id: newId(),
      donorId,
      donorName: DONORS.find((d) => d.id === donorId)?.name ?? donorId,
      createdAt: now - minsAgo * 60_000,
      input,
      result,
      facilityId,
      status: facilityId === null ? 'landfill' : status,
      photoUri: null,
      declinedBy: [],
    });
  }
  return items;
}

interface Store {
  items: Donation[];
  add: (donorId: string, donorName: string, input: RouteInput, result: RouteResult, photoUri: string | null) => Donation;
  setStatus: (id: string, status: Status) => void;
  reroute: (id: string) => void;
  remaining: Record<number, number>;
}

const Ctx = createContext<Store | null>(null);

export function StoreProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<Donation[]>(seed);

  const add: Store['add'] = useCallback((donorId, donorName, input, result, photoUri) => {
    const facilityId = result.chosen?.facility_id ?? null;
    const d: Donation = {
      id: newId(),
      donorId,
      donorName,
      createdAt: Date.now(),
      input,
      result,
      facilityId,
      status: facilityId === null ? 'landfill' : 'sent',
      photoUri,
      declinedBy: [],
    };
    setItems((xs) => [d, ...xs]);
    return d;
  }, []);

  const setStatus = useCallback((id: string, status: Status) => {
    setItems((xs) =>
      xs.map((d) =>
        d.id === id
          ? { ...d, status, declinedBy: status === 'declined' && d.facilityId !== null ? [...d.declinedBy, d.facilityId] : d.declinedBy }
          : d,
      ),
    );
  }, []);

  // A declined item is routed again with the declining facilities removed.
  const reroute = useCallback((id: string) => {
    setItems((xs) => {
      const d = xs.find((x) => x.id === id);
      if (!d) return xs;
      const others = xs.filter((x) => x.id !== id);
      const result = routeItemOffline(d.input, remainingCapacity(others, d.declinedBy));
      const facilityId = result.chosen?.facility_id ?? null;
      const updated: Donation = { ...d, result, facilityId, status: facilityId === null ? 'landfill' : 'sent' };
      return xs.map((x) => (x.id === id ? updated : x));
    });
  }, []);

  const remaining = useMemo(() => remainingCapacity(items), [items]);
  const value = useMemo(() => ({ items, add, setStatus, reroute, remaining }), [items, add, setStatus, reroute, remaining]);
  return createElement(Ctx.Provider, { value }, children);
}

export function useStore(): Store {
  const s = useContext(Ctx);
  if (!s) throw new Error('useStore must be used inside StoreProvider');
  return s;
}

export function timeAgo(ms: number): string {
  const mins = Math.max(0, Math.round((Date.now() - ms) / 60_000));
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins} min ago`;
  const h = Math.floor(mins / 60);
  return `${h} h ${mins % 60} min ago`;
}

export const statusLabel: Record<Status, string> = {
  sent: 'Waiting for the facility',
  accepted: 'Accepted · pickup on the way',
  received: 'Received',
  declined: 'Declined',
  landfill: 'No safe destination (landfill)',
};
