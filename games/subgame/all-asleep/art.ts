// Everything that is seen in All Asleep. Each thing has one name; `art.get(name)` gives a picture for it: the file of that
// name if there is one (have.ts), otherwise the painting below. Look: a box of cut paper with the moon behind it. Every
// thing is a few sheets lying on each other, each throwing a soft shadow; awake is warm paper, asleep is the same in blue.

import type { Ctx } from '../../../engine/api/core';
import { paint, type Paint } from '../../../engine/api/paint';
import { box, dice, mix, oval, rgb, Sheet, smooth, type Pt, type RGB } from './brush';
import { HAVE } from './have';
import type { Charm, Kind } from './rules';

export const C = { night: '#11163a', deep: '#1b2456', mid: '#2f4289', pale: '#8fa9e6', moon: '#ffe9a8', cream: '#fff6dc', amber: '#ff9f43', rose: '#ef7f8d', ink: '#1a1f47', green: '#5fb39a', dim: '#b9c6ef' };
const hex = (c: RGB): string => '#' + c.map((v) => Math.round(Math.max(0, Math.min(255, v))).toString(16).padStart(2, '0')).join('');
const blend = (a: string, b: string, k: number): string => hex(mix(rgb(a), rgb(b), k));

/** One sheet of paper: a shadow below, light on its upper edge, a little tooth. */
function sheet(s: Sheet, p: Pt[], tone: string, o: { up?: number; shade?: number; edge?: number } = {}): void {
  const up = o.up ?? 3, ys = p.map((v) => v[1]), hi = Math.max(...ys), lo = Math.min(...ys), a = rgb(blend(tone, '#ffffff', 0.12)), b = rgb(blend(tone, C.deep, 0.14)), area = s.area(p);
  if (up) s.shade(p, up * 1.7, 0, -up, o.shade ?? 0.42, '#070a22');
  s.lay(area, (_x, y) => mix(b, a, (y - lo) / (hi - lo || 1)), { tooth: 0.22 });
  if (o.edge !== 0) s.lay(s.line([...p.map(([x, y]) => [x, y - 1.2] as Pt), [p[0][0], p[0][1] - 1.2]], 1.8), (_x, y) => [255, 255, 255, Math.max(0, (y - lo) / (hi - lo || 1) - 0.35) * 0.6], { within: area });
}
const thin = (s: Sheet, p: Pt[], w: number, tone: string): void => { s.lay(s.line(p, w), tone); };

// ───────── the seven, sitting, yawning, asleep: feet at -50, asleep nobody is higher than 14 ─────────

