// Everything that is seen in After You, Please. Each thing has one name; `art.get(name)` gives a picture for it: the file of
// that name if there is one (have.ts), otherwise the painting below. Look: a printed poster of the nineteen-fifties. Flat
// colours, hard edges, no outlines, no soft shadows; every body is split into a lit side and a dark side by one cut.

import type { Ctx } from '../../../engine/api/core';
import { paint, type Paint } from '../../../engine/api/paint';
import { box, mix, oval, rgb, Sheet, smooth, type Mask, type Pt, type RGB } from './brush';
import { HAVE } from './have';

export const C = { night: '#2a1330', plum: '#44204a', mid: '#5f2f60', pale: '#8a5a86', cream: '#fdf0d2', must: '#f7b733', amber: '#e88a2a', rose: '#ef6f6c', wine: '#a83a4b', teal: '#2aa198', deep: '#12636b', mint: '#a9dccb', ink: '#24102a', skin: '#f6c59a' };
const hex = (c: RGB): string => '#' + c.map((v) => Math.round(Math.max(0, Math.min(255, v))).toString(16).padStart(2, '0')).join('');
const blend = (a: string, b: string, k: number): string => hex(mix(rgb(a), rgb(b), k));
const dark = (c: string, k = 0.28): string => blend(c, C.night, k);

/** A flat shape, its right part in shade: the cut runs through x = at, leaning a little. */
function cut(s: Sheet, p: Pt[], tone: string, at = 0, lean = 0.18, k = 0.28): Mask {
  const m = s.area(p); s.lay(m, tone); s.lay(s.area([[at + 400 * lean, 400], [900, 400], [900, -400], [at - 400 * lean, -400]]), dark(tone, k), { within: m }); return m;
}
const flat = (s: Sheet, p: Pt[], tone: string, within?: Mask): void => { s.fill(p, tone, within ? { within: within } : {}); };
const line = (s: Sheet, p: Pt[], w: number, tone: string, within?: Mask): void => { s.lay(s.line(p, w), tone, within ? { within: within } : {}); };
const flip = (p: Pt[], k: number): Pt[] => p.map(([x, y]) => [x * k, y]);

// ───────── the guests: feet at -58, four figures, from the front with a hat or from behind with a scarf ─────────

