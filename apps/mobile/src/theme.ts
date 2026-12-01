import type { Destination, Food, Storage } from './api';

export const colors = {
  brand: '#2e7d32',
  brandSoft: '#e8f5e9',
  ink: '#1b1b1b',
  muted: '#6b6b6b',
  line: '#e0e0e0',
  danger: '#c62828',
  dangerSoft: '#fdecea',
  warn: '#f9a825',
  bg: '#fafaf7',
  card: '#ffffff',
};

export const destinationLabel: Record<Destination, string> = {
  donation: 'Donation',
  feed: 'Animal feed',
  compost: 'Compost',
  biogas: 'Biogas',
};

export const destinationHint: Record<Destination, string> = {
  donation: 'Feeds people at a shelter',
  feed: 'Feeds livestock',
  compost: 'Becomes fertiliser',
  biogas: 'Becomes bio-CNG fuel',
};

export const foodLabel: Record<Food, string> = {
  cooked_meal: 'Cooked meal',
  bakery: 'Bakery',
  produce: 'Produce',
  meat_dairy: 'Meat / dairy',
};

export const storageLabel: Record<Storage, string> = {
  hot_held: 'Kept hot',
  chilled: 'Chilled',
  ambient: 'Room temp',
};

export const statusColor = {
  sent: '#f9a825',
  accepted: '#1565c0',
  received: '#2e7d32',
  declined: '#c62828',
  landfill: '#6b6b6b',
} as const;

export const kindColor: Record<Destination, string> = {
  donation: '#2e7d32',
  feed: '#b26a00',
  compost: '#00897b',
  biogas: '#3949ab',
};