type Pose = 'up' | 'yawn' | 'sleep';
type T = (tone: string) => string;
function face(s: Sheet, x: number, y: number, gap: number, r: number, pose: Pose, ink = C.ink): void {
  if (pose === 'up') for (const k of [-1, 1]) { s.fill(oval(x + k * gap, y, r, r * 1.08), C.cream); s.fill(oval(x + k * gap, y - 0.5, r * 0.62, r * 0.72), ink); s.fill(oval(x + k * gap - r * 0.2, y + r * 0.3, r * 0.24), '#ffffff'); }
  else for (const k of [-1, 1]) thin(s, oval(x + k * gap, y - 2, r * 0.95, r * 0.62, 0, 20, 160), 3.2, ink);
}
const mouth = (s: Sheet, t: T, x: number, y: number, pose: Pose): void => { if (pose === 'yawn') { s.fill(oval(x, y - 6, 8, 10), C.ink); s.fill(oval(x, y - 10, 5, 5), t(C.rose)); } else thin(s, [[x - 5, y - 1], [x, y - 4], [x + 5, y - 1]], 2.4, C.ink); };
/** A round sleeper: back, head on its paws. */
function curl(s: Sheet, t: T, body: string, head: string, w = 48): void { sheet(s, smooth([[-w, -38], [-w * 0.86, -8], [-w * 0.3, 13], [w * 0.4, 11], [w * 0.94, -8], [w, -36], [w * 0.6, -50], [-w * 0.6, -50]]), t(body), { up: 4 }); sheet(s, oval(-w * 0.42, -28, 25, 20), t(head)); }
const shut = (s: Sheet, x: number, y: number, r = 8): void => { for (const k of [-1, 1]) thin(s, oval(x + k * 10, y + 3, r * 0.8, r * 0.55, 0, 200, 340), 3, C.ink); };
const BEASTS: Record<Kind, (s: Sheet, t: T, pose: Pose) => void> = {
  hare: (s, t, pose) => {
    const fur = '#f6e3c4', pink = '#eda49a';
    if (pose === 'sleep') { sheet(s, oval(46, -30, 11), t(C.cream)); curl(s, t, fur, '#fbecd2'); sheet(s, oval(4, -10, 30, 9, -8), t(fur), { up: 2 }); s.fill(oval(6, -10, 20, 4, -8), t(pink)); shut(s, -20, -28); s.fill(oval(-20, -35, 3.5, 2.6), t(pink)); return; }
    const lean = pose === 'yawn' ? 26 : 8; for (const k of [-1, 1]) { sheet(s, oval(k * (13 + lean * 0.3), 36 - lean * 0.2, 10, 25, -k * lean), t(fur), { up: 2 }); s.fill(oval(k * (13 + lean * 0.3), 35 - lean * 0.2, 5, 18, -k * lean), t(pink)); }
    sheet(s, smooth([[-28, -48], [-31, -26], [-18, -6], [18, -6], [31, -26], [28, -48]]), t(fur)); s.fill(oval(0, -32, 16, 15), t(C.cream)); sheet(s, oval(0, 5, 30, 24), t('#fbecd2')); face(s, 0, 8, 12, 7.5, pose); s.fill(oval(0, -2, 4, 3), t(pink)); mouth(s, t, 0, -5, pose); for (const k of [-1, 1]) { s.fill(oval(k * 21, -3, 5, 3.4), t('#f7c3ae')); sheet(s, oval(k * 13, -47, 11, 6), t(C.cream), { up: 1.5 }); }
  },
  tanuki: (s, t, pose) => {
    const fur = '#b98352', dark = '#5b3f3a', pale = '#f1d9b2';
    if (pose === 'sleep') { curl(s, t, fur, pale); sheet(s, smooth([[48, -18], [58, -40], [30, -52], [-2, -46], [4, -36], [26, -36], [36, -20]]), t(dark)); s.fill(oval(24, -42, 5, 7, 30), t(pale)); for (const k of [-1, 1]) sheet(s, oval(-20 + k * 18, -11, 8), t(dark), { up: 1.5 }); for (const k of [-1, 1]) s.fill(oval(-20 + k * 11, -26, 10, 7, k * 24), t(dark)); for (const k of [-1, 1]) thin(s, oval(-20 + k * 10, -23, 6, 4, 0, 200, 340), 3, t(pale)); s.fill(oval(-20, -35, 4, 3), C.ink); return; }
    sheet(s, smooth([[26, -48], [54, -40], [56, -8], [44, 2], [36, -14], [30, -30]]), t(dark), { up: 2 }); s.fill(oval(47, -24, 9, 5, 60), t(pale)); for (const k of [-1, 1]) { sheet(s, oval(k * 24, 30, 12), t(dark), { up: 2 }); s.fill(oval(k * 24, 28, 6), t(fur)); }
    sheet(s, smooth([[-32, -48], [-36, -24], [-20, -4], [20, -4], [36, -24], [32, -48]]), t(fur)); s.fill(oval(0, -32, 20, 17), t(pale)); sheet(s, smooth([[-36, 4], [-28, 28], [0, 35], [28, 28], [36, 4], [16, -14], [-16, -14]]), t(pale)); for (const k of [-1, 1]) s.fill(smooth([[k * 4, 16], [k * 17, 20], [k * 32, 4], [k * 24, -6], [k * 9, 0]]), t(dark)); s.fill(smooth([[-14, 32], [0, 35], [14, 32], [4, 14], [-4, 14]]), t(fur)); face(s, 0, 9, 14, 7.5, pose, pose === 'up' ? C.ink : t(pale)); s.fill(oval(0, -1, 5, 4), C.ink); mouth(s, t, 0, -5, pose); for (const k of [-1, 1]) sheet(s, oval(k * 15, -47, 11, 6), t(dark), { up: 1.5 });
  },
  deer: (s, t, pose) => {
    const fur = '#cf7440', pale = '#fbe2bd', horn = '#8a5a48';
    if (pose === 'sleep') { curl(s, t, fur, fur, 54); for (const [x, y] of [[8, -16], [24, -14], [38, -24], [18, -30], [32, -38]]) s.fill(oval(x, y, 4), t(pale)); for (const k of [-1, 1]) { thin(s, [[-24 + k * 8, -12], [-26 + k * 16, 4], [-24 + k * 24, 12]], 4, t(horn)); sheet(s, oval(-23 + k * 25, -20, 11, 5, k * 16), t(fur), { up: 1.5 }); } shut(s, -23, -26); s.fill(oval(-23, -38, 12, 8), t(pale)); s.fill(oval(-23, -36, 4, 3), C.ink); return; }
    for (const k of [-1, 1]) { thin(s, smooth([[k * 8, 28], [k * 20, 42], [k * 24, 58]], false), 4.6, t(horn)); thin(s, [[k * 17, 38], [k * 32, 46]], 4, t(horn)); sheet(s, smooth([[k * 16, 24], [k * 36, 32], [k * 42, 24], [k * 28, 14]]), t(fur), { up: 2 }); }
    for (const k of [-1, 1]) sheet(s, box(k * 14, -42, 11, 22, 4), t('#a95a32'), { up: 1.5 }); sheet(s, smooth([[-34, -38], [-30, -14], [-13, 0], [13, 0], [30, -14], [34, -38], [0, -44]]), t(fur)); for (const [x, y] of [[-23, -24], [-15, -33], [23, -24], [15, -33]]) s.fill(oval(x, y, 3.6), t(pale)); s.fill(smooth([[-10, -4], [10, -4], [7, -28], [0, -34], [-7, -28]]), t(pale));
    sheet(s, smooth([[-23, 20], [-14, 33], [14, 33], [23, 20], [14, -8], [0, -15], [-14, -8]]), t(fur)); s.fill(oval(0, -4, 12, 10), t(pale)); face(s, 0, 14, 13, 7.5, pose); s.fill(oval(0, 0, 5, 3.6), C.ink); mouth(s, t, 0, -4, pose);
  },
  owl: (s, t, pose) => {
    const fur = '#9a86c9', dark = '#5e4f96', pale = '#eee2f6';
    if (pose === 'sleep') { sheet(s, smooth([[-38, -48], [-42, -20], [-26, 8], [0, 13], [26, 8], [42, -20], [38, -48]]), t(fur), { up: 4 }); for (const k of [-1, 1]) { sheet(s, smooth([[k * 40, -44], [k * 43, -16], [k * 28, 0], [k * 12, -20], [k * 16, -46]]), t(dark), { up: 2 }); s.fill(oval(k * 13, -7, 13, 11), t(pale)); thin(s, oval(k * 13, -5, 8, 5, 0, 200, 340), 3.2, C.ink); } s.fill([[-5, -12], [5, -12], [0, -22]], t(C.amber)); return; }
    for (const k of [-1, 1]) sheet(s, [[k * 10, 30], [k * 34, 50], [k * 36, 16]], t(dark), { up: 2 }); sheet(s, smooth([[-30, -48], [-40, -14], [-36, 22], [-16, 40], [16, 40], [36, 22], [40, -14], [30, -48]]), t(fur)); s.fill(smooth([[-20, -46], [-24, -20], [0, -8], [24, -20], [20, -46]]), t(pale)); for (const [x, y] of [[-10, -24], [10, -24], [0, -34], [-13, -40], [13, -40]]) thin(s, oval(x, y, 5, 4, 0, 200, 340), 2.6, t(dark)); for (const k of [-1, 1]) { sheet(s, smooth([[k * 34, 8], [k * 47, -16], [k * 34, -42], [k * 27, -16]]), t(dark), { up: 2 }); sheet(s, oval(k * 16, 14, 18, 18), t(pale), { up: 1.5 }); }
    face(s, 0, 14, 16, 12, pose); if (pose === 'yawn') { s.fill([[-8, 4], [8, 4], [0, 9]], t(C.amber)); s.fill(oval(0, -2, 6, 7), C.ink); s.fill([[-6, -6], [6, -6], [0, -14]], t(C.amber)); } else sheet(s, [[-7, 6], [7, 6], [0, -9]], t(C.amber), { up: 1 }); for (const k of [-1, 1]) for (const i of [-5, 0, 5]) s.fill(oval(k * 13 + i, -49, 3, 4), t(C.amber));
  },
  hog: (s, t, pose) => {
    const spine = '#5a5178', tip = '#c9b9d6', pale = '#f4d6ae', low = pose === 'sleep', cy = low ? -28 : -8, R = low ? 40 : 46, p: Pt[] = [], q: Pt[] = [];
    for (let i = 0; i <= 26; i++) { const a = (-18 + i * 216 / 26) * Math.PI / 180, r = i % 2 ? R : R * 0.76; p.push([Math.cos(a) * r * 1.12, cy + Math.sin(a) * r]); const r2 = i % 2 ? R * 0.8 : R * 0.58; q.push([Math.cos(a) * r2 * 1.12, cy + Math.sin(a) * r2]); }
    sheet(s, [...p, [-30, -50], [30, -50]], t(tip), { up: 4 }); sheet(s, [...q, [-26, -50], [26, -50]], t(spine), { up: 2 });
    if (low) { sheet(s, oval(-16, -36, 22, 14), t(pale), { up: 2 }); shut(s, -16, -34, 7); s.fill(oval(-16, -42, 4, 3), C.ink); return; }
    sheet(s, smooth([[-27, -44], [-28, -8], [-14, 10], [0, 5], [14, 10], [28, -8], [27, -44], [0, -50]]), t(pale), { up: 2 }); face(s, 0, -9, 12, 7.5, pose); s.fill(oval(0, -20, 6, 4.6), C.ink); mouth(s, t, 0, -24, pose); for (const k of [-1, 1]) sheet(s, oval(k * 14, -48, 10, 5.5), t('#d9a878'), { up: 1.5 });
  },
  sheep: (s, t, pose) => {
    const wool = '#fdf6ea', skin = '#4b4066', low = pose === 'sleep', puff = (all: [number, number, number][]): void => { for (const [x, y, r] of all) s.shade(oval(x, y, r), 5, 0, -4, 0.4, '#070a22'); for (const [x, y, r] of all) sheet(s, oval(x, y, r), t(wool), { up: 1.2, shade: 0.16 }); };
    if (low) { puff([[-34, -32, 18], [-14, -10, 19], [14, -8, 21], [38, -28, 19], [10, -32, 22], [-10, -34, 18]]); sheet(s, oval(-24, -30, 21, 16), t(skin)); for (const k of [-1, 1]) sheet(s, oval(-24 + k * 24, -25, 9, 5, -k * 20), t(skin), { up: 1.5 }); for (const k of [-1, 1]) thin(s, oval(-24 + k * 9, -27, 6, 4, 0, 200, 340), 3, t(C.cream)); puff([[-32, -13, 9], [-18, -10, 10]]); return; }
    for (const k of [-1, 1]) sheet(s, box(k * 15, -42, 10, 18, 4), t(skin), { up: 1.5 }); puff([[-29, -18, 19], [29, -18, 19], [-16, 4, 19], [16, 4, 19], [0, -26, 23], [-18, -32, 15], [18, -32, 15]]); for (const k of [-1, 1]) sheet(s, oval(k * 31, 14, 12, 6, -k * 24), t(skin), { up: 2 }); sheet(s, smooth([[-22, 20], [0, 30], [22, 20], [18, -10], [0, -20], [-18, -10]]), t(skin)); puff([[-12, 30, 10], [12, 30, 10], [0, 35, 12]]); face(s, 0, 9, 11, 7.5, pose, pose === 'up' ? C.ink : t(C.cream)); s.fill(oval(0, -4, 5, 3.4), t(C.rose)); if (pose === 'yawn') { s.fill(oval(0, -12, 7, 7), C.night); s.fill(oval(0, -15, 4, 3), t(C.rose)); }
  },
  bear: (s, t, pose) => {
    const fur = '#7d5248', dark = '#59383a', pale = '#e9c79c';
    if (pose === 'sleep') { curl(s, t, fur, fur, 58); sheet(s, oval(-22, -24, 30, 24), t(fur)); for (const k of [-1, 1]) sheet(s, oval(-22 + k * 24, -3, 9), t(dark), { up: 1.5 }); shut(s, -22, -20, 9); s.fill(oval(-22, -34, 15, 10), t(pale)); s.fill(oval(-22, -30, 5, 4), C.ink); sheet(s, oval(26, -44, 18, 8), t(dark), { up: 1.5 }); return; }
    for (const k of [-1, 1]) { sheet(s, oval(k * 30, 42, 13), t(fur), { up: 2 }); s.fill(oval(k * 30, 41, 7), t(pale)); } sheet(s, smooth([[-44, -46], [-50, -18], [-32, 8], [32, 8], [50, -18], [44, -46], [0, -52]]), t(fur)); s.fill(oval(0, -28, 27, 20), t('#a9775c')); for (const k of [-1, 1]) sheet(s, oval(k * 42, -20, 11, 20, k * 12), t(dark), { up: 2 }); sheet(s, smooth([[-42, 14], [-32, 42], [0, 50], [32, 42], [42, 14], [20, -10], [-20, -10]]), t(fur)); s.fill(oval(0, 6, 19, 14), t(pale)); face(s, 0, 25, 17, 8, pose); s.fill(oval(0, 12, 7, 5), C.ink); mouth(s, t, 0, 5, pose); for (const k of [-1, 1]) sheet(s, oval(k * 22, -48, 14, 7), t(dark), { up: 1.5 });
  },
};
export const KINDS = Object.keys(BEASTS) as Kind[];
const lit: T = (c) => c, blue: T = (c) => blend(c, '#40559f', 0.5), dozy: T = (c) => blend(c, '#40559f', 0.2);

