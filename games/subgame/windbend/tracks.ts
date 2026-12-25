// The six tracks by name, and how they and the numbers of the bikes come from the platform (content/tracks.ts and
// content/numbers.ts): neither is in the files of the built game.

import type { Ctx } from '../../../engine/api/core';
import { SKILL, type Skill } from './rival';
import { BIKES, type Bike, type BikeId } from './rules';
import { survey, type Plan, type Track } from './track';

export type TrackId = 'cape' | 'cedar' | 'mesa' | 'harbour' | 'pass' | 'terraces';
export const ORDER: TrackId[] = ['cape', 'cedar', 'mesa', 'harbour', 'pass', 'terraces'];

export interface Numbers { bikes: Record<BikeId, Bike>; skill: Skill[] }

const ready: Partial<Record<TrackId, Track>> = {};
/** Take in what the platform has handed out; the check scripts hand it over from the files themselves. */
export const learn = {
  numbers(n: Numbers): void { Object.assign(BIKES, n.bikes); SKILL.splice(0, SKILL.length, ...n.skill); },
  track(plan: Plan): void { ready[plan.id as TrackId] ??= survey(plan); },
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
