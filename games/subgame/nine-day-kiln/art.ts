// Every picture of the game: one name, one function. A file listed in IMAGES under the same name takes its place.
// Manner: a small world kneaded from clay on a late afternoon, thumb marks and all; only the glazes shine.
// Colours: plum evening, apricot light, terracotta, teal hill, cream slip, fire. Here y runs DOWN (see brush.ts).

import { both, box, circle, curve, cut, grow, join, line, mix, move, noise, oval, Pic, poly, rgb, ringed, soft, type RGB, type Shape as Form } from './brush';

/** Pictures from files, once they exist: name → file. */
export const IMAGES: Record<string, string> = {};
export interface Art { w: number; h: number; k?: number; draw: (s: Pic) => void }

export const C = { ink: '#3a1f33', plum: '#573552', rose: '#b9607a', apricot: '#f4a97a', terra: '#bd5b3c', brick: '#cf7a52', cream: '#f7e6cb', slip: '#ead0ab', teal: '#2f6464', leaf: '#5f9a78', fire: '#ffb03c', wood: '#94603c', night: '#2b1a2e' };

export const STYLE = {
  ink: C.ink, dim: '#2b1a2ecc', ring: '#fff3d6', digits: false, least: 24, broad: 1.188,
  buttons: {
    main: { ink: '#fff6e2', font: 'sign', lift: 4, outline: '#8a3520' },
    quiet: { ink: C.ink, font: 'sign', lift: 4 },
    on: { ink: C.ink, font: 'sign', lift: 4 },
    round: { ink: C.ink, font: 'sign' }, slip: { ink: C.ink, font: 'sign' },
  } as Record<string, { ink: string; font?: string; outline?: string; lift?: number }>,
};

const tone = (a: string, b: string, f: (x: number, y: number) => number) => (x: number, y: number): RGB => { const p = rgb(a), q = rgb(b), t = Math.max(0, Math.min(1, f(x, y))); return [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t]; };
const step = (a: number, b: number, v: number): number => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const hash = (i: number, j = 0): number => { const v = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return v - Math.floor(v); };
const blob = (pts: [number, number][], r = 0): Form => poly(curve(pts, 6), r);
const glow = (s: Pic, x: number, y: number, r: number, c: string, a: number): Pic => { const q = rgb(c); return s.fill(circle(x, y, r), (u, v) => [q[0], q[1], q[2], a * (1 - step(0, 1, Math.hypot(u - x, v - y) / r))]); };
const thumbs = (s: Pic, f: Form, list: [number, number, number][], c = C.ink): void => { for (const [x, y, r] of list) s.fill(oval(x, y, r, r * 0.8), (u, v) => { const d = Math.hypot((u - x) / r, (v - y) / (r * 0.8)), q = rgb(c); return [q[0], q[1], q[2], 0.16 * step(0.35, 0.95, d) * (v < y ? 1 : 0.25)]; }, 1, f); };