// ───────── Moss with her pipe, seen from behind, and Reed ─────────

const moss = (dir: number, step = 0) => (s: Sheet): void => {
  const px = dir * 44; if (!step) { sheet(s, [[-5 + dir * 6, -6], [5 + dir * 6, -6], [px + 7, 74], [px - 7, 74]], '#c7d98a', { up: 2 }); for (const k of [0.35, 0.7]) thin(s, [[dir * 6 + (px - dir * 6) * k - 7, -6 + 80 * k], [dir * 6 + (px - dir * 6) * k + 7, -6 + 80 * k]], 2.6, '#7f9a56'); }
  for (const k of [-1, 1]) sheet(s, oval(k * 13, -62 + (step === k ? 9 : 0), 12, 8), '#3a2f4c', { up: 1.5 }); sheet(s, smooth([[-34, -58], [-30, -18], [-16, 0], [16, 0], [30, -18], [34, -58], [0, -66]]), '#d9604f'); thin(s, [[0, -6], [0, -60]], 2.4, '#b04a42');
  sheet(s, smooth([[-22, -26], [-26, -50], [0, -58], [26, -50], [22, -26]]), '#b98352', { up: 3 }); for (const y of [-34, -44]) thin(s, smooth([[-23, y], [0, y - 6], [23, y]], false), 2.4, '#8a5a3c'); for (const [x, y, r] of [[-11, -22, 9], [8, -21, 11]]) { s.fill(box(x, y - 5, 6, 10), C.cream); sheet(s, smooth([[x - r, y], [x - r * 0.6, y + r * 0.8], [x + r * 0.6, y + r * 0.8], [x + r, y]]), C.amber, { up: 1.5 }); }
  sheet(s, oval(0, 12, 25, 23), '#46355c'); sheet(s, smooth([[-46, 14], [-34, 34], [-14, 46], [14, 46], [34, 34], [46, 14], [0, 4]]), '#5fb39a'); sheet(s, smooth([[-25, 24], [-16, 46], [0, 52], [16, 46], [25, 24], [0, 18]]), '#79c9ad', { up: 1.5 }); for (const [x, y] of [[-30, 19], [30, 19], [-10, 38], [12, 34]]) s.fill(oval(x, y, 3.6), C.cream);
};
function reed(s: Sheet): void { for (const k of [-1, 1]) { thin(s, smooth([[k * 6, 18], [k * 16, 40], [k * 34, 46]], false), 2.8, '#4c7a52'); thin(s, [[k * 18, -20], [k * 34, 2], [k * 38, -34]], 5, '#6aa25f'); } sheet(s, smooth([[-20, -36], [-22, -6], [0, 6], [22, -6], [20, -36]]), '#7fb868'); s.fill(smooth([[-10, -34], [-11, -8], [0, -2], [11, -8], [10, -34]]), '#cfe6a0'); sheet(s, oval(0, 8, 21, 18), '#8fc874'); for (const k of [-1, 1]) { s.fill(oval(k * 9, 11, 7), C.cream); s.fill(oval(k * 9 - 1, 9, 4), C.ink); thin(s, [[k * 2, 21], [k * 15, 18]], 3, '#4c7a52'); } thin(s, [[-5, -2], [5, -3]], 2.4, C.ink); sheet(s, [[-17, -8], [17, -8], [20, -17], [-20, -17]], C.rose, { up: 1.5 }); }

