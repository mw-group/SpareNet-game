// Ice to Share: the rules, without a picture. Ice is an outline of points; 1 is the room one small penguin needs.

export type P = [number, number];
export type Poly = P[];
export const area = (p: Poly): number => { let s = 0; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; s += a[0] * b[1] - b[0] * a[1]; } return Math.abs(s) / 2; };
export const rimOf = (p: Poly): number => { let s = 0; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; s += Math.hypot(b[0] - a[0], b[1] - a[1]); } return s; };
export function middle(p: Poly): P { let s = 0, x = 0, y = 0; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length], c = a[0] * b[1] - b[0] * a[1]; s += c; x += (a[0] + b[0]) * c; y += (a[1] + b[1]) * c; } return Math.abs(s) < 1e-9 ? [...p[0]] as P : [x / (3 * s), y / (3 * s)]; }
export const scaled = (p: Poly, k: number): Poly => p.map(([x, y]) => [x * k, y * k]);
export const moved = (p: Poly, dx: number, dy: number): Poly => p.map(([x, y]) => [x + dx, y + dy]);
export const inside = (p: Poly, x: number, y: number): boolean => { let r = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const a = p[i], b = p[j]; if (a[1] > y !== b[1] > y && x < ((b[0] - a[0]) * (y - a[1])) / (b[1] - a[1]) + a[0]) r = !r; } return r; };

/** A cut: the line of all points with x·nx + y·ny = c. */
export interface Cut { nx: number; ny: number; c: number }
export const cutThrough = (a: P, b: P): Cut => { const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l; return { nx, ny, c: a[0] * nx + a[1] * ny }; };
/** The part on the side the arrow points to (`side` 1) or on the other (-1). */
export function part(p: Poly, q: Cut, side: 1 | -1): Poly {
  const out: Poly = [], d = (v: P): number => (v[0] * q.nx + v[1] * q.ny - q.c) * side;
  for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length], u = d(a), v = d(b); if (u >= 0) out.push(a); if (u >= 0 !== v >= 0) { const t = u / (u - v); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); } }
  return out;
}
/** The same outline with points at even distances. */
export function even(p: Poly, step: number): Poly {
  const out: Poly = [], n = p.length; let left = 0;
  for (let i = 0; i < n; i++) { const a = p[i], b = p[(i + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]); let at = left; while (at < l) { out.push([a[0] + ((b[0] - a[0]) * at) / l, a[1] + ((b[1] - a[1]) * at) / l]); at += step; } left = at - l; }
  return out.length > 5 ? out : p;
}
/** Melts the rim by d (or lets it grow with d below 0). Corners go first. */
export function melt(p: Poly, d: number): Poly {
  if (area(p) < 0.3) return p;
  const q = even(p, Math.max(0.12, rimOf(p) / 90)), n = q.length; let turn = 0; for (let i = 0; i < n; i++) { const a = q[i], b = q[(i + 1) % n]; turn += a[0] * b[1] - b[0] * a[1]; }
  const s = turn > 0 ? 1 : -1, out: Poly = q.map((b, i) => { const a = q[(i + n - 1) % n], c = q[(i + 1) % n], dx = c[0] - a[0], dy = c[1] - a[1], l = Math.hypot(dx, dy) || 1, mx = (a[0] + c[0]) / 2, my = (a[1] + c[1]) / 2, w = d > 0 ? 0.5 : 0.35; return [b[0] + (mx - b[0]) * w - (dy / l) * d * s, b[1] + (my - b[1]) * w + (dx / l) * d * s]; });
  return out;
}
/** Lets the rim freeze until there is `more` ice. */
export function freeze(p: Poly, more: number): Poly { const want = area(p) + more; let q = p; for (let i = 0; i < 12; i++) { const lack = want - area(q); if (Math.abs(lack) < 0.02) break; q = melt(q, -lack / rimOf(q)); } return q; }
/** Longest and shortest way across. */
export function span(p: Poly): { long: number; wide: number } {
  let wide = 1e9, at = 0; const across = (a: number): number => { let lo = 1e9, hi = -1e9; for (const [x, y] of p) { const v = x * Math.cos(a) + y * Math.sin(a); if (v < lo) lo = v; if (v > hi) hi = v; } return hi - lo; };
  for (let i = 0; i < 36; i++) { const a = (i * Math.PI) / 36, v = across(a); if (v < wide) { wide = v; at = a; } }
  return { long: across(at + Math.PI / 2), wide };
}
/** Corners that are left when small bends are forgotten. */
export function corners(p: Poly): number {
  if (p.length < 3) return 0;
  const n = p.length, tol = 0.13 * Math.sqrt(area(p)); let a = 0, b = 0, far = -1; for (let i = 0; i < n; i++) { const d = Math.hypot(p[i][0] - p[0][0], p[i][1] - p[0][1]); if (d > far) { far = d; a = i; } } far = -1; for (let i = 0; i < n; i++) { const d = Math.hypot(p[i][0] - p[a][0], p[i][1] - p[a][1]); if (d > far) { far = d; b = i; } }
  const run = (i: number, j: number): number => { let top = -1, k = -1; const s = p[i % n], e = p[j % n], l = Math.hypot(e[0] - s[0], e[1] - s[1]) || 1; for (let m = i + 1; m < j; m++) { const q = p[m % n], d = Math.abs((e[0] - s[0]) * (s[1] - q[1]) - (s[0] - q[0]) * (e[1] - s[1])) / l; if (d > top) { top = d; k = m; } } return top > tol ? run(i, k) + run(k, j) : 1; };
  const [i, j] = a < b ? [a, b] : [b, a]; return run(i, j) + run(j, i + n);
}