// ───────── Pots ─────────
type Kind = 'cup' | 'bowl' | 'vase' | 'jar' | 'gift';
const mirror = (half: [number, number][]): [number, number][] => [...half, ...half.map(([x, y]) => [-x, y] as [number, number]).reverse()];
/** Outline of a pot; its foot at y = 52, its mouth an oval at the top. */
const BODY: Record<Kind, { f: () => Form; mouth: [number, number, number, number] }> = {
  cup: { f: () => poly(curve(mirror([[30, -34], [35, -8], [33, 24], [22, 48], [10, 51]]), 5), 1.5), mouth: [0, -34, 30, 9] },
  bowl: { f: () => poly(curve(mirror([[50, -14], [47, 10], [32, 34], [19, 42], [19, 51], [6, 52]]), 5), 1.5), mouth: [0, -14, 49, 12] },
  vase: { f: () => poly(curve(mirror([[17, -50], [12, -34], [22, -18], [36, 6], [33, 34], [20, 51], [6, 52]]), 5), 1.5), mouth: [0, -50, 17, 5.5] },
  jar: { f: () => poly(curve(mirror([[30, -112], [28, -98], [50, -76], [60, -36], [52, 14], [34, 50], [10, 52]]), 5), 2), mouth: [0, -112, 30, 9] },
  gift: { f: () => poly(curve([[-30, -26], [-38, 4], [-30, 34], [-14, 51], [16, 52], [32, 30], [34, 0], [38, -34], [14, -38], [-8, -30]], 5), 1.5), mouth: [4, -31, 33, 9] },
};
interface Skin { base: string; shine: number; tint?: (x: number, y: number) => RGB; over?: (s: Pic, f: Form) => void; in: string }
const spots = (s: Pic, f: Form, n: number, seed: number, r: [number, number], c: string, a = 1): void => { for (let i = 0; i < n; i++) { const x = (hash(i, seed) - 0.5) * 124, y = (hash(i, seed + 1) - 0.5) * 190 - 26, q = r[0] + hash(i, seed + 2) * (r[1] - r[0]); if (f.d(x, y) < -1) s.fill(circle(x, y, q), c, a, f); } };
/** Glaze that has run down from the lip and stopped in thick drops. */
const runs = (top: number, deep: number, seed: number): Form => ({ d: (x, y) => { const v = Math.sin(x * 0.17 + seed) * 0.5 + Math.sin(x * 0.41 + seed * 2.3) * 0.32 + noise(x * 0.05 + seed, 2) * 0.5, e = top + deep * (0.55 + v * 0.5); return (y - e) * 0.75; }, box: [-80, -130, 80, 70] });
const SKIN: Record<string, Skin> = {
  'wet-bare': { base: '#c9a184', shine: 0.05, in: '#a27c64' }, 'wet-wood': { base: '#a9a79a', shine: 0.05, in: '#83826f' }, 'wet-iron': { base: '#a5604c', shine: 0.05, in: '#7c4437' }, 'wet-stone': { base: '#ece4dc', shine: 0.05, in: '#c2b8b0' },
  plain: { base: '#dfae7c', shine: 0.08, tint: tone('#e6bb8b', '#cf8b5a', (_, y) => soft(y * 0.04, 3) * 0.8 + y / 160), in: '#b98556' },
  peach: { base: '#e39a72', shine: 0.12, tint: tone('#f3c39a', '#db6b4c', (x, y) => soft(x * 0.03 + 4, y * 0.035) * 1.5 - 0.35), in: '#b86847' },
  bark: { base: '#7c5138', shine: 0.12, tint: tone('#93623f', '#4b3028', (x, y) => noise(x * 0.16, y * 0.035) * 1.5 - 0.3), in: '#553529', over: (s, f) => { for (let i = 0; i < 16; i++) { const x = (hash(i, 5) - 0.5) * 100, y = hash(i, 6) * 120 - 80; s.fill(line([[x, y], [x + 3, y + 14 + hash(i, 7) * 16]], 1.7, 0.5), '#c8a35f', 0.8, f); } } },
  jade: { base: '#86583c', shine: 0.2, tint: tone('#a06a44', '#5f3c2e', (x, y) => soft(x * 0.05, y * 0.05) * 1.3 - 0.1), in: '#5c8a54', over: (s, f) => { const g = both(f, runs(-6, 34, 1.3)); s.clay(g, '#7fae62', { round: 6, shine: 1.3, grain: 0.3, tint: tone('#a4c878', '#4f8650', (x, y) => (y + 50) / 90 + soft(x * 0.08, 1) * 0.3) }); for (const [x, y] of [[-17, 36], [6, 30], [21, 41]] as [number, number][]) if (f.d(x, y) < -2) s.clay(oval(x, y, 4.6, 6.6), '#79b36a', { round: 5, shine: 2, grain: 0 }); } },
  milk: { base: '#d9d6c6', shine: 0.25, tint: tone('#ebe7d8', '#bdbcad', (x, y) => soft(x * 0.05, y * 0.03 + 9) * 1.4 - 0.3), in: '#b3b1a2' },
  honey: { base: '#d99a2f', shine: 0.9, tint: tone('#f0b949', '#a8641c', (x, y) => (y + 40) / 110 + (noise(x * 0.12, y * 0.02) - 0.5) * 0.9), in: '#b87820' },
  green: { base: '#8fb79a', shine: 0.7, tint: tone('#b4d1ae', '#64937e', (x, y) => (y + 30) / 110 + (soft(x * 0.04, y * 0.04) - 0.5) * 0.5), in: '#6f9c86' },
  water: { base: '#5bb0b8', shine: 1.1, tint: tone('#93d6d2', '#2f7f98', (x, y) => (y + 36) / 100 + (soft(x * 0.05, y * 0.03) - 0.5) * 0.7), in: '#3f8fa2', over: (s, f) => { const q: [number, number][] = [[-40, -10], [-22, 4], [-26, 26], [-4, 12], [6, 34], [22, 8], [38, 20], [18, -14], [2, -6], [-12, -22], [-4, 12], [22, 8]]; for (let i = 0; i < q.length - 1; i++) s.fill(line([q[i], q[i + 1]], 0.6), '#e2fbf4', 0.6, f); } },
  tea: { base: '#8a5a34', shine: 0.35, tint: tone('#a87344', '#6a4128', (_, y) => (y + 30) / 90), in: '#63402a' },
  black: { base: '#2a2430', shine: 1.6, tint: tone('#3c3444', '#17131c', (_, y) => (y + 40) / 90), in: '#17131c' },
  oil: { base: '#221f2b', shine: 1.3, in: '#15131a', over: (s, f) => { spots(s, f, 70, 3, [1.6, 4.4], '#d9b45e', 0.95); spots(s, f, 70, 9, [0.8, 2], '#fff0c0', 0.9); } },
  persimmon: { base: '#dd5a26', shine: 1, tint: tone('#f0823a', '#a8361c', (x, y) => (y + 34) / 100 + (soft(x * 0.05, y * 0.05) - 0.5) * 0.8), in: '#a93d1d' },
  rust: { base: '#8e3f2c', shine: 0.1, tint: tone('#a9503a', '#5e2a26', (x, y) => soft(x * 0.12, y * 0.12) * 1.6 - 0.35), in: '#5f2b25', over: (s, f) => spots(s, f, 60, 14, [0.8, 2.4], '#3c1c20', 0.75) },
  shell: { base: '#f0cdbd', shine: 0.12, tint: tone('#f8dfd0', '#e2ac9d', (x, y) => soft(x * 0.05, y * 0.05) * 1.4 - 0.3), in: '#d6a899' },
  blush: { base: '#f8ebdf', shine: 0.5, tint: (x, y) => tone('#fbf2e8', '#e4502f', (u, v) => step(0.35, 1, Math.abs(Math.sin(v * 0.075 + 0.7)) * 0.72 + soft(u * 0.07, v * 0.05) * 0.4 - 0.12))(x, y), in: '#e99a80' },
  snow: { base: '#f7f6f2', shine: 0.65, tint: tone('#ffffff', '#d3dbe4', (x, y) => (y + 10) / 110 + (soft(x * 0.05, y * 0.05) - 0.5) * 0.4), in: '#d3d9e2', over: (s, f) => spots(s, f, 34, 21, [0.7, 1.4], '#b7a79a', 0.7) },
  mist: { base: '#8d7ec4', shine: 1, tint: tone('#d8d3f1', '#5a4a9e', (x, y) => noise(x * 0.14, y * 0.03 + 2) * 1.2 - 0.2 + (y + 20) / 260), in: '#6d5db0', over: (s, f) => { for (let i = 0; i < 9; i++) { const x = (hash(i, 31) - 0.5) * 96, y = hash(i, 32) * 60 - 50; s.fill(line([[x, y], [x + 2, y + 22]], 2.6, 0.6), '#d77ab5', 0.38, f); } } },
  raw: { base: '#c8b3a4', shine: 0, tint: tone('#d6c4b6', '#a99384', (x, y) => soft(x * 0.12, y * 0.12)), in: '#9a8677' },
  slump: { base: '#3d3436', shine: 1.8, tint: tone('#5c4d49', '#241d22', (x, y) => soft(x * 0.05, y * 0.05)), in: '#241d22' },
  nameless: { base: '#8c8a72', shine: 0.35, tint: tone('#a5a07c', '#6a6e66', (x, y) => soft(x * 0.04, y * 0.06) * 1.4 - 0.2), in: '#666552' },
  crack: { base: '#c98a62', shine: 0.05, in: '#8f5b41', over: (s, f) => { s.fill(line([[-8, -60], [2, -22], [-9, -2], [6, 16], [-2, 34], [8, 60]], 2.4, 1.2), C.ink, 1, f); s.fill(line([[6, 16], [26, 24], [40, 20]], 1.8, 0.6), C.ink, 1, f); } },
};
const pot = (kind: Kind, skin: string): Art => ({ w: 132, h: kind === 'jar' ? 196 : 132, k: 2, draw: (p) => {
  const lift = kind === 'jar' ? 32 : 0, q = SKIN[skin], sag = skin === 'slump', b = BODY[kind], raw = b.f();
  const f: Form = sag ? { d: (x, y) => raw.d((x - (52 - y) * 0.16) / 1.14, 52 - (52 - y) * 1.5), box: [-64, -80, 64, 58] } : raw, s = lift ? shifted(p, lift) : p;
  s.shadow(oval(4, 53, 38, 7), 0, 0, 7, 0.45);
  s.clay(f, q.base, { round: 16, shine: q.shine, grain: skin.startsWith('wet') || q.shine < 0.2 ? 1.3 : 0.6, tint: q.tint });
  q.over?.(s, f);
  if (sag) { s.fill(oval(14, 4, 30, 6), q.in); return; }
  const [mx, my, rx, ry] = b.mouth; s.clay(oval(mx, my, rx + 2.5, ry + 2), q.base, { round: 4, shine: q.shine, grain: 0.4, tint: q.tint }); s.fill(oval(mx, my + 0.8, rx - 2.4, ry - 1.4), tone(mix(q.in, '#1c0f1a', 0.55), q.in, (_, y) => (y - my + ry) / (2 * ry)));
  if (kind === 'gift') for (const [x, y] of [[-16, 6], [14, 18], [-4, 34]] as [number, number][]) s.fill(oval(x, y, 7, 9), '#2b1a2e', 0.14, f);
  if (skin === 'wet-wood') { s.clay(move(blob([[0, -12], [7, 0], [0, 12], [-7, 0]]), 0, 18, 24), '#5f8a4e', { round: 4 }); } if (skin === 'wet-iron') { s.clay(join([box(0, 20, 4.6, 22, 1), box(0, 9, 15, 5, 2)]), '#4a3a44', { round: 3, shine: 0.7 }); } if (skin === 'wet-stone') s.clay(blob([[-10, 22], [-4, 11], [8, 13], [10, 24], [0, 28]]), '#a8a2b4', { round: 5 });
} });
/** The same painter with everything moved down. */
const shifted = (p: Pic, dy: number): Pic => { const m = (f: Form): Form => ({ d: (x, y) => f.d(x, y - dy), box: [f.box[0], f.box[1] + dy, f.box[2], f.box[3] + dy] }); return { shadow: (f: Form, a: number, b: number, c: number, d: number) => p.shadow(m(f), a, b, c, d), clay: (f: Form, c: string, o: Parameters<Pic['clay']>[2] = {}) => p.clay(m(f), c, { ...o, tint: o?.tint ? (x, y) => o.tint!(x, y - dy) : undefined }), fill: (f: Form, c: Parameters<Pic['fill']>[1], a = 1, i?: Form) => p.fill(m(f), typeof c === 'string' ? c : (x, y, d) => c(x, y - dy, d), a, i ? m(i) : undefined) } as unknown as Pic; };