// ───────── the woods: sheet upon sheet, the clearing deepest and lightest ─────────

const WOODS: [far: string, near: string, floor: string, extra: string][] = [['#2b5b86', '#10203f', '#3f7f9a', 'mushroom'], ['#34508f', '#141c44', '#4a6fae', 'leaf'], ['#2e6a78', '#0f2438', '#43908f', 'fern'], ['#4457a0', '#171b48', '#6a7fc4', 'fence'], ['#4b4b94', '#191640', '#6d6bb8', 'thorn'], ['#363f8a', '#10123c', '#5160b0', 'bough'], ['#28527c', '#0c1a3c', '#3b73a0', 'stone'], ['#6a5a9c', '#1d1846', '#9680b8', 'home']];
function rough(cx: number, cy: number, rx: number, ry: number, by: number, seed: number, n = 18): Pt[] { const r = dice(seed), p: Pt[] = []; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, k = 1 + (r() - 0.5) * by, sx = Math.sign(Math.cos(a)) * Math.pow(Math.abs(Math.cos(a)), 0.62), sy = Math.sign(Math.sin(a)) * Math.pow(Math.abs(Math.sin(a)), 0.62); p.push([cx + sx * rx * k, cy + sy * ry * k]); } return smooth(p); }
function mushroom(s: Sheet, x: number, y: number, r: number, tone: string): void { sheet(s, smooth([[x - r * 0.3, y], [x - r * 0.22, y + r], [x + r * 0.22, y + r], [x + r * 0.3, y]]), C.cream, { up: 2 }); sheet(s, smooth([[x - r, y + r * 0.8], [x - r * 0.6, y + r * 1.6], [x, y + r * 1.85], [x + r * 0.6, y + r * 1.6], [x + r, y + r * 0.8], [x, y + r * 0.66]]), tone, { up: 3 }); for (const [a, b] of [[-0.4, 1.2], [0.3, 1.4], [0.05, 1.02]]) s.fill(oval(x + a * r, y + b * r, r * 0.13), C.cream); }
const leaf = (s: Sheet, x: number, y: number, r: number, turn: number, tone: string): void => { const c = Math.cos(turn), d = Math.sin(turn), at = (u: number, v: number): Pt => [x + (u * c - v * d) * r, y + (u * d + v * c) * r]; sheet(s, smooth([at(-1, 0), at(-0.3, 0.42), at(0.5, 0.34), at(1, 0), at(0.5, -0.34), at(-0.3, -0.42)]), tone, { up: 2 }); thin(s, [at(-0.9, 0), at(0.85, 0)], 1.8, blend(tone, C.night, 0.35)); };
function tree(s: Sheet, x: number, foot: number, high: number, w: number, tone: string, seed: number): void { const r = dice(seed); sheet(s, [[x - w * 0.09, foot], [x + w * 0.09, foot], [x + w * 0.05, foot + high * 0.5], [x - w * 0.05, foot + high * 0.5]], blend(tone, C.night, 0.3), { up: 2 }); for (let i = 0; i < 4; i++) { const y = foot + high * (0.24 + i * 0.19), k = w * (0.5 - i * 0.095); sheet(s, smooth([[x - k, y], [x - k * 0.42, y + high * 0.12], [x + (r() - 0.5) * 4, y + high * 0.29], [x + k * 0.42, y + high * 0.12], [x + k, y], [x + k * 0.4, y - 5], [x, y + 4], [x - k * 0.4, y - 5]], true, 6), blend(tone, '#ffffff', i * 0.025), { up: 4 }); } }
export const FLOOR = { x: 0, y: 118, w: 700, h: 640 };
/** Painted in small steps, so that it can be done behind another scene without holding it up. */
function wood(n: number, cold: boolean): (s: Sheet) => Generator<undefined> {
  return function* (s) {
    const [far0, near0, floor0, extra] = WOODS[n], chill = (c: string): string => cold ? blend(c, '#7fb4e8', 0.2) : c, far = chill(far0), near = chill(near0), floor = chill(floor0), r = dice(40 + n * 9);
    // Sky, stars and the moon behind everything.
    s.lay(s.all(), (_x, y) => mix(rgb(blend(far, C.night, 0.25)), rgb(C.night), Math.max(0, Math.min(1, (y - 420) / 220))), { tooth: 0.2 }); s.glow(210, 560, 230, C.moon, 0.4); s.fill(oval(210, 560, 46), C.moon); s.fill(oval(196, 572, 9), '#f3d88c'); s.fill(oval(222, 548, 6), '#f3d88c'); for (let i = 0; i < 34; i++) s.fill(oval(-350 + r() * 700, 470 + r() * 170, 1 + r() * 1.6), C.cream, { alpha: 0.75 }); yield;
    for (let i = 0; i < 9; i++) { tree(s, -350 + i * 88 + (r() - 0.5) * 30, 400, 130 + r() * 90, 110, blend(far, C.night, 0.42), i + n * 20); yield; } for (let i = 0; i < 7; i++) { tree(s, -340 + i * 116 + (r() - 0.5) * 34, 356, 150 + r() * 80, 140, blend(far, near, 0.35), i + 50 + n * 20); yield; }
    // The ground: the wood is cut away in three sheets down to the light floor.
    sheet(s, [[-370, 430], [-200, 436], [0, 430], [200, 438], [370, 430], [370, -650], [-370, -650]], blend(far, near, 0.55), { up: 6 }); yield;
    const f = FLOOR; for (let i = 0; i < 3; i++) { const p = rough(f.x, f.y, f.w / 2 + 34 - i * 14, f.h / 2 + 26 - i * 12, 0.035, 7 + n * 5 + i), tone = blend(blend(far, near, 0.4), floor, [0.25, 0.6, 1][i]); s.lay(s.area(p), tone, { tooth: 0.24 }); s.lay(s.soft(s.line([...p, p[0]], 10), 12), '#070a22', { alpha: 0.5, within: s.area(p) }); yield; }
    for (let i = 0; i < 46; i++) { const x = f.x + (r() - 0.5) * f.w * 0.92, y = f.y + (r() - 0.5) * f.h * 0.9; thin(s, [[x - 5, y + 7], [x, y], [x + 1, y + 10], [x + 1, y], [x + 6, y + 6]], 1.8, blend(floor, r() < 0.5 ? near : '#ffffff', 0.2)); }
    if (cold) for (let i = 0; i < 26; i++) { const x = f.x + (r() - 0.5) * f.w, y = f.y + (r() - 0.5) * f.h, k = 14 + r() * 30; s.fill(rough(x, y, k, k * 0.4, 0.3, i + 3, 9), '#eaf4ff', { alpha: 0.2 }); }
    yield;
    // What this wood is known by, along the rims.
    const rim: [number, number, number][] = [[-318, 424, 1], [312, 414, 0.9], [-338, -196, 1.1], [336, -188, 1], [-322, 330, 0.7]];
    if (extra === 'mushroom') for (const [x, y, k] of rim) { mushroom(s, x, y - 20, 26 * k, C.amber); mushroom(s, x + 30 * Math.sign(-x), y - 28, 15 * k, C.rose); }
    if (extra === 'leaf') for (const [x, y] of rim) for (let i = 0; i < 6; i++) leaf(s, x + (r() - 0.5) * 80, y + (r() - 0.5) * 50, 22 + r() * 8, r() * 6, [C.amber, '#d9604f', '#e7b45c'][i % 3]);
    if (extra === 'fern') for (const [x, y, k] of rim) for (let i = -2; i <= 2; i++) { const a = Math.PI / 2 + i * 0.42; for (let j = 1; j < 7; j++) for (const w of [-1, 1]) leaf(s, x + Math.cos(a) * j * 12 * k, y - 34 + Math.sin(a) * j * 12 * k, 13 * k - j * 0.9, a + w * 0.9, blend(C.green, C.deep, 0.15 + (i + 2) * 0.06)); }
    if (extra === 'fence') { for (const k of [-1, 1]) for (let i = 0; i < 3; i++) { const x = k * (346 - i * 52); sheet(s, [[x - 9, 398], [x + 9, 398], [x + 9, 462], [x, 474], [x - 9, 462]], '#c99a6b', { up: 3 }); } for (const k of [-1, 1]) for (const y of [420, 446]) sheet(s, box(k * 292, y, 150, 10, 3), '#dbb083', { up: 2 }); for (const [x, y, k] of rim.slice(2, 4)) for (const [a, b] of [[-14, 0], [14, 2], [0, 14]]) sheet(s, oval(x + a, y + b, 15 * k), C.cream, { up: 2 }); }
    if (extra === 'thorn') for (const [x, y, k] of rim) for (let i = 0; i < 3; i++) { const p = smooth([[x - 44 * k, y - 30 + i * 12], [x - 14, y + 14 * k + i * 8], [x + 16, y - 10 + i * 12], [x + 46 * k, y + 16 + i * 6]], false); thin(s, p, 6, blend('#8e5a86', C.night, 0.2 + i * 0.1)); for (let j = 4; j < p.length; j += 5) s.fill([[p[j][0] - 5, p[j][1]], [p[j][0] + 5, p[j][1]], [p[j][0] + (j % 2 ? 4 : -4), p[j][1] + (j % 2 ? 15 : -15)]], '#c98bb0'); }
    if (extra === 'bough') { sheet(s, smooth([[-370, 470], [-250, 440], [-120, 452], [-60, 446], [-120, 432], [-250, 412], [-370, 420]]), '#6b4a5e', { up: 5 }); sheet(s, smooth([[370, 440], [280, 420], [180, 430], [280, 400], [370, 396]]), '#6b4a5e', { up: 5 }); for (let i = 0; i < 16; i++) leaf(s, i % 3 ? -350 + r() * 250 : 210 + r() * 140, 408 + r() * 50, 20, r() * 6, blend(C.green, C.deep, r() * 0.4)); }
    if (extra === 'stone') for (const [x, y, k] of rim) for (const [a, b, q] of [[0, 0, 1], [38, -10, 0.62], [-30, -14, 0.5]]) { const px = x + a * k * Math.sign(-x), py = y - 6 + b, w = 38 * q * k; sheet(s, smooth([[px - w, py - w * 0.6], [px - w * 0.7, py + w * 0.5], [px, py + w * 0.8], [px + w * 0.8, py + w * 0.4], [px + w, py - w * 0.6]]), blend('#93a4c4', C.deep, 0.15), { up: 4 }); sheet(s, smooth([[px - w * 0.7, py + w * 0.42], [px, py + w * 0.84], [px + w * 0.7, py + w * 0.42], [px, py + w * 0.5]]), C.green, { up: 1.5 }); }
    if (extra === 'home') { sheet(s, [[-352, 404], [-216, 404], [-216, 486], [-352, 486]], '#e8b27c', { up: 5 }); sheet(s, [[-372, 482], [-196, 482], [-234, 552], [-334, 552]], '#b8505a', { up: 5 }); for (const x of [-322, -246]) { s.glow(x, 446, 60, C.moon, 0.5); sheet(s, box(x, 446, 32, 34, 4), C.moon, { up: 0 }); thin(s, [[x, 430], [x, 462]], 3, '#a5673f'); thin(s, [[x - 15, 446], [x + 15, 446]], 3, '#a5673f'); } sheet(s, box(-284, 430, 28, 52, 6), '#8a4a3c', { up: 1 }); for (const [x, y, k] of rim.slice(1, 4)) mushroom(s, x, y - 20, 22 * k, C.rose); }
    yield;
    // The nearest sheets: dark, at the sides and under Moss's feet.
    sheet(s, smooth([[-380, -262], [-250, -236], [-80, -224], [80, -224], [250, -236], [380, -262], [380, -680], [-380, -680]]), blend(near, far, 0.24), { up: 8, shade: 0.6 }); yield; sheet(s, smooth([[-380, -420], [-200, -404], [0, -398], [200, -404], [380, -420], [380, -690], [-380, -690]]), blend(near, C.night, 0.2), { up: 8, shade: 0.55 });
    if (cold) for (let i = 0; i < 70; i++) s.fill(oval(-360 + r() * 720, -250 + r() * 890, 1.5 + r() * 2.6), '#ffffff', { alpha: 0.7 });
  };
}

