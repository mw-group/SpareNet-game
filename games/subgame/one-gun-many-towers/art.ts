// Everything that is seen in One Gun, Many Towers. Each thing has one name; `art.get(name)` gives a picture for it: the file of
// that name if there is one (have.ts), otherwise the painting below. Look: old wind-up tin toys. Printed enamel in mint, cream,
// tomato and mustard on pressed plates, with seams, rivets, a gloss along the upper edge, and paint chipped off down to the grey metal.

import type { Ctx } from '../../../engine/api/core';
import { paint, type Paint } from '../../../engine/api/paint';
import { box, dice, mix, oval, rgb, run, Sheet, smooth, type Mask, type Pt } from './brush';
import { HAVE } from './have';
import { FIELDS, H, landOf, W } from './rules';

export const C = { back: '#1f4a4c', deep: '#173739', cream: '#fff2d2', paper: '#f4e2b8', ink: '#35241c', soft: '#6d5747', red: '#d8452f', mustard: '#e8a92c', teal: '#2f8a86', mint: '#a9d3bd', blue: '#3f7fb5', plum: '#7b4a7f', metal: '#a9adab', dark: '#20302f', pale: '#cfe3d2' };
/** A square of the field. */
export const Z = 78;
type How = (s: Sheet) => void | Generator<undefined>;
type Row = [w: number, h: number, k: number, how: How];

const move = (p: Pt[], x: number, y: number, z = 1, turn = 0): Pt[] => { const c = Math.cos(turn), d = Math.sin(turn); return p.map(([u, v]) => [x + (u * c - v * d) * z, y + (u * d + v * c) * z] as Pt); };
const dark = (tone: string, k = 0.35): string => '#' + mix(rgb(tone), [40, 24, 20], k).map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');
const light = (tone: string, k = 0.4): string => '#' + mix(rgb(tone), [255, 250, 232], k).map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');
/** Pressed and printed: darker at the rim, a gloss along the top. */
function tin(s: Sheet, p: Pt[], tone: string, o: { gloss?: number; edge?: number; shade?: number } = {}): Mask {
  if (o.shade !== 0) s.shade(p, 7, 2, -5, o.shade ?? 0.34, '#1a2424'); const m = s.area(p), ys = p.map((v) => v[1]), top = Math.max(...ys), low = Math.min(...ys);
  s.lay(m, run([[low, dark(tone, 0.16)], [(top + low) / 2, tone], [top, light(tone, 0.16)]])); s.lay(s.line([...p, p[0]], o.edge ?? 3), dark(tone, 0.45), { within: m });
  if (o.gloss !== 0) { const xs = p.map((v) => v[0]), cx = (Math.max(...xs) + Math.min(...xs)) / 2, cy = (top + low) / 2, tall = top - low, q = p.map(([x, y]) => [cx + (x - cx) * 0.84, cy + (y - cy) * 0.8] as Pt).filter(([, y]) => y > low + tall * 0.72).sort((u, v) => u[0] - v[0]); if (q.length > 1) s.lay(s.line(q, Math.min(6, Math.max(2, tall * 0.05))), '#ffffff', { alpha: o.gloss ?? 0.5, within: m }); } return m;
}
const rivet = (s: Sheet, x: number, y: number, r = 4, tone: string = C.metal): void => { s.fill(oval(x + 0.6, y - 1.2, r * 1.15), dark(tone, 0.6), { alpha: 0.55 }); s.fill(oval(x, y, r), tone); s.fill(oval(x - r * 0.3, y + r * 0.35, r * 0.38), '#ffffff', { alpha: 0.8 }); };
/** Paint come off: grey metal with a light lower lip. */
function chip(s: Sheet, x: number, y: number, r: number, seed: number, within?: Mask): void { const d = dice(seed), p = smooth(Array.from({ length: 7 }, (_, i) => { const a = i / 7 * Math.PI * 2, q = r * (0.5 + d() * 0.7); return [x + Math.cos(a) * q * 1.3, y + Math.sin(a) * q * 0.8] as Pt; }), true, 4); s.fill(move(p, 0, -1.2), '#fff6df', { alpha: 0.5, within: within }); s.fill(p, '#8f9694', { within: within }); s.lay(s.line(p.slice(0, 14), 1.4), '#5d6664', { alpha: 0.8, within: within }); }
const bar = (s: Sheet, p: Pt[], w: number, tone: string, alpha = 1): void => { s.lay(s.line(p, w), tone, { alpha: alpha }); };
const star = (x: number, y: number, r: number, n = 5, k = 0.45, turn = 0): Pt[] => Array.from({ length: n * 2 }, (_, i) => { const a = Math.PI / 2 + turn + i * Math.PI / n, q = i % 2 ? r * k : r; return [x + Math.cos(a) * q, y + Math.sin(a) * q] as Pt; });

// ───────── the fields ─────────

