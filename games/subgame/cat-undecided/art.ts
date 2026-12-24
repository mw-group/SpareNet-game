// The Cat Has Not Decided, every picture: black shapes before an evening sky, and the light in the rooms. Flat colour, no outlines.
// A file of the same name in assets/ (listed in files.ts, see files.mjs) takes the place of the painting.

import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { blob, box, Brush, curve, ell, move, poly, type Path, type Pt } from './brush';
import { FILES } from './files';

export const INK = '#1f1626', DIM = '#43304c', LIT = '#ffdc80', LAMP = '#ffc24d', CREAM = '#fff3da', CORAL = '#dd4a3c', GREEN = '#2b9a78', ORANGE = '#f0884a', WINE = '#7b2d47', BROWN = '#b0713d';
const DARK = '#2a1f32';
interface Item { w: number; h: number; k: number; draw: (b: Brush) => void }
export const ART: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: (b: Brush) => void, k = 2): void => { ART[name] = { w: w, h: h, k: k, draw: draw }; };
const pts = (...p: number[]): Pt[] => { const o: Pt[] = []; for (let i = 0; i < p.length; i += 2) o.push([p[i], p[i + 1]]); return o; };
const lump = (...p: number[]): Path => blob(...pts(...p));
const flat = (...p: number[]): Path => poly(...pts(...p));
/** A line that is thick at first and thin at the end. */
const rope = (line: Pt[], w0: number, w1: number): Path => {
  const c = curve(line), a: Pt[] = [], b: Pt[] = [];
  c.forEach((p, i) => { const q = c[Math.min(c.length - 1, i + 1)], o = c[Math.max(0, i - 1)], dx = q[0] - o[0], dy = q[1] - o[1], l = Math.hypot(dx, dy) || 1, w = (w0 + (w1 - w0) * i / (c.length - 1)) / 2; a.push([p[0] - dy / l * w, p[1] + dx / l * w]); b.unshift([p[0] + dy / l * w, p[1] - dx / l * w]); });
  return [[...a, ...b]];
};