// ───────── small things ─────────

const moonSweet = (s: Sheet): void => { sheet(s, smooth([[8, 24], [-14, 20], [-24, 0], [-14, -20], [8, -24], [-4, -10], [-6, 8]]), C.moon); s.fill(oval(-14, 4, 2.6), C.amber); s.fill(oval(-9, -11, 2), C.amber); };
const star = (r: number, n = 5, k = 0.46): Pt[] => Array.from({ length: n * 2 }, (_, i) => { const a = Math.PI / 2 + i * Math.PI / n, q = i % 2 ? r * k : r; return [Math.cos(a) * q, Math.sin(a) * q] as Pt; });
const move = (p: Pt[], x: number, y: number): Pt[] => p.map(([a, b]) => [a + x, b + y] as Pt);
const dart = (s: Sheet, x = 0, y = 0): void => { sheet(s, move([[-3, -30], [3, -30], [3, 12], [-3, 12]], x, y), C.cream, { up: 1.5 }); sheet(s, oval(x, y + 18, 8, 11), C.green, { up: 1.5 }); sheet(s, move([[0, -14], [13, -34], [0, -27], [-13, -34]], x, y), C.rose, { up: 1.5 }); };
const CHARM_ART: Record<Charm, (s: Sheet) => void> = {
  herb: (s) => { for (const [x, a] of [[-14, 2.2], [14, 0.95], [0, Math.PI / 2]] as Pt[]) { thin(s, [[0, -34], [x, -4]], 4, '#3d7a68'); leaf(s, x * 1.5, 10 + (x ? 0 : 10), 26, a, x ? C.green : '#86d6b0'); } sheet(s, box(0, -26, 26, 9, 3), C.amber, { up: 1.5 }); },
  soft: (s) => { thin(s, [[0, -38], [0, 4]], 7, C.cream); for (const [x, y, r] of [[-11, 12, 14], [11, 12, 14], [0, 24, 15], [0, 6, 13]]) sheet(s, oval(x, y, r), '#fbdfe0', { up: 1.2, shade: 0.2 }); },
  long: (s) => { sheet(s, [[-34, -30], [-24, -38], [36, 26], [27, 35]], '#c7d98a'); for (const k of [0.25, 0.5, 0.75]) thin(s, [[-34 + 61 * k - 1, -30 + 65 * k + 1], [-24 + 60 * k + 1, -38 + 64 * k - 1]], 3, '#7f9a56'); s.fill(oval(31.5, 30.5, 4, 6, 45), C.ink); },
  strong: (s) => { sheet(s, smooth([[-22, -34], [-26, -4], [-9, 10], [-9, 26], [9, 26], [9, 10], [26, -4], [22, -34]]), '#a7c8f2'); s.fill(smooth([[-20, -32], [-22, -8], [0, -3], [22, -8], [20, -32]]), '#8a5fc0'); sheet(s, box(0, 30, 24, 10, 3), '#c99a6b', { up: 1.5 }); s.fill(oval(-8, -17, 4), '#d3b4f0'); s.fill(oval(7, -24, 3), '#d3b4f0'); },
  shoes: (s) => { for (const [x, y] of [[-14, 8], [12, -14]]) { sheet(s, smooth([[x - 20, y - 8], [x - 20, y + 12], [x - 8, y + 14], [x + 2, y + 4], [x + 24, y + 2], [x + 26, y - 10]]), C.rose); sheet(s, box(x + 3, y - 12, 48, 8, 4), C.cream, { up: 1 }); } },
  spare: (s) => { dart(s, -19, 2); dart(s, 19, 2); dart(s, 0, 8); },
  song: (s) => { thin(s, [[-14, -20], [-14, 24], [20, 32], [20, -12]], 6, C.rose); thin(s, [[-14, 22], [20, 30]], 9, C.rose); for (const [x, y] of [[-22, -22], [12, -14]]) sheet(s, oval(x, y, 11, 8.5, 18), C.rose, { up: 1.5 }); },
};
/** Fourteen pillows, two for each animal: whose, tone, second tone, sign. */
export const PILLOWS: [who: Kind, tone: string, second: string, sign: number][] = [['hare', '#ef7f8d', '#ffd9d2', 0], ['hare', '#ff9f43', '#5fb39a', 1], ['tanuki', '#5fb39a', '#fff6dc', 2], ['tanuki', '#d9604f', '#ffe9a8', 3], ['deer', '#e7b45c', '#8a5a48', 1], ['deer', '#6aa25f', '#fff6dc', 0], ['owl', '#ffe9a8', '#5e4f96', 3], ['owl', '#a7c8f2', '#2f4289', 4], ['hog', '#d3b4f0', '#5a5178', 0], ['hog', '#c7d98a', '#7f9a56', 2], ['sheep', '#a7c8f2', '#fff6dc', 4], ['sheep', '#46355c', '#ffe9a8', 3], ['bear', '#d9604f', '#fff6dc', 1], ['bear', '#ffe9a8', '#ff9f43', 0]];
const pillow = (i: number) => (s: Sheet): void => { const [, a, b, m] = PILLOWS[i], p = i % 2 ? smooth([[-46, 0], [-36, 15], [0, 18], [36, 15], [46, 0], [36, -15], [0, -18], [-36, -15]]) : smooth([[-48, 19], [-20, 14], [20, 14], [48, 19], [42, 0], [48, -19], [20, -14], [-20, -14], [-48, -19], [-42, 0]], true, 5); sheet(s, p, a, { up: 3 }); const w = s.area(p); if (m === 0) [-28, -10, 8, 26].forEach((x, j) => s.lay(s.area(oval(x, j % 2 ? 5 : -5, 4)), b, { within: w })); if (m === 1) for (const x of [-30, -15, 0, 15, 30]) s.lay(s.line([[x, -20], [x, 20]], 4), b, { within: w }); if (m === 2) leaf(s, 0, 0, 18, 0.3, b); if (m === 3) s.fill(star(11), b); if (m === 4) for (const x of [-22, 0, 22]) sheet(s, oval(x, 0, 9, 6), b, { up: 1 }); };

