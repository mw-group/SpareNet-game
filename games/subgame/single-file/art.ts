// Everything that is seen in Single File. Each thing has one name; `art.get(name)` gives a picture for it: the file of that
// name if there is one (have.ts), otherwise the painting below. Look: fat cartoon stickers, one thick dark line, two tones.

import type { Ctx } from '../../../engine/api/core';
import { paint, type Paint } from '../../../engine/api/paint';
import { box, dice, mix, oval, rgb, run, Sheet, smooth, type Pt, type Tone } from './brush';
import { HAVE } from './have';

/** Ink, cream, our warm yellow, persimmon, their cool blue, leaf, plum. */
export const C = { ink: '#33263a', cream: '#fff6e0', sun: '#ffc64a', fire: '#ee7440', cool: '#5f8fa3', leaf: '#7fae5c', plum: '#7b5a86', skin: '#ffd3ab', grey: '#8d8494' };

const LINE = 5;
/** A flat shape with a thick line round it, a darker side below right and a light one above left. */
function toon(s: Sheet, p: Pt[], tone: string, o: { line?: number; flat?: boolean; shift?: number } = {}): void {
  const a = s.area(p), w = o.line ?? LINE, d = o.shift ?? 7, c = rgb(tone);
  s.lay(s.line([...p, p[0]], w * 2), C.ink); s.lay(a, tone);
  if (!o.flat) { const dark = s.area(p, p.map(([x, y]) => [x - d, y + d] as Pt)); s.lay(dark, mix(c, rgb('#4a2f5e'), 0.3), { within: a, alpha: 0.75 }); s.lay(s.soft(s.area(p.map(([x, y]) => [x * 0.55 - d * 1.2, y * 0.6 + d] as Pt)), 10), mix(c, [255, 255, 255], 0.5), { within: a, alpha: 0.28 }); }
}
const ink = (s: Sheet, p: Pt[], w = 4, tone = C.ink): void => { s.lay(s.line(p, w), tone); };
const dot = (s: Sheet, x: number, y: number, r: number, tone = C.ink): void => { s.fill(oval(x, y, r), tone); };
/** Eyes, cheeks and a mouth: 'o', '-', ')' for glad, '(' for cross. */
function face(s: Sheet, x: number, y: number, mouth: string, o: { gap?: number; r?: number; brow?: number; cheek?: string } = {}): void {
  const g = o.gap ?? 11, r = o.r ?? 3.6;
  for (const e of [-g, g]) { s.fill(oval(x + e, y, r, r * 1.25), C.ink); dot(s, x + e + r * 0.3, y + r * 0.5, r * 0.35, '#ffffff'); }
  if (o.brow) for (const e of [-1, 1]) ink(s, [[x + e * (g + 6), y + 9 + (o.brow > 0 ? 4 : 0)], [x + e * (g - 5), y + 9 + (o.brow > 0 ? 0 : 4)]], 3.6);
  if (o.cheek !== '') for (const e of [-1, 1]) s.fill(oval(x + e * (g + 7), y - 8, 4.6, 3), o.cheek ?? '#ff8f7a', { alpha: 0.6 });
  if (mouth === 'o') s.fill(oval(x, y - 11, 3.6, 4.6), C.ink); else if (mouth === '-') ink(s, [[x - 5, y - 10], [x + 5, y - 10]], 3.2);
  else ink(s, smooth(mouth === ')' ? [[x - 6, y - 9], [x, y - 13], [x + 6, y - 9]] : [[x - 6, y - 13], [x, y - 9], [x + 6, y - 13]], false), 3.4);
}
const feet = (s: Sheet, tone: string, wide = 15, y = -70): void => { for (const x of [-wide, wide]) toon(s, smooth([[x - 11, y - 2], [x - 9, y + 8], [x + 6, y + 8], [x + 13, y - 1], [x, y - 4]]), tone, { flat: true, line: 4 }); };
const hand = (s: Sheet, x: number, y: number, tone = C.skin): void => toon(s, oval(x, y, 7), tone, { flat: true, line: 3.6 });
/** The bundle on the back, which only ours carry. */
const pack = (s: Sheet, x: number, y: number, tone: string): void => { toon(s, smooth([[x - 15, y - 14], [x - 18, y + 4], [x - 6, y + 17], [x + 10, y + 12], [x + 12, y - 12]]), tone, { line: 4 }); ink(s, [[x - 16, y - 1], [x + 10, y + 1]], 3); };

// ───────── ours: feet at -72, looking to the right ─────────