// ───────── The place ─────────
const hills = (s: Pic, w: number, h: number): void => {
  s.fill(box(0, 0, w, h), (x, y) => { const t = (y + h / 2) / h, c = tone(t < 0.45 ? '#6b4468' : '#d97b76', t < 0.45 ? '#d97b76' : '#f7bd86', () => (t < 0.45 ? t / 0.45 : (t - 0.45) / 0.55))(x, y); const n = (soft(x * 0.008, y * 0.02) - 0.5) * 18; return [c[0] + n, c[1] + n, c[2] + n]; });
  s.clay(circle(w * 0.27, -h * 0.17, 62), '#ffd9a0', { round: 40, shine: 0.1 });
  for (const [x, y, z] of [[-w * 0.3, -h * 0.33, 1], [w * 0.2, -h * 0.4, 0.8]]) s.clay(join([oval(x, y, 74 * z, 20 * z), circle(x - 24 * z, y - 12 * z, 24 * z), circle(x + 14 * z, y - 17 * z, 29 * z)], 14), '#efa08c', { round: 16, shine: 0.05 });
  s.clay(blob([[-w * 0.7, h * 0.2], [-w * 0.35, -h * 0.02], [0, h * 0.09], [w * 0.32, -h * 0.05], [w * 0.7, h * 0.12], [w * 0.7, h], [-w * 0.7, h]]), '#7c5a78', { round: 26, shine: 0 });
  s.clay(blob([[-w * 0.7, h * 0.16], [-w * 0.3, h * 0.2], [w * 0.05, h * 0.13], [w * 0.4, h * 0.21], [w * 0.7, h * 0.16], [w * 0.7, h], [-w * 0.7, h]]), '#3f7069', { round: 24, shine: 0.05 });
};
const bricks = (s: Pic, f: Form, c: string, w: number, h: number, seed = 0): void => { const [x0, y0, x1, y1] = f.box; for (let r = 0, y = y0; y < y1; y += h, r++) for (let x = x0 - (r % 2 ? w / 2 : 0); x < x1; x += w) { const q = both(f, box(x + w / 2, y + h / 2, w - 4, h - 4, 6)); s.clay(q, mix(c, hash(r * 7 + Math.round(x), seed) > 0.5 ? '#e09a6a' : '#8c4434', hash(Math.round(x), r + seed) * 0.4), { round: 6, shine: 0.08 }); } };
/** The kiln cut open: a low long arch, fire on the left, chimney on the right. */
const inside = (s: Pic): void => {
  const shell = poly(curve([[-352, 205], [-352, 20], [-330, -120], [-230, -188], [0, -204], [230, -190], [326, -150], [352, -60], [352, 205]], 6), 0), room = poly(curve([[-312, 184], [-314, 20], [-296, -98], [-212, -152], [0, -166], [216, -154], [296, -116], [318, -40], [318, 184]], 6), 0);
  s.shadow(shell, 6, 12, 18, 0.5); s.clay(shell, C.terra, { round: 24, shine: 0.1 });
  thumbs(s, shell, [[-334, 60, 15], [-338, 110, 13], [336, 30, 14], [338, 90, 16], [-120, -186, 15], [90, -186, 16], [180, -180, 13]]);
  s.fill(room, tone('#6d2f2c', '#3a1c2a', (x, y) => (x + 320) / 640 + (soft(x * 0.02, y * 0.02) - 0.5) * 0.4)); s.shadow(ringed(room, 8), 0, 8, 22, 0.5, '#1c0d18', room);
  for (let r = 0; r < 9; r++) for (let i = 0; i < 9; i++) { const q = both(room, box(-320 + i * 80 + (r % 2 ? 40 : 0), -140 + r * 40, 72, 33, 6)); s.fill(q, '#a4563f', 0.12); }
  glow(s, -330, 130, 260, '#ff9a3c', 0.5);
};
const outside = (s: Pic): void => {
  const shell = poly(curve([[-352, 205], [-354, 70], [-322, -58], [-214, -166], [0, -206], [214, -166], [322, -58], [354, 70], [352, 205]], 6), 0);
  s.shadow(shell, 6, 12, 18, 0.5); s.clay(shell, C.terra, { round: 60, shine: 0.12, tint: tone('#d0714c', '#96452f', (x, y) => (y + 160) / 380 + (soft(x * 0.012, y * 0.014) - 0.5) * 0.7) });
  for (let i = 0; i < 26; i++) { const x = (hash(i, 1) - 0.5) * 600, y = (hash(i, 2) - 0.5) * 300; s.clay(both(shell, box(x, y, 60 + hash(i, 3) * 26, 34, 9)), mix('#c46a48', '#a5503a', hash(i, 4)), { round: 9, shine: 0.05 }); }
  thumbs(s, shell, [[-250, -90, 18], [-120, -140, 16], [40, -150, 18], [200, -120, 20], [280, 40, 18], [120, 90, 17], [-20, 130, 18]]);
  const door = join([box(-262, 110, 104, 150, 40), box(-262, 150, 104, 96, 6)]); s.clay(grow(door, 15), '#8c4434', { round: 12 }); s.fill(door, tone('#ffdd7a', '#e8541f', (x, y) => Math.hypot(x + 262, y - 170) / 120)); s.shadow(ringed(door, 6), 0, 6, 12, 0.6, '#40120e', door);
};
const day = (kind: string): ((s: Pic) => void) => (s) => {
  if (kind === 'pine') { for (const [x, y, a] of [[-6, 12, -14], [8, 4, 12], [0, -8, -4]] as [number, number, number][]) { const f = move(box(0, 0, 62, 17, 8), x, y, a); s.clay(f, '#a9683f', { round: 8, shadow: 4 }); s.clay(move(circle(-26, 0, 8.6), x, y, a), '#f0c58a', { round: 3 }); } s.clay(move(blob([[0, -20], [8, -6], [4, 6], [-4, 6], [-8, -6]]), 20, -20, 30), '#5f8a4e', { round: 6 }); }
  if (kind === 'hard') { flame(s, 0, 4, 1.02); s.clay(move(box(0, 0, 66, 15, 7), 0, 30, 8), '#5b3a34', { round: 7, shadow: 3 }); s.clay(move(box(0, 0, 66, 15, 7), 0, 32, -8), '#74493a', { round: 7, shadow: 3 }); }
  if (kind === 'shut') { s.clay(box(0, 10, 66, 52, 8), '#8c4434', { round: 8, shadow: 4 }); s.clay(box(0, 12, 46, 34, 5), '#4a3444', { round: 5 }); s.clay(box(0, 12, 36, 7, 3), '#c9b39a', { round: 3 }); for (const [x, y, r] of [[-14, -26, 10], [0, -31, 13], [16, -25, 10]]) s.clay(circle(x, y, r), '#8f7f94', { round: 9, shine: 0 }); }
  if (kind === 'rest') { s.clay(blob([[-32, -4], [-26, 24], [-10, 33], [12, 33], [27, 22], [32, -4], [0, -10]]), '#5f8f96', { round: 10, shadow: 4 }); s.clay(ringed(move(circle(0, 0, 10), 34, 10), 3), '#5f8f96', { round: 3 }); s.fill(oval(0, -5, 27, 7), '#d99b4a'); for (const x of [-10, 8]) s.fill(line([[x, -14], [x + 5, -22], [x - 2, -29], [x + 3, -37]], 2.4, 1), '#fff3e0', 0.75); }
};
const flame = (s: Pic, x: number, y: number, z: number): void => { const f = (k: number): Form => { const g = blob([[0, -36 * k], [15 * k, -10 * k], [22 * k, 10 * k], [12 * k, 27 * k], [-12 * k, 27 * k], [-21 * k, 9 * k], [-11 * k, -7 * k]]); return move(g, x, y + (1 - k) * 22 * z); }; s.clay(f(z), '#ef6a2c', { round: 9, shine: 0.4 }); s.clay(f(z * 0.66), '#ffb03c', { round: 7, shine: 0.4 }); s.clay(f(z * 0.34), '#fff0b8', { round: 5, shine: 0.2 }); };
const face = (s: Pic, skin: string, y = 0, eyes: 'open' | 'shut' = 'open'): void => { s.clay(oval(0, y, 36, 38), skin, { round: 22, shine: 0.12, shadow: 6 }); s.clay(oval(0, y + 4, 8, 7), mix(skin, '#c4664a', 0.35), { round: 6 }); for (const x of [-14, 14]) if (eyes === 'open') s.clay(circle(x, y - 6, 4.2), C.ink, { round: 3, shine: 1.4 }); else s.fill(line([[x - 6, y - 6], [x, y - 3], [x + 6, y - 6]], 1.9), C.ink); for (const x of [-22, 22]) s.fill(circle(x, y + 9, 7), '#e8785c', 0.35); };
const WHO: ((s: Pic) => void)[] = [
  // Old Kuan of the noodle shop
  (s) => { s.clay(blob([[-52, 78], [-46, 40], [-20, 26], [20, 26], [46, 40], [52, 78]]), '#f1e4cf', { round: 14 }); s.clay(box(0, 62, 46, 36, 6), '#cf7a52', { round: 6 }); face(s, '#e6a57e', -4); s.clay(blob([[-40, -20], [-34, -46], [0, -56], [34, -46], [40, -20], [0, -30]]), '#f6efe2', { round: 12 }); s.clay(blob([[-20, 14], [0, 8], [20, 14], [0, 20]]), '#4a2f2a', { round: 5 }); s.clay(oval(0, 23, 8, 4), '#8c3a2e', { round: 3 }); },
  // Granny Ash
  (s) => { s.clay(blob([[-50, 78], [-44, 42], [-18, 28], [18, 28], [44, 42], [50, 78]]), '#5d7f86', { round: 14 }); s.clay(blob([[-24, 80], [-20, 46], [20, 46], [24, 80]]), '#e6cfae', { round: 8 }); thumbs(s, box(0, 64, 44, 36), [[-6, 62, 6], [8, 70, 6]]); s.clay(circle(0, -48, 17), '#d8d3d6', { round: 12 }); s.clay(oval(0, -10, 42, 38), '#d8d3d6', { round: 16 }); face(s, '#dba182', 2, 'shut'); s.clay(blob([[-34, -8], [-28, -30], [0, -36], [28, -30], [34, -8], [14, -20], [-14, -20]]), '#e6e2e2', { round: 9 }); s.fill(line([[-9, 23], [0, 27], [9, 23]], 2), C.ink); },
  // Mr Mo who drinks tea
  (s) => { s.clay(blob([[-46, 78], [-40, 40], [-14, 28], [14, 28], [40, 40], [46, 78]]), '#4c4266', { round: 14 }); s.fill(line([[-12, 34], [0, 52], [12, 34]], 3), '#d8cfe6'); face(s, '#efc6a2', 0); s.clay(blob([[-37, -6], [-36, -34], [0, -48], [36, -34], [37, -6], [22, -26], [-22, -26]]), '#2e2536', { round: 9 }); for (const x of [-14, 14]) s.clay(ringed(circle(x, -6, 11), 1.6), '#2e2536', { round: 2 }); s.fill(line([[-7, 20], [7, 20]], 1.8), C.ink); s.clay(blob([[-4, 26], [4, 26], [0, 42]]), '#2e2536', { round: 4 }); },
];
const ico = (f: (s: Pic) => void, k = 2): Art => ({ w: 72, h: 72, k, draw: f });