// ── The seven things a room can have, on a room of 160 by 160 whose floor lies at -70 ──
const THINGS: ((b: Brush, dark: boolean) => void)[] = [
  // Window
  (b, d) => { b.fill(box(-46, 30, 48, 54, 4), INK); b.fill(box(-46, 30, 38, 44, 2), d ? WINE : ORANGE); b.fill(ell(-38, 20, 9), d ? CORAL : LIT); b.fill(box(-46, 30, 4, 46), INK); b.fill(box(-46, 32, 40, 4), INK); b.fill(box(-46, 1, 58, 6, 2), INK); },
  // Rug
  (b, d) => { const c = d ? WINE : CORAL; b.fill(flat(-42, -64, 42, -64, 52, -76, -52, -76), c); for (const x of [-26, 0, 26]) b.fill(flat(x - 5, -64, x + 5, -64, x + 6, -76, x - 6, -76), d ? DIM : CREAM); },
  // Fish on a string
  (b, d) => { const c = d ? DARK : INK; b.fill(box(6, 66, 2, 28), c); b.fill(lump(6, 54, 18, 38, 16, 18, 6, 8, -4, 18, -6, 38), c); b.fill(flat(6, 12, 18, -4, 6, 1, -6, -4), c); b.fill(ell(10, 43, 2.6), d ? DIM : LIT); for (const y of [32, 25, 18]) b.fill(box(6, y, 14, 2), d ? DIM : LIT); },
  // Stove
  (b, d) => { const c = d ? DARK : INK; b.fill(box(-58, -10, 10, 44, 2), c); b.fill(box(-50, -46, 42, 44, 10), c); b.fill(box(-50, -23, 50, 6, 3), c); for (const x of [-64, -36]) b.fill(flat(x - 3, -66, x + 3, -66, x + 5, -78, x - 5, -78), c); b.fill(box(-50, -46, 26, 22, 6), d ? WINE : CORAL); if (!d) b.fill(lump(-50, -36, -42, -48, -46, -55, -54, -55, -58, -48), LAMP); },
  // Curtain in the doorway
  (b, d) => { const c = d ? '#5a2c48' : '#2f6f8f'; b.fill(box(50, 68, 60, 5, 2), INK); for (const x of [34, 50.5, 67]) b.fill([curve(pts(x - 7.6, 66, x + 7.6, 66, x + 8, 20, x + 4, 8, x - 6, 8, x - 8, 20), true, 3)], c); for (const x of [34, 50.5, 67]) b.fill(ell(x, 40, 4), d ? DIM : CREAM); },
  // Boards that creak
  (b, d) => { [-66, -40, -14, 12, 38, 64].forEach((x, i) => b.fill(move(box(0, 0, 25, 8, 1), x, -71 + (i % 2 ? 3 : -2), 1, i % 2 ? 13 : -11), d ? '#5e4238' : '#9a5b32')); if (!d) for (const x of [-27, 25]) for (const a of [-28, 0, 28]) b.fill(move(box(0, 24, 3, 9, 1), x, -72, 1, a), CORAL); },
  // Cardboard box
  (b, d) => { const c = d ? '#6b4a46' : BROWN, e = d ? '#57393c' : '#8a5128'; b.fill(box(50, -56, 46, 40), c); b.fill(flat(27, -36, 73, -36, 80, -24, 60, -30, 50, -36), e); b.fill(flat(27, -36, 50, -36, 38, -26, 18, -24), e); b.fill(box(50, -56, 8, 40), e, { alpha: 0.5 }); },
];
const room = (b: Brush, mask: number, dark: boolean): void => {
  b.fill(box(0, 0, 160, 160), dark ? DIM : LIT);
  if (!dark) { b.fill(flat(-10, 80, 10, 80, 74, -80, -74, -80), '#ffeaae'); }
  b.fill(box(0, -77, 160, 8), dark ? DARK : BROWN);
  for (const k of [5, 0, 4, 2, 3, 6, 1]) if (mask >> k & 1) THINGS[k](b, dark);
};
const ICON: [number, number, number][] = [[46, -28, 1.35], [0, 78, 0.92], [-6, -30, 1.15], [50, 34, 1.15], [-50, -38, 1.15], [0, 62, 0.74], [-50, 48, 1.35]];
for (let k = 0; k < 7; k++) add('ic-' + k, 100, 92, (b) => { const [x, y, z] = ICON[k]; THINGS[k]({ fill: (p: Path, c: string, how?: { alpha?: number }) => b.fill(move(p, x * z, y * z, z), c, how) } as unknown as Brush, false); });

// ── Tails: the foot of the tail lies in the middle, so that it swings round it ──
const TAIL: Pt[] = pts(0, 0, 3, 18, -5, 38, 2, 56, 15, 64);
const FUR = ['#1f1626', '#c8752f', '#fffaf0', '#7d7f92', '#fffaf0'];
export const tail = (b: Brush, cat: number, x = 0, k = 1): void => {
  const at = (p: Path): Path => move(p, x, 0, k), c = FUR[cat];
  if (cat === 1) { for (const s of [-1, 1]) { const l = TAIL.map(([u, v]): Pt => [u * s + s * 11, v]); b.fill(at(rope(l, 15, 11)), INK); b.fill(at(rope(l, 10, 7)), c); for (const v of [14, 28, 42]) b.fill(at(box(s * 11 + (v === 14 ? s * 2 : v === 28 ? 0 : -s * 3), v, 13, 4, 1)), INK); } return; }
  b.fill(at(rope(TAIL, 20, 15)), INK); b.fill(at(ell(15, 64, 7.5)), INK);
  if (cat) { b.fill(at(rope(TAIL, 14, 10)), c); b.fill(at(ell(15, 64, 5)), c); }
  if (cat === 3) for (const v of [16, 30, 44]) b.fill(at(box(v === 30 ? 0 : 1, v, 14, 4, 1)), '#5b5d72');
  if (cat === 4) { b.fill(at(rope(TAIL.slice(3), 11, 10)), INK); b.fill(at(rope(TAIL.slice(0, 2), 14, 13)), '#d9812f'); b.fill(at(ell(15, 64, 5)), INK); }
};
for (let c = 0; c < 5; c++) add('tail-' + c, 76, 150, (b) => tail(b, c));

