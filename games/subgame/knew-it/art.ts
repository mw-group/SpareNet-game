// Everything that is seen in Knew You'd Go There. Each thing has one name; `art.get(name)` gives a picture for it: the file
// of that name if there is one (have.ts), otherwise the painting below. Look: a cheap two-drum print. Three inks, cobalt,
// coral and yellow, on cool white paper; where two lie over each other a fourth colour comes out by itself; greys are dots;
// the colours never sit quite where the pen line is.

import type { Ctx } from '../../../engine/api/core';
import { paint, type Paint } from '../../../engine/api/paint';
import { box, dice, oval, rgb, shaky, Sheet, smooth, type Mask, type Pt } from './brush';
import { HAVE } from './have';

export const C = { paper: '#f3f6f2', blue: '#2a48c8', coral: '#ff5d52', sun: '#ffd12e', ink: '#1f2f8f', dark: '#1b2263', pink: '#ffc3bb', sky: '#c5d0f4', cream: '#fff0b8' };

/** Dots of an ink in a slanting net; `k` 0 to 1 is how dark. */
const net = (ink: string, k: number, step = 7) => { const c = rgb(ink), r = step * Math.sqrt(k / Math.PI); return (x: number, y: number): [number, number, number, number] => { const u = (x + y) * 0.7071, v = (x - y) * 0.7071, a = u - Math.round(u / step) * step, b = v - Math.round(v / step) * step; return [c[0], c[1], c[2], Math.max(0, Math.min(1, (r - Math.hypot(a, b)) * 1.6 + 0.5))]; }; };
const off = (p: Pt[], dx = 3, dy = -3): Pt[] => p.map(([x, y]) => [x + dx, y + dy]);
const flip = (p: Pt[], k: number): Pt[] => p.map(([x, y]) => [x * k, y]);
/** An ink laid flat, a little beside its line. */
const ink = (s: Sheet, p: Pt[], tone: string, o: { off?: boolean; within?: Mask } = {}): void => { s.over(s.area(o.off === false ? p : off(p)), tone, o.within); };
const dots = (s: Sheet, p: Pt[], tone: string, k: number, o: { step?: number; within?: Mask } = {}): void => { s.lay(s.area(p), net(tone, k, o.step), o.within ? { within: o.within } : {}); };
const white = (s: Sheet, p: Pt[]): Mask => { const m = s.area(p); s.lay(m, C.paper); return m; };
/** The pen: not quite even, not quite straight. */
function pen(s: Sheet, p: Pt[], w = 4, o: { closed?: boolean; tone?: string; seed?: number } = {}): void { const q = shaky(o.closed ? [...p, p[0]] : p, 0.9, o.seed ?? 3, 30); s.lay(s.line(q, (t) => w * (0.84 + 0.24 * Math.sin(t * 17 + (o.seed ?? 3)))), o.tone ?? C.ink); }
const shape = (s: Sheet, p: Pt[], tone: string | null, w = 4, seed = 3): void => { white(s, p); if (tone) ink(s, p, tone); pen(s, p, w, { closed: true, seed: seed }); };

// ───────── people: from the chest up ─────────