export function plate(kind: string, w: number, h: number): Art {
  return { w: w + 16, h: h + 18, k: w > 460 ? 1.2 : 1.8, draw: (s) => {
    const r = Math.min(kind === 'round' ? h / 2 : kind === 'sheet' ? 40 : 24, h / 2), f = box(0, -2, w, h - 2, r), wob: Form = { d: (x, y) => f.d(x, y) + (soft(x * 0.03, y * 0.03) - 0.5) * 3.4, box: f.box };
    const col: Record<string, string> = { main: '#d8582f', quiet: '#e9c9a0', on: '#ffc562', round: '#f0d6b0', sheet: '#f3dfc0', card: '#e6c89f', slip: '#fbeed7', slip2: '#fbeed7', tag: '#43283f', slot: '#7d4b48' };
    if (kind === 'slot') { s.fill(wob, '#2f1826', 0.55); s.shadow(ringed(wob, 3), 0, 4, 7, 0.5, '#14080f', wob); return; }
    if (kind === 'tag') { s.shadow(wob, 0, 3, 5, 0.35); s.clay(wob, col.tag, { round: 9, shine: 0.12, grain: 0.6 }); return; }
    s.shadow(wob, 0, 7, 8, 0.4); if (kind !== 'slip' && kind !== 'sheet') { const u: Form = { d: (x, y) => wob.d(x, y - 6), box: [wob.box[0], wob.box[1], wob.box[2], wob.box[3] + 6] }; s.clay(u, mix(col[kind] ?? col.quiet, '#4a1f2a', 0.45), { round: 6 }); }
    s.clay(wob, col[kind] ?? col.quiet, { round: kind === 'sheet' ? 22 : 13, shine: kind === 'main' || kind === 'on' ? 0.5 : 0.12, grain: kind === 'sheet' ? 0.7 : 1 });
    if (kind === 'sheet') thumbs(s, wob, [[-w / 2 + 24, -h / 2 + 34, 13], [w / 2 - 26, h / 2 - 40, 14], [w / 2 - 22, -h / 2 + 60, 11]]);
    if (kind === 'slip') { s.clay(circle(0, -h / 2 + 11, 8), '#bd4a35', { round: 6, shine: 0.8, shadow: 3 }); }
  } };
}