// ── The cats: heads that listen, and the whole cat when it has nowhere left to go ──
const EYE = ['#ffd24a', '#8fd46a', '#62b7dd', '#ffd24a', '#8fd46a'];
const head = (b: Brush, cat: number, mood: 0 | 1 | 2, x = 0, y = 0, k = 1): void => {
  const at = (p: Path): Path => move(p, x, y, k), c = FUR[cat], rim = cat ? INK : '#4a3a55', m = cat === 0 ? '#efe3ee' : INK, wide = cat === 2 ? 1.12 : 1;
  const skull = (g: number): Path => [curve(pts(-58 * wide - g, -6, -52 * wide - g, 26, -30, 40 + g, 0, 42 + g, 30, 40 + g, 52 * wide + g, 26, 58 * wide + g, -6, 40 * wide, -40 - g, 0, -48 - g, -40 * wide, -40 - g), true)];
  const ear = (s: number, g: number): Path => flat(s * (56 * wide + g), 14, s * (50 * wide + g * 0.7), 74 + g * 1.6, s * (12 - g), 38);
  for (const s of [-1, 1]) b.fill(at(ear(s, 4)), rim); b.fill(at(skull(4)), rim);
  for (const s of [-1, 1]) { b.fill(at(ear(s, 0)), cat === 4 ? (s < 0 ? '#d9812f' : INK) : c); b.fill(at(flat(s * 47 * wide, 26, s * 45 * wide, 58, s * 24, 38)), cat === 0 ? '#5b3a52' : '#f0a08c'); }
  b.fill(at(skull(0)), c);
  b.within(at(skull(0)), () => {
    if (cat === 1 || cat === 3) { const d = cat === 1 ? '#7d3f1c' : '#5b5d72'; for (const u of [-16, 0, 16]) b.fill(at(flat(u - 5, 46, u + 5, 46, u + 1.5, 18, u - 1.5, 18)), d); for (const s of [-1, 1]) for (const v of [2, -14]) b.fill(at(flat(s * 66, v + 7, s * 66, v - 5, s * 40, v - 1)), d); }
    if (cat === 4) { b.fill(at(lump(-70, 50, -10, 50, -8, 22, -26, 2, -66, 0)), '#d9812f'); b.fill(at(lump(70, 50, 14, 50, 16, 24, 34, 8, 66, 8)), INK); }
    b.fill(at(ell(0, -28, 24, 17)), cat === 0 ? '#33263c' : '#ffffff', { alpha: 0.7 });
  });
  for (const s of [-1, 1]) {
    if (mood === 1) { b.fill(at(rope(pts(s * 37, 3, s * 26, -5, s * 14, 1), 5, 5)), cat === 4 && s > 0 ? '#ffffff' : m); continue; }
    b.fill(at(ell(s * 26, 2, 14, mood === 2 ? 15 : 12)), cat === 0 ? '#120c18' : INK); b.fill(at(ell(s * 26, 2, 12, mood === 2 ? 13 : 10)), EYE[cat]); b.fill(at(ell(s * 26, 2, mood === 2 ? 3 : 4.5, mood === 2 ? 5 : 9)), INK); b.fill(at(ell(s * 26 - 4, 6, 2.4)), '#ffffff');
    if (mood === 0) b.fill(at(flat(s * 11, 9, s * 41, 15, s * 41, 20, s * 11, 20)), cat === 4 ? (s < 0 ? '#d9812f' : INK) : c);
  }
  b.fill(at(flat(-6, -15, 6, -15, 0, -22)), '#e4736a');
  b.fill(at(mood === 2 ? ell(0, -31, 5, 6) : rope(pts(-13, mood === 1 ? -26 : -30, -5, -31, 0, -24, 5, -31, 13, mood === 1 ? -26 : -30), 3, 3)), m);
  for (const s of [-1, 1]) for (const v of [0, 1]) b.fill(at(rope(pts(s * 28, -22 - v * 7, s * 62, -18 - v * 12), 2, 1)), cat === 0 ? '#8a7a92' : INK);
};
for (let c = 0; c < 5; c++) ['', '-smug', '-caught'].forEach((n, m) => add(`cat-${c}${n}`, 156, 140, (b) => head(b, c, m as 0 | 1 | 2, 0, -14)));
for (let c = 0; c < 5; c++) add('sit-' + c, 120, 136, (b) => {
  const f = FUR[c], rim = c ? INK : '#4a3a55', body = (g: number): Path => [curve(pts(-22 - g, 4, 22 + g, 4, 38 + g, -36, 34 + g, -62 - g, -34 - g, -62 - g, -38 - g, -36), true)];
  b.fill(rope(pts(26, -56, 52, -54, 54, -34, 44, -22), 16, 12), rim); b.fill(rope(pts(26, -56, 52, -54, 54, -34, 44, -22), 10, 7), f);
  b.fill(body(3), rim); b.fill(body(0), f);
  b.within(body(0), () => { if (c === 1 || c === 3) for (const v of [-16, -30, -44]) for (const s of [-1, 1]) b.fill(flat(s * 44, v + 5, s * 44, v - 5, s * 20, v), c === 1 ? '#7d3f1c' : '#5b5d72'); if (c === 4) b.fill(ell(28, -20, 24, 22), '#d9812f'); });
  for (const s of [-1, 1]) b.fill(ell(s * 13, -60, 12, 6), rim); for (const s of [-1, 1]) b.fill(ell(s * 13, -59, 9, 4.5), f);
  head(b, c, 2, 0, 24, 0.62);
});