export interface Face { w: number; h: number; hair: number; tint: string; coat: string; net?: string; hat?: number; beard?: number; glass?: boolean; ring?: boolean; brow?: number; nose?: number; old?: boolean }
export type Mood = 'calm' | 'glad' | 'sour';
const NAMED: Face[] = [
  { w: 62, h: 62, hair: 0, tint: C.blue, coat: C.sun, nose: 0 }, // the boy of the house
  { w: 72, h: 70, hair: 3, tint: C.sky, coat: C.coral, beard: 1, nose: 2, old: true, brow: 1 }, // counts beans
  { w: 52, h: 68, hair: 9, tint: C.coral, coat: C.blue, net: C.sun, nose: 1 }, // the apprentice
  { w: 58, h: 70, hair: 1, tint: C.blue, coat: C.coral, glass: true, nose: 1, brow: 1 }, // keeps the books
  { w: 56, h: 76, hair: 6, tint: C.blue, coat: C.sky, beard: 3, nose: 1 }, // the polite tailor
  { w: 68, h: 72, hair: 3, tint: C.blue, coat: C.sun, hat: 1, beard: 2, nose: 2 }, // the ferryman
  { w: 60, h: 64, hair: 2, tint: C.coral, coat: C.sun, net: C.blue, nose: 0 }, // one of the twins
  { w: 58, h: 80, hair: 6, tint: C.blue, coat: C.blue, beard: 1, nose: 2, brow: 1, old: true }, // the storyteller
  { w: 76, h: 72, hair: 8, tint: C.blue, coat: C.coral, nose: 2, brow: 2 }, // carries water
  { w: 60, h: 74, hair: 3, tint: C.blue, coat: C.sky, hat: 2, nose: 1, beard: 3 }, // the night watchman
  { w: 74, h: 70, hair: 3, tint: C.blue, coat: C.paper, hat: 3, nose: 2, brow: 1 }, // the cook
  { w: 54, h: 80, hair: 5, tint: C.blue, coat: C.coral, net: C.blue, nose: 1, brow: 2 }, // the puppeteer
  { w: 60, h: 64, hair: 2, tint: C.coral, coat: C.coral, net: C.blue, nose: 0 }, // both twins
  { w: 58, h: 74, hair: 6, tint: C.coral, coat: C.blue, hat: 4, beard: 3, nose: 1, brow: 1 }, // the conjurer
  { w: 58, h: 74, hair: 4, tint: C.blue, coat: C.blue, net: C.coral, ring: true, nose: 1 }, // the mistress of the house
];
function stranger(n: number): Face { const r = dice(n * 7919 + 13), pick = <T>(a: T[]): T => a[Math.floor(r() * a.length)]; r(); return { w: 52 + r() * 24, h: 62 + r() * 18, hair: Math.floor(r() * 10), tint: pick([C.blue, C.coral, C.sun, C.sky, C.blue]), coat: pick([C.blue, C.coral, C.sun, C.sky, C.pink]), ...(r() < 0.45 ? { net: pick([C.blue, C.coral, C.sun]) } : {}), ...(r() < 0.35 ? { hat: 1 + Math.floor(r() * 5) } : {}), ...(r() < 0.35 ? { beard: 1 + Math.floor(r() * 3) } : {}), glass: r() < 0.3, ring: r() < 0.25, brow: Math.floor(r() * 3), nose: Math.floor(r() * 3) }; }
export const faceOf = (n: number): Face => n < 100 ? NAMED[n] : stranger(n - 100);