/** Outline of the coat, height of the shoulders, size of the head. */
const BODY: { coat: Pt[]; neck: number; head: number }[] = [
  { coat: [[-20, -50], [20, -50], [14, 14], [-14, 14]], neck: 14, head: 15 },
  { coat: smooth([[-30, -50], [30, -50], [36, -24], [22, 6], [-22, 6], [-36, -24]]), neck: 4, head: 17 },
  { coat: [[-29, -50], [29, -50], [7, 2], [-7, 2]], neck: 0, head: 18 },
  { coat: [[-27, -50], [27, -50], [31, 8], [-31, 8]], neck: 8, head: 16 },
];
const feet = (s: Sheet, tone: string): void => { for (const k of [-1, 1]) flat(s, oval(k * 11, -52, 9, 6), k < 0 ? tone : dark(tone)); };
const HAT = ['#e2574c', '#f7b733', '#ef8f7a', '#f0a04b'], COAT = ['#f7b733', '#e2574c', '#f3a183', '#c8434e'];
function hat(s: Sheet, i: number, y: number, r: number): void {
  const tone = HAT[i];
  if (i === 0) { cut(s, [[-r * 0.72, y + 4], [r * 0.72, y + 4], [r * 0.82, y + 34], [-r * 0.82, y + 34]], tone); flat(s, box(0, y + 9, r * 1.5, 6), C.cream); cut(s, box(0, y + 4, r * 2.7, 6), tone); }
  if (i === 1) { cut(s, oval(0, y + 3, r * 0.95, r * 0.95, 0, 0, 180), tone); flat(s, box(0, y + 6, r * 1.9, 5), C.wine); cut(s, oval(0, y + 2, r * 1.55, 5), tone); }
  if (i === 2) { cut(s, smooth([[-r * 1.3, y + 4], [-r * 1.1, y + 17], [r * 0.5, y + 19], [r * 1.25, y + 8], [r * 0.9, y]]), tone); flat(s, box(-2, y + 21, 5, 8), dark(tone)); }
  if (i === 3) { cut(s, [[-r * 0.7, y + 3], [r * 0.7, y + 3], [r * 0.45, y + 20], [-r * 0.45, y + 20]], tone); flat(s, box(0, y + 7, r * 1.35, 5), C.cream); cut(s, oval(0, y + 2, r * 1.9, 6), tone); }
}
/** The neighbour's guest, coming down towards us. */
const front = (i: number, yawn: boolean) => (s: Sheet): void => {
  const { coat, neck, head: r } = BODY[i], tone = COAT[i], y = neck + r * 0.78; feet(s, C.night); const m = cut(s, coat, tone);
  if (i === 0) for (const v of [-6, -20, -34]) flat(s, oval(-4, v, 2.4), C.cream); if (i === 1) { flat(s, [[-9, 10], [9, 10], [0, -22]], C.cream, m); flat(s, [[-3, 4], [3, 4], [0, -16]], C.night, m); } if (i === 2) for (const v of [-20, -34, -48]) line(s, [[-40, v], [40, v]], 4, C.cream, m); if (i === 3) { line(s, [[0, 10], [0, -52]], 3, dark(tone, 0.5), m); for (const k of [-1, 1]) flat(s, box(k * 15, -30, 11, 9), dark(tone, 0.45), m); }
  cut(s, oval(0, y, r), C.skin, 3); const e = r * 0.42;
  if (yawn) { for (const k of [-1, 1]) line(s, oval(k * e, y + 2, 4, 3, 0, 20, 160), 2.4, C.ink); flat(s, oval(0, y - 7, 5, 6.5), C.wine); } else { for (const k of [-1, 1]) { flat(s, oval(k * e, y + 1, 2.8, 3.4), C.ink); line(s, [[k * e - 4.5, y + 5.4], [k * e + 4.5, y + 5.4]], 2.2, C.ink); } line(s, [[-4, y - 7], [4, y - 7]], 2.4, C.ink); }
  if (i === 1) flat(s, smooth([[-9, y - 5], [0, y - 2], [9, y - 5], [0, y - 7]]), C.night); if (i === 2) for (const k of [-1, 1]) flat(s, oval(k * 10, y - 5, 3.4, 2.6), C.rose);
  hat(s, i, y + r * 0.42, r);
};
const HAIR = ['#7a3b2e', '#f1d9b0', '#3a1c3a', '#c96f3a'], OWN = ['#2aa198', '#4fb7c4', '#7cc8a4', '#1d7f8c'];
export const SUITS = ['pyjama', 'tails', 'rain', 'cook'] as const;
/** The player's guest, walking away from us. */
const back = (i: number, suit: number, yawn: boolean) => (s: Sheet): void => {
  const { coat, neck, head: r } = BODY[i], tone = [OWN[i], '#cfe6f2', '#33304f', '#5fbf5a', '#fbf3e4'][suit + 1], y = neck + r * 0.78, side = i % 2 ? 1 : -1; feet(s, suit === 0 ? C.rose : C.night);
  if (yawn) for (const k of [-1, 1]) { line(s, [[k * 16, neck - 6], [k * 32, neck + 14], [k * 26, neck + 34]], 9, k < 0 ? tone : dark(tone)); flat(s, oval(k * 26, neck + 36, 6), C.skin); }
  const m = cut(s, coat, tone);
  if (suit < 0) { line(s, [[0, neck - 6], [0, -54]], 2.6, dark(tone, 0.5), m); line(s, [[-20, -18], [20, -18]], 5, dark(tone, 0.42), m); }
  if (suit === 0) for (let x = -36; x < 40; x += 12) line(s, [[x, 20], [x, -60]], 4, '#7fb2d6', m); if (suit === 1) { flat(s, [[-5, -14], [5, -14], [0, -56]], C.plum, m); for (const k of [-1, 1]) flat(s, oval(k * 6, -14, 2.4), C.must); }
  if (suit === 2) { line(s, [[-40, -30], [40, -30]], 4, C.cream, m); flat(s, oval(0, -8, 6), C.cream); } if (suit === 3) { line(s, [[-40, -16], [40, -16]], 5, C.mint, m); line(s, [[0, -16], [side * 10, -34]], 4, C.mint, m); line(s, [[0, -16], [side * -6, -36]], 4, C.mint, m); }
  if (suit === 2) { cut(s, smooth([[-r * 1.2, neck - 2], [-r * 1.1, y + 6], [0, y + r * 1.35], [r * 1.1, y + 6], [r * 1.2, neck - 2]]), tone); } else {
    for (const k of [-1, 1]) flat(s, oval(k * r * 0.98, y - 2, 4, 5), k < 0 ? C.skin : dark(C.skin)); cut(s, oval(0, y + 1, r), HAIR[i], 3); if (i === 2) for (const k of [-1, 1]) cut(s, oval(k * 15, y + 12, 7), HAIR[2], k * 15 + 2); if (i === 0) line(s, [[0, y + r], [6, y + r + 7]], 3, HAIR[0]);
  }
  if (suit === 0) { cut(s, [[-r * 1.02, y + 2], [r * 1.02, y + 2], [side * 24, y + 34]], '#7fb2d6'); flat(s, oval(side * 24, y + 34, 5.5), C.cream); } if (suit === 3) { for (const x of [-10, 0, 10]) cut(s, oval(x, y + 24, 10), C.cream, 4); cut(s, box(0, y + 11, r * 1.7, 14), C.cream); }
  // The scarf is what tells them apart.
  cut(s, box(0, neck + 1, r * 1.75, 10, 4), C.cream, 3); cut(s, [[side * 4, neck], [side * 14, neck], [side * 17, neck - 28], [side * 5, neck - 28]], C.cream, side * 10); line(s, [[side * 6, neck - 20], [side * 16, neck - 20]], 4, C.rose);
};