const FIGURES: Record<string, (s: Sheet) => void> = {
  carrier: (s) => {
    for (const x of [-60, 60]) { ink(s, [[x, 8], [x - 12, -10]], 3); ink(s, [[x, 8], [x + 12, -10]], 3); toon(s, smooth([[x - 18, -14], [x - 14, -40], [x + 14, -40], [x + 18, -14], [x, -8]]), x < 0 ? '#c98c50' : '#d9a05f', { line: 4 }); }
    feet(s, '#6d4a3c'); toon(s, smooth([[-26, 8], [-32, -34], [-26, -62], [26, -62], [32, -34], [26, 8]]), C.fire); ink(s, [[-29, -36], [29, -36]], 7, C.cream); ink(s, [[8, -36], [14, -50]], 5, C.cream);
    toon(s, smooth([[-30, 32], [-26, 60], [0, 70], [26, 60], [30, 32], [20, 10], [-20, 10]]), C.skin); s.fill(smooth([[-30, 44], [-24, 64], [0, 72], [24, 64], [30, 44], [16, 54], [-14, 54]]), C.ink); toon(s, smooth([[-31, 45], [0, 53], [31, 45], [30, 38], [0, 45], [-30, 38]]), C.cream, { flat: true, line: 3 });
    face(s, 5, 31, ')'); ink(s, smooth([[-76, 4], [-40, 12], [0, 8], [40, 12], [76, 4]], false), 11); ink(s, smooth([[-76, 4], [-40, 12], [0, 8], [40, 12], [76, 4]], false), 5, '#e0b06a'); hand(s, 32, 9);
  },
  lamp: (s) => {
    pack(s, -28, -22, '#8fb8a0'); feet(s, '#8a5145', 11); toon(s, smooth([[-15, 8], [-27, -60], [27, -60], [15, 8]]), C.sun); for (const x of [-12, 4, 18]) dot(s, x, -48, 3.4, C.cream);
    toon(s, smooth([[-29, 26], [-32, 52], [-12, 70], [14, 70], [32, 52], [29, 24], [18, 12], [-18, 12]]), '#5b3a44'); toon(s, smooth([[-20, 40], [-4, 48], [24, 44], [27, 28], [14, 12], [-10, 12], [-22, 26]]), C.skin, { flat: true, line: 3 }); face(s, 6, 30, ')');
    toon(s, oval(-26, 66, 9), C.fire, { flat: true, line: 3.6 }); toon(s, oval(-12, 72, 9), C.fire, { flat: true, line: 3.6 });
    ink(s, [[18, -18], [52, 34]], 9); ink(s, [[18, -18], [52, 34]], 4, '#a8724a'); ink(s, [[52, 34], [54, 22]], 3); s.glow(54, 2, 36, '#ffe48a', 0.8); toon(s, smooth([[42, 14], [54, 20], [66, 14], [68, -4], [54, -14], [40, -4]]), '#fff0a8', { line: 4 }); ink(s, [[44, 15], [64, 15]], 4); ink(s, [[46, -9], [62, -9]], 4); hand(s, 24, -10);
  },
  herb: (s) => {
    pack(s, -32, -20, '#d9c07c'); feet(s, '#5a4a52', 12); toon(s, smooth([[-22, 2], [-34, -62], [30, -62], [22, 0]]), C.plum); toon(s, smooth([[-30, 6], [-22, -18], [4, -28], [26, -16], [28, 6]]), '#c79fc0', { line: 4 });
    toon(s, smooth([[-27, 26], [-24, 48], [0, 58], [25, 47], [28, 24], [14, 6], [-14, 6]]), '#f4c9a4'); toon(s, smooth([[-28, 32], [-30, 52], [-8, 66], [18, 62], [29, 42], [10, 50], [-14, 46]]), '#dcd6de', { line: 4 }); toon(s, oval(-14, 68, 13, 11), '#dcd6de', { line: 4 }); ink(s, [[-28, 76], [0, 60]], 4, C.fire);
    ink(s, smooth([[-10, 28], [-4, 31], [1, 28]], false), 3.4); ink(s, smooth([[13, 28], [18, 31], [23, 28]], false), 3.4); ink(s, smooth([[-2, 15], [6, 12], [14, 16]], false), 3.2); for (const x of [-14, 24]) s.fill(oval(x, 19, 5, 3), '#ff8f7a', { alpha: 0.55 });
    toon(s, smooth([[34, -34], [28, -46], [36, -60], [52, -60], [60, -46], [52, -34], [56, -22], [44, -14], [32, -22]]), '#e0a24e', { line: 4 }); ink(s, [[36, -34], [52, -34]], 5, C.fire); toon(s, box(44, -9, 9, 8, 2), '#8a5a3c', { flat: true, line: 3 }); hand(s, 28, -34, '#f4c9a4');
  },
  archer: (s) => {
    ink(s, smooth([[-44, 48], [-62, 20], [-62, -20], [-44, -48]], false), 11); ink(s, smooth([[-44, 48], [-62, 20], [-62, -20], [-44, -48]], false), 5, '#c98a4c'); ink(s, [[-44, 48], [-44, -48]], 2.4);
    pack(s, -26, -22, '#b7824f'); for (const x of [-34, -26]) { ink(s, [[x, -10], [x - 6, 18]], 4); s.fill([[x - 10, 16], [x - 2, 16], [x - 7, 28]], C.fire); }
    feet(s, '#4f4238', 10); toon(s, smooth([[-14, 6], [-22, -60], [24, -60], [15, 6]]), C.leaf); ink(s, [[-19, -34], [21, -34]], 6, '#5b4634');
    toon(s, smooth([[-28, 20], [-30, 46], [-16, 66], [-22, 82], [6, 72], [26, 56], [30, 30], [20, 10], [-16, 8]]), '#6b9a4c'); toon(s, smooth([[-14, 42], [6, 50], [24, 42], [26, 26], [14, 12], [-6, 13], [-16, 26]]), C.skin, { flat: true, line: 3 }); face(s, 7, 30, '-', { brow: 1, gap: 9 }); s.fill(smooth([[-12, 44], [6, 48], [14, 38], [2, 40]]), '#e9b04c'); hand(s, 22, -22);
  },
  umbrella: (s) => {
    feet(s, '#33303f', 11); toon(s, smooth([[-18, 6], [-28, -62], [28, -62], [18, 6]]), '#4d5f7e'); ink(s, [[2, 4], [-4, -60]], 3.4); ink(s, [[-24, -30], [24, -30]], 7, C.sun); pack(s, -30, -26, '#a9695a');
    toon(s, smooth([[-23, 24], [-20, 44], [0, 52], [21, 44], [24, 22], [12, 6], [-12, 6]]), C.skin); s.fill(smooth([[-24, 30], [-22, 46], [0, 54], [22, 46], [23, 38], [4, 44], [-14, 38]]), C.ink); ink(s, [[-4, 28], [6, 28]], 3.4); ink(s, [[13, 28], [21, 28]], 3.4); ink(s, smooth([[4, 14], [11, 12], [17, 15]], false), 3.2);
    ink(s, [[30, -30], [30, 70]], 8); ink(s, [[30, -30], [30, 70]], 3.4, '#e0b06a'); const top = smooth([[-52, 48], [-34, 70], [4, 86], [44, 74], [70, 48], [50, 54], [30, 47], [9, 54], [-12, 47], [-32, 55]]); toon(s, top, '#e4543f'); for (const x of [-30, 9, 48]) ink(s, smooth([[6, 84], [x * 0.7 + 3, 76], [x, 54]], false), 3); hand(s, 30, -20);
  },
  drum: (s) => {
    pack(s, -36, -14, '#e0b25c'); feet(s, '#6d4a3c', 14); toon(s, smooth([[-26, 8], [-33, -30], [-24, -62], [26, -62], [33, -30], [26, 8]]), '#4f8bbd'); toon(s, smooth([[-28, 28], [-27, 52], [0, 66], [27, 52], [29, 27], [16, 10], [-15, 10]]), C.skin);
    s.fill(smooth([[-28, 40], [-24, 58], [0, 68], [24, 58], [28, 40], [0, 50]]), C.ink); toon(s, oval(0, 76, 8, 10), C.ink, { flat: true, line: 2 }); face(s, 5, 31, 'o');
    toon(s, oval(12, -30, 30, 26), '#d8553d', { line: 4.6 }); toon(s, oval(16, -29, 22, 19), C.cream, { flat: true, line: 3.4 }); ink(s, smooth([[8, -28], [16, -20], [24, -29], [16, -36]], false), 3.4, '#d8553d');
    for (const [x, y, u, v] of [[-22, -8, 4, 6], [46, -4, 34, 14]]) { ink(s, [[x, y], [u + 6, v]], 8); ink(s, [[x, y], [u + 6, v]], 3.6, '#e0b06a'); } hand(s, -22, -10); hand(s, 47, -6);
  },
  monkey: (s) => {
    const tail = smooth([[-14, -48], [-46, -50], [-58, -20], [-44, 4], [-34, -8], [-44, -18]], false); ink(s, tail, 15); ink(s, tail, 7, '#9a6238'); pack(s, -22, -16, '#7fa9bd');
    feet(s, '#7a4a2c', 13); toon(s, smooth([[-18, 4], [-24, -36], [-16, -62], [18, -62], [25, -36], [18, 4]]), '#a86c3e'); s.fill(oval(4, -34, 13, 19), '#f0c795');
    for (const x of [-29, 31]) { toon(s, oval(x, 36, 11), '#a86c3e', { line: 4 }); dot(s, x, 36, 5, '#f0a98a'); } toon(s, smooth([[-25, 28], [-24, 54], [0, 66], [26, 54], [27, 28], [14, 10], [-12, 10]]), '#a86c3e'); s.fill(smooth([[-16, 38], [-6, 48], [4, 43], [14, 48], [24, 38], [22, 20], [4, 11], [-14, 20]]), '#f5d0a2'); face(s, 4, 34, ')', { gap: 9 });
    toon(s, smooth([[-22, 9], [22, 9], [24, -2], [0, -9], [-24, -2]]), '#e4543f', { line: 4 }); toon(s, smooth([[-18, 0], [-40, -10], [-34, -20], [-12, -8]]), '#e4543f', { line: 4 }); ink(s, [[20, -14], [46, 14]], 13); ink(s, [[20, -14], [46, 14]], 6, '#a86c3e'); hand(s, 48, 17, '#f0c795');
  },
  wall: (s) => {
    feet(s, '#4a4a58', 26); toon(s, box(0, -14, 104, 100, 16), '#8fa0ab'); for (let i = 0; i < 5; i++) { const y = -52 + i * 18; ink(s, [[-48, y], [48, y]], 2.6, '#6d7c8b'); for (let k = 0; k < 4; k++) ink(s, [[-36 + k * 26 + (i % 2) * 12, y], [-36 + k * 26 + (i % 2) * 12, y + 18]], 2.6, '#6d7c8b'); }
    toon(s, smooth([[-30, 50], [-28, 76], [0, 88], [28, 76], [31, 50], [22, 32], [-22, 32]]), '#f0c39c'); toon(s, smooth([[-22, 48], [4, 54], [28, 48], [26, 30], [4, 22], [-18, 30]]), '#5c4a44', { line: 4 }); s.fill(smooth([[-30, 64], [-24, 82], [0, 91], [25, 81], [30, 64], [0, 73]]), '#5c4a44'); for (const x of [-7, 17]) s.fill(oval(x, 61, 3.4, 4), C.ink); ink(s, [[-13, 70], [0, 67]], 4.4); ink(s, [[11, 67], [24, 70]], 4.4);
    toon(s, smooth([[-52, 8], [-10, -4], [20, -2], [22, -16], [-10, -20], [-54, -10]]), '#f0c39c', { line: 4.4 }); toon(s, smooth([[52, 12], [18, 0], [-14, 2], [-16, -10], [18, -14], [54, -6]]), '#f0c39c', { line: 4.4 });
  },

  // ───────── theirs: no bundles, cool colours, wider ─────────

  stone: (s) => { toon(s, smooth([[-50, -62], [-58, -30], [-40, 6], [-8, 20], [30, 12], [54, -18], [54, -58], [20, -70], [-24, -70]]), '#8b9aa3'); toon(s, smooth([[-40, 7], [-8, 21], [26, 14], [20, 4], [6, 8], [-6, 0], [-20, 6]]), C.leaf, { line: 4, flat: true }); ink(s, [[-44, -40], [-34, -46], [-36, -56]], 3); ink(s, [[38, -52], [46, -44]], 3); face(s, 4, -20, '(', { gap: 15, brow: -1, r: 4.4, cheek: '' }); },
  tit: (s) => { for (const x of [-7, 9]) ink(s, [[x, -52], [x, -70], [x + 8, -71]], 4); toon(s, smooth([[-34, -34], [-60, -20], [-56, -36], [-34, -50]]), '#4a6478', { line: 4 }); toon(s, smooth([[-36, -32], [-26, -2], [4, 10], [32, -4], [38, -34], [16, -56], [-20, -54]]), '#6f97ad'); s.fill(smooth([[-14, -46], [8, -20], [34, -32], [16, -53]]), C.cream); toon(s, smooth([[-6, 6], [-14, 26], [4, 16], [12, 28], [14, 7]]), '#33506a', { line: 4 }); s.fill(smooth([[4, -6], [20, 0], [34, -10], [22, -22], [6, -18]]), '#ffffff'); s.fill(oval(17, -9, 3.8, 4.8), C.ink); toon(s, [[34, -8], [54, -14], [35, -20]], C.sun, { line: 3.6, flat: true }); toon(s, smooth([[-28, -18], [-4, -20], [-8, -38], [-30, -38]]), '#4a6478', { line: 3.6 }); },
  vine: (s) => { for (const [x, a] of [[-34, 1], [30, -1], [-12, 1], [12, -1]]) { const p = smooth([[x * 0.4, -30], [x, -50], [x + 10 * a, -66], [x - 10 * a, -72]], false); ink(s, p, 13); ink(s, p, 6, '#5d8a55'); } toon(s, smooth([[-28, -8], [-32, -46], [0, -58], [32, -46], [28, -8], [0, 4]]), '#71a067'); toon(s, smooth([[-30, 18], [-26, 44], [0, 54], [27, 44], [31, 18], [14, -4], [-14, -4]]), '#cfd6a0'); for (let i = 0; i < 7; i++) { const x = -34 + i * 11, p = smooth([[x * 0.7, 40], [x * 1.15, 62 - Math.abs(i - 3) * 5], [x * 1.5 + (i < 3 ? -6 : 6), 42 - Math.abs(i - 3) * 8], [x * 1.3, 28 - Math.abs(i - 3) * 6]], false); ink(s, p, 12); ink(s, p, 5.4, '#4f7d4b'); } for (const [x, y] of [[-20, 58], [22, 56], [2, 66]]) s.fill(oval(x, y, 7, 4, 30), '#9cc46a'); face(s, 3, 20, '(', { gap: 11, brow: 1 }); },
  mist: (s) => { s.lay(s.soft(s.area(oval(0, -54, 56, 16)), 12), '#c7dbe6', { alpha: 0.8 }); toon(s, smooth([[-46, -52], [-52, -24], [-38, -2], [-34, 24], [-6, 40], [26, 30], [40, 4], [54, -20], [48, -50], [26, -62], [8, -52], [-12, -64], [-30, -52]]), '#d5e4ec'); toon(s, smooth([[-4, 38], [-10, 56], [8, 62], [10, 50], [2, 48], [8, 36]]), '#d5e4ec', { line: 4, flat: true }); face(s, 6, 2, 'o', { gap: 13, cheek: '#9fc0dc' }); for (const [x, y] of [[-30, -30], [32, -34]]) ink(s, smooth([[x - 10, y], [x, y + 5], [x + 10, y]], false), 3, '#9db7c6'); },
  mud: (s) => { for (const x of [-34, -14, 18, 38]) toon(s, box(x, -62, 18, 22, 5), '#6b4e3c', { line: 4 }); toon(s, smooth([[-60, -40], [-62, -8], [-34, 20], [6, 22], [38, 22], [62, 2], [60, -36], [28, -56], [-34, -56]]), '#8a6549'); s.lay(s.area(smooth([[-58, -26], [-40, -10], [-20, -30], [0, -14], [24, -34], [58, -20], [56, -44], [0, -56], [-54, -46]])), '#6b4a34', { alpha: 0.6 }); toon(s, smooth([[6, 14], [8, 36], [34, 44], [60, 34], [64, 6], [48, -14], [20, -12]]), '#9b7354'); for (const [a, b, c] of [[14, 40, 4], [54, 40, 66]]) toon(s, smooth([[a, b - 4], [a + (a < 30 ? 8 : -8), b + 4], [c, b + 24]]), C.cream, { line: 4, flat: true }); toon(s, oval(40, -2, 19, 12), '#d4a68a', { line: 4 }); for (const x of [33, 47]) dot(s, x, -1, 2.6); for (const x of [26, 50]) s.fill(oval(x, 20, 3.8, 4.8), C.ink); ink(s, [[18, 32], [31, 27]], 4); ink(s, [[58, 32], [45, 27]], 4); },
  fish: (s) => { for (const x of [-14, 14]) toon(s, box(x, -66, 14, 14, 4), '#7c3a2e', { line: 4 }); toon(s, smooth([[-52, -26], [-44, 14], [-6, 34], [36, 20], [54, -18], [38, -54], [-6, -62], [-40, -54]]), '#b9573f'); toon(s, smooth([[-46, 12], [-66, 30], [-54, 38], [-34, 24]]), '#d9a04c', { line: 4 }); s.fill(smooth([[-26, -38], [10, -42], [48, -32], [50, -24], [10, -30], [-26, -30]]), C.ink); for (let i = 0; i < 3; i++) for (let k = 0; k < 2; k++) ink(s, smooth([[-38 + i * 15, 6 - k * 13], [-31 + i * 15, -1 - k * 13], [-24 + i * 15, 6 - k * 13]], false), 3, '#e59a6c'); for (const x of [12, 36]) { s.fill(oval(x, 2, 8), C.cream); s.fill(oval(x + 1, 1, 3.8, 4.6), C.ink); } ink(s, [[4, 14], [18, 12]], 4); ink(s, [[44, 12], [30, 13]], 4); },
  shade: (s) => { toon(s, smooth([[-24, 26], [-34, -20], [-46, -64], [-22, -58], [-8, -70], [8, -58], [26, -70], [44, -60], [34, -18], [26, 26]]), '#4b4a68'); toon(s, smooth([[-54, 26], [-10, 40], [4, 66], [18, 40], [58, 26], [30, 18], [-26, 18]]), '#c9a866'); for (const x of [-14, 0, 14]) ink(s, [[4, 62], [4 + x * 2.2, 24]], 2.4, '#8f7342'); for (const x of [-6, 16]) s.fill(oval(x, 4, 6, 7.4), C.cream); for (const x of [-4, 18]) s.fill(oval(x, 3, 2.6, 3.6), C.ink); },
  snow: (s) => { toon(s, smooth([[-22, 6], [-42, -64], [-14, -58], [2, -68], [18, -58], [44, -64], [24, 6]]), '#e6f2f7'); for (const [x, y] of [[-16, -36], [16, -44], [2, -20]]) for (let a = 0; a < 3; a++) ink(s, [[x - 6 * Math.cos(a * 1.05), y - 6 * Math.sin(a * 1.05)], [x + 6 * Math.cos(a * 1.05), y + 6 * Math.sin(a * 1.05)]], 2.4, '#8fb9d0'); toon(s, smooth([[-34, -30], [-34, 34], [-16, 62], [8, 66], [30, 50], [36, 10], [34, -26], [22, -10], [-20, -10]]), '#7fa7c9'); toon(s, smooth([[-18, 34], [4, 44], [22, 34], [22, 16], [4, 2], [-14, 14]]), '#f4f6f4', { flat: true, line: 3 }); ink(s, smooth([[-8, 22], [-3, 19], [2, 22]], false), 3.2); ink(s, smooth([[9, 22], [14, 19], [19, 22]], false), 3.2); s.fill(oval(6, 10, 3, 2.4), '#d8566a'); toon(s, [[-8, 60], [0, 82], [8, 62], [18, 78], [20, 56]], '#cfeaf5', { line: 3.6, flat: true }); },
  snake: (s) => { toon(s, smooth([[-52, -60], [-56, -40], [-30, -26], [30, -26], [56, -40], [52, -60], [0, -72]]), '#5f9a84'); toon(s, smooth([[-34, -36], [-38, -20], [0, -10], [38, -20], [34, -38], [0, -46]]), '#74b097', { line: 4.4 }); for (const [d, a] of [[-1, 0], [1, 1]]) { const p = smooth([[d * 10, -22], [d * 30, 2], [d * 18, 26], [d * 34, 46]], false); ink(s, p, 31); ink(s, p, 21, a ? '#74b097' : '#5f9a84'); toon(s, smooth([[d * 14, 44], [d * 20, 64], [d * 44, 66], [d * 62, 50], [d * 46, 36], [d * 24, 34]]), a ? '#74b097' : '#5f9a84', { line: 4.4 }); s.fill(oval(d * 36, 54, 3.6, 4.8), C.ink); ink(s, [[d * 28, 63], [d * 42, 60]], 3.6); ink(s, [[d * 58, 46], [d * 68, 44]], 3.6, '#e4543f'); } for (const [x, y] of [[-26, -54], [0, -58], [26, -54]]) s.fill([[x - 7, y], [x, y + 7], [x + 7, y], [x, y - 7]], '#ffd77a'); },
  echo: (s) => { ink(s, [[-46, 60], [46, 60]], 13); ink(s, [[-46, 60], [46, 60]], 6, '#a8724a'); for (const x of [-40, 40]) { ink(s, [[x, 60], [x * 1.15, -70]], 12); ink(s, [[x, 60], [x * 1.15, -70]], 5.4, '#a8724a'); } for (const x of [-10, 10]) ink(s, [[x, 58], [x, 40]], 3); toon(s, smooth([[-34, 38], [0, 46], [34, 38], [38, -14], [22, -44], [-22, -44], [-38, -14]]), '#7fb4bd'); for (const x of [-12, 14]) s.fill(oval(x, 16, 3.8, 4.8), C.ink); ink(s, [[-20, 27], [-6, 24]], 3.8); ink(s, [[22, 27], [8, 24]], 3.8); s.fill(oval(1, -10, 10, 13), C.ink); s.fill(oval(1, -16, 7, 5), '#e4705a'); },
  gate: (s) => { for (const x of [-46, 46]) { toon(s, box(x, -8, 32, 124, 4), '#a94a3c'); for (const y of [30, 4, -22, -48]) for (const d of [-7, 7]) dot(s, x + d, y, 3.4, C.sun); } feet(s, '#4a4a58', 11); toon(s, smooth([[-18, 4], [-26, -62], [26, -62], [18, 4]]), '#6b7d9a'); toon(s, smooth([[-26, 24], [-22, 48], [0, 58], [23, 48], [27, 24], [12, 4], [-12, 4]]), '#dfe0d2'); toon(s, box(0, 58, 50, 14, 5), '#39465e', { line: 4 }); toon(s, box(0, 70, 26, 14, 5), '#39465e', { line: 4 }); face(s, 2, 28, '-', { brow: 1, cheek: '#c9a7a0' }); for (const x of [-30, 30]) hand(s, x, -16, '#dfe0d2'); },
};
/** The three big ones have a larger sheet; feet at -112. */
const BIG: Record<string, (s: Sheet) => void> = {
  pine: (s) => { for (const [a, b, c] of [[-30, -70, -108], [28, 74, -108], [0, 6, -114]]) { const p = smooth([[a * 0.5, -70], [a, -96], [b, c]], false); ink(s, p, 28); ink(s, p, 18, '#7d5a44'); } toon(s, smooth([[-36, 30], [-30, -20], [-46, -92], [-14, -84], [20, -92], [48, -88], [34, -20], [38, 34]]), '#8f674c'); for (let i = 0; i < 5; i++) ink(s, [[-26 + i * 14, -78], [-24 + i * 13, -56]], 3, '#5f4334'); for (const [x, y, w, h] of [[-58, 40, 50, 24], [56, 46, 52, 25], [0, 78, 62, 32], [-34, 98, 34, 17]]) { toon(s, smooth([[x - w, y - 6], [x - w * 0.6, y + h * 0.7], [x, y + h], [x + w * 0.6, y + h * 0.7], [x + w, y - 6], [x, y - h * 0.5]]), '#4f8a63'); for (let k = -2; k <= 2; k++) ink(s, [[x + k * w * 0.3, y], [x + k * w * 0.3 + 4, y + h * 0.5]], 2.8, '#86b978'); } for (const x of [-14, 18]) { s.fill(oval(x, -2, 8, 7), C.cream); s.fill(oval(x + 1, -3, 4, 5), C.ink); } ink(s, [[-26, 10], [-6, 6]], 6); ink(s, [[30, 10], [10, 6]], 6); toon(s, smooth([[-4, -10], [2, -8], [8, -12], [6, -26], [-2, -26]]), '#a87a58', { line: 4 }); s.fill(smooth([[-20, -34], [2, -28], [26, -34], [14, -46], [-8, -46]]), C.ink); },
  badger: (s) => { const t = smooth([[-50, -80], [-96, -92], [-104, -50], [-84, -30], [-56, -52]]); toon(s, t, '#8a6a58'); s.lay(s.area(smooth([[-98, -60], [-84, -32], [-72, -40], [-84, -64]])), '#54424c'); for (const x of [-30, 34]) toon(s, smooth([[x - 22, -112], [x - 18, -94], [x + 12, -94], [x + 24, -110], [x, -116]]), '#54424c'); toon(s, smooth([[-58, -20], [-72, -66], [-46, -102], [46, -102], [72, -66], [58, -18], [0, 0]]), '#8a6a58'); toon(s, oval(2, -56, 46, 40), '#e8d2ac', { line: 4.4 }); ink(s, smooth([[-6, -60], [2, -55], [10, -60]], false), 3.6); for (const x of [-46, 50]) toon(s, smooth([[x - 15, 54], [x - 6, 78], [x + 12, 72], [x + 14, 50]]), '#8a6a58'); toon(s, smooth([[-56, 26], [-48, 58], [2, 74], [54, 58], [60, 26], [34, -8], [-30, -8]]), '#a07e68'); for (const x of [-22, 28]) s.lay(s.area(oval(x, 28, 20, 15, x < 0 ? 25 : -25)), '#54424c'); for (const x of [-19, 25]) { s.fill(oval(x, 28, 8), C.cream); s.fill(oval(x + 1, 27, 4, 5), C.ink); } s.fill(oval(3, 50, 9, 10), C.cream); s.fill(oval(4, 50, 5, 6), '#d8553d'); toon(s, oval(3, 12, 12, 8), C.ink, { flat: true, line: 1 }); ink(s, smooth([[-14, 2], [3, -4], [22, 3]], false), 4); toon(s, smooth([[-70, 68], [-24, 84], [2, 112], [30, 84], [76, 68], [36, 62], [-32, 62]]), '#d9b468'); for (const x of [-34, -12, 12, 36]) ink(s, [[3, 106], [x * 1.4, 68]], 2.8, '#a3803f'); toon(s, smooth([[62, -44], [54, -66], [66, -86], [88, -86], [98, -66], [88, -44]]), '#f3ead8', { line: 4.4 }); ink(s, [[66, -44], [84, -44]], 6); ink(s, smooth([[70, -62], [78, -70], [86, -62]], false), 4, '#4f8bbd'); },
  lord: (s) => { for (const x of [-34, 36]) toon(s, smooth([[x - 26, -114], [x - 20, -94], [x + 18, -94], [x + 28, -112], [x, -117]]), '#5a5568'); toon(s, smooth([[-98, -92], [-84, -20], [-48, 44], [-22, 98], [6, 112], [30, 94], [56, 36], [88, -24], [100, -92], [0, -108]]), '#6f7d9c'); toon(s, smooth([[-34, 74], [-22, 99], [6, 113], [30, 95], [42, 66], [26, 74], [14, 60], [0, 76], [-14, 62], [-24, 76]]), '#ffffff', { flat: true, line: 3 }); for (const [x, y, h] of [[-68, -56, 24], [-54, -30, 20], [70, -60, 24], [58, -26, 19]]) { toon(s, [[x - 13, y], [x + 13, y], [x, y + h * 1.4]], '#4f8a63', { line: 3.6 }); } toon(s, smooth([[-46, 14], [2, 30], [52, 12], [46, -40], [22, -78], [2, -92], [-20, -78], [-42, -42]]), '#eef0ee'); for (const x of [-20, -4, 12, 28]) ink(s, smooth([[x, -24], [x * 0.8, -48], [x * 0.5 + 2, -70]], false), 3, '#b9c2cc'); toon(s, smooth([[-34, 10], [4, 26], [42, 9], [30, -10], [4, -4], [-24, -8]]), '#e5b48f', { line: 4 }); for (const x of [-13, 23]) s.fill(oval(x, 8, 4.6, 5.6), C.ink); toon(s, smooth([[-34, 14], [-22, 26], [-2, 18], [-14, 14]]), '#ffffff', { flat: true, line: 3 }); toon(s, smooth([[44, 13], [32, 26], [11, 18], [24, 13]]), '#ffffff', { flat: true, line: 3 }); toon(s, oval(4, 0, 9, 7), '#d98f70', { line: 3.4 }); },
};