const GROUND: [plate: string, print: string, road: string, edge: string][] = [['#a9d3bd', '#7fb59b', '#f6dfa6', '#c98f3f'], ['#9fcbd8', '#6fa7ba', '#f7e4c0', '#c07a4a'], ['#e3b896', '#c98f6b', '#fbeccb', '#a8573d'], ['#b9b3d3', '#8d84b4', '#f4e0b4', '#9a5a72']];
function* field(s: Sheet, n: number): Generator<undefined> {
  const [plate, print, road, edge] = GROUND[Math.floor(n / 5)], l = landOf(FIELDS[n]), r = dice(n * 91 + 5), X = (x: number): number => (x - (W - 1) / 2) * Z, Y = (y: number): number => ((H - 1) / 2 - y) * Z, all = box(0, 0, W * Z, H * Z, 14), whole = s.area(all);
  s.lay(whole, run([[-H * Z / 2, dark(plate, 0.1)], [H * Z / 2, light(plate, 0.12)]])); yield;
  // Squares, printed only just darker, so that the eye can count them.
  for (let y = 0; y < H; y++) { for (let x = 0; x < W; x++) if ((x + y) % 2) s.fill(box(X(x), Y(y), Z, Z), print, { alpha: 0.16, within: whole }); yield; }
  for (let y = 0; y < H; y++) { for (let x = 0; x < W; x++) { const c = y * W + x; if (l.road[c] || l.rock[c] || l.gun === c) continue; const k = r(); if (k < 0.2) for (let i = 0; i < 3; i++) { const u = X(x) - 22 + r() * 44, v = Y(y) - 24 + r() * 44; for (const d of [-5, 0, 5]) bar(s, [[u, v], [u + d, v + 11 - Math.abs(d) * 0.6]], 2.4, print, 0.8); } else if (k < 0.32) { const u = X(x) - 14 + r() * 28, v = Y(y) - 14 + r() * 28; for (let i = 0; i < 5; i++) { const a = i * 1.257; s.fill(oval(u + Math.cos(a) * 6, v + Math.sin(a) * 6, 4), C.cream, { alpha: 0.75 }); } s.fill(oval(u, v, 3), C.mustard); } } yield; }
  const lanes = l.lanes.map((q) => { const p = q.map(([x, y]) => [X(x), Y(y)] as Pt); return [[p[0][0] - 60, p[0][1]] as Pt, ...p, [p[p.length - 1][0] + 60, p[p.length - 1][1]] as Pt]; });
  for (const p of lanes) s.lay(s.soft(s.line(move(p, 2, -5), 64), 7), '#1a2424', { alpha: 0.26, within: whole }); yield; for (const p of lanes) s.lay(s.line(p, 64), edge, { within: whole }); yield; for (const p of lanes) s.lay(s.line(p, 55), road, { within: whole }); yield;
  // Little printed stones along the way, and arrows where it begins.
  for (const p of lanes) for (let i = 1; i < p.length; i++) if (r() < 0.75) { const [x, y] = p[i]; for (const d of [-18, 18]) s.fill(oval(x + (r() * 30 - 15), y + d * (0.7 + r() * 0.3), 3.4, 2.4), edge, { alpha: 0.5, within: whole }); } for (const p of lanes) for (const d of [0, 16]) bar(s, [[p[1][0] - 26 + d, p[1][1] + 11], [p[1][0] - 15 + d, p[1][1]], [p[1][0] - 26 + d, p[1][1] - 11]], 5, edge, 0.9); yield;
  for (let c = 0; c < l.rock.length; c++) if (l.rock[c]) { const x = X(c % W), y = Y(Math.floor(c / W)), p = smooth([[-32, -20], [-28, 10], [-10, 28], [14, 25], [30, 8], [32, -20], [4, -28]].map(([u, v]) => [x + u + r() * 5, y + v + r() * 5] as Pt), true, 5), m = tin(s, p, '#8d979a', { gloss: 0 }); s.fill([[x - 10, y + 28], [x + 14, y + 25], [x + 4, y + 4], [x - 16, y + 8]], '#b9c2c2', { within: m }); s.fill([[x + 4, y + 4], [x + 14, y + 25], [x + 30, y + 8], [x + 32, y - 20]], '#6d787c', { alpha: 0.6, within: m }); yield; }
  // Seams of the pressed plates, rivets at their corners.
  for (const x of [-Z * 2, Z * 2]) { bar(s, [[x, -400], [x, 400]], 1.6, dark(plate, 0.5), 0.35); bar(s, [[x + 1.6, -400], [x + 1.6, 400]], 1.2, '#ffffff', 0.3); } for (const x of [-Z * 6 + 12, -Z * 2 - 9, Z * 2 + 9, Z * 6 - 12]) for (const y of [-Z * 4 + 12, Z * 4 - 12]) rivet(s, x, y, 4.4); s.lay(s.line([...all, all[0]], 7), dark(plate, 0.5), { within: whole }); yield;
  for (let i = 0; i < 9; i++) { const side = r() < 0.5, x = side ? (r() < 0.5 ? -1 : 1) * (W * Z / 2 - 8 - r() * 14) : (r() - 0.5) * W * Z, y = side ? (r() - 0.5) * H * Z : (r() < 0.5 ? -1 : 1) * (H * Z / 2 - 6 - r() * 12); chip(s, x, y, 5 + r() * 8, n * 17 + i, whole); }
}

// ───────── the gun, the towers ─────────

