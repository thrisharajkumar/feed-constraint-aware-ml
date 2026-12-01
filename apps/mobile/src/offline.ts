// On-device FEED routing: a faithful TypeScript port of feed.pipeline.route_item
// (src/feed/pipeline.py, gate.py, domain.py, config.py, assignment.pair_value).
// Lets the installed app work with no laptop, server or Wi-Fi, e.g. at the poster.
// Keep the numbers below in sync with src/feed/config.py.

import type { Destination, FacilityOption, RouteInput, RouteResult } from './api';

const CFG = {
  speedKmh: 20.0,
  detour: 1.3,
  pickupH: 0.25,
  serveBufferH: 0.5,
  dangerLimitH: 4.0,
  transportPenalty: 0.02,
  feedAllowed: true,
  valuePerKg: { donation: 4.0, feed: 3.0, biogas: 2.0, compost: 2.0 } as Record<Destination, number>,
  plantBased: { cooked_meal: false, bakery: true, produce: true, meat_dairy: false } as Record<string, boolean>,
};

const DESTINATIONS: Destination[] = ['donation', 'feed', 'compost', 'biogas'];
const UNSAFE_CONCEPTS = ['mold_detected', 'spoilage_visible'] as const;
const CONCEPT_THRESHOLD = 0.5;

export interface Facility {
  id: number;
  kind: Destination;
  x: number;
  y: number;
  capKg: number;
  name: string;
}

// Same fixed 10 km x 10 km pilot district as feed.pipeline.demo_network().
export const DEMO_NETWORK: Facility[] = [
  { id: 0, kind: 'donation', x: 2.0, y: 3.0, capKg: 60.0, name: 'Shelter A (community kitchen)' },
  { id: 1, kind: 'donation', x: 7.0, y: 8.0, capKg: 40.0, name: 'Shelter B (night shelter)' },
  { id: 2, kind: 'donation', x: 5.5, y: 1.0, capKg: 30.0, name: 'Shelter C (food bank)' },
  { id: 3, kind: 'feed', x: 9.0, y: 2.0, capKg: 80.0, name: 'Farm (livestock)' },
  { id: 4, kind: 'compost', x: 1.0, y: 9.0, capKg: 300.0, name: 'Compost site' },
  { id: 5, kind: 'biogas', x: 8.0, y: 5.0, capKg: 500.0, name: 'Biogas plant (bio-CNG)' },
];

// Matches Python's round(v, 2): both round the exact binary value of the float.
const round2 = (v: number) => Number(v.toFixed(2));

// Python's f"{v:.2f}" and f"{v:g}" for the reason strings.
const fmt2 = (v: number) => v.toFixed(2);
const fmtG = (v: number) => String(Number(v.toPrecision(6)));

function travel(x: number, y: number, f: Facility): [number, number] {
  const d = CFG.detour * Math.hypot(x - f.x, y - f.y);
  return [d / CFG.speedKmh, d];
}

// remainingKg: spare capacity per facility id (defaults to full capacity), like route_item's
// remaining_kg argument in Python.
export function routeItemOffline(input: RouteInput, remainingKg?: Record<number, number>): RouteResult {
  const concepts: Record<string, number> = {
    mold_detected: input.mold_detected,
    spoilage_visible: input.spoilage_visible,
  };
  const flagged = UNSAFE_CONCEPTS.filter((c) => (concepts[c] ?? 0) >= CONCEPT_THRESHOLD);
  const spoiled = flagged.length > 0;
  const outAtPickup = input.storage === 'ambient' ? input.hours_since_prep : 0;

  const options: FacilityOption[] = DEMO_NETWORK.map((f) => {
    const [t, d] = travel(input.x, input.y, f);
    const reasons: string[] = [];
    let danger: number | null = null;
    if (f.kind === 'donation') {
      if (spoiled) reasons.push('visible spoilage detected (concept gate)');
      const hours = outAtPickup + CFG.pickupH + t + CFG.serveBufferH;
      danger = hours;
      if (hours > CFG.dangerLimitH) {
        reasons.push(
          `${fmt2(hours)} h out of temperature control at serving exceeds the ${fmtG(CFG.dangerLimitH)} h limit`,
        );
      }
    } else if (f.kind === 'feed') {
      if (!CFG.feedAllowed) reasons.push('animal feed from food waste is not permitted in this region');
      if (!CFG.plantBased[input.food]) reasons.push('feed accepts plant-based items only');
      if (spoiled) reasons.push('visible spoilage detected (concept gate)');
    }
    const allowed = reasons.length === 0;
    const spare = remainingKg?.[f.id] ?? f.capKg;
    if (allowed && spare < input.kg) reasons.push(`only ${spare.toFixed(0)} kg capacity left`);
    return {
      facility_id: f.id,
      name: f.name,
      kind: f.kind,
      road_km: round2(d),
      transit_h: round2(t),
      allowed,
      reasons,
      danger_hours: danger === null ? null : round2(danger),
      value: round2(input.kg * (CFG.valuePerKg[f.kind] - CFG.transportPenalty * d)),
      spare_kg: spare,
    };
  });

  const usable = options.filter((o) => o.allowed && o.spare_kg >= input.kg);
  // max() keeps the first of equal values, like Python's max().
  const chosen = usable.reduce<FacilityOption | null>((best, o) => (best === null || o.value > best.value ? o : best), null);

  const destinations = {} as Record<Destination, boolean>;
  const blocked: Partial<Record<Destination, string[]>> = {};
  for (const k of DESTINATIONS) {
    destinations[k] = options.some((o) => o.kind === k && o.allowed);
    if (!destinations[k]) {
      blocked[k] = [...new Set(options.filter((o) => o.kind === k).flatMap((o) => o.reasons))].sort();
    }
  }

  return {
    destinations,
    blocked_reasons: blocked,
    options,
    chosen,
    hours_out_at_pickup: round2(outAtPickup),
    flagged_concepts: [...flagged],
  };
}
