// Forty-Eight Drawers: the days, the customers and the money, without a picture.
import { GOODS, WHO, type Who } from './goods';

export const COLS = 8, ROWS = 6, CELLS = COLS * ROWS;
/** How many different things the shop has on day n (counted from 0). */
export const STOCK = [8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 39, 42, 45, 48, 48];
export const VISITS = [6, 6, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13, 14, 14, 15, 15, 16];
export const GOALS = [60, 62, 74, 84, 86, 98, 98, 110, 114, 126, 150, 160, 162, 176, 180, 198, 198, 212, 204, 228];
export const DAYS = 20;
/** name, use, look, whose: the day each way of asking begins. */
export const KIND_FROM = [0, 2, 6, 12];
export type Tool = 'label' | 'wax' | 'label2' | 'tea' | 'label3' | 'bell';
export const TOOLS: Tool[] = ['label', 'wax', 'label2', 'tea', 'label3', 'bell'];
export const PRICES: Record<Tool, number> = { label: 50, wax: 110, label2: 170, tea: 240, label3: 300, bell: 360 };
export const labels = (own: Tool[]): number => (own.includes('label') ? 3 : 0) + (own.includes('label2') ? 3 : 0) + (own.includes('label3') ? 4 : 0);
export const wait = (own: Tool[]): number => (own.includes('tea') ? 17 : 14);
/** Seconds of patience that a wrong drawer costs. */
export const slip = (own: Tool[]): number => (own.includes('wax') ? 1.25 : 1.5);
export const coins = (tries: number, own: Tool[]): number => (tries <= 1 ? 15 : tries === 2 ? 12 : 6) + (own.includes('bell') ? 2 : 0);
export const wage = (n: number, ok: boolean): number => { const v = 25 + 5 * n; return ok ? v : Math.floor(v / 2); };

/** One customer. `back` brings a borrowed thing home; two things in `want` are fetched in any order. */
export interface Visit { who: Who; want: number[]; kind: number[]; back?: boolean }
export function rng(seed: number): () => number { let s = seed >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const books: { days: Visit[][]; last: number[] }[] = [];
/** The customers of a day; the same for everybody. After moving house (`m` times) others come, and they ask in every way from the first day. */
export function visits(day: number, m = 0): Visit[] { const b = (books[m] ??= { days: [], last: GOODS.map(() => -1) }); while (b.days.length <= day) b.days.push(plan(b.days.length, m, b.last)); return b.days[day]; }
function plan(d: number, m: number, last: number[]): Visit[] {
  const r = rng(d * 131 + 17 + m * 977), have = STOCK[d], before = d ? STOCK[d - 1] : 0, n = VISITS[d], out: Visit[] = [], used = new Set<number>(), fresh: number[] = [], old: number[] = [];
  for (let i = 0; i < have; i++) (i >= (d > 1 ? STOCK[d - 2] : before) ? fresh : old).push(i);
  const take = (l: number[], oldest: boolean): number => { const free = l.filter((v) => !used.has(v)); if (!free.length) return -1; if (oldest) free.sort((a, b) => last[a] - last[b] || a - b); const v = free[Math.floor(r() * (oldest ? Math.min(3, free.length) : free.length))]; used.add(v); return v; };
  const newest = m ? -1 : KIND_FROM.lastIndexOf(d), kinds = m ? 4 : KIND_FROM.filter((v) => v <= d).length; let first = newest > 0 ? 2 : 0;
  const how = (i: number): number => { if (first && i > 0 && r() < first / Math.max(1, n - i - 1)) { first--; return newest; } const top = newest > 0 ? kinds - 1 : kinds, w = [Math.max(0.16, 0.62 - d * 0.03), 0.3, 0.24, 0.28].slice(0, top); let x = r() * w.reduce((a, b) => a + b, 0); for (let k = 0; k < top; k++) if ((x -= w[k]) < 0) return k; return top - 1; };
  const pairs = d >= 10 ? (d >= 16 ? 3 : 2) : 0, homes = d >= 14 ? (d >= 18 ? 2 : 1) : 0;
  for (let i = 0; i < n; i++) {
    const late = i === n - 1; let v = late || !old.length ? -1 : r() < (i < n * 0.4 ? 0.65 : 0.22) ? take(fresh, false) : -1; if (v < 0) v = take(old, true); if (v < 0) v = take(fresh, false);
    const k = late && d >= 2 ? Math.max(1, how(i)) : how(i), own = GOODS[v].who, who = k === 3 ? WHO[(WHO.indexOf(own) + 1 + Math.floor(r() * 9)) % 10] : own; out.push({ who, want: [v], kind: [k] });
  }
  for (let p = 0, i = 2; p < pairs && i < n - 1; p++, i += 4) { const a = out[i], mate = old.concat(fresh).filter((v) => !used.has(v) && GOODS[v].who === a.who), v = mate.length ? mate[Math.floor(r() * mate.length)] : take(old, true); if (v < 0) break; used.add(v); const k = how(i); a.want.push(v); a.kind.push(k === 3 ? 1 : k); }
  for (let p = 0; p < homes; p++) { const i = 4 + p * 6, v = take(old, true); if (v < 0 || i >= out.length) break; out[i] = { who: GOODS[v].who, want: [v], kind: [0], back: true }; }
  // Nobody comes in twice in a row if it can be helped.
  for (let i = 1; i < n - 1; i++) if (out[i].who === out[i - 1].who) for (let j = i + 1; j < n - 1; j++) if (out[j].who !== out[i - 1].who && out[j].who !== out[i + 1]?.who) { [out[i], out[j]] = [out[j], out[i]]; break; }
  for (const v of out) for (const w of v.want) last[w] = d;
  return out;
}
/** Seconds a customer waits: a little longer for two things. */
export const patience = (v: Visit, own: Tool[]): number => wait(own) + (v.want.length > 1 ? 7 : 0);