/** Seen from above, the mouth to the right. */
function gun(s: Sheet, coat: string): void {
  const brass = coat === 'c1' ? '#e2647c' : coat === 'c2' ? '#2f3f78' : coat === 'c3' ? '#efb52e' : coat === 'c4' ? '#f0e2c4' : '#c98a2f';
  for (const y of [-25, 25]) { tin(s, box(-8, y, 40, 13, 6), C.red); for (const x of [-20, -8, 4]) bar(s, [[x, y - 5], [x, y + 5]], 2, dark(C.red, 0.5)); } tin(s, box(-12, 0, 36, 42, 8), C.teal); const p: Pt[] = [[-32, -10], [-26, -16], [-6, -15], [30, -11], [32, -14], [40, -14], [40, 14], [32, 14], [30, 11], [-6, 15], [-26, 16], [-32, 10]], m = tin(s, p, brass);
  if (coat === 'c1') for (const [x, y] of [[-20, 6], [-8, -7], [4, 6], [14, -5], [24, 5], [-20, -8]]) s.fill(oval(x, y, 2, 1.4, 40), C.cream, { within: m }); if (coat === 'c2') for (const [x, y, q] of [[-20, 6, 4], [-6, -6, 5], [8, 5, 4], [22, -3, 4]]) s.fill(star(x, y, q), '#ffe9a0', { within: m }); if (coat === 'c3') for (const x of [-20, -4, 12, 28]) s.fill(box(x, 0, 7, 40), C.ink, { within: m }); if (coat === 'c4') for (let i = 0; i < 9; i++) for (const y of [-9, 9]) s.fill([[-32 + i * 9, y], [-27.5 + i * 9, y + 9], [-23 + i * 9, y], [-27.5 + i * 9, y - 9]], i % 2 ? C.teal : C.red, { within: m });
  for (const x of [-10, 12]) bar(s, [[x, -15], [x, 15]], 3, dark(brass, 0.45)); bar(s, [[-26, 7], [28, 6]], 3.4, '#ffffff', 0.5); s.fill(oval(39, 0, 4, 9), '#2a1d18'); rivet(s, -34, 0, 6, brass);
}
const TONE: Record<string, string> = { bend: '#e8a92c', heavy: '#b5532c', frost: '#4f9fd0', fork: '#4d9a57', fire: '#d8452f', back: '#7b4a7f' };
/** A round tin foot; what stands on it says what it does. */
function foot(s: Sheet, tone: string): void { tin(s, oval(0, -2, 33), dark(tone, 0.25)); tin(s, oval(0, 1, 27), light(tone, 0.62), { shade: 0, gloss: 0 }); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3 + 0.52; rivet(s, Math.cos(a) * 29.5, Math.sin(a) * 29.5 - 1, 2.4); } }
/** kind + how it leans. The bend is a slanting mirror. */
function tower(s: Sheet, kind: string, lean = 1): void {
  const tone = TONE[kind]; foot(s, tone); if (kind === 'bend') { const q = move(box(0, 0, 66, 15, 6), 0, 1, 1, lean === 1 ? Math.PI / 4 : -Math.PI / 4); tin(s, q, tone); const m = s.area(move(box(0, 0, 54, 5, 2.5), 0, 1, 1, lean === 1 ? Math.PI / 4 : -Math.PI / 4)); s.lay(m, '#fffbe9'); return; }
  if (kind === 'heavy') { tin(s, [[-20, -15], [-13, 9], [13, 9], [20, -15]], tone); s.lay(s.line(oval(0, 14, 8), 5), dark(tone, 0.3)); bar(s, [[-7, -4], [7, -4]], 4, C.cream); bar(s, [[0, -11], [0, 3]], 4, C.cream); }
  else if (kind === 'frost') { for (let i = 0; i < 3; i++) { const a = i * Math.PI / 3 + Math.PI / 2, u = Math.cos(a), v = Math.sin(a); bar(s, [[-u * 21, 1 - v * 21], [u * 21, 1 + v * 21]], 5.4, dark(tone, 0.1)); for (const d of [-1, 1]) for (const e of [-0.6, 0.6]) { const b = a + (d < 0 ? Math.PI : 0); bar(s, [[Math.cos(b) * 12, 1 + Math.sin(b) * 12], [Math.cos(b) * 12 + Math.cos(b + e) * 8, 1 + Math.sin(b) * 12 + Math.sin(b + e) * 8]], 4, dark(tone, 0.1)); } } s.fill(oval(0, 1, 5), C.cream); }
  else if (kind === 'fork') { bar(s, [[0, -18], [0, 0], [-15, 15]], 8, dark(tone, 0.12)); bar(s, [[0, 0], [15, 15]], 8, dark(tone, 0.12)); for (const d of [-1, 1]) s.fill([[d * 22, 21], [d * 21, 5], [d * 6, 20]], dark(tone, 0.12)); }
  else if (kind === 'fire') { s.fill(smooth([[-15, -10], [-13, 6], [-6, 2], [1, 24], [10, 8], [15, -6], [8, -18], [-7, -18]], true, 6), tone); s.fill(smooth([[-6, -10], [1, 6], [7, -8], [3, -15], [-3, -15]], true, 6), '#ffd25a'); }
  else { bar(s, [...oval(0, 3, 13, 13, 0, 200, -20)], 7.5, tone); s.fill([[3, -4], [23, -4], [13, -18]], tone); bar(s, [[-12.4, 0], [-12.4, -15]], 7.5, tone); }
}

