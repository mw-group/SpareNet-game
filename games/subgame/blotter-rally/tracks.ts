// The six tracks by name, and how they and the numbers of the karts come from the platform (content/tracks.ts and
// content/numbers.ts): neither is in the files of the built game.

import type { Ctx } from '../../../engine/api/core';
import { SKILL, type Skill } from './rival';
import { CHANCE, KARTS, type Kart, type KartId, type Chance } from './rules';
import { survey, type Plan, type Track } from './track';

export type TrackId = 'mat' | 'books' | 'ink' | 'paint' | 'atlas' | 'lamp';
export const ORDER: TrackId[] = ['mat', 'books', 'ink', 'paint', 'atlas', 'lamp'];

export interface Numbers { karts: Record<KartId, Kart>; skill: Skill[]; chance: Chance }

/** The plans are drawn a little large: the desk is this much smaller, and everything along the road moves with it. */
const SIZE = 0.86;
const fit = (p: Plan): Plan => ({ ...p, points: p.points.map(([x, z, y, h]) => (h === undefined ? [x * SIZE, z * SIZE, y] : [x * SIZE, z * SIZE, y, h])), ramps: p.ramps?.map((r) => ({ ...r, at: r.at * SIZE })), parcels: p.parcels.map((v) => v * SIZE), patches: p.patches?.map((q) => { const c = ((q.from + q.to) / 2) * SIZE, h = (q.to - q.from) / 2; return { ...q, from: c - h, to: c + h }; }) });
const ready: Partial<Record<TrackId, Track>> = {};
/** Take in what the platform has handed out; the check scripts hand it over from the files themselves. */
export const learn = {
  numbers(n: Numbers): void { Object.assign(KARTS, n.karts); Object.assign(CHANCE, n.chance); SKILL.splice(0, SKILL.length, ...n.skill); },
  track(plan: Plan): void { ready[plan.id as TrackId] ??= survey(fit(plan)); },
};
export const trackHere = (id: TrackId): boolean => SKILL.length > 0 && !!ready[id];
/** Fetch a track and the numbers, before anything is ridden there. */
export async function fetchTrack(ctx: Ctx, id: TrackId): Promise<void> {
  if (trackHere(id)) return;
  const [n, plan] = await Promise.all([ctx.content.get<Numbers>('numbers'), ctx.content.get<Plan>('tracks', ORDER.indexOf(id))]);
  learn.numbers(n); learn.track(plan);
}
/** A track that has been fetched. */
export function track(id: TrackId): Track {
  const t = ready[id]; if (!t) throw new Error(`track ${id} has not been fetched`);
  return t;
}