// ───────── the mountain ─────────

/** The road rises to the right: how high its middle lies at x. */
export const roadAt = (x: number): number => -96 + x * 0.1;
const SKIES: Record<string, [string, string, string, string, string, string]> = {
  // Sky above, sky below, far mountain, near mountain, road, earth.
  foot: ['#8ed0cf', '#fdeec2', '#a9cfae', '#86b87a', '#eccb8f', '#c0824f'], mist: ['#a7c6d6', '#f1ead9', '#b3c9d0', '#8aa9a6', '#dccfae', '#93806a'], high: ['#6a7fb8', '#f7c5a5', '#a597bd', '#7b7aa6', '#d9bfa6', '#7a5f73'], night: ['#28305e', '#8d7bb0', '#5a5f94', '#474a7c', '#b9a9c8', '#4a3f66'],
};
function land(s: Sheet, kind: string): void {
  const [top, low, far, near, road, earth] = SKIES[kind], r = dice(kind.length * 7 + kind.charCodeAt(0)), night = kind === 'night';
  s.lay(s.all(), run([[-60, low], [360, top]]));
  if (night) for (let i = 0; i < 60; i++) dot(s, -640 + r() * 1280, 60 + r() * 300, 1 + r() * 1.8, '#fff3c9'); else { s.glow(kind === 'high' ? -380 : 420, kind === 'high' ? 90 : 250, 190, '#fffbe0', 0.8); s.fill(oval(kind === 'high' ? -380 : 420, kind === 'high' ? 90 : 250, 46), kind === 'high' ? '#ff9f6b' : '#fff7d2'); }
  const ridge = (p: Pt[], tone: string, cap: boolean): void => { const q = smooth(p, false, 10), a = s.area([...q, [700, -400], [-700, -400]]); s.lay(a, tone); s.lay(s.soft(s.area([[-700, -400], [700, -400], [700, -40], [-700, -110]]), 90), low, { within: a, alpha: 0.5 }); if (cap) for (const [x, y] of p) if (y > 170) s.lay(s.area(smooth([[x - 46, y - 40], [x, y + 20], [x + 48, y - 40], [x + 22, y - 32], [x + 4, y - 46], [x - 20, y - 32]])), '#ffffff', { within: a, alpha: 0.85 }); };
  ridge([[-700, 40], [-520, 130], [-380, 60], [-200, 190], [-40, 90], [150, 236], [330, 110], [500, 180], [700, 70]], far, kind !== 'foot');
  // Round clouds with a flat foot.
  for (let i = 0; i < 6; i++) { const x = -560 + i * 220 + r() * 90, y = 110 + r() * 190, w = 0.6 + r() * 0.7; s.fill(smooth([[x - 70 * w, y], [x - 56 * w, y + 24 * w], [x - 20 * w, y + 22 * w], [x, y + 44 * w], [x + 34 * w, y + 26 * w], [x + 66 * w, y + 18 * w], [x + 74 * w, y]], true, 6), night ? '#7f78ae' : '#ffffff', { alpha: night ? 0.5 : 0.75 }); }
  ridge([[-700, -40], [-560, 40], [-400, -10], [-230, 70], [-60, 10], [120, 84], [300, 40], [480, 110], [700, 60]], near, false);
  for (let i = 0; i < 26; i++) { const x = -640 + i * 50 + r() * 26, y = roadAt(x) + 58 + r() * 26, h = 34 + r() * 40, c = mix(rgb(near), rgb(night ? '#1f2347' : '#2f6a55'), 0.3 + r() * 0.35); s.lay(s.line([[x, y - 8], [x, y + 12]], 6), mix(c, [40, 26, 40], 0.4)); if (i % 3) for (const k of [0, 1, 2]) s.fill([[x - 22 + k * 5, y + 6 + k * h * 0.3], [x + 22 - k * 5, y + 6 + k * h * 0.3], [x, y + 6 + k * h * 0.3 + h * 0.5]], c); else s.fill(oval(x, y + h * 0.6, h * 0.36, h * 0.46), c); }
  if (kind === 'mist') for (let i = 0; i < 5; i++) s.lay(s.soft(s.area(oval(-500 + i * 260, 40 + r() * 70, 230, 26)), 34), '#f4f3ea', { alpha: 0.75 });
  // The road: one person wide.
  const up: Pt[] = [], down: Pt[] = []; for (let x = -700; x <= 700; x += 70) { up.push([x, roadAt(x) + 34 + r() * 7]); down.push([x, roadAt(x) - 40 - r() * 8]); }
  s.fill([...smooth(up, false), [700, -420], [-700, -420]], earth); s.fill([...smooth(down, false).map(([x, y]) => [x, y - 14] as Pt), ...smooth(up, false).reverse()], mix(rgb(earth), [40, 24, 44], 0.35)); s.fill([...smooth(down, false), ...smooth(up, false).reverse()], road); s.lay(s.line(smooth(up, false), 5), C.ink); s.lay(s.line(smooth(down, false), 5), C.ink);
  for (let i = 0; i < 40; i++) { const x = -640 + r() * 1280, y = roadAt(x) - 26 + r() * 48; s.fill(oval(x, y, 4 + r() * 9, 2 + r() * 2.4), mix(rgb(road), rgb(earth), 0.35 + r() * 0.3), { alpha: 0.7 }); }
  // Earth in broad steps down to the edge, with grass on the shoulder.
  for (let i = 0; i < 5; i++) { const y = -190 - i * 46; s.fill([...smooth(Array.from({ length: 12 }, (_, k) => [-700 + k * 128, y + k * 5 + r() * 18] as Pt), false), [700, -420], [-700, -420]], mix(rgb(earth), rgb(night ? '#1b1a3a' : '#5a2f3f'), 0.12 + i * 0.1)); }
  for (let i = 0; i < 46; i++) { const x = -640 + r() * 1280, y = roadAt(x) - 58 - r() * 12; for (const d of [-7, 0, 7]) s.lay(s.line([[x, y], [x + d, y + 12 + r() * 8]], 4), mix(rgb(near), rgb(night ? '#2c3263' : '#3f7a48'), 0.5)); }
}
function climb(s: Sheet): void {
  const r = dice(3);
  s.lay(s.all(), run([[-360, '#fdeec2'], [60, '#f7cba0'], [220, '#8f9ccf'], [360, '#4b5796']]));
  for (let i = 0; i < 26; i++) dot(s, -640 + r() * 1280, 210 + r() * 150, 1.4 + r() * 1.6, '#fff6d8');
  const far = smooth([[-700, -100], [-480, 60], [-300, -40], [-120, 40], [400, 60], [560, 10], [700, 80]], false); s.fill([...far, [700, -400], [-700, -400]], '#c7a7b4');
  const hill = smooth([[-660, -400], [-560, -250], [-420, -150], [-330, 10], [-190, 120], [-110, 250], [-20, 312], [70, 250], [150, 130], [300, 20], [390, -140], [540, -240], [660, -400]], false, 10), a = s.area(hill);
  s.lay(s.line(hill, 11), C.ink); s.lay(a, run([[-360, '#8fbf6e'], [-140, '#6fa36c'], [60, '#7d8ba3'], [230, '#8f8fb4'], [312, '#a7a5c6']]));
  s.lay(s.area(smooth([[-190, 190], [-20, 330], [150, 190], [96, 214], [64, 186], [22, 220], [-18, 180], [-60, 216], [-100, 186], [-140, 214]])), '#ffffff', { within: a });
  s.lay(s.soft(s.area([[20, 340], [700, -400], [700, 340]]), 40), '#3c2f56', { within: a, alpha: 0.2 });
  const way = smooth(STOPS, false, 12); s.lay(s.line(way, 36), C.ink); s.lay(s.line(way, 27), '#f1d59c'); for (let i = 6; i < way.length; i += 9) s.fill(oval(way[i][0], way[i][1], 5, 2.4), '#cfa668');
  for (let i = 0; i < 80; i++) { const x = -600 + r() * 1200, y = -340 + r() * 430; if (way.some(([p, q]) => Math.hypot(p - x, q - y - 10) < 46)) continue; const c = mix(rgb('#3f7d56'), rgb('#8fa35c'), r()); s.lay(s.area([[x - 14, y], [x + 14, y], [x, y + 34 + r() * 12]]), c, { within: a }); }
  toon(s, box(-20, 306, 70, 12, 3), '#c84f3a', { line: 4 }); for (const x of [-44, 4]) toon(s, box(x, 286, 9, 38, 2), '#c84f3a', { line: 4, flat: true });
}
/** Where the fifteen climbs begin on the map. */
export const STOPS: Pt[] = [[-452, -262], [-314, -284], [-170, -262], [-26, -286], [118, -262], [262, -282], [330, -194], [196, -156], [52, -172], [-92, -148], [-226, -120], [-200, -32], [-64, -8], [76, 14], [-6, 118]];

