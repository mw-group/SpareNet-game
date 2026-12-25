// The ten places on the way to the sea, what the coins buy, and the places of the road back.
import { type Gear, type Place, type Rule, RULES, run } from './town';

export const PLACES: Place[] = [
  { days: 14, every: 3, hands: 2, bricks: 24, kinds: 2, flag: 0, goal: 130, soil: null, start: ['tent', 'tent', 'tent'] },
  { days: 18, every: 3, hands: 3, bricks: 28, kinds: 3, flag: 0.2, goal: 165, soil: 'canal' },
  { days: 22, every: 3, hands: 3, bricks: 32, kinds: 3, flag: 0.25, goal: 235, soil: 'fat' },
  { days: 22, every: 3, hands: 4, bricks: 36, kinds: 4, flag: 0.3, goal: 285, soil: 'pit' },
  { days: 22, every: 2, hands: 4, bricks: 40, kinds: 4, flag: 0.4, goal: 180, soil: null },
  { days: 26, every: 3, hands: 4, bricks: 44, kinds: 5, flag: 0.3, goal: 455, soil: null, caravan: [10, 20] },
  { days: 28, every: 3, hands: 5, bricks: 50, kinds: 6, flag: 0.35, goal: 560, soil: null },
  { days: 26, every: 2, hands: 4, bricks: 50, kinds: 6, flag: 0.35, goal: 460, soil: 'roofs' },
  { days: 28, every: 2, hands: 5, bricks: 58, kinds: 6, flag: 0.4, goal: 590, soil: null },
  { days: 30, every: 2, hands: 5, bricks: 62, kinds: 6, flag: 0.45, goal: 700, soil: null, sea: 4 },
];
export type Ware = keyof Gear;
export const WARES: Ware[] = ['bricks', 'fame', 'rope'];
export const PRICE: Record<Ware, readonly number[]> = { bricks: [30, 45, 65, 90, 120, 155], fame: [40, 65, 95, 130, 170], rope: [50, 90, 140] };
/** Coins for a place: passed, not passed, passed before. */
export const coins = (n: number, won: boolean, before: boolean): number => (won ? Math.round((60 + 18 * n) * (before ? 0.5 : 1)) : 26 + 8 * n);
const mix32 = (n: number): number => { let q = (n + 0x6d2b79f5) >>> 0; q = Math.imul(q ^ (q >>> 15), 1 | q); q ^= q + Math.imul(q ^ (q >>> 7), 61 | q); return ((q ^ (q >>> 14)) >>> 0) / 4294967296; };
/** Three rules to choose from before every third place of the road back. */
export function offer(seed: number, n: number, have: Rule[]): Rule[] { const list = RULES.filter((r) => !have.includes(r)), out: Rule[] = []; for (let i = 0; i < 3 && list.length; i++) out.push(list.splice(Math.floor(mix32(seed * 31 + n * 97 + i * 7) * list.length), 1)[0]); return out; }
/** The n-th place of a road back. What it asks for is measured: a careful keeper walks it sixteen times, and each place asks for one of the better walks. */
export function backPlace(seed: number, n: number, gear: Gear, rules: Rule[]): Place {
  const q = (i: number): number => mix32(seed * 1009 + n * 53 + i), every = q(1) < 0.5 ? 2 : 3, p: Place = { days: 18 + Math.floor(q(2) * 7), every, hands: 4 + (q(3) < 0.4 ? 1 : 0), bricks: 50 + Math.floor(q(4) * 3) * 6, kinds: 6, flag: 0.2 + Math.floor(q(5) * 4) * 0.08, goal: 0, soil: (['canal', 'fat', 'pit', 'roofs', null] as const)[Math.floor(q(6) * 5)], caravan: q(7) < 0.4 ? [8, 16] : undefined }; const got = Array.from({ length: 16 }, (_, i) => run(p, gear, 500 + i * 37, { miss: 0.06, err: 0.15, way: 'time' }, rules).s.money).sort((a, b) => a - b); p.goal = Math.floor((got[Math.min(12, 1 + n)] * 0.94) / 5) * 5; return p;
}