// ───────── Guests ─────────
export type Kind = 'emperor' | 'rock' | 'blue' | 'choir' | 'seal' | 'walrus' | 'bear';
export const KINDS: Kind[] = ['emperor', 'rock', 'blue', 'choir', 'seal', 'walrus', 'bear'];
export const SIZE: Record<Kind, number> = { emperor: 3, rock: 4, blue: 5, choir: 6, seal: 7, walrus: 8, bear: 9 };
export interface Guest { kind: Kind; bags?: boolean }
export type Tool = 'mat' | 'step' | 'squeeze' | 'steps' | 'mat2' | 'squeeze2';
export const TOOLS: Tool[] = ['mat', 'step', 'squeeze', 'steps', 'mat2', 'squeeze2'];
export const PRICES: Record<Tool, number> = { mat: 60, step: 120, squeeze: 190, steps: 260, mat2: 330, squeeze2: 400 };
export const melting = (own: Tool[]): number => (own.includes('mat2') ? 0.065 : own.includes('mat') ? 0.078 : 0.09);
export const enough = (own: Tool[]): number => (own.includes('squeeze2') ? 0.88 : own.includes('squeeze') ? 0.9 : 0.93);
export const pay = (n: number, ok: boolean): number => { const v = 30 + 5 * n; return ok ? v : Math.floor(v / 2); };
/** How a piece counts for a guest: 1 is exactly what they asked for. Those with bags need it twice as long as wide. */
export function fits(p: Poly, g: Guest): number { const a = area(p) / SIZE[g.kind]; if (!g.bags) return a; const s = span(p); return s.long >= s.wide * 2 ? a : a * 0.9; }
export const JUST = 0.05;

