// What is saved, and the moss that grows by itself.

import type { Ctx } from '../../../engine/api/core';
import type { Season } from './art';
import { AWAY, copy, FIRST, Flow, GOODS, PER_SECOND, WAYS, type Good, type Tree } from './rules';

export interface Saved { v: 1; trees: Tree[]; done: boolean[]; plans: (Tree | null)[][]; moss: number; seconds: number; left: number; have: Good[]; season: Season; night: boolean; free: Tree[]; days: number[]; all: boolean; hints: number[]; told: string[] }
const fresh = (): Saved => ({ v: 1, trees: WAYS.map(() => null), done: WAYS.map(() => false), plans: WAYS.map(() => [null, null, null]), moss: 0, seconds: 0, left: 0, have: [], season: 'summer', night: false, free: [null, null], days: [], all: false, hints: WAYS.map(() => 0), told: [] });
let state: Saved | null = null, unsaved = 0;
/** The water of every finished corner; it runs on through all scenes. */
let flows: (Flow | null)[] = [];
let part = 0;

export function load(ctx: Ctx): Saved {
  if (state) return state;
  const s = { ...fresh(), ...ctx.save.get<Partial<Saved>>('garden', {}) };
  state = s;
  flows = s.done.map((d, i) => (d ? running(s.trees[i], s.seconds) : null));
  return s;
}
/** After a break every flow goes on where it would be by now. */
function running(t: Tree, seconds: number): Flow { const f = new Flow(copy(t)), n = Math.floor(seconds) % 2880; for (let i = 0; i < n; i++) f.tick(); return f; }
export function save(ctx: Ctx): void { if (!state) return; state.left = Date.now(); unsaved = 0; ctx.save.set('garden', state); }
export const has = (s: Saved, g: Good): boolean => s.have.includes(g);
export const count = (s: Saved): number => s.done.filter(Boolean).length;
export const rate = (s: Saved): number => count(s) * PER_SECOND;

/** The moss that grew while the game was closed. */
export function returned(s: Saved): number {
  if (!s.left) return 0;
  const away = Math.max(0, (Date.now() - s.left) / 1000), n = Math.floor(count(s) * Math.min(AWAY, away * PER_SECOND));
  s.moss += n; s.seconds += away; s.left = Date.now();
  flows = s.done.map((d, i) => (d ? running(s.trees[i], s.seconds) : null));
  return n;
}
/** One frame of the garden; gives back which corners rang. */
export function grow(ctx: Ctx, s: Saved, dt: number): { corner: number; m: number; kind: 'ring' | 'tip'; way: string }[] {
  s.moss += rate(s) * dt; part += dt; unsaved += dt;
  const out: { corner: number; m: number; kind: 'ring' | 'tip'; way: string }[] = [];
  while (part >= 1) { part--; s.seconds++; flows.forEach((f, i) => { for (const d of f?.tick() ?? []) if (d.k === 'ring' || d.k === 'tip') out.push({ corner: i, m: d.m, kind: d.k, way: d.way }); }); }
  if (unsaved > 8) save(ctx);
  return out;
}
export function solve(ctx: Ctx, s: Saved, i: number, t: Tree): boolean {
  const first = !s.done[i];
  s.trees[i] = copy(t); s.done[i] = true; flows[i] = new Flow(copy(t));
  if (first) s.moss += FIRST;
  save(ctx);
  return first;
}
export function buy(ctx: Ctx, s: Saved, g: Good): boolean {
  const cost = GOODS.filter((v) => v.id === g)[0].cost;
  if (has(s, g) || s.moss < cost) return false;
  s.moss -= cost; s.have.push(g);
  if (g === 'maple' || g === 'snow') s.season = g;
  if (g === 'lamp') s.night = true;
  save(ctx);
  return true;
}
/** Tones of the bowls: nine that never quarrel. The more water, the lower. */
export const TONES = [0.5, 0.5612, 0.6674, 0.7491, 0.8408, 1, 1.1225, 1.3348, 1.4983];
export const toneOf = (m: number, note?: number, soft?: boolean): number => (TONES[note ?? Math.max(0, 9 - m)] ?? 0.5) * (soft ? 0.5 : 1);
