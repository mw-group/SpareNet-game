// The shop without a screen: a rail of coats, two neighbours sewn into one, customers who want exactly this one.
import { RAILS } from './rails';

/** Cut 0 long coat, 1 short coat, 2 cape, 3 jacket; colour 0 red, 1 blue, 2 yellow, 3 green; trims as bits 1 collar, 2 belt, 4 pockets, 8 buttons. -1 none (plain lining), cut -2 scissors. */
export interface Coat { id: number; s: number; c: number; t: number }
export interface Guest { s: number; c: number; t: number; rush: boolean }
export interface Rail { coats: Coat[]; guests: Guest[]; way: [number, number][] }
export const SCISSORS = -2;

/** The left one gives the cut, the right one the colour, both keep their trims. null: these two do not go together. */
export function sew(a: Coat, b: Coat, id: number): Coat | null {
  if (a.s === SCISSORS) return null; if (b.s === SCISSORS) return { ...a, id, t: 0 };
  return { id, s: a.s >= 0 ? a.s : b.s, c: b.c >= 0 ? b.c : a.c, t: a.t | b.t };
}
export const fits = (a: Coat, g: Guest): boolean => a.s === g.s && (g.c < 0 || a.c === g.c) && a.t === g.t;
/** What is wrong, for the customer to say. */
export const wrong = (a: Coat, g: Guest): 'cut' | 'color' | 'less' | 'more' => (a.s !== g.s ? 'cut' : g.c >= 0 && a.c !== g.c ? 'color' : a.t & ~g.t ? 'more' : 'less');

export interface Gear { hook: number; bench: number; book: number }
export const NO_GEAR: Gear = { hook: 0, bench: 0, book: 0 };
/** `from`: after how many days it can be had. */
export const SHOP: { id: keyof Gear; prices: number[]; from: number }[] = [{ id: 'hook', prices: [30, 80], from: 1 }, { id: 'bench', prices: [60, 140], from: 2 }, { id: 'book', prices: [40, 100], from: 3 }];
/** Points for a pass, and for everything served and every rail empty. */
export const DAYS: { pass: number; full: number }[] = [[125, 165], [134, 195], [130, 195], [177, 225], [195, 225], [196, 225], [205, 255], [235, 255], [225, 285], [217, 285]].map(([pass, full]) => ({ pass, full }));
export const dayPay = (day: number, score: number, won: boolean): number => Math.floor(score / 10) + (won ? 14 + 5 * day : 0);
export const LEFT_OVER = [15, 6, 4, 2];

export interface Shop { coats: Coat[]; line: { g: Guest; n: number }[]; seats: number; served: number[]; gone: number[]; hooks: number; score: number; back: Coat[][]; backHooks: number[]; ids: number; made: Coat[] }
export function open(rail: Rail, gear: Gear): Shop { return { coats: rail.coats.map((c) => ({ ...c })), line: rail.guests.map((g, n) => ({ g, n })), seats: 2 + gear.bench, served: [], gone: [], hooks: gear.hook, score: 0, back: [], backHooks: [], ids: 1000, made: [] }; }
const keepBack = (y: Shop): void => { y.back.push(y.coats.map((c) => ({ ...c }))); y.backHooks.push(y.hooks); };
/** Sews the coats at i and i + 1. */
export function join(y: Shop, i: number): Coat | null { const a = y.coats[i], b = y.coats[i + 1]; if (!a || !b) return null; const c = sew(a, b, y.ids); if (!c) return null; keepBack(y); y.ids++; y.coats.splice(i, 2, c); return c; }
/** Takes one coat off and hangs it elsewhere; needs a spare hook. */
export function rehang(y: Shop, from: number, to: number): boolean { if (!y.hooks || from === to || !y.coats[from]) return false; keepBack(y); y.hooks--; const [c] = y.coats.splice(from, 1); y.coats.splice(to, 0, c); return true; }
export function undo(y: Shop): boolean { const c = y.back.pop(); if (!c) return false; y.coats = c; y.hooks = y.backHooks.pop() ?? y.hooks; return true; }
export const seated = (y: Shop): { g: Guest; n: number }[] => y.line.slice(0, y.seats);
/** Hands the coat at i to the customer in seat k. Returns who left in a hurry, or null if the coat is not the right one. */
export function serve(y: Shop, i: number, k: number): number[] | null {
  const who = y.line[k], coat = y.coats[i]; if (!who || !coat || k >= y.seats || !fits(coat, who.g)) return null; const left = y.line.slice(0, k).filter((q) => q.g.rush).map((q) => q.n);
  y.coats.splice(i, 1); y.made.push(coat); y.served.push(who.n); y.gone.push(...left); y.line = y.line.filter((q) => q.n !== who.n && !left.includes(q.n)); y.score += 10; y.back = []; y.backHooks = []; if (!y.line.length) y.score += LEFT_OVER[y.coats.length] ?? 0; return left;
}
/** "Sorry": the customer goes, ten points are lost. */
export function sorry(y: Shop, k: number): void { const who = y.line[k]; if (!who) return; y.line.splice(k, 1); y.gone.push(who.n); y.back = []; y.backHooks = []; if (!y.line.length) y.score += LEFT_OVER[y.coats.length] ?? 0; }