// ───────── the sixteen neighbours, head and shoulders ─────────

type Face = { coat: string; hair: string; skin?: string; w?: number; h?: number; over?: (s: Sheet, f: Face) => void; under?: (s: Sheet, f: Face) => void; eyes?: 'dot' | 'glass' | 'thin'; mouth?: number };
const bob = (s: Sheet, f: Face, w = 46, low = -34, top = 52): void => { cut(s, smooth([[-w, low], [-w - 2, 18], [-26, top], [26, top], [w + 2, 18], [w, low]]), f.hair, 6); };
const fringe = (s: Sheet, f: Face, y = 14): void => { cut(s, smooth([[-34, y - 4], [-34, 34], [0, 50], [34, 34], [34, y - 4], [10, y + 6], [-14, y + 4]]), f.hair, 6); };
const FACES: Face[] = [
  { coat: C.teal, hair: '#3a1c3a', w: 32, h: 34, under: (s, f) => { for (const k of [-1, 1]) cut(s, oval(k * 34, 36, 17), f.hair, k * 34 + 4); }, over: (s, f) => { fringe(s, f, 12); for (const k of [-1, 1]) flat(s, box(k * 24, 26, 8, 14, 3), C.rose); }, mouth: 1 },
  { coat: C.rose, hair: '#7a3b2e', under: (s, f) => bob(s, f, 42), over: (s) => { cut(s, smooth([[-44, 8], [-38, 44], [0, 58], [38, 44], [44, 8], [0, 26]]), C.must, 6); for (const [x, y] of [[-22, 30], [0, 42], [22, 30]]) flat(s, oval(x, y, 4), C.cream); flat(s, [[34, 4], [54, -8], [48, 12]], dark(C.must)); }, mouth: 1 },
  { coat: '#7cae5a', hair: '#8a7a6a', skin: '#d99a6c', over: (s) => { cut(s, smooth([[-26, 18], [-20, 50], [20, 50], [26, 18]]), '#e9c06a', 6); cut(s, oval(0, 20, 62, 11), '#e9c06a', 6); flat(s, box(0, 28, 50, 7), C.wine); for (let i = 0; i < 5; i++) flat(s, oval(28 + Math.cos(i * 1.257) * 8, 32 + Math.sin(i * 1.257) * 8, 5), C.rose); flat(s, oval(28, 32, 4.5), C.must); }, mouth: 0 },
  { coat: '#cfe6f2', hair: '#33304f', under: (s, f) => { cut(s, oval(26, 46, 18), f.hair, 30); }, over: (s, f) => { fringe(s, f); flat(s, box(36, 24, 7, 24, 2), C.must); flat(s, box(36, 14, 3, 6), C.wine); }, mouth: 1 },
  { coat: '#9a5a3c', hair: '#c96f3a', w: 23, h: 46, over: (s, f) => { cut(s, smooth([[-24, 24], [-22, 52], [4, 60], [24, 46], [24, 24], [0, 34]]), f.hair, 5); line(s, [[14, 14], [44, 34]], 5, C.must); flat(s, [[42, 37], [47, 31], [54, 42]], C.cream); }, eyes: 'thin', mouth: 0 },
  { coat: C.cream, hair: '#24102a', over: (s, f) => { cut(s, smooth([[-36, 8], [-38, 36], [-8, 56], [30, 50], [37, 8], [24, 30], [-12, 32]]), f.hair, 6); for (const k of [-1, 1]) flat(s, flip(smooth([[1, -14], [14, -10], [30, -2], [18, -18]]), k), f.hair); line(s, [[-10, 38], [22, 46]], 3, C.pale); }, mouth: 0 },
  { coat: C.wine, hair: '#24102a', skin: '#e8b48c', w: 29, h: 40, under: (s, f) => { cut(s, oval(0, 62, 18), f.hair, 4); }, over: (s, f) => { fringe(s, f, 20); for (const k of [-1, 1]) flat(s, oval(k * 31, -12, 6), C.must); }, mouth: 1 },
  { coat: C.deep, hair: '#e6e0ea', skin: '#e0a57c', w: 36, h: 36, over: (s, f) => { cut(s, smooth([[-36, -4], [-30, -44], [0, -62], [30, -44], [36, -4], [16, -14], [-16, -14]]), f.hair, 5); line(s, [[-7, -24], [7, -24]], 4, C.wine); for (const k of [-1, 1]) line(s, [[k * 7, 14], [k * 22, 17]], 6, f.hair); } },
  { coat: C.must, hair: '#5a3a2a', over: (s, f) => { cut(s, [[-38, 8], [-46, 30], [-30, 34], [-28, 54], [-8, 46], [8, 60], [18, 44], [40, 48], [36, 26], [40, 8], [18, 24], [-14, 26]], f.hair, 6); }, eyes: 'glass', mouth: 1 },
  { coat: '#4a6fa5', hair: '#c96f3a', w: 27, h: 42, over: (s, f) => { cut(s, box(0, 16, 58, 18), f.hair, 6); cut(s, smooth([[-34, 22], [-32, 46], [0, 56], [34, 46], [34, 22]]), '#4a6fa5', 6); cut(s, [[-36, 26], [36, 26], [54, 14], [-20, 16]], dark('#4a6fa5', 0.3), 10); flat(s, oval(0, 42, 6), C.must); }, mouth: 1 },
  { coat: '#7d4a8f', hair: '#a83a4b', under: (s, f) => bob(s, f, 44, -30), over: (s, f) => { fringe(s, f, 10); for (const k of [-1, 1]) line(s, [[k * 18, -50], [k * 24, -78]], 9, C.must); for (const y of [-58, -68]) for (const k of [-1, 1]) line(s, [[k * 18, y], [k * 25, y - 1]], 2.4, C.ink); }, mouth: 0 },
  { coat: '#b9a4d6', hair: '#e6e0ea', w: 34, h: 34, under: (s, f) => { for (const [x, y] of [[-36, 8], [36, 8], [-32, 30], [32, 30], [-15, 46], [15, 46], [0, 50]]) cut(s, oval(x, y, 15), f.hair, x + 4); }, eyes: 'glass', mouth: 1 },
  { coat: '#3e4a6b', hair: '#6b5a5a', skin: '#d99a6c', w: 38, h: 38, over: (s) => { cut(s, [[-42, 24], [42, 24], [50, 48], [-50, 48]], '#3e4a6b', 6); flat(s, [[-40, 24], [40, 24], [34, 12], [-34, 12]], C.ink); flat(s, [[0, 46], [8, 38], [0, 28], [-8, 38]], C.must); }, mouth: -1 },
  { coat: '#d8d3c2', hair: '#33304f', w: 28, h: 40, over: (s, f) => { cut(s, smooth([[-30, 12], [-30, 44], [0, 54], [30, 44], [30, 12], [22, 32], [-10, 30]]), f.hair, 6); cut(s, [[-29, -6], [29, -6], [20, -38], [-20, -38]], C.cream, 6); line(s, [[-28, -6], [-36, 6]], 2.4, C.cream); line(s, [[28, -6], [36, 6]], 2.4, C.pale); }, eyes: 'thin' },
  { coat: C.cream, hair: '#24102a', skin: '#e8a77e', w: 40, h: 36, over: (s) => { for (const x of [-26, 0, 26]) cut(s, oval(x, 58, 21), C.cream, x + 6); cut(s, box(0, 34, 72, 26), C.cream, 8); flat(s, oval(0, -12, 7, 5), C.rose); }, mouth: 1 },
  { coat: C.ink, hair: '#ffffff', w: 28, h: 42, over: (s, f) => { cut(s, smooth([[-31, 8], [-33, 38], [-6, 58], [28, 48], [32, 8], [22, 32], [-12, 34]]), f.hair, 6); for (const k of [-1, 1]) { line(s, smooth([[k * 6, 13], [k * 18, 18], [k * 33, 4]], false), 5.5, f.hair); flat(s, [[0, -58], [k * 17, -49], [k * 17, -67]], k < 0 ? C.rose : dark(C.rose)); } }, eyes: 'thin', mouth: 1 },
];
const portrait = (i: number, sleep: boolean) => (s: Sheet): void => {
  const f = FACES[i], w = f.w ?? 33, h = f.h ?? 38, skin = f.skin ?? C.skin, gap = w * 0.45; cut(s, smooth([[-62, -92], [-52, -58], [-20, -46], [20, -46], [52, -58], [62, -92]]), f.coat, 8); f.under?.(s, f); cut(s, box(0, -42, 20, 24), skin, 0); cut(s, smooth([[-w, 4], [-w * 0.72, h * 0.86], [0, h], [w * 0.72, h * 0.86], [w, 4], [w * 0.62, -h * 0.82], [0, -h], [-w * 0.62, -h * 0.82]]), skin, 6);
  for (const k of [-1, 1]) if (sleep) line(s, oval(k * gap, 2, 7, 5, 0, 200, 340), 3, C.ink); else if (f.eyes === 'thin') line(s, [[k * gap - 6, 2], [k * gap + 6, 2]], 4, C.ink); else { flat(s, oval(k * gap, 1, 4.2, 5.4), C.ink); line(s, [[k * gap - 7, 8], [k * gap + 7, 8]], 2.6, C.ink); }
  if (f.eyes === 'glass') { for (const k of [-1, 1]) line(s, oval(k * gap, 1, 12), 3, C.wine); line(s, [[-4, 2], [4, 2]], 3, C.wine); }
  flat(s, [[-1, 0], [4, -11], [-4, -11]], dark(skin, 0.2)); const y = -h * 0.55, v = f.mouth ?? 0; if (sleep) flat(s, oval(0, y, 5, 4), C.wine); else line(s, smooth([[-8, y + v * 3], [0, y - v * 2], [8, y + v * 3]], false), 3, C.wine); f.over?.(s, f);
};