/** Hair behind the head, and in front of it. */
function behind(s: Sheet, f: Face, y: number): void {
  const { w, h, tint } = f; if (f.hair === 1) shape(s, oval(0, y + h + 18, 26, 24), tint); if (f.hair === 2) for (const k of [-1, 1]) shape(s, oval(k * (w + 16), y - 8, 18, 34, k * 12), tint, 4, 5 + k); if (f.hair === 4) { shape(s, smooth([[-w - 16, y - h * 0.7], [-w - 14, y + h * 0.5], [0, y + h + 12], [w + 14, y + h * 0.5], [w + 16, y - h * 0.7]]), tint); shape(s, oval(w * 0.5, y + h + 14, 24, 20, 20), tint); } if (f.hair === 5) shape(s, smooth([[-w - 18, y - h - 16], [-w - 10, y + h * 0.6], [0, y + h + 10], [w + 10, y + h * 0.6], [w + 18, y - h - 16], [w * 0.4, y - h * 0.8], [-w * 0.4, y - h * 0.8]]), tint); if (f.hair === 7) for (const [x, v] of [[-1, 0.1], [1, 0.1], [-0.95, 0.55], [0.95, 0.55]]) shape(s, oval(x * (w + 6), y + v * h, 22), tint, 4, 3 + x * 2);
}
function hairOf(s: Sheet, f: Face, y: number): void {
  const { w, h, tint } = f, t = y + h; let p: Pt[] | null = null;
  if (f.hair === 0) p = smooth([[-w - 6, y + 2], [-w - 4, y + h * 0.6], [0, t + 14], [w + 4, y + h * 0.6], [w + 6, y + 6], [w * 0.5, y + 32], [-w * 0.5, y + 32]]); if (f.hair === 1 || f.hair === 4) p = smooth([[-w - 4, y + 6], [-w * 0.8, t - 6], [0, t + 8], [w * 0.8, t - 6], [w + 4, y + 6], [w * 0.55, y + h * 0.55], [0, y + h * 0.72], [-w * 0.55, y + h * 0.55]]); if (f.hair === 2 || f.hair === 5) p = smooth([[-w - 4, y + 10], [-w * 0.7, t], [0, t + 9], [w * 0.7, t], [w + 4, y + 10], [w * 0.4, y + h * 0.38], [0, y + h * 0.7], [-w * 0.4, y + h * 0.38]]);
  if (f.hair === 6) p = smooth([[-w - 3, y + 4], [-w * 0.9, t - 8], [-w * 0.2, t + 14], [w * 0.8, t], [w + 4, y + 4], [w * 0.7, y + h * 0.56], [-w * 0.35, y + h * 0.66]]); if (f.hair === 7) { for (const [x, v] of [[-0.7, 0.86], [-0.25, 1.05], [0.25, 1.05], [0.7, 0.86]]) shape(s, oval(x * w, y + v * h, 23), tint, 4, 7 + x * 9); } if (f.hair === 8) p = [[-w - 4, y + 14], [-w - 10, t - 10], [-w * 0.6, t - 2], [-w * 0.4, t + 22], [-w * 0.05, t + 4], [w * 0.3, t + 24], [w * 0.55, t], [w + 8, t - 4], [w + 4, y + 14], [w * 0.5, y + h * 0.5], [-w * 0.4, y + h * 0.56]]; if (f.hair === 9) { p = smooth([[-w - 3, y + 12], [-w * 0.75, t], [0, t + 10], [w * 0.75, t], [w + 3, y + 12], [w * 0.6, y + h * 0.45], [-w * 0.2, y + h * 0.6]]); }
  if (p) shape(s, p, tint); if (f.hair === 9) shape(s, smooth([[-w * 0.6, t + 2], [-w * 0.9, t + 28], [-w * 0.3, t + 22]]), tint, 4, 9); if (f.hair === 3) for (const k of [-1, 1]) shape(s, oval(k * (w + 1), y + 6, 12, 18), tint, 3.4, 4 + k);
  const m = f.hat ?? 0, b = y + h * 0.58; if (m === 1) { shape(s, smooth([[-w * 0.62, b + 6], [-w * 0.4, t + 22], [w * 0.4, t + 22], [w * 0.62, b + 6]]), C.sun); shape(s, oval(0, b + 8, w * 1.75, 15), C.sun); for (const k of [-0.5, 0, 0.5]) pen(s, [[k * w, b + 14], [k * w * 0.7, t + 14]], 2, { seed: 4 + k }); } if (m === 2) { shape(s, smooth([[-w - 6, b], [-w - 2, t + 12], [0, t + 24], [w + 2, t + 12], [w + 6, b]]), C.blue); shape(s, smooth([[-w - 4, b + 8], [w + 4, b + 8], [w + 30, b - 6], [0, b - 12]]), C.coral); }
  if (m === 3) { shape(s, smooth([[-w * 0.8, b + 30], [-w - 18, t + 30], [-w * 0.4, t + 58], [w * 0.4, t + 58], [w + 18, t + 30], [w * 0.8, b + 30]]), null); shape(s, box(0, b + 18, w * 1.8, 34), null); dots(s, box(0, b + 18, w * 1.8, 34), C.blue, 0.2); } if (m === 4) { shape(s, [[-w * 0.72, b + 8], [-w * 0.8, t + 56], [w * 0.8, t + 56], [w * 0.72, b + 8]], C.blue); ink(s, box(0, b + 20, w * 1.4, 16), C.coral, { off: false }); shape(s, oval(0, b + 6, w * 1.35, 11), C.blue); } if (m === 5) { shape(s, smooth([[-w - 8, b - 6], [-w * 0.9, t + 6], [0, t + 20], [w * 0.9, t + 6], [w + 8, b - 6], [0, b + 14]]), C.coral); for (const [x, v] of [[-0.5, 10], [0, 26], [0.5, 10]]) s.fill(oval(x * w, b + 10 + v, 6), C.paper); }
}
const face = (f: Face, mood: Mood) => function* (s: Sheet): Generator<undefined> {
  const { w, h } = f, y = 24; behind(s, f, y); yield; const coat = smooth([[-138, -168], [-118, -96], [-44, -66], [44, -66], [118, -96], [138, -168]]), m = white(s, coat); ink(s, coat, f.coat, { within: m }); if (f.net) dots(s, coat, f.net, 0.34, { step: 15, within: m }); pen(s, coat, 4.4); if (f.coat === C.paper) dots(s, box(0, -140, 60, 90), C.blue, 0.12); yield;
  const neck = box(0, -62, 42, 46); shape(s, neck, null); dots(s, neck, C.coral, 0.34, { step: 6 }); pen(s, [[-40, -68], [0, -104], [40, -68]], 4); for (const k of [-1, 1]) { shape(s, oval(k * (w + 2), y - 4, 12, 17), C.pink, 4, 8 + k); if (f.ring) shape(s, oval(k * (w + 4), y - 30, 7), C.sun, 3); }
  const head = smooth([[-w, y + 6], [-w * 0.82, y + h * 0.72], [0, y + h], [w * 0.82, y + h * 0.72], [w, y + 6], [w * 0.72, y - h * 0.68], [0, y - h], [-w * 0.72, y - h * 0.68]]); const hm = white(s, head); s.lay(hm, C.pink, { alpha: 0.42 }); dots(s, smooth([[w * 0.35, y + h], [w * 1.2, y + h], [w * 1.2, y - h], [-w * 0.2, y - h * 1.05], [w * 0.5, y - h * 0.4]]), C.coral, 0.3, { step: 6, within: hm }); pen(s, head, 4.4, { closed: true, seed: 6 }); yield;
  for (const k of [-1, 1]) dots(s, oval(k * w * 0.6, y - 20, 15, 11), C.coral, mood === 'calm' ? 0.4 : 0.75, { step: 6 });
  if (f.beard === 2) { const p = smooth([[-w * 0.9, y - 14], [-w * 0.7, y - h - 8], [0, y - h - 34], [w * 0.7, y - h - 8], [w * 0.9, y - 14], [w * 0.4, y - 28], [-w * 0.4, y - 28]]); shape(s, p, f.tint === C.blue ? C.sky : f.tint); } if (f.beard === 1) shape(s, smooth([[-14, y - h + 14], [0, y - h - 46], [14, y - h + 14]]), C.sky);
  const e = w * 0.42, ey = y + 8; for (const k of [-1, 1]) {
    if (mood === 'glad') pen(s, oval(k * e, ey - 4, 12, 12, 0, 20, 160), 5); else if (mood === 'sour') pen(s, k < 0 ? [[-e - 10, ey + 8], [-e + 9, ey], [-e - 10, ey - 8]] : [[e + 10, ey + 8], [e - 9, ey], [e + 10, ey - 8]], 5); else { s.fill(oval(k * e, ey, 6.4, 8), C.dark); s.fill(oval(k * e - 2, ey + 3, 2), C.paper); }
    const b = f.brow ?? 0, by = ey + 23 + (mood === 'glad' ? 6 : 0); if (b < 2 || mood === 'glad') pen(s, smooth([[k * (e - 12), by], [k * e, by + 6], [k * (e + 13), by]], false), b ? 6 : 4, { tone: f.old ? C.blue : C.ink }); else pen(s, [[k * (e - 12), by - 4], [k * (e + 13), by + 5]], 7);
  }
  if (f.glass) { for (const k of [-1, 1]) pen(s, oval(k * e, ey, 20), 4, { closed: true, tone: C.coral }); pen(s, [[-e + 20, ey + 2], [e - 20, ey + 2]], 4, { tone: C.coral }); }
  const n = f.nose ?? 1, ny = y - 12; if (n === 0) pen(s, oval(0, ny, 5, 4, 0, 200, 340), 4); if (n === 1) pen(s, smooth([[2, ny + 16], [9, ny - 2], [-2, ny - 5]], false), 4); if (n === 2) { shape(s, oval(0, ny, 14, 11), C.pink, 3.8); } const my = y - h * 0.62;
  if (mood === 'glad') { const p = smooth([[-24, my + 8], [0, my + 4], [24, my + 8], [14, my - 14], [-14, my - 14]]); s.fill(p, C.dark); s.fill(oval(0, my - 9, 12, 6), C.coral); pen(s, p, 3.4, { closed: true }); } else if (mood === 'sour') pen(s, smooth([[-18, my - 2], [-9, my + 4], [0, my - 3], [9, my + 4], [18, my - 3]], false), 5); else pen(s, smooth([[-13, my + 2], [0, my - 2], [13, my + 2]], false), 4.6);
  if (f.beard === 3) for (const k of [-1, 1]) shape(s, flip(smooth([[1, my + 12], [18, my + 15], [40, my + 4], [22, my + 3]]), k), f.tint === C.sun ? C.coral : f.tint, 3, 5 + k); yield; hairOf(s, f, y);
  if (mood === 'sour') { const p = smooth([[w + 16, y + h + 4], [w + 26, y + h - 20], [w + 16, y + h - 30], [w + 6, y + h - 20]]); shape(s, p, C.sky, 3.4); } if (mood === 'glad') for (const a of [40, 62, 84]) { const u = Math.cos(a * Math.PI / 180), v = Math.sin(a * Math.PI / 180); pen(s, [[u * (w + 34), y + v * (h + 34)], [u * (w + 52), y + v * (h + 52)]], 5, { tone: C.coral, seed: a }); }
};