// ───────── The thirty rails of the ten days ─────────

/** A coat is written as cut, colour, trims, e.g. 013 is a long blue coat with collar and belt; -15 is plain with belt; X is a pair of scissors. */
export function read(day: number, n: number): Rail {
  const [coats, guests, way] = RAILS[day][n].split('/'), num = (c: string): number => (c === '-' ? -1 : parseInt(c, 16));
  return { coats: coats.split(' ').map((w, id) => (w === 'X' ? { id, s: SCISSORS, c: -1, t: 0 } : { id, s: num(w[0]), c: num(w[1]), t: num(w[2]) })), guests: guests.split(' ').map((w) => ({ s: num(w[0]), c: num(w[1]), t: num(w[2]), rush: w.endsWith('!') })), way: way.split(' ').map((w) => { const [p, l] = w.split('.').map(Number); return [p, l]; }) };
}
/** Which coats are meant for the last customer, for the apprentice's pin. */
export function forTheLast(rail: Rail): number[] { let q = rail.coats.map((c) => c.id); for (const [p, l] of rail.way.slice(0, -1)) q = [...q.slice(0, p), ...q.slice(p + l)]; return q; }

// ───────── Somebody else's rail: made backwards, so that it can always be emptied ─────────

export function make(size: number, random: () => number, wish?: { s: number; c: number; t: number }): Rail {
  const int = (n: number): number => Math.floor(random() * n), guests: Guest[] = [], way: [number, number][] = []; let coats: Coat[] = [], id = 0; const folk = Math.max(3, Math.min(9, Math.round(size / 2.7)));
  // From the last customer to the first: take the wanted coat apart and hang the pieces somewhere into the rail.
  const parts = Array.from({ length: folk }, () => 1); for (let k = folk; k < size; ) { const i = int(folk); if (parts[i] < 5) { parts[i]++; k++; } else if (parts.every((p) => p > 4)) break; }
  for (let g = folk - 1; g >= 0; g--) {
    const three = (): number => { let t = 0; for (let k = int(4); k > 0; k--) t |= 1 << int(4); return t; }, w = g === 0 && wish ? wish : { s: int(4), c: int(4), t: three() }, n = parts[g], cut = Array.from({ length: n }, () => ({ s: int(4), c: int(4), t: 0 })); cut[0].s = w.s; cut[n - 1].c = w.c;
    for (let b = 0; b < 4; b++) if (w.t & (1 << b)) { cut[int(n)].t |= 1 << b; if (n > 2 && random() < 0.25) cut[int(n)].t |= 1 << b; } for (let k = 1; k < n - 1; k++) if (random() < 0.22) { cut[k].s = -1; cut[k].c = -1; }
    const at = int(coats.length + 1); coats = [...coats.slice(0, at), ...cut.map((q) => ({ ...q, id: id++ })), ...coats.slice(at)]; guests.unshift({ ...w, c: g > 0 && random() < 0.15 ? -1 : w.c, rush: g > 0 && g < folk - 1 && random() < 0.12 }); way.unshift([at, n]);
  }
  return { coats: coats.map((c, i) => ({ ...c, id: i })), guests, way };
}
/** All 240 coats of the sample book: every cut and colour with at most three kinds of trim. */
export const TRIMS = Array.from({ length: 15 }, (_, t) => t).sort((a, b) => bits(a) - bits(b) || a - b);
export function bits(t: number): number { let n = 0; for (; t; t >>= 1) n += t & 1; return n; }
export const code = (q: { s: number; c: number; t: number }): string => `${q.s}${q.c}${q.t.toString(16)}`;