type Made = [w: number, h: number, k: number, how: (s: Sheet) => void];
const sign = (s: Sheet, f: () => void): void => { f(); };
export const PAINTINGS: Record<string, Made> = {
  map: [1280, 720, 0.9, climb],
  shadow: [150, 34, 1, (s) => s.lay(s.soft(s.area(oval(0, 0, 58, 9)), 6), '#3a2440', { alpha: 0.35 })],
  ours: [160, 44, 1.6, (s) => { s.lay(s.soft(s.area(oval(0, 0, 62, 13)), 7), '#ffdf7a', { alpha: 0.95 }); s.lay(s.line(oval(0, 0, 60, 12), 3.6), '#e08a2c'); }], theirs: [160, 44, 1.6, (s) => { s.lay(s.soft(s.area(oval(0, 0, 62, 13)), 7), '#5f8fa3', { alpha: 0.8 }); s.lay(s.line(oval(0, 0, 60, 12), 3.6), '#2f5a72'); }],
  place: [160, 60, 2, (s) => { for (let i = 0; i < 12; i++) s.lay(s.line(oval(0, 0, 58, 17, 0, i * 30, i * 30 + 17), 5), C.cream); }],
  front: [64, 64, 2.4, (s) => { s.glow(0, 0, 31, '#ffe58a', 0.9); ink(s, [[0, 26], [0, 16]], 4); toon(s, smooth([[-13, 9], [0, 15], [13, 9], [15, -8], [0, -17], [-15, -8]]), '#ffe27a', { line: 4 }); ink(s, [[-10, 11], [10, 11]], 4); ink(s, [[-10, -11], [10, -11]], 4); s.fill(smooth([[0, 7], [4, -1], [0, -6], [-4, -1]]), '#ff8a3c'); }],
  bad: [78, 58, 2.4, (s) => { toon(s, smooth([[-32, 2], [-22, 20], [22, 20], [32, 2], [20, -14], [4, -14], [0, -24], [-5, -14], [-22, -14]]), C.fire, { line: 4 }); }], good: [78, 58, 2.4, (s) => { toon(s, smooth([[-32, 2], [-22, 20], [22, 20], [32, 2], [20, -14], [4, -14], [0, -24], [-5, -14], [-22, -14]]), '#5fae62', { line: 4 }); }], none: [78, 58, 2.4, (s) => { toon(s, smooth([[-32, 2], [-22, 20], [22, 20], [32, 2], [20, -14], [4, -14], [0, -24], [-5, -14], [-22, -14]]), '#d8cfc4', { line: 4 }); }],
  hp: [62, 40, 2.4, (s) => toon(s, box(0, 0, 50, 28, 13), '#fff1c6', { line: 4, flat: true })], 'hp-cool': [62, 40, 2.4, (s) => toon(s, box(0, 0, 50, 28, 13), '#cfe3ea', { line: 4, flat: true })],
  twice: [54, 54, 2.4, (s) => { toon(s, oval(0, 0, 20, 17), '#d8553d', { line: 4 }); s.fill(oval(3, 1, 13, 11), C.cream); for (const d of [-1, 1]) ink(s, [[d * 22, 22], [d * 6, 6]], 4.4); }],
  tired: [50, 50, 2.4, (s) => { toon(s, oval(0, 0, 19), '#e9dff0', { line: 4, flat: true }); ink(s, [[-7, 7], [7, 7], [-7, -7], [7, -7]], 4.4, C.plum); }],
  away: [54, 50, 2.4, (s) => { const p = smooth([[18, -8], [14, 14], [-6, 14], [-14, 0]], false); ink(s, p, 12); ink(s, p, 5.4, C.sun); toon(s, [[-26, 2], [-14, -16], [-3, 3]], C.sun, { line: 4, flat: true }); }],
  arc: [16, 16, 2.4, (s) => { dot(s, 0, 0, 6.6); dot(s, 0, 0, 4, C.cream); }],
  poof: [120, 90, 1.6, (s) => { for (const [x, y, q] of [[-28, -8, 20], [26, -10, 22], [0, 8, 26], [-14, 12, 17], [18, 14, 16]]) s.fill(oval(x, y, q), '#fff8ea', { alpha: 0.95 }); }],
  bump: [90, 90, 2, (s) => { const p: Pt[] = Array.from({ length: 16 }, (_, i) => { const a = i * Math.PI / 8, q = i % 2 ? 19 : 38; return [Math.cos(a) * q, Math.sin(a) * q]; }); toon(s, p, '#fff0a0', { line: 4, flat: true }); }],
  coin: [44, 44, 2.6, (s) => { toon(s, oval(0, 0, 16), '#f0b73e', { line: 4 }); s.lay(s.line([...box(0, 0, 9, 9), [-4.5, -4.5]], 3), C.ink); }],
  pole: [40, 86, 2.2, (s) => { ink(s, [[0, 38], [0, -38]], 11); ink(s, [[0, 38], [0, -38]], 4.6, '#a8724a'); }], 'pole-gold': [40, 86, 2.2, (s) => { ink(s, [[0, 38], [0, -38]], 12); ink(s, [[0, 38], [0, -38]], 6, '#ffd24a'); toon(s, oval(0, 36, 6), '#ffd24a', { line: 3, flat: true }); }],
  lock: [44, 44, 2.6, (s) => { s.lay(s.line(oval(0, 5, 8, 9, 0, 0, 180), 5), C.ink); toon(s, box(0, -6, 24, 18, 5), '#b9aebf', { line: 3, flat: true }); }], stop: [74, 62, 2.4, (s) => { toon(s, oval(0, 0, 28, 22), '#ffe2a0', { line: 4.6 }); }], 'stop-shut': [74, 62, 2.4, (s) => { toon(s, oval(0, 0, 24, 19), '#b9aebf', { line: 4.4 }); }], 'stop-big': [90, 74, 2.4, (s) => { toon(s, oval(0, 0, 36, 28), '#ffb04a', { line: 5 }); }],
  pause: [44, 44, 2.6, (s) => { for (const x of [-7, 7]) s.fill(box(x, 0, 8, 24, 3), C.ink); }], undo: [48, 48, 2.6, (s) => { const p = smooth([[14, -12], [16, 6], [2, 13], [-10, 6]], false); ink(s, p, 6); s.fill([[-20, 6], [-4, 16], [-4, -5]], C.ink); }], left: [44, 44, 2.6, (s) => ink(s, [[6, 12], [-7, 0], [6, -12]], 6.4)],
  finger: [60, 70, 2.4, (s) => toon(s, smooth([[-6, 28], [5, 28], [7, 6], [20, 2], [20, -20], [10, -30], [-10, -30], [-22, -10], [-16, -4], [-7, -8]]), C.skin, { line: 4 })],
  torii: [440, 420, 1.4, (s) => sign(s, () => { for (const x of [-120, 120]) toon(s, box(x, -30, 34, 340, 4), '#c84f3a'); toon(s, smooth([[-200, 150], [-190, 186], [0, 168], [190, 186], [200, 150], [0, 134]]), '#4a3a52'); toon(s, box(0, 96, 296, 26, 4), '#c84f3a'); toon(s, box(0, 122, 50, 44, 4), C.sun); })],
  lantern: [180, 230, 1.8, (s) => { toon(s, box(0, -86, 60, 34, 5), '#8f8a9c'); toon(s, box(0, -44, 28, 60, 4), '#a9a4b4'); toon(s, box(0, 14, 92, 64, 8), '#a9a4b4'); toon(s, box(0, 14, 62, 42, 5), '#4a3f52', { flat: true, line: 4 }); toon(s, smooth([[-72, 46], [-40, 76], [0, 100], [40, 76], [72, 46]]), '#6f6a80'); }], 'lantern-lit': [180, 230, 1.8, (s) => { PAINTINGS.lantern[3](s); s.fill(box(0, 14, 62, 42, 5), '#fff0a8'); s.fill(smooth([[0, 32], [11, 14], [0, -4], [-11, 14]]), '#ff9a3c'); s.glow(0, 14, 88, '#ffe38a', 0.75); }],
};
for (const k of Object.keys(SKIES)) PAINTINGS['land-' + k] = [1280, 720, 0.9, (s) => land(s, k)];
for (const k of Object.keys(FIGURES)) PAINTINGS[k] = [170, 190, 1.7, FIGURES[k]];
for (const k of Object.keys(BIG)) PAINTINGS[k] = [230, 250, 1.6, BIG[k]];
/** Flags, small: passed, nobody sat, two others, one fewer. */
for (const [k, tone] of [['f-pass', C.fire], ['f-whole', '#5fae62'], ['f-others', '#4f8bbd'], ['f-fewer', '#c07a48'], ['f-none', '#d8cfc4']]) PAINTINGS[k] = [52, 44, 2.6, (s) => { toon(s, smooth([[-19, 13], [0, 15], [19, 9], [12, 0], [19, -12], [0, -11], [-19, -13]]), tone, { line: 4 }); }];