// ───────── those who come ─────────

/** From above, walking to the right; `step` swings the legs. */
function bug(s: Sheet, kind: string, step: number): void {
  const [len, wide, tone] = ({ w: [21, 17, '#d8452f'], f: [22, 11, '#efb52e'], s: [22, 19, '#5d7f95'], b: [31, 27, '#7b4a7f'], l: [34, 30, '#2f3f4c'] } as Record<string, [number, number, string]>)[kind], big = kind === 'b' || kind === 'l';
  for (const d of [-1, 1]) for (let i = 0; i < 3; i++) { const x = (i - 1) * len * 0.55, k = (i + (d > 0 ? 0 : 1) + step) % 2 ? 5 : -5; bar(s, [[x, d * wide * 0.7], [x + k * 0.5, d * (wide + 5)], [x + k, d * (wide + 9)]], big ? 5 : 3.8, C.ink); }
  const head = oval(len * 0.86, 0, wide * 0.52, wide * 0.6); tin(s, head, C.ink, { gloss: 0.3 }); for (const d of [-1, 1]) { bar(s, [[len * 1.1, d * 4], [len * 1.38, d * wide * 0.5]], 2.6, C.ink); s.fill(oval(len * 1.0, d * wide * 0.32, big ? 5 : 3.6), C.cream); s.fill(oval(len * 1.04, d * wide * 0.32, big ? 2.4 : 1.8), C.ink); }
  const body = oval(-2, 0, len, wide), m = tin(s, body, tone); if (kind === 'w') for (const [x, y] of [[-10, 8], [-10, -8], [6, 9], [6, -9]]) s.fill(oval(x, y, 3.4), C.ink, { within: m }); if (kind === 'f') for (const x of [-12, -2, 8]) s.fill(box(x, 0, 4.4, 40), C.ink, { within: m });
  if (kind === 's') { for (const x of [-13, -2, 9]) s.lay(s.line(oval(x, 0, 5, wide, 0, -90, 90), 3), '#c9d6dc', { within: m }); s.lay(s.line([...body], 4), '#dbe5e8', { alpha: 0.7, within: m }); } if (kind === 'b') { for (const y of [-13, 0, 13]) s.fill(oval(-4, y, 20, 3.4), '#f0c14b', { alpha: 0.9, within: m }); } if (kind === 'l') { for (const x of [-20, -6, 8]) s.fill(box(x, 0, 5, 80), '#e8a92c', { within: m }); s.fill([[len * 0.52, -13], [len * 0.52, 13], [len * 0.95, 15], [len * 0.74, 7], [len * 1.02, 0], [len * 0.74, -7], [len * 0.95, -15]], '#ffce4a'); }
  bar(s, [[-len, 0], [len * 0.7, 0]], 1.8, dark(tone, 0.5), 0.8);
}

// ───────── people of tin ─────────

function man(s: Sheet, who: 'hob' | 'mina', x = 0, y = 0, z = 1): void {
  const P = (p: Pt[]): Pt[] => move(p, x, y, z), skin = '#f0c39b', coat = who === 'hob' ? C.teal : C.mustard; tin(s, P(smooth([[-78, -130], [-70, -66], [-34, -48], [34, -48], [70, -66], [78, -130]], true, 5)), coat); for (const v of [-80, -106]) rivet(s, x, y + v * z, 5 * z, C.metal); if (who === 'mina') { bar(s, P([[-34, -52], [-26, -128]]), 9 * z, C.red); bar(s, P([[34, -52], [26, -128]]), 9 * z, C.red); }
  if (who === 'mina') for (const d of [-1, 1]) { tin(s, P(oval(d * 66, 2, 20, 26, d * 20)), '#8a4a2a'); tin(s, P(oval(d * 53, 22, 8)), C.red); }
  tin(s, P(oval(0, 0, 54, 56)), skin, { gloss: 0.35 }); for (const d of [-1, 1]) { s.fill(P(oval(d * 20, 6, 6.4, 8)), C.ink); s.fill(P(oval(d * 20 + 2, 9, 2.2)), '#ffffff'); s.fill(P(oval(d * 34, -13, 11, 8)), C.red, { alpha: 0.4 }); }
  if (who === 'hob') { for (const d of [-1, 1]) { s.fill(P(smooth([[0, -10], [d * 20, -8], [d * 40, -20], [d * 24, -27], [0, -20]], true, 5)), '#efe9dc'); bar(s, P([[d * 10, 22], [d * 30, 26]]), 7 * z, '#efe9dc'); } s.fill(P(oval(0, -5, 8, 7)), '#dc8f6c'); tin(s, P(smooth([[-56, 22], [-52, 52], [0, 68], [52, 52], [56, 22], [0, 34]], true, 6)), C.red); tin(s, P(box(0, 27, 122, 13, 6)), dark(C.red, 0.2)); tin(s, P(oval(0, 70, 9)), C.mustard); }
  else { bar(s, P([[-14, -22], [0, -29], [14, -22]]), 5 * z, C.ink); s.fill(P(oval(0, -7, 5, 4)), '#dc8f6c'); tin(s, P(smooth([[-55, 8], [-52, 44], [0, 62], [52, 44], [55, 8], [30, 32], [-6, 36], [-30, 26]], true, 6)), '#8a4a2a'); tin(s, P([[-54, 30], [-20, 46], [20, 46], [54, 30], [52, 42], [20, 58], [-20, 58], [-52, 42]]), C.teal, { gloss: 0 }); }
}
const icon = (how: How): Row => [80, 80, 1.3, how];
const dash = (tone: string, edge: string): Row => [Z, 20, 1.3, (s) => { for (const x of [-Z / 4, Z / 4]) { bar(s, [[x - 9, 0], [x + 9, 0]], 11, edge, 0.75); bar(s, [[x - 9, 0], [x + 9, 0]], 6.4, tone); } }];
const shot = (tone: string, ice: boolean, fire: boolean): Row => [64, 64, 1.5, (s) => { if (fire) { s.glow(-4, 0, 28, '#ff9b3a', 0.8); s.fill(smooth([[-30, 0], [-12, 13], [8, 13], [8, -13], [-12, -13]], true, 5), '#ff9b3a', { alpha: 0.9 }); } if (ice) { s.glow(0, 0, 28, '#aee6ff', 0.95); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; bar(s, [[Math.cos(a) * 10, Math.sin(a) * 10], [Math.cos(a) * 21, Math.sin(a) * 21]], 3.4, '#e4f8ff'); } } tin(s, oval(0, 0, 13), tone, { gloss: 0.8 }); }];
/** A sheet of printed tin for a room: broad stripes, a seam, rivets. */
function* wall(s: Sheet, a: string, b: string): Generator<undefined> { s.fill(box(0, 0, 1700, 800), a); yield; for (let x = -800; x <= 800; x += 160) s.fill(box(x, 0, 80, 800), b, { alpha: 0.5 }); yield; const r = dice(12); for (let i = 0; i < 26; i++) chip(s, -820 + r() * 1640, (r() < 0.5 ? -1 : 1) * (300 + r() * 80), 5 + r() * 10, i); yield; for (const y of [-352, 352]) { s.fill(box(0, y, 1700, 40), dark(a, 0.3)); bar(s, [[-840, y + 19], [840, y + 19]], 2, '#ffffff', 0.3); for (let x = -800; x <= 800; x += 80) rivet(s, x, y, 5, C.mustard); yield; } }