// ───────── things ─────────

type Row = [w: number, h: number, k: number, how: (s: Sheet) => Generator<undefined> | void];
const icon = (how: (s: Sheet) => void): Row => [100, 100, 1.6, how];
const slip = (s: Sheet, w: number, h: number, tone: string | null): Mask => { const p: Pt[] = [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2 - h * 0.24], [w / 2 - h * 0.24, h / 2], [-w / 2, h / 2]], m = white(s, p); if (tone) ink(s, p, tone, { within: m }); pen(s, p, 3.6, { closed: true }); pen(s, [[w / 2 - h * 0.24, h / 2], [w / 2 - h * 0.24, h / 2 - h * 0.24], [w / 2, h / 2 - h * 0.24]], 3); return m; };
/** The room behind the person: a yellow wall in dots, a shelf, a window. */
const room = (wall: string, extra: number) => function* (s: Sheet): Generator<undefined> {
  s.lay(s.all(), C.paper, { tooth: 0.12 }); yield; ink(s, [[-360, 640], [360, 640], [360, 236], [-360, 236]], wall, { off: false }); yield; dots(s, [[-360, 640], [360, 640], [360, 236], [-360, 236]], C.coral, 0.1, { step: 13 }); yield;
  if (extra === 0) { const w = box(-270, 430, 150, 170); shape(s, w, null); dots(s, w, C.blue, 0.24, { step: 8 }); shape(s, oval(-300, 456, 24), C.coral, 3.4); pen(s, [[-270, 514], [-270, 346]], 4); pen(s, [[-344, 430], [-196, 430]], 4); } if (extra === 1) { for (let i = 0; i < 5; i++) { shape(s, box(-320 + i * 66, 590, 50, 76), i % 2 ? C.pink : C.sky, 3.4, i); pen(s, [[-334 + i * 66, 604], [-308 + i * 66, 604]], 3); pen(s, [[-334 + i * 66, 590], [-312 + i * 66, 590]], 3); } } yield;
  const t: Pt[] = [[-370, 240], [370, 240], [370, -650], [-370, -650]]; s.fill(t, C.coral); yield; dots(s, [[-370, 240], [370, 240], [370, 196], [-370, 196]], C.blue, 0.42, { step: 9 }); yield; for (let i = 0; i < 7; i++) pen(s, [[-360, 150 - i * 128], [-140 + (i * 173) % 300, 146 - i * 128], [360, 152 - i * 128]], 2.4, { tone: '#e2443f', seed: i }); pen(s, [[-360, 240], [360, 240]], 5); yield;
};
export const PAINTINGS: Record<string, Row> = {
  room: [720, 1280, 1, room(C.sun, 1)], hall: [720, 1280, 1, room(C.sky, 0)],
  // The page behind lists: a grid as in a school book.
  page: [720, 1280, 1, function* (s) { s.lay(s.all(), C.paper, { tooth: 0.12 }); yield; for (let i = -8; i <= 8; i++) { s.lay(s.line([[i * 44, 640], [i * 44, -640]], 1.6), C.sky); } yield; for (let i = -15; i <= 15; i++) s.lay(s.line([[-360, i * 44], [360, i * 44]], 1.6), C.sky); yield; ink(s, [[-360, 640], [360, 640], [360, 512], [-360, 528]], C.sun, { off: false }); yield; dots(s, [[-360, -470], [360, -500], [360, -640], [-360, -640]], C.coral, 0.4, { step: 12 }); yield; }],
  // The cloth over the table, when the thing changes hands.
  cloth: [720, 1280, 1, function* (s) { s.fill([[-360, 640], [360, 640], [360, -640], [-360, -640]], C.blue); yield; for (let j = -13; j <= 13; j++) { for (let i = -7; i <= 7; i++) s.fill(oval(i * 52 + (j % 2 ? 26 : 0), j * 50, 9), (i + j) % 5 ? C.paper : C.sun); yield; } }],
  you: icon((s) => { const p = oval(0, 0, 40); shape(s, p, C.sun, 4.4); dots(s, oval(3, -3, 38), C.coral, 0.34, { step: 9, within: s.area(p) }); for (const [x, y] of [[-14, 12], [14, 10], [0, -14]]) s.fill(oval(x, y, 5.4), C.ink); }),
  they: icon((s) => { const p = box(0, 0, 74, 74, 9); shape(s, p, C.blue, 4.4); for (const x of [-17, 17]) for (const y of [-17, 17]) s.fill(oval(x, y, 5.6), C.paper); pen(s, box(0, 0, 56, 56, 5), 2.6, { closed: true, tone: C.sky }); }),
  cell: icon((s) => { const p = box(0, 0, 96, 96, 4); white(s, p); pen(s, p, 3, { closed: true, tone: C.blue, seed: 11 }); }), 'cell-b': icon((s) => { const p = box(0, 0, 96, 96, 4); white(s, p); dots(s, p, C.blue, 0.1, { step: 9 }); pen(s, p, 3, { closed: true, tone: C.blue, seed: 14 }); }), gone: icon((s) => { const p = box(0, 0, 90, 90, 4); s.lay(s.area(p), net(C.ink, 0.3, 8)); }), pick: icon((s) => { pen(s, box(0, 0, 90, 90, 8), 8, { closed: true, tone: C.coral }); }),
  slip: [100, 80, 1.6, (s) => { const m = slip(s, 88, 62, C.sun); for (const y of [10, -2, -14]) s.lay(s.line([[-30, y], [22 - (y + 14) * 0.7, y + 1]], 3), C.blue, { alpha: 0.35, within: m }); }], mine: [100, 80, 1.6, (s) => { slip(s, 88, 62, C.pink); pen(s, [[-24, 2], [-8, -14], [26, 16]], 5, { tone: C.coral }); }], cross: icon((s) => { pen(s, [[-26, 26], [26, -26]], 9, { tone: C.coral }); pen(s, [[26, 26], [-26, -26]], 9, { tone: C.coral, seed: 5 }); }),
  boom: [160, 160, 1.5, (s) => { const p: Pt[] = []; for (let i = 0; i < 24; i++) { const a = i * Math.PI / 12, r = i % 2 ? 48 : 74; p.push([Math.cos(a) * r, Math.sin(a) * r]); } shape(s, p, C.sun, 4.4); dots(s, oval(0, 0, 40), C.coral, 0.4, { step: 8 }); }],
  more: icon((s) => { for (const [x, y, t] of [[-10, 14, C.sun], [0, 0, C.pink], [10, -14, C.sun]] as [number, number, string][]) { const p = box(x, y, 60, 40, 3); shape(s, p, t, 3.6, x + 20); } pen(s, [[-6, -14], [24, -14]], 3); }), rubber: icon((s) => { const p: Pt[] = [[-36, -10], [8, 26], [36, 6], [-8, -30]]; shape(s, p, C.coral, 4.4); const q: Pt[] = [[-36, -10], [-12, 10], [16, -11], [-8, -30]]; shape(s, q, C.sky, 4); for (const [x, y] of [[-30, -32], [24, -32], [34, -22]]) s.fill(oval(x, y, 3), C.ink); }), ask: icon((s) => { const p = smooth([[-38, 8], [-24, 34], [16, 36], [38, 14], [28, -12], [-2, -16], [-20, -34], [-18, -12]]); shape(s, p, C.sun, 4.4); pen(s, smooth([[-10, 18], [0, 26], [12, 18], [2, 6], [2, 0]], false), 5); s.fill(oval(2, -8, 3.6), C.ink); }),
  bun: icon((s) => { const p = smooth([[-34, -16], [-28, 14], [0, 28], [28, 14], [34, -16]]); shape(s, p, null, 4.4); dots(s, smooth([[4, 26], [28, 14], [34, -16], [8, -16]]), C.coral, 0.36, { step: 7 }); s.fill(oval(0, 14, 7), C.coral); pen(s, [[-38, -18], [38, -18]], 5); }), book: icon((s) => { shape(s, box(0, 0, 62, 76, 5), C.blue, 4.4); shape(s, box(4, 8, 36, 24, 3), C.sun, 3.4); for (const y of [-26, -8, 10, 28]) pen(s, [[-38, y], [-24, y]], 4); pen(s, [[-6, 10], [14, 10]], 3); }),
  left: icon((s) => { pen(s, [[16, 30], [-16, 0], [16, -30]], 13); }), bars: icon((s) => { for (const x of [-15, 15]) pen(s, [[x, 26], [x, -26]], 13, { seed: x }); }), lock: icon((s) => { pen(s, oval(0, 8, 16, 20, 0, 0, 180), 7); shape(s, box(0, -14, 50, 40, 5), C.sky); }), tick: icon((s) => { pen(s, [[-24, 0], [-6, -20], [28, 24]], 11, { tone: C.coral }); }), dot: icon((s) => { s.fill(oval(0, 0, 20), C.ink); }), 'pip-you': icon((s) => { const p = oval(0, 0, 30); s.fill(p, C.paper); pen(s, p, 5, { closed: true }); }), 'pip-they': icon((s) => { const p = box(0, 0, 58, 58, 8); s.fill(p, C.paper); pen(s, p, 5, { closed: true }); }),
  finger: [90, 110, 1.8, (s) => { shape(s, smooth([[-12, 44], [-2, 50], [8, 42], [9, 6], [28, 2], [34, -16], [26, -44], [-14, -44], [-34, -12], [-26, -4], [-12, -14]], true, 6), null, 4.4); shape(s, box(6, -46, 48, 12, 3), C.coral, 3.4); }], pencil: [60, 160, 1.6, (s) => { shape(s, box(0, 10, 26, 104, 2), C.sun, 4); shape(s, [[-13, -42], [13, -42], [0, -72]], null, 4); s.fill([[-4, -62], [4, -62], [0, -72]], C.ink); shape(s, box(0, 66, 26, 14, 3), C.coral, 4); }],
  // What can stand on the table.
  'set-0': [120, 140, 1.6, (s) => { pen(s, smooth([[0, -8], [-6, 26], [-22, 50]], false), 4); pen(s, smooth([[2, -8], [8, 22], [22, 38]], false), 4); for (const [x, y, t] of [[-24, 50, C.coral], [22, 40, C.sun], [0, 34, C.coral]] as [number, number, string][]) { for (let i = 0; i < 5; i++) s.fill(oval(x + Math.cos(i * 1.257) * 9, y + Math.sin(i * 1.257) * 9, 7.4), t); s.fill(oval(x, y, 4.4), C.ink); } shape(s, smooth([[-14, -6], [-28, -34], [-18, -62], [18, -62], [28, -34], [14, -6]]), C.blue); }],
  'set-1': [120, 140, 1.6, (s) => { s.lay(s.area([[-40, 34], [40, 34], [58, -64], [-58, -64]]), net(C.sun, 0.3, 8)); pen(s, [[0, 20], [0, -58]], 5); shape(s, [[-22, 58], [22, 58], [42, 18], [-42, 18]], C.coral); shape(s, oval(0, -60, 28, 8), C.blue); }],
  'set-2': [120, 140, 1.6, (s) => { shape(s, box(0, -28, 92, 66, 8), C.sun); dots(s, box(0, -28, 88, 62, 8), C.coral, 0.3, { step: 12 }); shape(s, box(0, 12, 100, 20, 6), C.blue); shape(s, oval(0, 30, 10, 9), C.coral); }],
  'set-3': [120, 140, 1.6, (s) => { shape(s, smooth([[-48, -58], [-46, -26], [-16, -8], [30, -16], [48, -44], [44, -60]]), C.coral); shape(s, oval(-26, 6, 25, 22), C.coral); for (const x of [-34, -18]) s.fill(oval(x, 10, 3.6), C.dark); pen(s, smooth([[-34, -4], [-26, -8], [-18, -4]], false), 3.6); for (const k of [-1, 1]) shape(s, oval(-26 + k * 20, 28, 8), C.coral, 3.4); pen(s, smooth([[46, -40], [58, -24], [50, -14]], false), 5); }],
};
for (let i = 0; i < 15; i++) for (const m of ['calm', 'glad', 'sour'] as Mood[]) PAINTINGS[`f${i}-${m}`] = [300, 340, 1.3, face(NAMED[i], m)];
for (let i = 0; i < 42; i++) for (const m of ['calm', 'glad', 'sour'] as Mood[]) PAINTINGS[`f${100 + i}-${m}`] = [300, 340, 1.3, face(stranger(i), m)];

