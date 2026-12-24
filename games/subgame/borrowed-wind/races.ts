// Sixteen races in four regions, what the ground is made of in each, and how their skies are drawn from a number.
import type { Ground, Sky, Zone } from './wind';

export interface Race { region: 0 | 1 | 2 | 3; layers: number; zones: number; kind: 'plain' | 'fog' | 'lift' | 'lift2' | 'mix' | 'cup' | 'morning' | 'noon' | 'ridge' | 'noon2' | 'day' | 'dusk' | 'cape' | 'long'; pay: number; /** Parts somebody has by then, for reckoning the time to beat. */ parts: number }
export const RACES: Race[] = [
  { region: 0, layers: 2, zones: 5, kind: 'plain', pay: 80, parts: 0 }, { region: 0, layers: 3, zones: 5, kind: 'plain', pay: 95, parts: 0 }, { region: 0, layers: 3, zones: 6, kind: 'fog', pay: 110, parts: 1 }, { region: 0, layers: 5, zones: 6, kind: 'plain', pay: 130, parts: 2 },
  { region: 1, layers: 5, zones: 6, kind: 'lift', pay: 150, parts: 3 }, { region: 1, layers: 5, zones: 6, kind: 'lift2', pay: 160, parts: 3 }, { region: 1, layers: 5, zones: 6, kind: 'mix', pay: 175, parts: 4 }, { region: 1, layers: 5, zones: 8, kind: 'cup', pay: 220, parts: 5 },
  { region: 2, layers: 5, zones: 6, kind: 'morning', pay: 200, parts: 5 }, { region: 2, layers: 5, zones: 6, kind: 'noon', pay: 215, parts: 6 }, { region: 2, layers: 5, zones: 6, kind: 'ridge', pay: 230, parts: 7 }, { region: 2, layers: 5, zones: 8, kind: 'noon2', pay: 280, parts: 8 },
  { region: 3, layers: 5, zones: 6, kind: 'day', pay: 260, parts: 9 }, { region: 3, layers: 5, zones: 6, kind: 'dusk', pay: 290, parts: 10 }, { region: 3, layers: 5, zones: 7, kind: 'cape', pay: 320, parts: 10 }, { region: 3, layers: 5, zones: 12, kind: 'long', pay: 420, parts: 11 },
];
const LAND: Ground[][] = [['meadow', 'village', 'lake'], ['field', 'village', 'soil'], ['valley', 'pines', 'village'], ['beach', 'sea', 'village']];
export function dice(seed: number): () => number { let a = (seed * 2654435761) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const half = (v: number): number => Math.round(v * 2) / 2;
/** One fast layer, one fair one, the rest slow; the fast one never stays where it was. */
export function draw(r: Race, seed: number): Sky {
  const d = dice(seed), n = r.layers, zones: Zone[] = [], bells: number[] = []; let fast = -9, was: Ground | null = null; const place = (z: number): number => Math.floor((z * 4) / r.zones);
  for (let z = 0; z < r.zones; z++) {
    const part = r.kind === 'long' ? place(z) : r.region, gap = n >= 5 && !(part === 2 && r.kind !== 'ridge' && r.kind !== 'long') ? 2 : 1; let f = 0, m = 0; do { f = Math.floor(d() * n); } while (Math.abs(f - fast) < gap || (z === 0 && f === 0) || (part === 2 && r.kind !== 'ridge' && f < 2 && r.kind !== 'long') || (part === 3 && r.kind !== 'cape' && f === n - 1)); do { m = Math.floor(d() * n); } while (m === f || (n > 3 && Math.abs(m - f) < 1)); fast = f;
    const wind = Array.from({ length: n }, (_, l) => half(l === f ? 15 + d() * 5 : l === m ? 9 + d() * 3.5 : 2.5 + d() * 3.5)); let lift = 0, len = 200, ground: Ground; const land = LAND[part]; do { ground = land[Math.floor(d() * 3)]; } while (ground === was);
    if (r.kind === 'lift' || r.kind === 'lift2' || (r.kind === 'long' && part === 1)) { if (z % 2 === 1) { lift = r.kind === 'lift2' ? 0.16 : 0.12; ground = 'soil'; } else if (ground === 'soil') ground = 'field'; } else if (r.kind === 'mix' || r.kind === 'cup') { if (z % 3 === 1) { lift = 0.12; ground = 'soil'; } else if (z % 3 === 2) { lift = -0.1; ground = 'pond'; } else ground = z % 2 ? 'village' : 'field'; }
    if (part === 2) { if (r.kind === 'morning' || r.kind === 'noon' || r.kind === 'noon2') { wind[0] = half(4 + d() * 4); wind[1] = half(6 + d() * 5); if (r.kind === 'morning' && z % 3 === 2) { wind[0] = 3; wind[1] = 4; } } if (r.kind === 'ridge') { if (z === 2) ground = 'ridge'; else if (z === 3 || z === 4) { ground = 'lee'; wind[0] = 0.5; wind[1] = 1.5; if (f < 2) { wind[3] = half(14 + d() * 4); fast = 3; } } } }
    if (part === 3) { if (r.kind !== 'cape') { if (wind[0] < 6) wind[0] = half(6 + d() * 5); wind[n - 1] = -half(3 + d() * 4); } else if (z % 2 === 1) { len = 150; ground = 'cape'; wind[f] = 25; } }
    was = ground; zones.push({ len, wind, lift, ground });
  }
  const all = zones.reduce((s, z) => s + z.len, 0), stations: number[] = r.kind === 'cup' || r.kind === 'noon2' ? [all / 2] : r.kind === 'long' ? [600, 1200, 1800] : []; if (r.kind === 'noon') bells.push(48, 78); if (r.kind === 'noon2') bells.push(42, 92); if (r.kind === 'dusk') bells.push(50); return { zones, layers: n, bells, flip: r.kind === 'noon' || r.kind === 'noon2' ? 'low' : r.kind === 'dusk' ? 'swap' : 'none', stations };
}