export const PAINTINGS: Record<string, Row> = {
  gun: [100, 100, 1.5, (s) => gun(s, '')], 'gun-c1': [100, 100, 1.5, (s) => gun(s, 'c1')], 'gun-c2': [100, 100, 1.5, (s) => gun(s, 'c2')], 'gun-c3': [100, 100, 1.5, (s) => gun(s, 'c3')], 'gun-c4': [100, 100, 1.5, (s) => gun(s, 'c4')],
  'bend-1': [84, 84, 1.5, (s) => tower(s, 'bend', 1)], 'bend-2': [84, 84, 1.5, (s) => tower(s, 'bend', 2)], heavy: [84, 84, 1.5, (s) => tower(s, 'heavy')], frost: [84, 84, 1.5, (s) => tower(s, 'frost')], fork: [84, 84, 1.5, (s) => tower(s, 'fork')], fire: [84, 84, 1.5, (s) => tower(s, 'fire')], back: [84, 84, 1.5, (s) => tower(s, 'back')],
  ...Object.fromEntries('wfsbl'.split('').flatMap((k) => [0, 1].map((n) => [`${k}-${n + 1}`, [k === 'b' || k === 'l' ? 110 : 76, k === 'b' || k === 'l' ? 90 : 62, 1.5, (s: Sheet) => bug(s, k, n)] as Row]))),
  key: [34, 34, 1.5, (s) => { bar(s, [[0, -10], [0, 10]], 4, C.metal); for (const d of [-1, 1]) { tin(s, oval(0, d * 10, 6, 5), '#dfe3e0', { shade: 0.3 }); s.fill(oval(0, d * 10, 2.4, 1.8), C.ink); } }], seed: [34, 34, 1.5, (s) => { tin(s, smooth([[0, 13], [8, 0], [5, -10], [-5, -10], [-8, 0]], true, 6), '#8a5a2c'); }], sprout: [54, 54, 1.4, (s) => { bar(s, [[0, -20], [0, 4]], 4, '#4d9a57'); for (const d of [-1, 1]) tin(s, move(smooth([[0, 0], [10, 9], [24, 8], [14, -2]], true, 5).map(([x, y]) => [x * d, y] as Pt), 0, 2), '#6fbf63'); }],
  shot: shot('#5a4a44', false, false), 'shot-i': shot('#7fc4e8', true, false), 'shot-f': shot('#d8452f', false, true), 'shot-b': shot('#b58fd8', true, true), puff: [80, 80, 1, (s) => { for (const [x, y, r] of [[-10, 0, 24], [12, 8, 20], [8, -12, 18]]) s.glow(x, y, r, '#fff8e6', 0.9); }], spark: [70, 70, 1.2, (s) => { s.fill(star(0, 0, 30, 8, 0.4), '#fff3b8'); s.fill(star(0, 0, 18, 8, 0.4, 0.3), C.mustard); }],
  dash: dash('#fffdf2', '#7a5a35'), 'dash-i': dash('#8fdcff', '#1f5c84'), 'dash-f': dash('#ffb04a', '#9c2e18'), 'dash-b': dash('#d9b4ff', '#5a2f78'), lit: [Z, Z, 1, (s) => { s.lay(s.area(box(0, 0, 60, 60, 12)), '#ff8a3c', { alpha: 0.42 }); }], here: [Z + 8, Z + 8, 1.2, (s) => { const p = box(0, 0, Z, Z, 12); s.lay(s.line([...p, p[0]], 8), C.ink); s.lay(s.line([...p, p[0]], 4.6), '#ffe27a'); }],
  bars: icon((s) => { for (const x of [-12, 12]) tin(s, box(x, 0, 13, 42, 5), C.cream); }), left: icon((s) => { bar(s, [[12, 22], [-12, 0], [12, -22]], 11, C.cream); }), lock: icon((s) => { bar(s, [...oval(0, 6, 14, 18, 0, 0, 180)], 7, C.metal); tin(s, box(0, -9, 44, 34, 7), C.mustard); s.fill(oval(0, -7, 5), C.ink); s.fill(box(0, -15, 4, 12), C.ink); }),
  coin: icon((s) => { tin(s, oval(0, 0, 28), C.mustard); s.lay(s.line([...oval(0, 0, 20)], 3), dark(C.mustard, 0.4)); s.fill(star(0, 0, 12), dark(C.mustard, 0.4)); }), life: icon((s) => { tin(s, box(0, -6, 44, 44, 8), '#c98f5c'); s.fill(box(0, 14, 50, 12, 5), '#8a5a2c'); for (const [x, y] of [[-10, -4], [8, 0], [0, -16]]) s.fill(oval(x, y, 4), '#5b3417'); }),
  screw: icon((s) => { tin(s, [[-7, 6], [7, 6], [5, -28], [0, -34], [-5, -28]], C.metal); for (const y of [-2, -11, -20]) bar(s, [[-9, y], [9, y + 4]], 3, '#6d7674'); tin(s, oval(0, 16, 20, 15), C.metal); bar(s, [[-12, 14], [12, 18]], 5, C.ink); }), badge: icon((s) => { tin(s, star(0, 0, 34, 10, 0.8), C.mustard); tin(s, oval(0, 0, 20), C.cream, { shade: 0 }); bar(s, [[-10, 0], [-2, -9], [12, 9]], 6, C.teal); }), nobadge: icon((s) => { s.lay(s.area(star(0, 0, 34, 10, 0.8)), '#6f7c78', { alpha: 0.45 }); }),
  fast: icon((s) => { for (const x of [-22, 4]) tin(s, [[x, 22], [x + 22, 0], [x, -22]], C.cream); }), test: icon((s) => { bar(s, [[-30, -18], [-8, -18], [-8, 14], [20, 14]], 5, C.cream, 0.9); s.fill([[16, 26], [34, 14], [16, 2]], C.cream); tin(s, oval(-28, -18, 9), C.ink); }), go: icon((s) => { tin(s, [[-20, 28], [28, 0], [-20, -28]], C.cream); }), broom: icon((s) => { bar(s, [[24, 30], [-4, -2]], 7, '#8a5a2c'); tin(s, [[-2, 8], [8, -4], [-10, -32], [-30, -14]], C.mustard); for (const k of [0.3, 0.6]) bar(s, [[-2 + 10 * k, 8 - 12 * k], [-30 + 20 * k, -14 - 18 * k]], 2.4, dark(C.mustard, 0.5)); }),
  away: icon((s) => { bar(s, [[-18, 18], [18, -18]], 10, C.cream); bar(s, [[-18, -18], [18, 18]], 10, C.cream); }), tick: icon((s) => { bar(s, [[-20, 0], [-5, -16], [22, 18]], 10, C.teal); }), wrench: icon((s) => { bar(s, [[-20, -22], [12, 12]], 13, C.metal); tin(s, [[6, 26], [16, 32], [32, 16], [26, 6], [18, 14], [12, 8], [20, 0], [8, -2], [0, 6]], C.metal); }), hand: icon((s) => { tin(s, smooth([[-6, 36], [6, 36], [9, 4], [28, 0], [30, -20], [18, -36], [-14, -36], [-30, -12], [-22, -5], [-9, -12]], true, 5), C.cream); }), road: icon((s) => { bar(s, [[-30, -20], [-6, -20], [-6, 18], [30, 18]], 20, '#c98f3f'); bar(s, [[-30, -20], [-6, -20], [-6, 18], [30, 18]], 13, '#f6dfa6'); }), cannon: icon((s) => { tin(s, oval(-10, -14, 17), C.red); tin(s, move(box(6, 0, 52, 22, 6), -2, 4, 1, 0.45), '#c98a2f'); rivet(s, -10, -14, 5); }),
  hob: [220, 260, 1, (s) => man(s, 'hob', 0, 20)], mina: [220, 260, 1, (s) => man(s, 'mina', 0, 20)],
  ...Object.fromEntries(FIELDS.map((_, n) => [`field-${n + 1}`, [W * Z, H * Z, 1, (s: Sheet) => field(s, n)] as Row])),
  wall: [1660, 760, 0.7, (s) => wall(s, '#2b6466', '#24585a')], shop: [1660, 760, 0.7, (s) => wall(s, '#7e3a30', '#6f3029')],
  front: [1660, 760, 0.8, function* (s) {
    s.fill(box(0, 0, 1700, 800), run([[-100, '#f6dfa6'], [60, '#f3c98a'], [380, '#4fa3a0']])); yield; const sun = star(330, 120, 260, 24, 0.72); s.fill(sun, '#ffe9b0', { alpha: 0.5 }); tin(s, oval(330, 120, 96), C.mustard, { shade: 0 }); yield;
    tin(s, smooth([[-900, -420], [-900, 10], [-560, 60], [-200, 0], [120, 50], [480, 10], [900, 70], [900, -420]], true, 8), '#7fb59b', { gloss: 0 }); yield; tin(s, smooth([[-900, -420], [-900, -110], [-500, -80], [-60, -140], [380, -90], [900, -130], [900, -420]], true, 8), '#a9d3bd', { gloss: 0 }); yield;
    const road: Pt[] = smooth([[-900, -300], [-420, -290], [-140, -210], [140, -250], [420, -320], [900, -300]], false, 8); s.lay(s.line(road, 92), '#c98f3f'); yield; s.lay(s.line(road, 78), '#f6dfa6'); yield;
    for (const [x, y, z, a, b] of [[120, 60, 1, C.red, C.cream], [240, 34, 0.8, C.teal, C.mustard], [500, 44, 1.1, C.mustard, C.red], [650, 66, 0.9, C.plum, C.cream]] as [number, number, number, string, string][]) { tin(s, move(box(0, 0, 90, 84, 3), x, y, z), b); tin(s, move([[-58, 38], [0, 92], [58, 38]], x, y, z), a); s.fill(move(box(0, -22, 24, 40, 4), x, y, z), dark(a, 0.3)); for (const d of [-26, 26]) s.fill(move(box(d, 12, 18, 18, 3), x, y, z), '#4fa3a0'); for (const d of [-38, 38]) rivet(s, x + d * z, y + 34 * z, 3); yield; }
    // The line of one shot, all over the village.
    const way: Pt[] = [[-70, -120], [330, -120], [330, 230], [590, 230], [590, -200], [40, -200]], far = 46; for (let i = 1; i < way.length; i++) { const [a, b] = [way[i - 1], way[i]], n = Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / far); for (let k = 0; k < n; k++) { const x = a[0] + (b[0] - a[0]) * k / n, y = a[1] + (b[1] - a[1]) * k / n; s.fill(oval(x, y, 8), '#7a5a35'); s.fill(oval(x, y, 5.6), '#fffdf2'); } yield; } s.glow(40, -200, 60, '#fff3b8', 0.4); tin(s, oval(40, -200, 22), '#5a4a44', { gloss: 0.9 });
    const mirror = (x: number, y: number, a: number): void => { tin(s, box(x, y - 44, 20, 60, 4), C.red); tin(s, move(box(0, 0, 104, 26, 9), x, y, 1, a), C.mustard); s.fill(move(box(0, 0, 84, 8, 4), x, y, 1, a), '#fffbe9'); }; mirror(330, -120, Math.PI / 4); mirror(330, 230, Math.PI / 4); mirror(590, 230, -Math.PI / 4); mirror(590, -200, Math.PI / 4); yield;
    // The gun from the side.
    const g = (p: Pt[]): Pt[] => move(p, -190, -140, 1.7); tin(s, g([[-60, -30], [30, 0], [44, -34], [-60, -44]]), C.teal); yield; tin(s, g([[-58, -8], [-52, 22], [-20, 26], [60, 22], [62, 28], [76, 28], [76, -6], [62, -6], [60, 0], [-20, -10]]), '#c98a2f'); for (const x of [-22, 18]) bar(s, g([[x, -9], [x, 25]]), 8, dark('#c98a2f', 0.35)); rivet(s, -296, -128, 13, '#c98a2f'); yield; tin(s, oval(-206, -186, 58), C.red); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; bar(s, [[-206, -186], [-206 + Math.cos(a) * 42, -186 + Math.sin(a) * 42]], 8, C.cream); } s.lay(s.line([...oval(-206, -186, 44)], 6), dark(C.red, 0.3)); rivet(s, -206, -186, 12); yield;
    const r = dice(9); for (let i = 0; i < 22; i++) chip(s, -820 + r() * 1640, (r() < 0.5 ? -1 : 1) * (338 + r() * 30), 5 + r() * 10, 40 + i); }],
  ring: [1660, 760, 0.8, function* (s) { s.fill(box(0, 0, 1700, 800), run([[-160, '#f0b777'], [120, '#a86a86'], [380, '#2f4a72']])); yield; const r = dice(3); for (let i = 0; i < 40; i++) s.fill(star(-820 + r() * 1640, 60 + r() * 310, 3 + r() * 5, 4, 0.4), '#fff3c8', { alpha: 0.8 }); yield; tin(s, smooth([[-900, -420], [-900, -120], [-400, -60], [0, -90], [400, -50], [900, -120], [900, -420]], true, 8), '#5f8f84', { gloss: 0 }); yield; for (let i = 0; i < 9; i++) { const x = -480 + i * 120, y = -76 + (i % 2) * 14 - Math.abs(i - 4) * 6, z = 0.8 + (i % 3) * 0.12, a = [C.red, C.teal, C.mustard, C.plum][i % 4]; tin(s, move(box(0, 0, 90, 84, 3), x, y, z), C.paper); tin(s, move([[-58, 38], [0, 92], [58, 38]], x, y, z), a); for (const d of [-22, 22]) { s.glow(x + d * z, y + 6, 26, '#ffd25a', 0.5); s.fill(move(box(d, 8, 20, 20, 3), x, y, z), '#ffe49a'); } yield; } tin(s, smooth([[-900, -420], [-900, -230], [0, -190], [900, -230], [900, -420]], true, 8), '#a9d3bd', { gloss: 0 }); }],
};