const PLATES: Record<string, [face: string, net: string, k: number]> = { button: [C.paper, C.blue, 0.1], main: [C.sun, C.coral, 0.16], dark: [C.dark, C.blue, 0.4], paper: [C.paper, C.paper, 0], bubble: [C.paper, C.paper, 0], blue: [C.sky, C.blue, 0.12], coral: [C.pink, C.coral, 0.2] };
/** Pictures live as long as the game does, not only for a scene. */
const made = new Set<string>(), begun = new Map<string, { s: Sheet; g: Generator<undefined> }>();
export class Art {
  private write: Paint;
  constructor(ctx: Ctx) { this.write = paint(ctx); }
  has(name: string): boolean { return !!HAVE[name] || made.has(name); }
  /** Paints a little of a picture; true when it is finished. */
  part(name: string, ms: number): boolean {
    if (this.has(name)) return true; const [w, h, k, how] = PAINTINGS[name]; let b = begun.get(name);
    if (!b) { const s = new Sheet(w, h, k), g = how(s); if (!g) { this.keep(name, s); return true; } b = { s: s, g: g }; begun.set(name, b); }
    const end = Date.now() + ms; do if (b.g.next().done) { this.keep(name, b.s); begun.delete(name); return true; } while (Date.now() < end); return false;
  }
  private keep(name: string, s: Sheet): void { const [w, h] = PAINTINGS[name]; made.add(name); this.write.write('p-' + name, s.pixels(), { width: w, height: h }); }
  get(name: string): string { if (HAVE[name]) return name; this.part(name, 1e9); return 'p-' + name; }
  /** A printed label: pen line round it, a coral shadow of the second drum beside it. */
  plate(kind: string, w: number, h: number): string {
    w = Math.round(w / 4) * 4; h = Math.round(h / 4) * 4; const name = `plate-${kind}-${w}-${h}`; if (made.has(name)) return name; made.add(name);
    const s = new Sheet(w + 24, h + 24, 1.3), [tone, dot, k] = PLATES[kind] ?? PLATES.button, r = Math.min(kind === 'bubble' ? 34 : 14, h * 0.3), p = box(0, 0, w - 4, h - 4, r); if (kind !== 'dark') s.fill(off(p, 7, -7), kind === 'main' ? C.coral : C.blue); s.fill(p, tone); if (k) dots(s, box(0, -h * 0.25, w - 6, h * 0.5 - 4, 6), dot, k, { step: 8, within: s.area(p) }); if (kind !== 'dark') pen(s, p, 4, { closed: true, seed: (w * 7 + h) % 13 + 1 });
    this.write.write(name, s.pixels(), { width: w + 24, height: h + 24 }); return name;
  }
}