export const ART: Record<string, Art> = {
  hill: { w: 760, h: 1300, k: 0.75, draw: (s) => hills(s, 760, 1300) },
  yard: { w: 760, h: 1300, k: 0.75, draw: (s) => { s.fill(box(0, 0, 760, 1300), (x, y) => { const c = tone('#8a4f63', '#573552', () => (y + 650) / 900)(x, y), n = (soft(x * 0.01, y * 0.01) - 0.5) * 22; return [c[0] + n, c[1] + n, c[2] + n]; }); s.clay(blob([[-420, 60], [-200, 40], [0, 54], [200, 38], [420, 60], [420, 800], [-420, 800]]), '#6d4157', { round: 26, shine: 0 }); thumbs(s, box(0, 300, 800, 700), [...Array(26)].map((_, i) => [(hash(i, 1) - 0.5) * 700, 90 + hash(i, 2) * 540, 15 + hash(i, 3) * 12] as [number, number, number])); } },
  inside: { w: 720, h: 430, k: 1.3, draw: inside }, outside: { w: 720, h: 430, k: 1.3, draw: outside },
  shelf: { w: 200, h: 22, k: 1.6, draw: (s) => { s.clay(box(0, 0, 196, 14, 5), '#d9a074', { round: 6, shadow: 5 }); } },
  chimney: { w: 110, h: 200, k: 1.4, draw: (s) => { const f = poly([[-36, 96], [-28, -80], [28, -80], [38, 96]], 4); s.shadow(f, 4, 6, 8, 0.4); bricks(s, f, C.brick, 34, 24, 3); s.clay(box(0, -84, 74, 18, 8), '#a5503a', { round: 7 }); } },
  smoke: { w: 90, h: 90, k: 1.4, draw: (s) => { s.clay(join([circle(-12, 6, 22), circle(13, 8, 20), circle(2, -12, 23)], 16), '#d9c3cf', { round: 22, shine: 0 }); } },
  brick: { w: 128, h: 100, k: 1.8, draw: (s) => { s.clay(box(0, 0, 122, 92, 13), C.brick, { round: 13, shine: 0.12, shadow: 0, tint: tone('#dc8a5e', '#b7603f', (x, y) => soft(x * 0.03, y * 0.03) * 1.3 - 0.1) }); thumbs(s, box(0, 0, 122, 92, 13), [[-28, 8, 16], [30, -10, 14]]); } },
  flame: { w: 80, h: 92, k: 2, draw: (s) => flame(s, 0, 6, 1.2) }, ember: { w: 200, h: 200, k: 0.8, draw: (s) => { glow(s, 0, 0, 98, '#ff9a3c', 0.75); } }, shine: { w: 240, h: 240, k: 0.8, draw: (s) => { glow(s, 0, 0, 118, '#fff0c4', 0.9); } },
  hand: { w: 100, h: 120, k: 2, draw: (s) => { const f = join([line([[0, -42], [0, 4]], 10), box(4, 20, 50, 42, 16), line([[-18, 10], [-28, 22]], 9)], 8); s.shadow(f, 3, 6, 8, 0.5); s.clay(f, '#f3c49a', { round: 10, shine: 0.3 }); s.clay(box(4, 48, 46, 18, 6), '#5d7f86', { round: 6 }); } },
  shed: { w: 760, h: 200, k: 1.1, draw: (s) => { s.clay(box(0, 60, 700, 24, 9), '#a5693f', { round: 9, shadow: 8 }); for (const x of [-290, 290]) s.clay(box(x, 84, 26, 40, 6), '#7e4c32', { round: 7 }); } },
  tree: { w: 180, h: 240, k: 1.3, draw: (s) => { s.clay(line([[6, 116], [0, 40], [-8, -20]], 12, 7), '#7a4a3a', { round: 8, shadow: 6 }); for (const [x, y, r] of [[-34, -30, 40], [30, -44, 44], [0, -76, 38], [40, 0, 28], [-46, 10, 26]]) s.clay(circle(x, y, r), mix('#4d8a72', '#7bb07c', hash(x, y)), { round: 26, shine: 0.05 }); } },
  house: { w: 190, h: 170, k: 1.3, draw: (s) => { s.clay(box(0, 34, 130, 90, 8), '#f1d6ae', { round: 10, shadow: 6 }); s.clay(poly([[-84, -8], [0, -66], [84, -8]], 8), '#4f6f86', { round: 14, shadow: 6 }); s.clay(box(-24, 48, 34, 60, 8), '#8c4434', { round: 6 }); s.fill(box(32, 28, 32, 30, 5), '#ffd27a'); s.clay(ringed(box(32, 28, 34, 32, 5), 3), '#8c4434', { round: 3 }); } },
  lock: ico((s) => { s.clay(ringed(circle(0, -12, 15), 5), '#8f7f94', { round: 5 }); s.clay(box(0, 14, 44, 36, 9), '#cf7a52', { round: 8 }); }),
  'who-0': { w: 120, h: 160, k: 2, draw: WHO[0] }, 'who-1': { w: 120, h: 160, k: 2, draw: WHO[1] }, 'who-2': { w: 120, h: 160, k: 2, draw: WHO[2] },
  'fire-pine': { w: 84, h: 84, k: 2, draw: day('pine') }, 'fire-hard': { w: 84, h: 84, k: 2, draw: day('hard') }, 'fire-shut': { w: 84, h: 84, k: 2, draw: day('shut') }, 'fire-rest': { w: 84, h: 84, k: 2, draw: day('rest') },
  'p-heat': { w: 22, h: 26, k: 2.4, draw: (s) => flame(s, 0, 1, 0.34) }, 'p-cool': { w: 22, h: 26, k: 2.4, draw: (s) => { s.clay(blob([[0, -11], [7, 2], [0, 10], [-7, 2]]), '#58a3b0', { round: 5, shine: 0.8 }); } }, 'p-ash': { w: 22, h: 26, k: 2.4, draw: (s) => { s.clay(circle(0, 0, 7), '#b9b1a4', { round: 5 }); } }, 'p-shut': { w: 30, h: 26, k: 2.4, draw: (s) => { s.clay(join([circle(-6, 2, 7), circle(6, 2, 7), circle(0, -4, 8)], 5), '#6f5a78', { round: 6 }); } },
  'i-menu': ico((s) => { for (const y of [-16, 0, 16]) s.clay(box(0, y, 42, 9, 4), C.terra, { round: 4 }); }), 'i-back': ico((s) => { s.clay(line([[10, -20], [-12, 0], [10, 20]], 6), C.terra, { round: 6 }); }),
  'i-coin': ico((s) => { s.clay(cut(circle(0, 0, 28), box(0, 0, 14, 14, 2)), '#e0a53a', { round: 9, shine: 0.9, shadow: 3 }); s.clay(ringed(circle(0, 0, 23), 1.6), '#b97a22', { round: 2 }); }),
  'i-book': ico((s) => { s.clay(box(2, 2, 50, 58, 6), '#4f6f86', { round: 7, shadow: 4 }); s.clay(box(5, 0, 40, 50, 3), '#fbeed7', { round: 3 }); s.clay(circle(4, -4, 10), '#d8582f', { round: 7 }); s.fill(line([[-8, 14], [16, 14]], 1.8), C.ink, 0.6); }),
  'i-shop': ico((s) => { s.clay(box(0, 14, 54, 38, 5), '#a5693f', { round: 6, shadow: 3 }); for (let i = 0; i < 4; i++) s.clay(join([box(-22 + i * 14.6, -16, 14, 18), circle(-22 + i * 14.6, -8, 7)]), i % 2 ? '#fbeed7' : '#d8582f', { round: 5 }); s.fill(box(0, 18, 30, 20, 3), '#4a2a30'); }),
  'i-trial': ico((s) => { s.clay(blob([[-28, 28], [-26, -6], [0, -26], [26, -6], [28, 28]]), C.terra, { round: 14, shadow: 3 }); s.fill(join([circle(0, 8, 13), box(0, 17, 26, 18)]), '#ffb03c'); }),
  'i-show': ico((s) => { s.clay(cut(box(0, 0, 58, 50, 5), box(0, 0, 42, 34, 2)), '#e0a53a', { round: 6, shadow: 3 }); s.fill(box(0, 0, 42, 34, 2), '#43283f'); s.clay(oval(0, 6, 10, 9), '#5bb0b8', { round: 6, shine: 1 }); }),
  'i-pupil': ico((s) => { s.clay(blob([[-26, 34], [-20, 12], [20, 12], [26, 34]]), '#5f9a78', { round: 8 }); s.clay(circle(0, -4, 20), '#efc6a2', { round: 14 }); s.clay(blob([[-21, -4], [-18, -24], [0, -30], [18, -24], [21, -4], [0, -14]]), '#4a2f2a', { round: 7 }); for (const x of [-7, 7]) s.fill(circle(x, -2, 2.6), C.ink); }),
  'i-swap': ico((s) => { s.clay(line([[-20, -8], [14, -8]], 4.5), C.terra, { round: 4 }); s.clay(poly([[10, -20], [24, -8], [10, 4]], 2), C.terra, { round: 4 }); s.clay(line([[20, 12], [-14, 12]], 4.5), C.terra, { round: 4 }); s.clay(poly([[-10, 0], [-24, 12], [-10, 24]], 2), C.terra, { round: 4 }); }),
  'i-tick': ico((s) => { s.clay(line([[-18, 2], [-5, 16], [20, -16]], 6.5), '#5f9a78', { round: 6, shadow: 3 }); }), 'i-clock': ico((s) => { s.clay(circle(0, 0, 27), '#fbeed7', { round: 8, shadow: 3 }); s.fill(line([[0, 2], [0, -17]], 2.6), C.ink); s.fill(line([[0, 2], [12, 8]], 2.6), C.ink); }),
  'i-again': ico((s) => { const r = cut(ringed(circle(0, 0, 19), 4.6), box(18, -12, 22, 20)); s.clay(r, C.terra, { round: 4 }); s.clay(poly([[8, -26], [24, -14], [6, -6]], 2), C.terra, { round: 4 }); }),
};
/** Marks a potter may press into the foot of a pot. */
const SEALS: ((s: Pic) => Form)[] = [() => ringed(circle(0, 0, 11), 3), () => box(0, 0, 20, 20, 3), () => poly([[0, -13], [13, 10], [-13, 10]], 1), () => join([box(0, 0, 26, 6, 2), box(0, 0, 6, 26, 2)]), () => join([-8, 0, 8].map((x) => box(x, 0, 5, 24, 2))), () => blob([[0, -14], [9, 0], [0, 14], [-9, 0]]), () => join([circle(-7, -6, 6), circle(7, -6, 6), circle(0, 7, 6)]), () => cut(circle(0, 0, 14), circle(7, -3, 11)), () => line([[-12, -6], [-4, 6], [4, -6], [12, 6]], 3), () => join([line([[0, 12], [0, -4]], 2.6), line([[0, -2], [-10, -12]], 2.6), line([[0, -2], [10, -12]], 2.6)]), () => cut(box(0, 0, 26, 26, 4), box(0, 0, 13, 13, 1)), () => join([oval(0, 4, 13, 8), poly([[8, 0], [18, -8], [16, 8]], 1)])];
SEALS.forEach((f, i) => { ART['seal-' + i] = ico((s) => { s.clay(box(0, 0, 54, 54, 12), '#d8582f', { round: 9, shadow: 3 }); s.fill(f(s), '#fbeed7'); }); });
/** From warm to cool: how hot a place was the last time. */
['#ff9a3c', '#ec7a4a', '#c06a72', '#8a6f96', '#5f83a4'].forEach((c, i) => { ART['spot-' + i] = { w: 200, h: 160, k: 0.7, draw: (s) => { const q = rgb(c); s.fill(oval(0, 0, 98, 78), (x, y) => [q[0], q[1], q[2], 0.55 * (1 - step(0.2, 1, Math.hypot(x / 98, y / 78)))]); } }; });
export const KINDS: Kind[] = ['cup', 'bowl', 'vase', 'jar', 'gift'];
for (const k of KINDS) for (const t of Object.keys(SKIN)) ART[`${k}-${t}`] = pot(k, t);
/** What a colour looks like, for words and light: its middle. */
export const HUE = (t: string): string => SKIN[t].base;
ART['bowl-?'] = { w: 132, h: 132, k: 1.6, draw: (s) => { const f = BODY.bowl.f(); s.fill(f, '#8c6a62', 0.35); s.fill(ringed(f, 1.6), '#6d4157', 0.6); } };
const upgrade: Record<string, (s: Pic) => void> = {
  wood: (s) => { s.clay(blob([[-34, 34], [-30, 6], [0, -2], [30, 6], [34, 34]]), '#8f7f94', { round: 12, shadow: 4 }); s.clay(oval(0, 4, 26, 9), '#d9d6c6', { round: 5 }); s.clay(move(blob([[0, -20], [10, -2], [0, 16], [-10, -2]]), 8, -20, 24), '#5f8a4e', { round: 7 }); },
  iron: (s) => { s.clay(blob([[-34, 34], [-30, 6], [0, -2], [30, 6], [34, 34]]), '#8f7f94', { round: 12, shadow: 4 }); s.clay(oval(0, 4, 26, 9), '#a5604c', { round: 5 }); s.clay(move(join([box(0, 4, 8, 36, 2), box(0, -14, 22, 8, 3)]), 6, -18, 18), '#4a3a44', { round: 4, shine: 0.7 }); },
  stone: (s) => { s.clay(blob([[-34, 34], [-30, 6], [0, -2], [30, 6], [34, 34]]), '#8f7f94', { round: 12, shadow: 4 }); s.clay(oval(0, 4, 26, 9), '#fbf6ee', { round: 5 }); s.clay(blob([[-16, -12], [-8, -34], [14, -32], [20, -14], [2, -8]]), '#d8d3e4', { round: 9, shine: 0.6 }); },
  row4: (s) => { for (let i = 0; i < 4; i++) s.clay(box(-33 + i * 22, 6, 19, 54, 6), i === 3 ? '#ffc562' : C.brick, { round: 6 }); }, row5: (s) => { for (let i = 0; i < 5; i++) s.clay(box(-34 + i * 17, 6, 15, 54, 5), i === 4 ? '#ffc562' : C.brick, { round: 5 }); },
  loft: (s) => { for (let i = 0; i < 3; i++) s.clay(box(0, 28 - i * 27, 70, 11, 4), i === 2 ? '#ffc562' : C.brick, { round: 5 }); for (const x of [-28, 28]) s.clay(box(x, 4, 9, 66, 4), '#7e4c32', { round: 4 }); },
  cones: (s) => { [0, 14, 38].forEach((a, i) => s.clay(move(poly([[-8, 0], [0, -46], [8, 0]], 3), -24 + i * 24, 24, a), ['#fbeed7', '#f1c6a2', '#e08a5a'][i], { round: 6 })); s.clay(box(0, 30, 76, 14, 6), '#8c4434', { round: 6 }); },
  brick: (s) => { bricks(s, box(0, 0, 76, 60, 8), '#c4573a', 38, 20, 5); },
  pupil: (s) => ART['i-pupil'].draw(s), name: (s) => ART['seal-6'].draw(s),
  saggar: (s) => { s.clay(blob([[-32, 34], [-34, -14], [34, -14], [32, 34]]), '#b7805a', { round: 12, shadow: 4 }); s.clay(oval(0, -16, 38, 11), '#d9a074', { round: 8 }); s.clay(circle(0, -28, 8), '#d9a074', { round: 6 }); },
  rebuild: (s) => { s.clay(blob([[-38, 34], [-36, -4], [0, -30], [36, -4], [38, 34]]), C.terra, { round: 16, shadow: 4 }); s.fill(join([circle(0, 10, 14), box(0, 21, 28, 22)]), '#ffb03c'); s.clay(line([[22, -10], [40, -34]], 5), '#94603c', { round: 4 }); s.clay(box(42, -36, 26, 15, 4), '#8f7f94', { round: 5 }); },
};
for (const [k, f] of Object.entries(upgrade)) ART['w-' + k] = { w: 104, h: 92, k: 2, draw: f };