// ───────── the plates ─────────

const PLATES: Record<string, [fill: string, bolts: boolean]> = { button: [C.teal, false], main: [C.red, false], board: [C.paper, true], soft: ['#c9b48c', false], on: [C.mustard, false], sheet: [C.cream, true], tip: [C.cream, false], dark: [C.deep, false], tower: ['#dfeadb', false], off: ['#5f8583', false] };
export class Art {
  private brush: Paint; private names = new Map<string, string>();
  constructor(ctx: Ctx) { this.brush = paint(ctx); }
  get(name: string): string { const had = this.names.get(name); if (had) return had; if (HAVE[name]) { this.names.set(name, name); return name; } const row = PAINTINGS[name]; if (!row) throw new Error('no picture ' + name); const s = new Sheet(row[0], row[1], row[2]), g = row[3](s); if (g) while (!g.next().done); return this.keep(name, s, row); }
  /** Pictures begun, each with its own place: two in work at once must not start each other again. */ private work = new Map<string, { s: Sheet; g: Generator<undefined> }>();
  part(name: string, ms: number): boolean {
    if (this.has(name)) return true; if (HAVE[name]) { this.names.set(name, name); return true; } const row = PAINTINGS[name], end = Date.now() + ms; let now = this.work.get(name); if (!now) { const s = new Sheet(row[0], row[1], row[2]), g = row[3](s); if (!g) { this.keep(name, s, row); return true; } now = { s: s, g: g }; this.work.set(name, now); }
    while (Date.now() < end) if (now.g.next().done) { this.keep(name, now.s, row); this.work.delete(name); return true; } return false;
  }
  /** The road of a field, small, for the map. */
  mini(n: number): string {
    const key = 'mini-' + n, had = this.names.get(key); if (had) return had; const [plate, , road, edge] = GROUND[Math.floor(n / 5)], l = landOf(FIELDS[n]), s = new Sheet(216, 144, 1), X = (x: number): number => (x - 5.5) * 17, Y = (y: number): number => (3.5 - y) * 17, m = s.area(box(0, 0, 208, 138, 9)); s.lay(m, plate); s.lay(s.line([...box(0, 0, 208, 138, 9), [104, 0]], 5), dark(plate, 0.45), { within: m });
    for (const [w, tone] of [[15, edge], [11, road]] as [number, string][]) for (const q of l.lanes) s.lay(s.line([[X(q[0][0]) - 12, Y(q[0][1])], ...q.map(([x, y]) => [X(x), Y(y)] as Pt), [X(12), Y(q[q.length - 1][1])]], w), tone, { within: m }); for (let c = 0; c < l.rock.length; c++) if (l.rock[c]) s.fill(oval(X(c % W), Y(Math.floor(c / W)), 7, 6), '#8d979a'); s.fill(oval(X(l.gun % W), Y(Math.floor(l.gun / W)), 8), C.red); return this.keep(key, s, [216, 144, 1, () => undefined]);
  }
  has(name: string): boolean { return this.names.has(name); }
  private keep(name: string, s: Sheet, [w, h]: Row): string { const made = 'og-' + name; this.brush.write(made, s.pixels(), { width: w, height: h }); this.names.set(name, made); return made; }
  plate(kind: string, w: number, h: number): string {
    const key = `plate-${kind}-${Math.round(w)}x${Math.round(h)}`, had = this.names.get(key); if (had) return had; const [tone, bolts] = PLATES[kind], s = new Sheet(w, h, 1.2), r = Math.min(16, h * 0.22), p = box(0, 2, w - 10, h - 12, r), m = s.area(p); s.shade(p, 5, 0, -4, 0.4, '#101c1c'); s.lay(m, run([[-h / 2, dark(tone, 0.12)], [0, tone], [h / 2, light(tone, 0.14)]])); s.lay(s.line([...p, p[0]], 5), dark(tone, 0.4), { within: m }); bar(s, [[-w / 2 + r + 8, h / 2 - 11], [w / 2 - r - 8, h / 2 - 11]], 2.6, '#ffffff', 0.45);
    if (bolts) for (const x of [-1, 1]) for (const y of [-1, 1]) rivet(s, x * (w / 2 - 18), y * (h / 2 - 18) + 2, 4.4); if (w > 120 && kind !== 'tip') { chip(s, w / 2 - 12, -h * 0.22, 5, Math.round(w + h), m); if (w > 240) chip(s, -w / 2 + 40, -h / 2 + 9, 6, Math.round(w * 2 + h), m); } return this.keep(key, s, [w, h, 1, () => undefined]);
  }
}
