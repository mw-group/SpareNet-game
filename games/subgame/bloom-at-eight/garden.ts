// The rules of Open at Eight, without pictures: flowers that open some time after the water, one gardener, one can, a well,
// and the second at which the gate opens. Distances are in plots: `c` 0 to 5 across, `r` 1 to 8 away from the well.

export interface Kind { id: string; wait: number; open: number; from: number }
/** In the order in which they come; the codes of the gardens count from 1, the tenth is 0. */
export const KINDS: Kind[] = [
  { id: 'moon', wait: 20, open: 30, from: 1 }, { id: 'jasmine', wait: 35, open: 26, from: 2 }, { id: 'lily', wait: 50, open: 24, from: 4 }, { id: 'tobacco', wait: 65, open: 22, from: 6 }, { id: 'pink', wait: 28, open: 18, from: 9 },
  { id: 'primrose', wait: 80, open: 20, from: 11 }, { id: 'larkspur', wait: 45, open: 14, from: 13 }, { id: 'cereus', wait: 95, open: 18, from: 15 }, { id: 'bell', wait: 12, open: 12, from: 17 }, { id: 'nymph', wait: 72, open: 12, from: 19 },
];
export interface Spot { k: number; c: number; r: number }
export interface Night { spots: Spot[]; long: number; need: number; guest: number; must: number[]; free: number; stream: boolean }

const PLANS = [
  '1a1 1c2 1e1', '1a2 2e1 1b1 2d1', '1a1 2e2 1c1 2f2 1d2', '1b2 2c1 3a1 1c3 2d3 3d2', '1f1 2a2 3a1 1d2 2d1 3f3 1b1', '1a1 2c1 3b2 4b1 1c3 2d1 3e2', '1c1 2c2 3a3 4e1 1f2 2f1 3a4 4c4', '1e1 2e2 3e3 4f1 1d1 2c2 3d2 4a2 1f2',
  '1e2 2c3 3d2 4b3 5d3 1b4 2a2 3e1 4c4', '1c2 2f2 3d2 4c3 5b4 1d3 2a3 3a1 4f1 5b1', '1d2 2f3 3c3 4b1 5b2 6d3 1b3 2c4 3e2 4e1 5e3', '1d3 2b2 3f2 4b1 5d2 6a1 1a4 2d1 3e4 4e2 5b3', '1a1 2b2 3d1 4f3 5d2 6e3 7c1 1b3 2b5 3f2 4a4 5f1', '1e3 2a2 3c1 4f2 5c2 6d3 7d1 1a5 2d4 3a4 4c4 5b3 6b5',
  '1a4 2a3 3e3 4d2 5f4 6b3 7b4 8c1 1a1 2a5 3e5 4c5 5b1 6f2', '1e2 2c4 3b1 4e3 5c1 6c3 7c2 8a5 1b5 2e4 3a2 4b4 5f3 6e5 7d5', '1e1 2d2 3b2 4c1 5e3 6b1 7f2 8a3 9d5 1f1 2c2 3c3 4f5 5a2 6a5 7e6', '1b2 2d4 3c2 4b1 5d1 6e3 7a2 8f5 9a3 1c3 2b4 3d3 4a5 5f1 6a6 7c1 8a4',
  '1e3 2c2 3f3 4c3 5d1 6c4 7f1 8e1 9d4 0a3 1d5 2a5 3f4 4f2 5c1 6f5 7b3 8d6', '1d1 2e3 3e2 4b1 5a4 6a2 7b5 8e5 9d5 0f2 1f5 2c5 3a1 4f3 5c2 6a7 7d2 8b2',
];
const LONG = [55, 70, 75, 85, 90, 90, 95, 95, 105, 105, 110, 105, 115, 115, 120, 120, 125, 125, 130, 125];
const NEED = [2, 3, 4, 5, 6, 6, 7, 8, 8, 9, 10, 10, 11, 12, 12, 13, 14, 15, 15, 16];
export const read = (plan: string): Spot[] => plan.trim().split(/\s+/).map((t) => ({ k: (Number(t[0]) + 9) % 10, c: t.charCodeAt(1) - 97, r: Number(t[2]) }));
/** The two who meet for the first time want to see one corner first. */
const MUST: Record<number, (s: Spot) => boolean> = { 12: (s) => s.r >= 3 && s.c >= 4, 13: (s) => s.r >= 4 && s.c <= 2 };
export const NIGHTS: Night[] = PLANS.map((p, n) => { const spots = read(p); return { spots, long: LONG[n], need: NEED[n], guest: n >> 1, must: MUST[n] ? spots.flatMap((s, i) => (MUST[n](s) ? [i] : [])) : [], free: n === 8 || n === 9 ? 2 : 0, stream: n === 6 || n === 7 }; });