// ───────── things ─────────

const shoe = (s: Sheet, x: number, y: number, k: number, tone: string): void => { cut(s, smooth([[x - 14 * k, y - 6 * k], [x - 14 * k, y + 10 * k], [x - 5 * k, y + 10 * k], [x + 2 * k, y + 2 * k], [x + 15 * k, y], [x + 16 * k, y - 7 * k]], true, 5), tone, x); };
const icon = (how: (s: Sheet) => void): [number, number, number, (s: Sheet) => void] => [100, 100, 1.6, how];
/** A house front with rows of windows; `lit` says which burn. */
function front16(s: Sheet, x: number, y: number, w: number, h: number, tone: string, cols: number, rows: number, lit: (n: number) => boolean): void {
  flat(s, box(x, y, w, h), tone); const cw = w / cols, ch = h / rows; for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const px = x - w / 2 + cw * (c + 0.5), py = y + h / 2 - ch * (r + 0.5), on = lit(r * cols + c); flat(s, box(px, py, cw * 0.46, ch * 0.56), on ? C.must : dark(tone, 0.35)); if (on) flat(s, [[px, py + ch * 0.28], [px + cw * 0.23, py + ch * 0.28], [px + cw * 0.23, py - ch * 0.28], [px - cw * 0.1, py - ch * 0.28]], C.amber); }
}
export const PAINTINGS: Record<string, [w: number, h: number, k: number, how: (s: Sheet) => Generator<undefined> | void]> = {
  // The alley, seen while playing: a lamp at each end throws its wedge of light.
  lane: [720, 1280, 1, function* (s) { s.lay(s.all(), C.night); yield; flat(s, [[-40, 640], [40, 640], [420, -60], [-420, -60]], '#35193b'); yield; flat(s, [[-30, -640], [30, -640], [420, 40], [-420, 40]], '#3d1d42'); yield; for (const k of [-1, 1]) { flat(s, flip([[360, 640], [300, 640], [330, 200], [330, -260], [292, -640], [360, -640]], k), '#1f0d24'); yield; } }],
  // The title: two doors facing each other across the alley.
  doors: [720, 1280, 1, function* (s) {
    s.lay(s.all(), C.plum); yield; flat(s, [[-360, 640], [360, 640], [360, 320], [-360, 200]], C.night); yield;
    front16(s, -250, 60, 220, 760, C.deep, 2, 5, (n) => n === 3); yield; front16(s, 250, 60, 220, 760, C.wine, 2, 5, (n) => n === 2 || n === 7); yield;
    flat(s, [[-360, -210], [360, -210], [360, -640], [-360, -640]], C.mid); yield; flat(s, [[-200, -210], [-120, -210], [250, -640], [-330, -640]], C.amber); yield; flat(s, [[120, -210], [200, -210], [330, -640], [-250, -640]], '#c96a2c'); yield; flat(s, [[-120, -210], [120, -210], [0, -352]], C.mid); yield; flat(s, [[-1, -352], [250, -640], [-250, -640]], C.must); yield;
    for (const k of [-1, 1]) { flat(s, box(k * 200, -90, 128, 250), k < 0 ? '#0b464d' : '#7d2437'); flat(s, box(k * 200, -98, 104, 230), C.must); flat(s, flip([[148, 17], [200, 17], [230, -213], [148, -213]], k), C.amber); flat(s, box(k * 200, -212, 150, 12), C.cream); yield; }
  }],
  // The house of sixteen windows.
  house: [720, 1280, 1, function* (s) { s.lay(s.all(), C.night); yield; flat(s, [[-360, 640], [-360, 470], [-240, 560], [-120, 470], [0, 560], [120, 470], [240, 560], [360, 470], [360, 640]], '#1b0b1f'); yield; flat(s, [[-352, 452], [352, 452], [352, -640], [-352, -640]], C.wine); yield; flat(s, [[120, 452], [352, 452], [352, -640], [-150, -640]], '#8d2f45'); yield; for (let r = 0; r < 5; r++) { flat(s, box(0, 440 - r * 234, 704, 14), '#c8505a'); yield; } }],
  // The night after: everything dark, one umbrella by the door.
  dark: [720, 1280, 1, function* (s) { s.lay(s.all(), '#170a1c'); yield; front16(s, -190, 80, 300, 820, '#1d2b3d', 3, 6, () => false); yield; front16(s, 190, 40, 300, 740, '#2f1830', 3, 5, () => false); yield; flat(s, [[-360, -330], [360, -330], [360, -640], [-360, -640]], '#2a1330'); yield; flat(s, box(0, -210, 120, 240), '#12636b'); flat(s, box(0, -330, 150, 10), C.pale); yield; }],
  pantry: [720, 1280, 1, function* (s) { s.lay(s.all(), C.deep); yield; flat(s, [[60, 640], [360, 640], [360, -640], [-240, -640]], '#0e545c'); yield; for (const y of [300, -30, -360]) { flat(s, box(0, y - 8, 720, 24), C.amber); flat(s, box(0, y - 26, 720, 12), dark(C.amber, 0.45)); yield; } }],
  'tile-0': [100, 100, 1, (s) => { flat(s, box(0, 0, 97, 97), '#6d3a6c'); flat(s, [[48, 48], [48, -48], [-48, -48]], '#673567'); }], 'tile-1': [100, 100, 1, (s) => { flat(s, box(0, 0, 97, 97), '#7c4678'); flat(s, [[48, 48], [48, -48], [-48, -48]], '#764172'); }],
  pot: [100, 120, 1.6, (s) => { for (const [x, y, a] of [[-18, 30, 35], [18, 30, -35], [0, 40, 0], [-30, 12, 62], [30, 12, -62]]) cut(s, oval(x, y, 9, 22, a), '#4caf7a', x + 2); cut(s, [[-26, 8], [26, 8], [19, -46], [-19, -46]], C.rose, 4); cut(s, box(0, 8, 62, 13), C.rose, 5); for (const [x, y] of [[-16, 38], [16, 44], [2, 24]]) { flat(s, oval(x, y, 7), C.cream); flat(s, oval(x, y, 3), C.must); } }],
  mat: [100, 100, 1.6, (s) => { for (const k of [-1, 1]) for (let i = -3; i <= 3; i++) line(s, [[k * 40, i * 9], [k * 47, i * 9]], 3, C.must); const m = cut(s, box(0, 0, 82, 62, 4), C.teal, 12); for (const x of [-26, 0, 26]) line(s, [[x - 9, 12], [x, 0], [x - 9, -12]], 5, C.mint, m); }],
  gate: [100, 26, 1, (s) => { flat(s, box(0, 0, 100, 26), C.must); flat(s, [[10, 13], [50, 13], [50, -13], [-10, -13]], C.amber); }],
  spot: [100, 100, 1.4, (s) => { flat(s, box(0, 0, 90, 90, 8), C.must); flat(s, [[40, 45], [45, 40], [45, -45], [-36, -45]], '#f0a62c'); }], ask: [110, 110, 1.4, (s) => { for (const a of [0, 1, 2, 3]) { const [u, v] = [[-1, 1], [1, 1], [1, -1], [-1, -1]][a]; line(s, [[u * 24, v * 48], [u * 48, v * 48], [u * 48, v * 24]], 6, C.must); } }],
  print: [30, 30, 2, (s) => { flat(s, oval(-6, 4, 4, 7), C.must); flat(s, oval(6, -4, 4, 7), C.must); }],
  shoe: icon((s) => { shoe(s, 0, -2, 2.5, C.plum); line(s, [[-32, 20], [-14, 20]], 6, C.wine); }), lost: icon((s) => { flat(s, oval(0, 0, 47), C.cream); shoe(s, 0, -4, 2, C.pale); line(s, [[-30, -28], [30, 28]], 9, C.wine); }),
  scarf: icon((s) => { cut(s, [[-24, 8], [-4, 8], [-12, -42], [-34, -42]], C.cream, 40); cut(s, [[4, 8], [24, 8], [34, -36], [12, -36]], '#e9d6b4', 60); line(s, [[-33, -32], [-10, -32]], 7, C.rose); line(s, [[13, -26], [32, -26]], 7, C.rose); cut(s, smooth([[-36, 24], [-20, 34], [20, 34], [36, 24], [30, 4], [0, -4], [-30, 4]]), C.cream, 8); flat(s, oval(0, 20, 20, 8), C.wine); }), hat: icon((s) => { cut(s, oval(0, -4, 27, 32, 0, 0, 180), C.must, 5); flat(s, box(0, 0, 54, 9), C.wine); cut(s, oval(0, -8, 44, 10), C.must, 5); }),
  quick: icon((s) => { shoe(s, -4, -16, 1.5, C.rose); shoe(s, 14, 12, 1.5, C.rose); line(s, [[-40, 4], [-24, 4]], 5, C.pale); line(s, [[-40, 18], [-18, 18]], 5, C.pale); }), tea: icon((s) => { line(s, oval(28, -6, 13, 13, 0, -90, 90), 6, C.cream); cut(s, smooth([[-30, 10], [30, 10], [22, -26], [-22, -26]], true, 4), C.cream, 6); flat(s, oval(0, 9, 28, 6), C.amber); cut(s, oval(0, -32, 38, 6), C.teal, 6); for (const x of [-10, 10]) line(s, smooth([[x, 20], [x + 6, 30], [x - 2, 40]], false), 4, C.pale); }), own: icon((s) => { cut(s, box(-8, 0, 54, 62, 4), C.teal, 4); cut(s, oval(26, 0, 14, 31), C.mint, 26); flat(s, oval(26, 0, 7, 18), C.deep); for (const y of [-16, 0, 16]) line(s, [[-28, y], [-12, y]], 5, C.mint); }),
  sweet: icon((s) => { cut(s, smooth([[-30, -20], [-26, 14], [0, 30], [26, 14], [30, -20]]), C.cream, 6); cut(s, box(0, -22, 70, 12, 5), C.rose, 6); for (const [x, y] of [[-12, 4], [8, 14], [12, -6]]) flat(s, oval(x, y, 4.5), C.wine); }), bell: icon((s) => { cut(s, box(0, 0, 58, 78, 10), C.must, 8); flat(s, oval(0, 6, 17), C.cream); cut(s, oval(0, 6, 11), C.rose, 2); line(s, [[-14, -26], [14, -26]], 5, C.wine); }), 'bell-0': icon((s) => { s.lay(s.line([...box(0, 0, 54, 74, 10), [27, 27]], 4), C.pale); s.lay(s.line(oval(0, 6, 13), 4), C.pale); }),
  left: icon((s) => { line(s, [[16, 30], [-16, 0], [16, -30]], 14, C.ink); }), bars: icon((s) => { for (const x of [-15, 15]) line(s, [[x, 26], [x, -26]], 14, C.ink); }), undo: icon((s) => { line(s, oval(2, -4, 26, 24, 0, -120, 120), 11, C.ink); flat(s, [[-34, 18], [-4, 40], [-4, -2]], C.ink); }), lock: icon((s) => { line(s, oval(0, 8, 16, 20, 0, 0, 180), 8, C.pale); flat(s, box(0, -14, 50, 40, 5), C.pale); }), turn: icon((s) => { line(s, [[-30, 18], [30, 18]], 9, C.ink); flat(s, [[20, 36], [44, 18], [20, 0]], C.ink); line(s, [[30, -18], [-30, -18]], 9, C.ink); flat(s, [[-20, -36], [-44, -18], [-20, 0]], C.ink); }),
  finger: [90, 110, 1.8, (s) => { cut(s, smooth([[-12, 44], [-2, 50], [8, 42], [9, 6], [28, 2], [34, -16], [26, -44], [-14, -44], [-34, -12], [-26, -4], [-12, -14]], true, 6), C.cream, 8); cut(s, box(6, -46, 48, 12), C.rose, 10); }], umbrella: [120, 200, 1.4, (s) => { line(s, smooth([[0, 80], [0, -70], [-10, -86], [-24, -72]], false), 7, C.must); cut(s, [[-15, 62], [15, 62], [5, -40], [-5, -40]], C.rose, 2); cut(s, [[-15, 62], [15, 62], [0, 84]], C.rose, 2); }],
  'win-1': [160, 200, 1.2, (s) => { flat(s, box(0, 0, 158, 196), C.cream); const m = s.area(box(0, 4, 138, 172)); s.lay(m, C.must); flat(s, [[10, 90], [80, 90], [80, -90], [-40, -90]], C.amber, m); }], 'win-0': [160, 200, 1.2, (s) => { flat(s, box(0, 0, 158, 196), '#c98f8f'); const m = s.area(box(0, 4, 138, 172)); s.lay(m, '#3a2450'); flat(s, [[10, 90], [80, 90], [80, -90], [-40, -90]], '#301c44', m); }], 'win-x': [160, 200, 1.2, (s) => { flat(s, box(0, 0, 158, 196), '#6f2337'); const m = s.area(box(0, 4, 138, 172)); s.lay(m, '#551a2c'); for (let y = -76; y <= 84; y += 16) line(s, [[-70, y], [70, y]], 3, '#6f2337', m); }],
};
for (let i = 0; i < 4; i++) { PAINTINGS['g' + i] = [110, 130, 1.8, front(i, false)]; PAINTINGS[`g${i}-yawn`] = [110, 130, 1.8, front(i, true)]; for (let q = -1; q < 4; q++) { const n = q < 0 ? 'm' + i : `m${i}-${SUITS[q]}`; PAINTINGS[n] = [110, 130, 1.8, back(i, q, false)]; if (q < 0) PAINTINGS[n + '-yawn'] = [110, 130, 1.8, back(i, q, true)]; } }
for (let i = 0; i < 16; i++) { PAINTINGS['who-' + i] = [150, 170, 1.6, portrait(i, false)]; PAINTINGS[`who-${i}-sleep`] = [150, 170, 1.6, portrait(i, true)]; }

