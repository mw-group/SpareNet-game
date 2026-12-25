// Bramblepost, the lands and the change from one to another. Whoever builds a ground or a world enters a land first.
// Shape and rules of a land are code; what happens and what is said there (content/lands.ts) is fetched and held before it is entered.

import { first } from './land1';
import { second } from './land2';
import { third } from './land3';
import { fourth } from './land4';
import { fifth } from './land5';
import { useRegion, type Land, type Region, type Story } from './things';
import { WORDS } from './words';

export const LANDS: Record<number, Land> = { 1: first, 2: second, 3: third, 4: fourth, 5: fifth };
const held: Record<number, Region> = {};
/** From now on this land can be entered. */
export function hold(id: number, story: Story): void { held[id] = { ...LANDS[id], ...story }; Object.assign(WORDS, story.words); }
export function enter(id: number): Region { const r = held[id]; if (!r) throw new Error(`land ${id} has not been fetched`); useRegion(r); return r; }