// ───────── What can be bought ─────────
export type Tool = 'can4' | 'sandals' | 'can5' | 'spout' | 'can7' | 'soft' | 'watch';
export const TOOLS: Tool[] = ['can4', 'sandals', 'can5', 'spout', 'can7', 'soft', 'watch'];
export const PRICE: Record<Tool, number> = { can4: 60, sandals: 120, can5: 180, spout: 240, can7: 300, soft: 360, watch: 420 };
export const volume = (own: Tool[]): number => (own.includes('can7') ? 7 : own.includes('can5') ? 5 : own.includes('can4') ? 4 : 3);
export const speed = (own: Tool[]): number => (own.includes('soft') ? 2.3 : own.includes('sandals') ? 1.9 : 1.6);
export const pour = (own: Tool[]): number => (own.includes('spout') ? 1.5 : 2);
/** Filling the can at the well. */
export const FILL = 1.4;
export const pay = (n: number, won: boolean): number => { const v = 30 + 5 * (n + 1); return won ? v : Math.round(v / 2); };

// ───────── Ways ─────────
export interface P { c: number; r: number }
export const WELL: P = { c: 2.5, r: 0 };
/** The stream runs between c and d; the bridge lies at this distance from the well. */
export const BRIDGE = 2.5;
const flat = (a: P, b: P): number => Math.hypot(a.c - b.c, a.r - b.r);
/** Corners of the way from a to b. At the well one can walk round the end of the stream. */
export function way(a: P, b: P, stream: boolean): P[] {
  if (!stream || (a.c < 2.5) === (b.c < 2.5) || a.r < 0.4 || b.r < 0.4) return [b];
  const bridge: P = { c: 2.5, r: BRIDGE }, end: P = { c: 2.5, r: 0.2 };
  return flat(a, bridge) + flat(bridge, b) <= flat(a, end) + flat(end, b) ? [bridge, b] : [end, b];
}
export const far = (a: P, b: P, stream: boolean): number => { let s = 0, p = a; for (const q of way(a, b, stream)) { s += flat(p, q); p = q; } return s; };

/** What becomes of a flower whose water ended with `left` seconds to go: 0 just right, above 0 so many seconds early, below 0 late. */
export function off(kind: Kind, left: number): number { return left > kind.wait + kind.open ? left - kind.wait - kind.open : left < kind.wait ? left - kind.wait : 0; }

// ───────── A gardener who never misreads the time, for checks and for one's own gardens ─────────
export interface Plan { got: number; order: number[] }
export function best(spots: Spot[], long: number, own: Tool[], stream = false, wide = 60): Plan {
  const v = speed(own), p = pour(own), full = volume(own), n = spots.length;
  interface S { t: number; at: P; can: number; done: Uint8Array; got: number; order: number[]; cost: number }
  let line: S[] = [{ t: 0, at: WELL, can: full, done: new Uint8Array(n), got: 0, order: [], cost: 0 }], top = line[0];
  for (let step = 0; step < n; step++) {
    const next: S[] = [];
    for (const s of line) for (let i = 0; i < n; i++) {
      if (s.done[i]) continue; const k = KINDS[spots[i].k];
      for (const fill of s.can === full ? [false] : s.can === 0 ? [true] : [false, true]) {
        const go = fill ? far(s.at, WELL, stream) / v + FILL + far(WELL, spots[i], stream) / v : far(s.at, spots[i], stream) / v;
        const end = Math.max(s.t + go + p, long - k.wait - k.open + 0.6); if (end > long - k.wait - 0.3) continue;
        const done = s.done.slice(); done[i] = 1; let late = 0; for (let j = 0; j < n; j++) if (!done[j]) { const last = long - KINDS[spots[j].k].wait - 0.3; if (end + p > last) late++; }
        next.push({ t: end, at: spots[i], can: (fill ? full : s.can) - 1, done, got: s.got + 1, order: [...s.order, i], cost: late * 40 + end * 0.25 + go });
      }
    }
    if (!next.length) break;
    next.sort((a, b) => a.cost - b.cost); const seen = new Set<string>(); line = [];
    for (const s of next) { const key = s.done.join('') + s.order[s.order.length - 1]; if (seen.has(key)) continue; seen.add(key); line.push(s); if (line.length >= wide) break; }
    for (const s of line) if (s.got > top.got) top = s;
  }
  return { got: top.got, order: top.order };
}
/** One's own garden may be given away when at least nine in ten can open. */
export const fair = (spots: Spot[], long: number): boolean => best(spots, long, TOOLS).got >= Math.ceil(spots.length * 0.9);
export const code = (spots: Spot[], long: number): string => `${long}-${spots.map((s) => `${(s.k + 1) % 10}${String.fromCharCode(97 + s.c)}${s.r}`).join('')}`;
export function decode(text: string): { spots: Spot[]; long: number } | null {
  const m = text.trim().toLowerCase().match(/^(\d{2,3})-((?:\d[a-f][1-8]){1,24})$/); if (!m) return null;
  const spots = read(m[2].match(/.{3}/g)!.join(' ')), long = Number(m[1]); if (long < 40 || long > 150 || new Set(spots.map((s) => s.c + ',' + s.r)).size !== spots.length) return null; return { spots, long };
}