// ── Small things ──
const paw = (b: Brush, x: number, y: number, k: number, c: string): void => { b.fill(ell(x, y - 3 * k, 7 * k, 5.6 * k), c); for (const [u, v] of [[-8, 4], [-3, 9], [3, 9], [8, 4]]) b.fill(ell(x + u * k, y + v * k, 2.9 * k, 3.6 * k), c); };
add('paw', 30, 30, (b) => paw(b, 0, 0, 1.3, INK)); add('paw-light', 40, 40, (b) => paw(b, 0, 0, 1.7, CREAM));
add('flap-h', 40, 56, (b) => { b.fill([[[-17, -26], [17, -26], ...curve(pts(17, 4, 12, 20, 0, 26, -12, 20, -17, 4))] as Pt[]], INK); b.fill([[[-12, -26], [12, -26], ...curve(pts(12, 4, 8, 16, 0, 21, -8, 16, -12, 4))] as Pt[]], CREAM); paw(b, 0, -4, 0.8, ORANGE); });
add('flap-v', 60, 40, (b) => { b.fill(box(0, 0, 56, 34, 8), INK); b.fill(box(0, 0, 46, 24, 5), CREAM); paw(b, 0, 0, 0.8, ORANGE); });
add('dried', 72, 34, (b) => { b.fill([curve(pts(-30, 0, -14, 11, 8, 10, 22, 0, 8, -9, -14, -11), true)], '#8fa7b8'); b.fill(flat(18, 0, 34, 12, 29, 0, 34, -11), '#8fa7b8'); b.fill([curve(pts(-28, -1, -14, -10, 8, -8, 20, 0, 0, -2), true)], '#dfe8ea'); b.fill(ell(-19, 2.5, 2.6), INK); });
add('ask-1', 34, 46, (b) => { b.fill(move(rope(TAIL, 22, 16), -4, -20, 0.62), LAMP); b.fill(ell(5, 20, 5), LAMP); }); add('ask-0', 34, 46, (b) => { b.fill(move(rope(TAIL, 22, 16), -4, -20, 0.62), '#5a4763'); b.fill(ell(5, 20, 5), '#5a4763'); });
add('yes', 56, 56, (b) => { b.fill(ell(0, 0, 25), GREEN); b.fill(rope(pts(-11, 0, -3, -9, 12, 10), 7, 7), CREAM); }); add('no', 56, 56, (b) => { b.fill(ell(0, 0, 25), CORAL); for (const a of [45, -45]) b.fill(move(box(0, 0, 27, 7, 3), 0, 0, 1, a), CREAM); });
add('bless', 80, 60, (b) => { for (const [a, l] of [[-40, 26], [-14, 32], [14, 32], [40, 26]]) b.fill(move(flat(-3, 8, 3, 8, 1.5, l, -1.5, l), 0, -20, 1, -a), LAMP); b.fill(ell(0, -18, 7, 5), LAMP); });
const ic = (name: string, f: (b: Brush) => void): void => add(name, 60, 60, f);
ic('i-pause', (b) => { for (const x of [-9, 9]) b.fill(box(x, 0, 10, 32, 2), CREAM); }); ic('i-back', (b) => b.fill(flat(12, 18, 12, -18, -16, 0), CREAM)); ic('i-next', (b) => b.fill(flat(-12, 18, -12, -18, 16, 0), CREAM));
ic('i-lock', (b) => { b.fill([curve(pts(-12, 0, -12, 14, 0, 22, 12, 14, 12, 0), false)], CREAM); b.fill(ell(0, 9, 6, 7), INK); b.fill(box(0, -8, 34, 24, 4), CREAM); });
add('hand', 76, 84, (b) => { const p: Path = [curve(pts(-6, 36, 6, 36, 8, 6, 26, 2, 30, -10, 24, -34, -14, -34, -28, -8, -20, -2, -8, -10), true)]; b.fill(move(p, 0, 0, 1.12), INK); b.fill(p, CREAM); });
add('star', 44, 44, (b) => { const p: Pt[] = []; for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 8 : 19; p.push([r * Math.cos(a), r * Math.sin(a)]); } b.fill([p], LAMP); });
add('fluff', 20, 20, (b) => b.fill(ell(0, 0, 8), CREAM));

