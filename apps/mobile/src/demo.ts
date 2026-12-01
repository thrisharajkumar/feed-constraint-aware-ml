// Demo organisations for the sign-in screen. Everything is fictional and stays on the phone:
// there are no passwords, accounts or servers in the prototype.

import type { Destination } from './api';
import { DEMO_NETWORK } from './offline';

export type Role = 'donor' | 'receiver' | 'coordinator';

export interface Org {
  id: string;
  name: string;
  role: Role;
  emoji: string;
  subtitle: string;
  /** Donors: default pick-up point (km east, km north) in the demo district. */
  place?: { x: number; y: number; label: string };
  /** Receivers: the facility this organisation runs. */
  facilityId?: number;
  kind?: Destination;
}

export const DONORS: Org[] = [
  { id: 'spice-garden', name: 'Spice Garden Restaurant', role: 'donor', emoji: '🍽️', subtitle: 'Restaurant · City centre', place: { x: 4, y: 4, label: 'City centre' } },
  { id: 'harbour-hotel', name: 'Harbour View Hotel', role: 'donor', emoji: '🏨', subtitle: 'Hotel · North market', place: { x: 6, y: 9, label: 'North market' } },
  { id: 'station-bakery', name: 'Station Bakery', role: 'donor', emoji: '🥐', subtitle: 'Bakery · South station', place: { x: 5, y: 1.5, label: 'South station' } },
  { id: 'home-kitchen', name: 'Home kitchen', role: 'donor', emoji: '🏠', subtitle: 'Household · West suburbs', place: { x: 1, y: 5, label: 'West suburbs' } },
];

const KIND_EMOJI: Record<Destination, string> = { donation: '🤝', feed: '🐄', compost: '🌱', biogas: '⚡' };
const KIND_ROLE_LABEL: Record<Destination, string> = {
  donation: 'Shelter / NGO',
  feed: 'Farm',
  compost: 'Compost site',
  biogas: 'Biogas plant',
};

export const RECEIVERS: Org[] = DEMO_NETWORK.map((f) => ({
  id: `facility-${f.id}`,
  name: f.name,
  role: 'receiver' as const,
  emoji: KIND_EMOJI[f.kind],
  subtitle: `${KIND_ROLE_LABEL[f.kind]} · capacity ${f.capKg} kg`,
  facilityId: f.id,
  kind: f.kind,
}));

export const COORDINATOR: Org = {
  id: 'coordinator',
  name: 'FEED city coordinator',
  role: 'coordinator',
  emoji: '🧭',
  subtitle: 'Sees the whole district',
};

export const ALL_ORGS: Org[] = [...DONORS, ...RECEIVERS, COORDINATOR];

export const kindEmoji = KIND_EMOJI;
export const kindRoleLabel = KIND_ROLE_LABEL;
