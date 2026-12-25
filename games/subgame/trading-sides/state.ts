// What is kept. A game under way is its steps; the board is made again from them.
import type { Ctx } from '../../../engine/api/core';
import { again, BOARDS, dice, GEAR, GEARPRICE, weekly, type Board, type Game, type Gear } from './rules';

export type Mode = 'solo' | 'duo' | 'week';
export interface Match { mode: Mode; n: number; first: 0 | 1; gear: [Gear | null, Gear | null]; extra: number; help: number; log: number[] }
export interface Saved { wages: number; beaten: boolean[]; best: number[]; loss: number[]; played: number; own: Gear[]; pick: Gear | null; floors: number[]; floor: number; match: Match | null; /** One's own game, put aside while two people play. */ kept: Match | null; at: number; week: Record<number, number>; seen: string[]; tea: number[]; ended: boolean }
const NEW: Saved = { wages: 0, beaten: [], best: [], loss: [], played: 0, own: [], pick: null, floors: [0], floor: 0, match: null, kept: null, at: 0, week: {}, seen: [], tea: [], ended: false };
const copy = <T>(v: T): T => JSON.parse(JSON.stringify(v)) as T;
export const load = (ctx: Ctx): Saved => ({ ...copy(NEW), ...copy(ctx.save.get<Partial<Saved>>('sides', {})) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('sides', s);
export const fresh = (): Saved => copy(NEW);
export const wins = (s: Saved): number => s.beaten.filter(Boolean).length;
/** The next after the last one beaten; the last of all once half of them are beaten. */
export const open = (s: Saved, n: number): boolean => n === 0 || !!s.beaten[n] || !!s.beaten[n - 1] || (n === 7 && wins(s) >= 4);
export const boardOf = (m: Match): Board => (m.mode === 'week' ? weekly(m.n) : BOARDS[m.n]);
export const gameOf = (m: Match): Game => again(boardOf(m), m.first, m.gear, m.extra, m.log);
export const thisWeek = (): number => Math.max(0, Math.floor(Date.now() / 604800000 - 2972));
/** 1 to 8: who sits opposite. */
export const foeOf = (m: Match): number => (m.mode === 'duo' ? 9 : m.mode === 'week' ? 5 + (m.n % 4) : m.n + 1);
export function begin(s: Saved, mode: Mode, n: number, gear: Gear | null, theirs?: Gear | null): Match {
  const l = mode === 'solo' ? s.loss[n] ?? 0 : 0, r = dice(s.played * 7 + n + 3); r(); const foe = theirs !== undefined ? theirs : gear && (mode === 'week' || n > 3) ? GEAR[Math.floor(r() * 3)] : null;
  if (mode !== 'duo') s.at = mode === 'solo' ? n : s.at; if (theirs === undefined && s.own.includes(gear as Gear)) s.pick = gear;
  return (s.match = { mode, n, first: (mode === 'duo' ? 0 : s.played % 2) as 0 | 1, gear: [gear, foe], extra: l > 2 ? Math.min(5, l) : 0, help: Math.min(2, l), log: [] });
}
export interface Prize { d: number; wages: number; won: boolean; tie: boolean; slip: boolean; opened: boolean; tea: boolean; all: boolean }
export function finish(s: Saved, m: Match, d: number): Prize {
  const won = d > 0, p: Prize = { d, wages: m.mode === 'duo' ? 0 : won ? 12 + Math.min(3, d) : 5, won, tie: d === 0, slip: false, opened: false, tea: false, all: false }; s.match = null; if (m.mode === 'duo') { s.match = s.kept; s.kept = null; return p; }
  s.wages += p.wages; s.played++;
  if (m.mode === 'week') { if (won && d > (s.week[m.n] ?? 0)) { s.week[m.n] = d; p.slip = true; } return p; }
  if (won) { p.opened = !s.beaten[m.n]; s.beaten[m.n] = true; s.loss[m.n] = 0; if (d > (s.best[m.n] ?? 0)) { s.best[m.n] = d; p.slip = true; } if (m.n === 7 && !s.ended) { p.all = true; s.at = 7; } else if (p.opened && m.n < 7) s.at = m.n + 1; } else if (!p.tie) { s.loss[m.n] = (s.loss[m.n] ?? 0) + 1; if (s.loss[m.n] === 3) p.tea = true; }
  return p;
}
export const FLOOR = 10;
export function buy(s: Saved, what: Gear | number): boolean { const p = typeof what === 'number' ? FLOOR : GEARPRICE[what]; if (s.wages < p || (typeof what === 'number' ? s.floors.includes(what) : s.own.includes(what))) return false; s.wages -= p; if (typeof what === 'number') { s.floors.push(what); s.floor = what; } else s.own.push(what); return true; }
