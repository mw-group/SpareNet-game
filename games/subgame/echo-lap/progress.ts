// Echo Lap, what is saved.
import type { Ctx } from '../../../engine/api/core';
import type { Kit, Lap } from './rules';
import { TRACKS } from './tracks';

export interface Progress {
  /** Best seconds of every track that was enough. */
  best: Record<string, number>;
  tickets: number; parts: number[];
  /** What rides along now. */
  gear: string[];
  /** Tries in a row that were not enough, by track. */
  lost: Record<string, number>;
  charms: number[]; row: number; yard: number; ended: boolean;
  /** The best lap of the last race on the last track, every sixth step: place, side; then the presses. */
  kept: { s: number[]; x: number[]; press: [number, number][] } | null;
}
export const PRICE = [110, 160, 210, 260, 330, 390, 420, 520];
/** Parts that bring something for the ride. */
export const GIFT: Record<number, string> = { 2: 'wheels', 3: 'hinge', 5: 'chalk', 6: 'bell' };
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { best: p.best ?? {}, tickets: p.tickets ?? 0, parts: p.parts ?? [0, 0, 0, 0], gear: p.gear ?? [], lost: p.lost ?? {}, charms: p.charms ?? [], row: p.row ?? 0, yard: p.yard ?? 0, ended: p.ended ?? false, kept: p.kept ?? null }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
export const count = (p: Progress): number => p.parts.reduce((a, b) => a + b, 0);
export const price = (p: Progress): number => PRICE[count(p)] ?? 0;
export const owned = (p: Progress): string[] => Object.keys(GIFT).filter((n) => +n <= count(p)).map((n) => GIFT[+n]);
/** Room for one thing after the fifth track, for two after the ninth. */
export const slots = (p: Progress): number => { const n = TRACKS.filter((t) => p.best[t.name]).length; return n >= 9 ? 2 : n >= 5 ? 1 : 0; };
export const kit = (p: Progress): Kit => ({ parts: p.parts, gear: p.gear.slice(0, slots(p)) });
export const next = (p: Progress): number => TRACKS.findIndex((t) => !p.best[t.name]);
export const open = (p: Progress, n: number): boolean => n === 0 || !!p.best[TRACKS[n - 1].name];
export const canBuy = (p: Progress): boolean => count(p) < 8 && p.tickets >= price(p);
export const fines = (p: Progress): number => TRACKS.filter((t) => p.best[t.name] && p.best[t.name] <= t.fine).length;
export const clock = (s: number): string => s.toFixed(1);
/** Laps are kept thin and filled again: a straight line between two points that were kept. */
export const thin = (l: Lap): Progress['kept'] => ({ s: l.s.filter((_, i) => i % 6 === 0).map((v) => Math.round(v * 10) / 10), x: l.x.filter((_, i) => i % 6 === 0).map((v) => Math.round(v)), press: l.press });
export function thick(k: Progress['kept']): Lap | null { if (!k || k.s.length < 20) return null; const s: number[] = [], x: number[] = []; for (let i = 0; i < k.s.length - 1; i++) for (let j = 0; j < 6; j++) { s.push(k.s[i] + (k.s[i + 1] - k.s[i]) * j / 6); x.push(k.x[i] + (k.x[i + 1] - k.x[i]) * j / 6); } return { s: s, x: x, press: k.press, time: s.length / 60 }; }