export type Picture = [w: number, h: number, k: number, how: (s: Sheet) => void | Generator<undefined>];
export const PAINTINGS: Record<string, Picture> = {
  'moss-0': [130, 160, 2, moss(0)], 'moss-1': [130, 160, 2, moss(1)], 'moss-2': [130, 160, 2, moss(-1)], 'walk-1': [130, 160, 2, moss(0, 1)], 'walk-2': [130, 160, 2, moss(0, -1)], reed: [96, 110, 2, reed],
  // Moss in bed, only the head on its pillow; the quilt is a sheet of its own so that somebody can pull it up.
  bed: [420, 220, 1.5, (s) => { sheet(s, smooth([[-190, -90], [-196, 10], [-150, 70], [150, 70], [196, 10], [190, -90]]), C.cream, { up: 6 }); sheet(s, oval(0, -4, 78, 74), '#46355c', { up: 5 }); sheet(s, oval(0, -22, 58, 52), '#f6d3b4', { up: 1 }); sheet(s, smooth([[-62, 6], [-44, 48], [0, 58], [44, 48], [62, 6], [30, 18], [0, 8], [-30, 18]]), '#46355c', { up: 2 }); for (const k of [-1, 1]) { thin(s, oval(k * 24, -20, 13, 8, 0, 200, 340), 4.5, C.ink); s.fill(oval(k * 38, -38, 10, 7), '#f2a590'); } thin(s, oval(0, -46, 8, 5, 0, 200, 340), 4, C.ink); }],
  quilt: [860, 460, 1, (s) => { sheet(s, smooth([[-420, 150], [-240, 184], [0, 170], [240, 184], [420, 150], [420, -240], [-420, -240]]), C.green, { up: 8 }); sheet(s, smooth([[-420, 150], [-240, 184], [0, 170], [240, 184], [420, 150], [420, 100], [240, 132], [0, 118], [-240, 132], [-420, 100]]), C.cream, { up: 4 }); for (let i = 0; i < 26; i++) s.fill(move(star(12), -330 + (i % 7) * 110 + (Math.floor(i / 7) % 2) * 55, 60 - Math.floor(i / 7) * 82), '#86d6b0'); }],
  fire: [100, 100, 2, (s) => { s.glow(0, 0, 48, C.amber, 0.5); sheet(s, smooth([[-30, -12], [-24, -38], [24, -38], [30, -12]], true, 4), '#8a4a3c'); sheet(s, oval(0, -12, 33, 9), '#b8674c', { up: 2 }); sheet(s, smooth([[-18, -12], [-21, 6], [-8, 18], [-3, 36], [12, 20], [20, 4], [16, -12]]), C.amber, { up: 1 }); s.fill(smooth([[-9, -11], [-10, 2], [0, 18], [9, 2], [8, -11]]), C.moon); }],
  flame: [260, 260, 0.5, (s) => { s.glow(0, 0, 128, C.amber, 0.55); }], dart: [44, 80, 2, (s) => dart(s)], cake: [64, 64, 2, (s) => { sheet(s, oval(0, 0, 25), '#e7b45c'); s.lay(s.line(oval(0, 0, 18), 2.4), '#b98352'); for (const [x, y] of [[-8, 5], [8, 6], [0, -8]]) s.fill(oval(x, y, 3.4), '#7d5248'); }], 'cake-0': [64, 64, 2, (s) => { s.lay(s.line(oval(0, 0, 23), 3), C.pale, { alpha: 0.55 }); }],
  flute: [72, 72, 2, (s) => { sheet(s, [[-28, -16], [-22, -26], [28, 16], [22, 26]], '#c7d98a'); for (const k of [0.35, 0.55, 0.75]) s.fill(oval(-25 + 50 * k, -21 + 42 * k, 3.6), C.ink); }], sweet: [64, 64, 2, moonSweet], stamp: [96, 96, 2, (s) => { sheet(s, star(40, 12, 0.86), C.moon); s.fill(smooth([[10, 24], [-14, 20], [-24, 0], [-14, -20], [10, -24], [-4, -10], [-6, 8]]), C.mid); s.fill(move(star(8), 14, 4), C.amber); }], 'stamp-0': [96, 96, 2, (s) => { for (let i = 0; i < 16; i++) s.lay(s.line(oval(0, 0, 34, 34, 0, i * 22.5, i * 22.5 + 12), 3.4), C.pale, { alpha: 0.7 }); }],
  moon: [300, 300, 1, (s) => { s.glow(0, 0, 148, C.moon, 0.55); s.fill(oval(0, 0, 80), C.moon); s.fill(oval(-26, 22, 15), '#f3d88c'); s.fill(oval(22, -8, 10), '#f3d88c'); s.fill(oval(-10, -30, 8), '#f3d88c'); }], badge: [64, 64, 2, (s) => { sheet(s, oval(0, 0, 26), C.moon, { up: 2 }); }], 'badge-low': [64, 64, 2, (s) => { sheet(s, oval(0, 0, 26), C.amber, { up: 2 }); }],
  cell: [100, 100, 1, (s) => { s.fill(box(0, 0, 90, 90, 16), '#ffffff'); }], ring: [130, 130, 1.5, (s) => { s.lay(s.soft(s.line(oval(0, 0, 54), 9), 6), C.moon, { alpha: 0.8 }); s.lay(s.line(oval(0, 0, 54), 5), C.moon); }], bead: [28, 28, 2, (s) => { s.fill(oval(0, 0, 8), C.moon); }], puff: [90, 90, 1.5, (s) => { for (const [x, y, r] of [[-14, -4, 18], [14, -4, 18], [0, 12, 20], [0, -10, 16]]) sheet(s, oval(x, y, r), '#cfe6d8', { up: 1, shade: 0.12 }); }], yawn: [90, 60, 1.5, (s) => { for (const [x, y, r] of [[-20, -8, 10], [2, 2, 14], [26, 12, 17]]) sheet(s, oval(x, y, r), '#ffffff', { up: 1, shade: 0.15 }); }],
  crack: [70, 70, 2, (s) => { for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3 + 0.3; thin(s, [[Math.cos(a) * 14, Math.sin(a) * 14], [Math.cos(a) * 30, Math.sin(a) * 30]], 5, C.amber); } }], left: [48, 48, 2, (s) => { thin(s, [[8, 16], [-9, 0], [8, -16]], 8, C.ink); }], bars: [48, 48, 2, (s) => { for (const x of [-9, 9]) thin(s, [[x, 14], [x, -14]], 8, C.ink); }], lock: [48, 48, 2, (s) => { thin(s, oval(0, 5, 9, 12, 0, 0, 180), 5, C.pale); s.fill(box(0, -7, 30, 22, 5), C.pale); }],
  'aim-0': [72, 72, 2, (s) => { thin(s, [[0, -24], [0, 14]], 8, C.ink); thin(s, [[-15, 4], [0, 22], [15, 4]], 8, C.ink); }], 'aim-1': [72, 72, 2, (s) => { thin(s, [[-20, -20], [14, 14]], 8, C.ink); thin(s, [[-5, 20], [19, 19], [20, -5]], 8, C.ink); }], 'aim-2': [72, 72, 2, (s) => { thin(s, [[20, -20], [-14, 14]], 8, C.ink); thin(s, [[5, 20], [-19, 19], [-20, -5]], 8, C.ink); }],
  finger: [90, 110, 2, (s) => { sheet(s, smooth([[-12, 44], [-2, 50], [8, 42], [9, 6], [28, 2], [34, -16], [26, -44], [-14, -44], [-34, -12], [-26, -4], [-12, -14]], true, 6), C.cream); sheet(s, box(6, -46, 48, 12, 4), C.rose, { up: 1.5 }); }], dawn: [720, 1280, 1, (s) => { s.lay(s.all(), (_x, y) => mix(mix(rgb('#ffcf9a'), rgb('#ef9aa0'), Math.max(0, Math.min(1, (y + 100) / 300))), rgb('#6a7fc4'), Math.max(0, Math.min(1, (y - 180) / 440))), { tooth: 0.2 }); s.glow(0, 60, 420, '#fff3c4', 0.7); for (let i = 0; i < 8; i++) tree(s, -350 + i * 100, 0, 190 + (i * 37) % 70, 130, '#8a6fa5', i); sheet(s, smooth([[-380, 40], [-160, 62], [80, 44], [380, 66], [380, -700], [-380, -700]]), '#6f6a9c', { up: 6 }); }],
  room: [720, 1280, 1, (s) => { s.lay(s.all(), (_x, y) => mix(rgb('#4a3a66'), rgb('#2c2a5c'), (y + 640) / 1280), { tooth: 0.24 }); for (let i = -5; i <= 5; i++) s.lay(s.line([[i * 72, 640], [i * 72, -130]], 3), '#584677', { alpha: 0.6 }); sheet(s, box(0, 300, 520, 420, 26), '#c99a6b', { up: 8 }); s.fill(box(0, 300, 470, 370, 14), '#ffcf9a'); s.lay(s.area(box(0, 300, 470, 370, 14)), (_x, y) => mix(rgb('#ffe2ad'), rgb('#8fa9e6'), Math.max(0, Math.min(1, (y - 180) / 280)))); s.glow(60, 200, 180, '#fff3c4', 0.8); for (let i = 0; i < 5; i++) tree(s, -200 + i * 100, 112, 130 + (i * 31) % 50, 90, '#7f9ac4', i + 3); thin(s, [[0, 116], [0, 484]], 12, '#b98352'); sheet(s, box(0, 108, 580, 34, 8), '#dbb083', { up: 6 });
    sheet(s, box(0, -400, 760, 500, 20), '#8a5a48', { up: 8 }); sheet(s, box(0, -430, 760, 420, 10), '#a87358', { up: 4 }); }],
};
for (const k of KINDS) for (const [n, t, pose] of [['', lit, 'up'], ['-yawn', dozy, 'yawn'], ['-sleep', blue, 'sleep']] as [string, T, Pose][]) PAINTINGS[k + n] = [124, 124, 2, (s) => BEASTS[k](s, t, pose)];
for (const c of Object.keys(CHARM_ART) as Charm[]) PAINTINGS['charm-' + c] = [92, 92, 2, CHARM_ART[c]];
for (let i = 0; i < 14; i++) PAINTINGS['pillow-' + i] = [106, 52, 2, pillow(i)];
for (let i = 0; i < 16; i++) PAINTINGS['wood-' + i] = [720, 1280, 1, wood(i % 8, i > 7)];

