// What is kept: the two slopes block by block, the air in the belly, who lives where, orders for the neighbours, lines copied. Time runs while the game is closed.

import type { Ctx } from '../../../engine/api/core';
import { bite, BITE, CAP, CARRY, CELLS, copy, DEEPER, erupt, GUESTS, kindOf, REST, settle, START, type Land, type Out, type Side } from './rules';

/** Blocks from the bottom up, one letter each: o old, a A burps, b B bubbles, c a lump from a bang, s carried by the neighbours. */
export type Stacks = [string[], string[]];
export interface Job { side: Side; from: number; to: number; left: number }
export interface Island {
  no: 1 | 2; stacks: Stacks; air: number;
  /** Minutes since the last nibble of the sea, and since the last release. */
  sea: number; idle: number;
  who: number[]; next: number; homes: number[]; jobs: Job[]; let: number; used: number; full: boolean;
}
export interface Saved { v: 1; clock: number; now: Island; pairs: boolean[]; told: string[]; lines: number[]; past: { no: number; land: Land; homes: number[]; used: number; let: number }[]; ended: boolean }
export const floorOf = (no: number): number => (no === 2 ? -7 : -5);
export const stacksOf = (h: number[], floor: number): string[] => h.map((v) => 'o'.repeat(v - floor));
export const fresh = (no: 1 | 2): Island => { const base = no === 2 ? DEEPER : START; return { no: no, stacks: [stacksOf(base, floorOf(no)), stacksOf(base, floorOf(no))], air: no === 1 ? CAP : 20, sea: 0, idle: 0, who: [], next: no === 1 ? 0 : -1, homes: Array(GUESTS).fill(-1) as number[], jobs: [], let: 0, used: 0, full: false }; };
export const landOf = (i: { stacks: Stacks; no: number }): Land => [0, 1].map((s) => i.stacks[s].map((q) => q.length + floorOf(i.no))) as Land;

let state: Saved | null = null;
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, clock: Date.now(), now: fresh(1), pairs: Array(12).fill(false) as boolean[], told: [], lines: Array(20).fill(-1) as number[], past: [], ended: false, ...ctx.save.get<Partial<Saved>>('island', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('island', state); }
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }

// ───────── time ─────────
export interface News { k: 'breath' | 'full' | 'bite' | 'carried'; side?: Side; cell?: number; to?: number }
/** One minute: a breath in, the sea, the neighbours with their barrow. */
export function minute(i: Island, news: News[]): void {
  if (i.air < CAP) { i.air++; news.push({ k: i.air === CAP ? 'full' : 'breath' }); }
  i.idle++;
  const j = i.jobs[0];
  if (j && --j.left <= 0) { i.jobs.shift(); if (carry(i, j)) news.push({ k: 'carried', side: j.side, cell: j.from, to: j.to }); }
  // The sea sleeps an hour after the belly is full, however long one stays away.
  if (i.idle > CAP + REST) return;
  if (++i.sea >= BITE) { i.sea = 0; const l = landOf(i); for (const s of [0, 1] as Side[]) { const c = bite(l[s], s, i.homes); if (c >= 0) { i.stacks[s][c] = i.stacks[s][c].slice(0, -1); news.push({ k: 'bite', side: s, cell: c }); } } }
}
function carry(i: Island, j: Job): boolean { const s = i.stacks[j.side]; if (s[j.from].length + floorOf(i.no) < 1) return false; s[j.from] = s[j.from].slice(0, -1); s[j.to] += 's'; return true; }
/** Catches up with the clock on the wall. A clock turned back stands still; more than two days make no difference. */
export function pass(g: Saved, at = Date.now()): News[] {
  const news: News[] = [], n = Math.floor((at - g.clock) / 60000);
  if (n < 0) { g.clock = at; return news; }
  for (let k = 0; k < Math.min(n, 2880); k++) minute(g.now, news);
  g.clock += n * 60000; return news;
}
export const order = (i: Island, side: Side, from: number, to: number): void => { i.jobs.push({ side: side, from: from, to: to, left: CARRY }); };

// ───────── letting go ─────────
/** Lays the blocks of a release on a slope; `turn` changes the colour from one release to the next. */
export function pour(s: string[], floor: number, p: number, turn: number): Out {
  const o = erupt(s.map((q) => q.length + floor), p), c = (kindOf(p) === 1 ? 'aA' : 'bB')[turn & 1];
  if (o.shot >= 0) { s[o.shot] += 'cccc'; s[o.shot - 1] += 'c'; if (o.shot < CELLS - 1) s[o.shot + 1] += 'c'; for (const [k, by] of [[0, 4], [1, 2]]) s[k] = s[k].slice(0, Math.max(1 - floor, s[k].length - by)); }
  for (const f of o.falls) s[f] += c;
  return o;
}
/** What an early finger keeps in stays for the next time. */
export function release(i: Island, side: Side, p: number): Out { const o = pour(i.stacks[side], floorOf(i.no), p, i.let); i.used += p; i.air -= p; i.let++; i.idle = 0; return o; }
export interface Moves { came: number; moved: number[]; lost: number[]; back: number[] }
export function seat(i: Island): Moves {
  const was = i.homes, r = settle(landOf(i), i.who, i.next, was), m: Moves = { came: -1, moved: [], lost: [], back: [] }; i.homes = r.homes;
  for (const g of i.who) { if (was[g] >= 0 && r.homes[g] < 0) m.lost.push(g); else if (was[g] < 0 && r.homes[g] >= 0) m.back.push(g); else if (was[g] !== r.homes[g]) m.moved.push(g); }
  if (r.came) { m.came = i.next; i.who.push(i.next); i.next = i.no === 1 && i.who.length < GUESTS ? i.who.length : -1; if (i.who.length === GUESTS) i.full = true; }
  return m;
}
/** What would happen, without doing it. */
export function guess(i: Island, side: Side, p: number): { land: Land; happy: number[]; sad: number[]; out: Out } {
  const l = copy(landOf(i)), o = erupt(l[side], p); l[side] = o.land; const r = settle(l, i.who, i.next, i.homes);
  return { land: l, out: o, happy: r.came ? [i.next] : [], sad: i.who.filter((g) => i.homes[g] >= 0 && r.homes[g] < 0) };
}
/** The smallest release that brings the guest on the boat ashore, for the first lessons; one or two are hard to hit with a finger. */
export function smallest(i: Island): { side: Side; p: number } | null { for (const from of [3, 1]) for (let p = from; p <= i.air; p++) for (const s of [1, 0] as Side[]) if (guess(i, s, p).happy.length) return { side: s, p: p }; return null; }
