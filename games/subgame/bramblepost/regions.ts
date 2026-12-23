// Bramblepost, the lands and the change from one to another. Whoever builds a ground or a world enters a land first.

import { first } from './land1';
import { second } from './land2';
import { third } from './land3';
import { fourth } from './land4';
import { useRegion, type Region } from './things';

export const REGIONS: Record<number, Region> = { 1: first, 2: second, 3: third, 4: fourth };
export function enter(id: number): Region { const r = REGIONS[id] ?? first; useRegion(r); return r; }
enter(1);