// ───────── Trips ─────────
export interface Trip { guests: Guest[]; slack: number; fog?: boolean; crack?: boolean; warm?: number }
const g = (s: string): Guest[] => s.split(' ').map((v) => ({ kind: KINDS[Number(v[0]) - 3], ...(v[1] === '=' ? { bags: true } : {}) }));
/** The numbers are the sizes, = marks a guest with bags. */
export const TRIPS: Trip[] = [
  { guests: g('4 6 5 4'), slack: 1.75 }, { guests: g('5 3 6 5'), slack: 1.62 },
  { guests: g('4 6 3 5 6'), slack: 1.6 }, { guests: g('6 5 4 6 5'), slack: 1.52 },
  { guests: g('5 4 6 3 6 5'), slack: 1.56, fog: true }, { guests: g('6 5 3 6 4 6'), slack: 1.49, fog: true },
  { guests: g('5 7 4 6 3 7 5'), slack: 1.52 }, { guests: g('7 4 6 5 7 3 6'), slack: 1.45 },
  { guests: g('6 4 7 5 3 7 6 5'), slack: 1.48, crack: true }, { guests: g('7 5 6 4 7 6 3 6'), slack: 1.42, crack: true },
  { guests: g('5 6= 4 7 5= 6 3 7 5'), slack: 1.45 }, { guests: g('6 7= 5 4= 6 7 5 6= 4'), slack: 1.4 },
  { guests: g('4 6 7 5 3 7 6= 5 4 6'), slack: 1.47, warm: 5 }, { guests: g('7 5 6 4 7= 3 6 5 7 4'), slack: 1.45, warm: 5 },
  { guests: g('6 8 4 5 7 3 8 6 5 4 6'), slack: 1.4 }, { guests: g('8 5 7= 4 6 8 3 5 6= 7 4'), slack: 1.39 },
  { guests: g('5 7 4 8 6= 3 9 5 6 4 7 5'), slack: 1.41, crack: true }, { guests: g('6 9 4 7= 5 8 3 6 7 4 5= 6'), slack: 1.38, warm: 6, crack: true },
];
export function rng(seed: number): () => number { let s = seed >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
/** Round ice with a soft uneven rim. */
export function floe(size: number, seed: number): Poly {
  const r = rng(seed), a = [r() * 6.28, r() * 6.28, r() * 6.28], p: Poly = []; for (let i = 0; i < 80; i++) { const t = (i / 80) * Math.PI * 2, k = 1 + 0.05 * Math.sin(2 * t + a[0]) + 0.035 * Math.sin(3 * t + a[1]) + 0.012 * Math.sin(5 * t + a[2]); p.push([Math.cos(t) * k, Math.sin(t) * k]); }
  return scaled(p, Math.sqrt(size / area(p)));
}
/** Shapes for the ice of the day; all are drawn round a middle. */
const SHAPES: P[][] = [
  [[-1.5, 0], [-1, 0.75], [0, 0.85], [0.8, 0.35], [1.5, 0.9], [1.35, 0], [1.5, -0.9], [0.8, -0.35], [0, -0.85], [-1, -0.75]], [[-0.7, 1.4], [0.35, 1.4], [0.4, 0.1], [1.2, -0.25], [1.35, -0.9], [0.4, -1.1], [-0.75, -1.05], [-0.8, 0.2]],
  [[0, 0.75], [0.6, 1.2], [1.3, 0.85], [1.2, 0], [0, -1.35], [-1.2, 0], [-1.3, 0.85], [-0.6, 1.2]], [[-1.5, -0.5], [-0.9, 0.7], [0, 1], [0.9, 0.7], [1.5, -0.5], [0.7, -0.75], [0, -0.35], [-0.7, -0.75]],
  [[-1.7, 0.45], [1.7, 0.75], [1.7, -0.45], [-1.7, -0.7]], [[0, 1.5], [1.35, -0.9], [-1.35, -0.9]], [[-1.1, 1], [1.1, 1], [0.55, 0], [1.1, -1], [-1.1, -1], [-0.55, 0]], [[-0.4, 1.4], [0.4, 1.4], [0.55, 0.5], [1.3, 0.2], [1.2, -0.9], [0, -1.3], [-1.2, -0.9], [-1.3, 0.2], [-0.55, 0.5]],
];
export function shapeOf(k: number, size: number): Poly { let p: Poly = even(SHAPES[k % SHAPES.length].map((v) => [...v] as P), 0.12); for (let i = 0; i < 4; i++) p = melt(p, 0); const m = middle(p); p = moved(p, -m[0], -m[1]); return scaled(p, Math.sqrt(size / area(p))); }
export const wanted = (l: Guest[]): number => l.reduce((s, v) => s + SIZE[v.kind], 0);
export const tripIce = (n: number): Poly => floe(wanted(TRIPS[n].guests) * TRIPS[n].slack, n * 77 + 5);
export function dayTrip(day: string): { ice: Poly; guests: Guest[] } { const h = [...day].reduce((v, c) => (v * 31 + c.charCodeAt(0)) >>> 0, 7), r = rng(h), guests: Guest[] = []; let last = -1; for (let i = 0; i < 8; i++) { let k = Math.floor(r() * 6); if (k === last) k = (k + 1) % 6; last = k; guests.push({ kind: KINDS[k] }); } return { ice: shapeOf(h % SHAPES.length, wanted(guests) * 1.5), guests }; }
/** The crack in old ice: a line across, a little beside the middle. */
export function crackOf(p: Poly, seed: number): Cut { const r = rng(seed + 9), a = r() * Math.PI, m = middle(p); const nx = Math.cos(a), ny = Math.sin(a); return { nx, ny, c: m[0] * nx + m[1] * ny + (r() - 0.5) * Math.sqrt(area(p)) * 0.5 }; }
/** A line that runs almost along the crack slips into it. */
export function along(q: Cut, crack: Cut | null, ice: Poly): Cut { if (!crack || Math.min(area(part(ice, crack, 1)), area(part(ice, crack, -1))) < 0.5) return q; const d = q.nx * crack.nx + q.ny * crack.ny, s = d < 0 ? -1 : 1; return Math.abs(d) > 0.975 && Math.abs(q.c * s - crack.c) < 0.7 ? { ...crack } : q; }
/** The cut at angle a that leaves `size` on the far side. */
export function cutFor(p: Poly, a: number, size: number): Cut { const nx = Math.cos(a), ny = Math.sin(a); let lo = 1e9, hi = -1e9; for (const [x, y] of p) { const v = x * nx + y * ny; lo = Math.min(lo, v); hi = Math.max(hi, v); } for (let i = 0; i < 26; i++) { const c = (lo + hi) / 2; if (area(part(p, { nx, ny, c }, 1)) > size) lo = c; else hi = c; } return { nx, ny, c: (lo + hi) / 2 }; }

// ───────── The album of cuts ─────────
export type Look = 'first' | 'just' | 'hair' | 'dot' | 'all' | 'triangle' | 'square' | 'round' | 'long' | 'needle' | 'half' | 'bigger' | 'crumb' | 'home' | 'crash' | 'again' | 'gift' | 'crack' | 'bags' | 'warm' | 'bear' | 'walrus' | 'three' | 'five';
export const LOOKS: Look[] = ['first', 'just', 'hair', 'dot', 'triangle', 'square', 'round', 'long', 'needle', 'half', 'bigger', 'gift', 'crash', 'again', 'three', 'five', 'all', 'crumb', 'home', 'crack', 'bags', 'warm', 'walrus', 'bear'];
export interface Done { give: Poly; keep: Poly; guest: Guest; ratio: number; ok: boolean; bigger: boolean; crack: boolean; warm: boolean; run: number; again: boolean }
export function looks(d: Done): Look[] {
  const out: Look[] = ['first'], off = Math.abs(d.ratio - 1), just = d.ok && off <= JUST, s = span(d.give), A = area(d.give), n = corners(d.give), round = (4 * Math.PI * A) / rimOf(d.give) ** 2, add = (on: boolean, l: Look): void => { if (on) out.push(l); };
  if (!d.ok) return ['crash'];
  add(just, 'just'); add(off < 0.01, 'hair'); add(off < 0.003, 'dot'); add(n === 3, 'triangle'); add(n === 4 && s.long < s.wide * 1.3, 'square'); add(round > 0.88, 'round'); add(s.long > s.wide * 3, 'long'); add(s.long > s.wide * 5, 'needle'); add(Math.abs(A - area(d.keep)) < A * 0.02, 'half'); add(d.bigger, 'bigger'); add(d.ratio > 1.6, 'gift'); add(just && d.again, 'again'); add(d.run >= 3, 'three'); add(d.run >= 5, 'five'); add(d.crack, 'crack'); add(just && !!d.guest.bags, 'bags'); add(just && d.warm, 'warm'); add(just && d.guest.kind === 'walrus', 'walrus'); add(just && d.guest.kind === 'bear', 'bear');
  return out;
}