const PLATES: Record<string, [face: string, side: string]> = { button: ['#e7b7c0', '#d99fae'], main: [C.must, '#ee9f2b'], dark: ['#1e0d23', '#271230'], paper: [C.cream, '#f6e3bb'], card: [C.cream, '#f3dcae'], up: [C.must, '#ee9f2b'], mine: [C.deep, '#0e545c'], theirs: [C.wine, '#93303f'], none: [C.mid, '#57295a'] };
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
  /** A flat plate with one corner cut off and one slanting fold. */
  plate(kind: string, w: number, h: number): string {
    w = Math.round(w / 4) * 4; h = Math.round(h / 4) * 4; const name = `plate-${kind}-${w}-${h}`; if (made.has(name)) return name; made.add(name);
    const s = new Sheet(w + 12, h + 12, 1.3), [face, side] = PLATES[kind] ?? PLATES.button, c = Math.min(18, h * 0.22), p = (d: number, x = 0, y = 0): Pt[] => [[-w / 2 + d + x, h / 2 - d + y], [w / 2 - c + x, h / 2 - d + y], [w / 2 - d + x, h / 2 - c + y], [w / 2 - d + x, -h / 2 + d + y], [-w / 2 + c + x, -h / 2 + d + y], [-w / 2 + d + x, -h / 2 + c + y]];
    if (kind !== 'dark') s.fill(p(2, 4, -4), '#170a1c'); const m = s.area(p(2)); s.lay(m, face); s.fill([[w * 0.3, h], [w, h], [w, -h], [w * 0.08, -h]], side, { within: m });
    this.write.write(name, s.pixels(), { width: w + 12, height: h + 12 }); return name;
  }
}