function plate(s: Sheet, kind: string, w: number, h: number): void {
  const deep = kind === 'main' ? '#a8432a' : kind === 'on' ? '#c98a1e' : kind === 'dark' ? '#241a2a' : '#c9ab7e', tone = kind === 'main' ? C.fire : kind === 'on' ? C.sun : kind === 'dark' ? '#4a3a55' : C.cream, r = Math.min(24, h / 2.6), d = kind === 'note' ? 0 : 6;
  s.lay(s.area(box(0, 0, w - 4, h - 4, r + 3)), C.ink); s.fill(box(0, 0, w - 13, h - 13, r - 2), deep); s.fill(box(0, d / 2, w - 13, h - 13 - d, r - 2), tone);
  if (kind !== 'note' && kind !== 'sheet') s.fill(box(0, h / 2 - 13, w - 44, 5, 2.5), '#ffffff', { alpha: 0.45 });
}

/** Paintings stay for the whole game once they are made. */
const done = new Set<string>();
export class Art {
  private tool: Paint;
  constructor(ctx: Ctx) { this.tool = paint(ctx); }
  private make(name: string, w: number, h: number, k: number, how: (s: Sheet) => void): string {
    if (HAVE[name]) return name;
    if (!done.has(name)) { const s = new Sheet(w, h, k); how(s); this.tool.write(name, s.pixels(), { width: w, height: h }); done.add(name); }
    return name;
  }
  get(name: string): string { const p = PAINTINGS[name]; if (!p) throw new Error('art.ts has no ' + name); return this.make(name, ...p); }
  has(name: string): boolean { return done.has(name) || !!HAVE[name]; }
  plate(kind: string, w: number, h: number): string { return this.make(`plate-${kind}-${Math.round(w)}x${Math.round(h)}`, w, h, Math.min(2, 2000 / w), (s) => plate(s, kind, w, h)); }
}
export type { Tone };