// ── The evening ──
const sky = (b: Brush, low: number): void => {
  const c = ['#5b2947', '#8d3347', '#c4473f', '#e56f44', '#f3984f', '#f9bd66']; b.fill(box(0, 0, 900, 1600), c[0]);
  const top = 560, step = (top - low) / 5; for (let i = 1; i < 6; i++) { const y = top - (i - 1) * step; b.fill([[[-400, -800], [400, -800], ...curve(pts(400, y - 14, 200, y + 12, 0, y - 8, -200, y + 14, -400, y - 6), false, 8)] as Pt[]], c[i]); }
};
const roofs = (b: Brush, y: number, c: string, seed: number): void => { let x = -400, i = seed; while (x < 400) { const w = 60 + (i * 37) % 70, h = 40 + (i * 53) % 90; b.fill(box(x + w / 2, y + h / 2 - 60, w + 1, h + 120), c); if (i % 3 === 0) b.fill(flat(x - 6, y + h - 1, x + w + 6, y + h - 1, x + w / 2, y + h + 34), c); if (i % 4 === 1) b.fill(box(x + w * 0.7, y + h + 14, 12, 34), c); x += w; i++; } };
add('bg-play', 740, 1420, (b) => { sky(b, -80); b.fill(ell(210, 60, 120), '#ffe08c'); roofs(b, -60, '#a63c44', 3); roofs(b, -150, WINE, 8); b.fill(box(0, -440, 760, 560), INK); b.fill(box(0, -163, 760, 6), '#3a2a44'); }, 1);
add('bg-title', 740, 1420, (b) => { sky(b, -200); b.fill(ell(-190, 40, 130), '#ffe08c'); roofs(b, -160, '#a63c44', 5); roofs(b, -250, WINE, 2); b.fill(box(0, -550, 760, 420), INK); }, 1);
add('bg-street', 740, 1420, (b) => { sky(b, 330); b.fill(ell(220, 480, 70), '#ffe08c'); b.fill(box(0, -60, 760, 1000), '#a63c44'); for (let r = 0; r < 4; r++) { b.fill(box(0, 233 - r * 235, 760, 12), INK); b.fill(box(0, 214 - r * 235, 760, 28), '#8d3347'); } b.fill(box(0, -640, 760, 230), INK); }, 1);
add('bg-night', 740, 1420, (b) => { const c = ['#17152e', '#1f1d3d', '#2a2850', '#383463']; c.forEach((q, i) => b.fill(box(0, -i * 190 - 60 + (i ? 0 : 400), 760, i ? 1300 : 1500), q)); b.fill(ell(200, 420, 74), CREAM); for (const [x, y, r] of [[176, 446, 15], [222, 404, 20], [190, 388, 9], [236, 452, 8]]) b.fill(ell(x, y, r), '#ead6a8'); for (let i = 0; i < 46; i++) b.fill(ell((i * 173) % 720 - 360, 690 - (i * 97) % 640, 1.5 + i % 3), CREAM, { alpha: 0.8 }); roofs(b, -240, '#211b38', 4); b.fill(box(0, -550, 760, 420), INK); }, 1);