const PLATES: Record<string, [face: string, rim: string]> = { button: ['#c9d6ff', '#ffffff'], main: [C.moon, '#ffffff'], dark: ['#161c48', '#3d50a0'], paper: [C.cream, '#ffffff'], none: ['#24306c', '#4a60b4'], card: ['#dfe7ff', '#ffffff'] };
/** Pictures live as long as the game does, not only for a scene. */
const made = new Set<string>(), begun = new Map<string, { s: Sheet; g: Generator<undefined> }>();
export class Art {
  private write: Paint;
  constructor(ctx: Ctx) { this.write = paint(ctx); }
  static size(name: string, k = 1): { width: number; height: number } { const [w, h] = PAINTINGS[name]; return { width: w * k, height: h * k }; }
  has(name: string): boolean { return !!HAVE[name] || made.has(name); }
  /** Paints a little of a picture; true when it is finished. */
  part(name: string, ms: number): boolean {
    if (this.has(name)) return true; const [w, h, k, how] = PAINTINGS[name]; let b = begun.get(name);
    if (!b) { const s = new Sheet(w, h, k), g = how(s); if (!g) { this.keep(name, s); return true; } b = { s: s, g: g }; begun.set(name, b); }
    const end = Date.now() + ms; do if (b.g.next().done) { this.keep(name, b.s); begun.delete(name); return true; } while (Date.now() < end); return false;
  }
  private keep(name: string, s: Sheet): void { const [w, h] = PAINTINGS[name]; made.add(name); this.write.write('p-' + name, s.pixels(), { width: w, height: h }); }
  get(name: string): string { if (HAVE[name]) return name; this.part(name, 1e9); return 'p-' + name; }
  plate(kind: string, w: number, h: number): string {
    w = Math.round(w / 4) * 4; h = Math.round(h / 4) * 4; const name = `plate-${kind}-${w}-${h}`; if (made.has(name)) return name; made.add(name);
    const s = new Sheet(w + 20, h + 20, 1.5), [face, rim] = PLATES[kind] ?? PLATES.button, r = Math.min(26, h * 0.3), p = box(0, 1, w - 2, h - 2, r); s.shade(p, 8, 0, -5, 0.5, '#070a22'); s.fill(p, rim); const q = box(0, 0, w - 6, h - 6, r - 2), a = rgb(face), b = rgb(blend(face, C.deep, kind === 'dark' ? 0 : 0.12)); s.lay(s.area(q), (_x, y) => mix(b, a, y / h + 0.5), { tooth: 0.2 });
    this.write.write(name, s.pixels(), { width: w + 20, height: h + 20 }); return name;
  }
}
