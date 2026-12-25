// Track Ahead Taken, what is saved.
import type { Ctx } from '../../../engine/api/core';
import { STAGES } from './line';
/** place: best place of every race (0 not yet passed, 1 or 2); white: races without a stop; laid: nets that are there; fast: quickest seven homes on each net. */
export interface Progress { place: number[]; white: number[]; points: number; laid: number; lost: number; fast: number[]; day: string; dayPlace: number; dayTime: number; ended: boolean; races: number; homes: number; still: number; told: string[]; party: { people: number; net: number; goal: number; fix: boolean; team: boolean } }
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { place: STAGES.map((_, i) => p.place?.[i] ?? 0), white: p.white ?? [], points: p.points ?? 0, laid: p.laid ?? 1, lost: p.lost ?? 0, fast: [0, 1, 2, 3].map((i) => p.fast?.[i] ?? 0), day: p.day ?? '', dayPlace: p.dayPlace ?? 0, dayTime: p.dayTime ?? 0, ended: p.ended ?? false, races: p.races ?? 0, homes: p.homes ?? 0, still: p.still ?? 0, told: p.told ?? [], party: { people: 2, net: 0, goal: 5, fix: false, team: false, ...p.party } }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
export const done = (p: Progress): number => { const i = p.place.indexOf(0); return i < 0 ? STAGES.length : i; };
export const finished = (p: Progress): boolean => done(p) >= STAGES.length;
/** Points for a new net. */
export const PRICE = [0, 5, 6, 6];
export const needsLaying = (p: Progress, k: number): boolean => k < STAGES.length && STAGES[k].net >= p.laid;
export const today = (): string => { const d = new Date(); return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; };
export const seedOf = (day: string): number => [...day].reduce((a, c) => (a * 31 + c.charCodeAt(0)) >>> 0, 7);