const made = new Set<string>();
const KINDS: Record<string, [string, string]> = { red: [CORAL, '#9c2a2c'], green: [GREEN, '#1a6a54'], lamp: ['#e8912c', '#a85c16'], dark: ['#5a4366', '#36263f'], plain: ['#8d3347', '#5b2032'], off: ['#3d2d47', '#2c2034'] };
export class Art {
  private tool;
  constructor(ctx: Ctx) { this.tool = paint(ctx); }
  make(name: string, w: number, h: number, k: number, draw: (b: Brush) => void): string {
    if (FILES.includes(name) || made.has(name)) return name;
    const b = new Brush(w, h, k); draw(b);
    this.tool.write(name, b.pixels(), { width: w, height: h }); made.add(name);
    return name;
  }
  need(name: string): string { const a = ART[name]; if (!a) throw new Error('no picture ' + name); return this.make(name, a.w, a.h, a.k, a.draw); }
  /** A plate cut from card: straight edges, one corner folded away. */
  sheet(w: number, h: number, color = CREAM): string { return this.make(`sheet-${w}-${h}-${color.slice(1)}`, w + 16, h + 20, w * h > 160000 ? 1.3 : 2, (b) => { const p = (d: number): Path => flat(-w / 2 + 12, h / 2 + d, w / 2, h / 2 + d, w / 2, -h / 2 + 12 + d, w / 2 - 12, -h / 2 + d, -w / 2, -h / 2 + d, -w / 2, h / 2 - 12 + d); b.fill(p(-7), '#120b18', { alpha: 0.5 }); b.fill(p(0), color); }); }
  button(w: number, h: number, kind: string): string { return this.make(`button-${kind}-${w}-${h}`, w + 8, h + 16, 2, (b) => { const [c, d] = KINDS[kind], p = (y: number, z: number): Path => flat(-w / 2 + 14, z, w / 2, z, w / 2, y + 14, w / 2 - 14, y, -w / 2, y, -w / 2, z - 14); b.fill(p(-h / 2 - 5, h / 2 - 8), d); b.fill(p(-h / 2 + 4, h / 2), c); }); }
  room(mask: number, dark: boolean): string { return this.make(`room-${mask}-${dark ? 'd' : 'l'}`, 160, 160, 1.6, (b) => room(b, mask, dark)); }
  /** Walls and roof round cols by rows rooms of w by h, walls of t. */
  house(cols: number, rows: number, w: number, h: number, t: number): string {
    const W = cols * w + (cols + 1) * t, H = rows * h + (rows + 1) * t;
    return this.make(`house-${cols}-${rows}`, W + 60, H + 170, 1.25, (b) => { const y = -85 + 0, top = y + H / 2; b.fill(box(0, y, W, H), INK); b.fill(flat(-W / 2 - 26, top - 2, W / 2 + 26, top - 2, W / 2 - 40, top + 78, -W / 2 + 40, top + 78), INK); b.fill(box(W / 2 - 100, top + 70, 44, 90), INK); b.fill(box(W / 2 - 100, top + 116, 58, 12), INK); b.fill(ell(0, top + 36, 24), '#ffdc80'); b.fill(box(0, top + 36, 4, 50), INK); b.fill(box(0, top + 36, 50, 4), INK); });
  }
  /** Which floor or which column: the whole house small, the rooms in question lit. */
  grid(cols: number, rows: number, kind: number): string { return this.make(`grid-${cols}-${rows}-${kind}`, 100, 92, 2, (b) => { const u = Math.min(17, 66 / rows - 3), v = Math.min(17, 84 / cols - 3), W = cols * (v + 3) + 3, H = rows * (u + 3) + 3; b.fill(box(0, -8, W, H), INK); b.fill(flat(-W / 2 - 6, H / 2 - 9, W / 2 + 6, H / 2 - 9, W / 2 - 8, H / 2 + 6, -W / 2 + 8, H / 2 + 6), INK); for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) b.fill(box(-W / 2 + 3 + v / 2 + c * (v + 3), -8 + H / 2 - 3 - u / 2 - r * (u + 3), v, u), (kind >= 20 ? rows - 1 - r === kind - 20 : c === kind - 10) ? CORAL : '#6d5877'); }); }
  /** A house of the street: 0 closed, 1 to be played, 2 found with a fish for help, 3 found. */
  mini(n: number, cols: number, rows: number, state: number, cat: number): string { return this.make(`mini-${n}-${state}`, 112, 170, 2, (b) => {
    const u = 19, v = 17, W = cols * (v + 4) + 8, H = rows * (u + 5) + 10, y0 = -84; b.fill(box(0, y0 + H / 2, W, H), INK); if (n % 3) b.fill(flat(-W / 2 - 7, y0 + H - 1, W / 2 + 7, y0 + H - 1, W / 2 - 12, y0 + H + 18, -W / 2 + 12, y0 + H + 18), INK); else b.fill(flat(-W / 2 - 7, y0 + H - 1, W / 2 + 7, y0 + H - 1, 0, y0 + H + 34), INK); b.fill(box(n % 2 ? W / 4 : -W / 4, y0 + H + 14, 9, 34), INK);
    const keep = (n * 7) % (cols * rows); for (let i = 0; i < cols * rows; i++) { const x = -W / 2 + 6 + v / 2 + (i % cols) * (v + 4), y = y0 + H - 7 - u / 2 - Math.floor(i / cols) * (u + 5), on = state === 1 || (state > 1 && i === keep); b.fill(box(x, y, v, u), on ? LIT : DIM); if (state === 1) tailBit(b, cat, x, y - u / 2); if (state > 1 && i === keep) { b.fill(ell(x, y - 4, 6, 5.5), FUR[cat] === INK ? INK : FUR[cat]); for (const s of [-1, 1]) b.fill(flat(x + s * 6, y - 3, x + s * 5, y + 6, x + s, y + 1), FUR[cat]); if (state === 3) for (const s of [-1, 1]) b.fill(ell(x + s * 2.4, y - 3.5, 1.3), cat === 0 ? LAMP : INK); else for (const s of [-1, 1]) b.fill(box(x + s * 2.6, y - 4, 3, 1), cat === 0 ? LAMP : INK); } }
  }); }
}
const tailBit = (b: Brush, cat: number, x: number, y: number): void => { b.fill(rope(pts(x, y, x + 1, y + 5, x - 1.5, y + 10, x + 2, y + 15), 4.5, 3.5), INK); if (cat) b.fill(rope(pts(x, y, x + 1, y + 5, x - 1.5, y + 10, x + 2, y + 15), 2.6, 2), FUR[cat]); };
