// Every picture of Walked by Five Dogs, one name and one function each: pieces of coloured felt, sewn on with thick thread,
// and five real cords. A picture of the same name in PICTURES (made later by a painter) takes the place of the drawn one.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Pic, blob, box, curve, mix, oval, trace } from './draw';

/** name → file in assets, for pictures that no longer need to be drawn. */
export const PICTURES: Record<string, string> = {};
export const C = { night: '#12302f', grass: '#1d5a4f', path: '#2f7a68', cream: '#fff4dc', sun: '#ffc233', rose: '#ef5d60', skin: '#f7bf97' };
/** The five cords: the colour, and the colour of its pattern. Mantou, Tiaotiao, Old General, Shuangxi, Dafu. */
export const CORD = [['#fff7e8', '#e2373f'], ['#2f9bff', '#f4fbff'], ['#5fd35c', '#2c9447'], ['#ff8a2b', '#a8440e'], ['#b877ff', '#efdcff']] as const;

type Draw = { width: number; height: number; k?: number; draw: (p: Pic) => void };
const list: Record<string, Draw> = {};
const add = (name: string, width: number, height: number, draw: (p: Pic) => void, k = 2): void => { list[name] = { width, height, draw, k }; };
type P2 = [number, number];
let seed = 5; const rnd = (): number => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };

/** Goes along a path and stops every `step`: place and direction. */
function along(d: string, step: number, fn: (x: number, y: number, tx: number, ty: number, n: number) => void): void {
  let n = 0; for (const r of trace(d, 24)) { const q = r.closed ? [...r.pts, r.pts[0]] : r.pts; let left = step / 2; for (let i = 1; i < q.length; i++) { const [ax, ay] = q[i - 1], [bx, by] = q[i], l = Math.hypot(bx - ax, by - ay); if (!l) continue; let at = left; while (at <= l) { fn(ax + ((bx - ax) * at) / l, ay + ((by - ay) * at) / l, (bx - ax) / l, (by - ay) / l, n++); at += step; } left = at - l; } }
}
/** A row of stitches. */
const sew = (p: Pic, d: string, c: string, w = 2, len = 6, gap = 5): void => { let o = ''; along(d, len + gap, (x, y, tx, ty) => { o += `M${x - (tx * len) / 2} ${y - (ty * len) / 2}L${x + (tx * len) / 2} ${y + (ty * len) / 2}`; }); if (o) p.line(o, c, w); };
/** A piece of felt: a soft shadow below it, a woolly face, a darker rim. */
const felt = (p: Pic, d: string, c: string, lift = 3): void => { if (lift) p.fill(d, '#0a1f1e', { a: 0.42, blur: lift, dy: lift }); p.fill(d, c, { grain: 0.16, patch: 2.4, rim: 0.3, reach: 5 }); };
/** The same with stitches a little inside the rim, around the middle x, y. */
const patch = (p: Pic, d: string, c: string, x: number, y: number, thread = mix(c, C.night, 0.4), s = 0.86, lift = 3): void => { felt(p, d, c, lift); p.at(x * (1 - s), y * (1 - s), 0, s, s, () => sew(p, d, thread, 2.1, 6, 5)); };

// ───────── Cords ─────────
const THICK = [18, 18, 19, 18, 22];
function cord(p: Pic, d: string, n: number, over = false, w = THICK[n]): void {
  const [a, b] = CORD[n];
  if (over) { p.line(d, '#0a1f1e', w + 6, { a: 0.7 }); p.line(d, '#0c2524', w + 17, { a: 0.92, thin: 0.3 }); p.line(d, C.cream, w + 8, { thin: 0.3 }); } else p.line(d, '#0a1f1e', w + 6, { a: 0.7 });
  p.line(d, mix(a, C.night, 0.42), w); p.line(d, a, w - 4, { grain: 0.1, patch: 2 });
  const s = w / 18, seg = (step: number, len: number, wide: number, c: string, lean = 0): void => { let o = ''; along(d, step, (x, y, tx, ty) => { const nx = -ty, ny = tx, h = (len / 2) * s; o += `M${x - nx * h - tx * lean} ${y - ny * h - ty * lean}L${x + nx * h + tx * lean} ${y + ny * h + ty * lean}`; }); p.line(o, c, wide * s); };
  if (n === 0) { let o = ''; along(d, 14 * s, (x, y, tx, ty, i) => { const k = (i % 2 ? 2.6 : -2.6) * s; o += oval(x - ty * k, y + tx * k, 3.1 * s); }); p.fill(o, b); }
  if (n === 1) seg(17 * s, 9, 6.5, b, 0);
  if (n === 2) { p.line(d, mix(a, '#ffffff', 0.45), 3 * s); }
  if (n === 3) seg(9 * s, 9, 2.4, b, 4 * s);
  if (n === 4) sew(p, d, b, 3.4 * s, 9 * s, 7 * s);
}
// A piece of cord between two rows of the tangle: 80 high, lanes are 88 apart.
export const LANE = 88, ROW = 80;
for (let n = 0; n < 5; n++) {
  add('cord-' + n, 40, ROW, (p) => cord(p, 'M0 60L0 -60', n));
  const S = `M-44 60L-44 40C-44 6 44 -6 44 -40L44 -60`; add('under-' + n, 136, ROW, (p) => cord(p, S, n)); add('over-' + n, 136, ROW, (p) => cord(p, S, n, true));
  const x = (n - 2) * LANE; add('fan-' + n, 420, 110, (p) => cord(p, `M0 70L0 48C0 14 ${x} 8 ${x} -40L${x} -70`, n));
}

// ───────── Dogs ─────────
interface Look { coat: string; dark: string; ear: 'drop' | 'point' | 'long'; long: number; wide: number; leg: number; tail: 'curl' | 'up' | 'thin' | 'fluff'; spots?: boolean; beard?: boolean }
export const DOG: Look[] = [
  { coat: '#fff3df', dark: '#e8b98d', ear: 'point', long: 26, wide: 24, leg: 7, tail: 'curl' },
  { coat: '#ffc64a', dark: '#d98420', ear: 'long', long: 34, wide: 17, leg: 17, tail: 'thin' },
  { coat: '#a9b4bd', dark: '#66737f', ear: 'point', long: 30, wide: 22, leg: 9, tail: 'up', beard: true },
  { coat: '#f7f4ee', dark: '#33333d', ear: 'drop', long: 31, wide: 21, leg: 12, tail: 'fluff', spots: true },
  { coat: '#a8683c', dark: '#6d3d20', ear: 'drop', long: 36, wide: 29, leg: 11, tail: 'thin' },
];
/** From above, running up the page. `f` is one of two strides. */
function runner(p: Pic, n: number, f: number): void {
  const g = DOG[n], { coat, dark, long: L, wide: W, leg } = g, s = f ? 1 : -1, y = 14;
  const foot = (x: number, yy: number, dy: number): void => { p.line(`M${x * 0.6} ${yy}L${x} ${yy + dy}`, mix(dark, C.night, 0.25), 13); p.line(`M${x * 0.6} ${yy}L${x} ${yy + dy}`, n === 3 ? dark : coat, 9.5); };
  foot(-W * 0.72, y - L * 0.5, -leg * s - 4); foot(W * 0.72, y - L * 0.5, leg * s - 4); foot(-W * 0.72, y + L * 0.7, leg * s + 6); foot(W * 0.72, y + L * 0.7, -leg * s + 6);
  const t = y + L - 3, q = s * 7; const tail = g.tail === 'curl' ? `M0 ${t}C-14 ${t + 14} ${16 + q} ${t + 22} ${8 + q} ${t + 4}` : `M0 ${t}Q${q * 0.4} ${t + 12} ${q} ${t + (g.tail === 'thin' ? 26 : 20)}`; p.line(tail, mix(dark, C.night, 0.3), g.tail === 'fluff' ? 16 : 11, { thin: 0.2 }); p.line(tail, g.tail === 'fluff' ? dark : coat, g.tail === 'fluff' ? 12 : 7.5, { thin: 0.2 });
  const body = blob([[-W * 0.86, y - L * 0.5], [0, y - L * 0.86], [W * 0.86, y - L * 0.5], [W, y + L * 0.3], [W * 0.7, y + L * 0.92], [0, y + L * 1.05], [-W * 0.7, y + L * 0.92], [-W, y + L * 0.3]]); felt(p, body, coat); if (g.spots) p.within(body, () => { p.fill(oval(-W * 0.6, y + 4, 15, 13), dark, { grain: 0.1 }); p.fill(oval(W * 0.7, y + L * 0.7, 14, 15), dark, { grain: 0.1 }); }); else p.within(body, () => p.fill(oval(0, y + 4, W * 0.42, L * 0.8), dark, { a: 0.28, blur: 6 })); sew(p, `M0 ${y - L * 0.3}L0 ${y + L * 0.8}`, dark, 2, 5, 5);
  const c = y - L * 0.72; p.line(`M${-W * 0.6} ${c}Q0 ${c + 8} ${W * 0.6} ${c}`, C.night, 11); p.line(`M${-W * 0.6} ${c}Q0 ${c + 8} ${W * 0.6} ${c}`, CORD[n][0], 7); p.fill(oval(0, c + 5, 5.5), C.sun);
  const h = c - 16, r = n === 0 ? 20 : n === 4 ? 21 : 17; p.line(`M0 ${h - 4}L0 ${h - r - 3}`, mix(dark, C.night, 0.3), 19); p.line(`M0 ${h - 4}L0 ${h - r - 3}`, g.beard ? '#e8edf0' : coat, 15); p.fill(oval(0, h - r - 10, 5.6, 4.4), C.night);
  felt(p, oval(0, h, r, r * 0.92), coat, 2); if (g.spots) p.within(oval(0, h, r, r * 0.92), () => p.fill(oval(9, h, 11, 18), dark, { grain: 0.1 }));
  const ear = (e: number): void => { if (g.ear === 'point') felt(p, `M${e * r * 0.95} ${h - 7}L${e * (r + 5)} ${h + 13}Q${e * r * 0.6} ${h + 11} ${e * r * 0.35} ${h + 4}Z`, dark, 1.5); else felt(p, blob([[e * r * 0.55, h - 7], [e * (r + 4), h - 4], [e * (r + (g.ear === 'long' ? 12 : 9)), h + (g.ear === 'long' ? 18 : 12)], [e * (r + 1), h + 13], [e * r * 0.55, h + 3]]), dark, 1.5); }; ear(-1); ear(1);
}
/** From the front, sitting. */
function sitter(p: Pic, n: number, glad: boolean): void {
  const g = DOG[n], { coat, dark } = g, W = g.wide * 1.75, H = 38 + g.long * 0.7, top = 74 - H; const eyeY = top - 32;
  const t = glad ? `M${W * 0.8} 58Q${W + 26} 40 ${W + 16} 12` : `M${W * 0.8} 62Q${W + 22} 62 ${W + 24} 44`; p.line(t, mix(dark, C.night, 0.3), 16, { thin: 0.3 }); p.line(t, g.spots ? dark : coat, 11, { thin: 0.3 });
  const body = blob([[-W * 0.55, top - 6], [0, top - 14], [W * 0.55, top - 6], [W * 0.95, 34], [W, 66], [W * 0.5, 77], [-W * 0.5, 77], [-W, 66], [-W * 0.95, 34]]); felt(p, body, coat, 4); if (g.spots) p.within(body, () => p.fill(oval(-W * 0.8, 44, 24, 28), dark, { grain: 0.1 }));
  for (const e of [-1, 1]) { const x = e * W * 0.3; p.line(`M${x} 28L${x} 66`, mix(dark, C.night, 0.1), 19); p.line(`M${x} 28L${x} 66`, coat, 15.5); felt(p, oval(x + e * 2, 71, 14, 8.5), n === 3 ? dark : mix(coat, '#ffffff', 0.35), 1.5); }
  p.line(`M${-W * 0.52} ${top}Q0 ${top + 17} ${W * 0.52} ${top}`, C.night, 15); p.line(`M${-W * 0.52} ${top}Q0 ${top + 17} ${W * 0.52} ${top}`, CORD[n][0], 10.5); sew(p, `M${-W * 0.46} ${top + 2}Q0 ${top + 16} ${W * 0.46} ${top + 2}`, CORD[n][1], 2.6, 4, 5); p.fill(oval(0, top + 17, 8.5), C.night); p.fill(oval(0, top + 17, 6.5), C.sun);
  const R = n === 1 ? 32 : n === 4 ? 42 : 37, Q = n === 1 ? 35 : R * 0.86, head = blob([[-R * 0.7, eyeY - Q * 0.72], [0, eyeY - Q * 0.92], [R * 0.7, eyeY - Q * 0.72], [R, eyeY], [R * 0.72, eyeY + Q * 0.72], [0, eyeY + Q], [-R * 0.72, eyeY + Q * 0.72], [-R, eyeY]]);
  const ear = (e: number): void => { if (g.ear === 'point') { felt(p, `M${e * R * 0.95} ${eyeY - 8}Q${e * (R + 6)} ${eyeY - Q - 14} ${e * R * 0.78} ${eyeY - Q - 20}Q${e * R * 0.4} ${eyeY - Q - 6} ${e * R * 0.16} ${eyeY - Q * 0.8}Z`, n === 0 ? coat : dark, 2); p.fill(`M${e * R * 0.84} ${eyeY - 16}Q${e * (R + 0)} ${eyeY - Q - 8} ${e * R * 0.74} ${eyeY - Q - 11}Q${e * R * 0.5} ${eyeY - Q} ${e * R * 0.36} ${eyeY - Q * 0.7}Z`, n === 0 ? '#f5a99c' : mix(dark, '#ffffff', 0.25)); } };
  if (g.ear === 'point') { ear(-1); ear(1); } felt(p, head, coat, 3); if (g.spots) p.within(head, () => p.fill(oval(R * 0.55, eyeY - 6, R * 0.62, Q * 0.8), dark, { grain: 0.1 })); if (g.beard) p.within(head, () => p.fill(oval(0, eyeY - Q * 0.8, R * 0.6, Q * 0.6), dark, { a: 0.6, blur: 5 }));
  if (g.ear !== 'point') for (const e of [-1, 1]) { const l = g.ear === 'long' ? 34 : 24; felt(p, blob([[e * R * 0.6, eyeY - Q * 0.74], [e * R * 1.08, eyeY - Q * 0.5], [e * (R + 13), eyeY + l * 0.6], [e * (R + 5), eyeY + l], [e * R * 0.86, eyeY + l * 0.6]]), dark, 2); }
  const m = eyeY + Q * 0.42; if (g.beard) { felt(p, blob([[-26, m - 7], [0, m - 14], [26, m - 7], [24, m + 14], [10, m + 32], [0, m + 24], [-10, m + 32], [-24, m + 14]]), '#eef2f4', 1.5); for (const e of [-1, 1]) p.line(`M${e * 6} ${eyeY - 14}Q${e * 18} ${eyeY - 22} ${e * 27} ${eyeY - 9}`, '#eef2f4', 8, { thin: 0.3 }); } else p.fill(oval(0, m, R * 0.5, Q * 0.42), mix(coat, '#ffffff', 0.55), { grain: 0.08, patch: 2 });
  const ex = R * 0.42, white = g.spots ? '#ffffff' : C.night; for (const e of [-1, 1]) { const c = e === 1 && g.spots ? white : C.night; if (glad) p.line(`M${e * ex - 7} ${eyeY - 1}Q${e * ex} ${eyeY - 10} ${e * ex + 7} ${eyeY - 1}`, c, 4); else { p.fill(oval(e * ex, eyeY - 2, 5.4, 6.4), c); p.fill(oval(e * ex + 1.8, eyeY - 4.6, 2), c === white ? C.night : '#ffffff'); } }
  p.fill(blob([[-9, m - 11], [0, m - 14], [9, m - 11], [0, m - 1]]), C.night); if (glad) { p.fill(`M-13 ${m + 2}Q0 ${m + 11} 13 ${m + 2}Q11 ${m + 19} 0 ${m + 20}Q-11 ${m + 19} -13 ${m + 2}Z`, '#7a2630'); p.fill(oval(1, m + 16, 7.5, 9), '#ff7f8a'); } else p.line(`M-10 ${m + 5}Q-4 ${m + 11} 0 ${m + 3}Q4 ${m + 11} 10 ${m + 5}`, C.night, 3.2);
}
for (let n = 0; n < 5; n++) { add(`run-${n}-0`, 110, 150, (p) => runner(p, n, 0)); add(`run-${n}-1`, 110, 150, (p) => runner(p, n, 1)); add('sit-' + n, 170, 180, (p) => p.at(0, 6, 0, 1, 1, () => sitter(p, n, false))); add('glad-' + n, 170, 180, (p) => p.at(0, 6, 0, 1, 1, () => sitter(p, n, true))); }

// ───────── People ─────────
const HOOD = '#ff6b57', HAIR = '#3a2430';
/** Xiao Lu from above, one hand forward with all five loops. */
for (const f of [0, 1]) add('lu-' + f, 150, 150, (p) => {
  const s = f ? 1 : -1; p.line(`M-16 34L-17 ${50 + 12 * s}`, '#1b3554', 19); p.line(`M16 34L17 ${50 - 12 * s}`, '#1b3554', 19); p.fill(oval(-17, 56 + 12 * s, 9, 11), C.cream); p.fill(oval(17, 56 - 12 * s, 9, 11), C.cream);
  p.line('M30 14Q44 26 34 44', mix(HOOD, C.night, 0.35), 20); p.line('M30 14Q44 26 34 44', HOOD, 16); p.fill(oval(33, 47, 7), C.skin);
  felt(p, blob([[-34, 2], [-22, -14], [0, -18], [24, -14], [34, 4], [28, 34], [0, 42], [-28, 34]]), HOOD, 4); patch(p, box(0, 22, 38, 34, 9), '#2f6fb0', 0, 22, C.cream, 0.78, 2);
  p.line('M-28 0Q-34 -34 -4 -54', mix(HOOD, C.night, 0.35), 20); p.line('M-28 0Q-34 -34 -4 -54', HOOD, 16); felt(p, oval(0, -58, 12, 11), C.skin, 2); p.line('M-7 -63L7 -63M-8 -57L8 -57', mix(C.skin, C.night, 0.35), 2);
  felt(p, blob([[-20, -14], [-10, -30], [10, -30], [21, -14], [17, 6], [0, 13], [-17, 6]]), HAIR, 3); p.line('M4 -26Q-6 -14 2 6', mix(HAIR, '#ffffff', 0.25), 3, { thin: 0.4 }); p.line('M17 -26Q28 -30 30 -20', HAIR, 7, { thin: 0.5 });
});
/** A person down to the chest; `mood` 0 friendly, 1 delighted, 2 worn out. */
function bust(p: Pic, who: string, mood: number): void {
  const lu = who === 'lu', qiu = who === 'qiu', top = lu ? HOOD : qiu ? '#7d4fb0' : '#2d7f5e', hair = lu ? HAIR : '#e9e6ea';
  if (lu) felt(p, blob([[-48, -34], [-34, -72], [0, -84], [36, -72], [50, -30], [48, 24], [-48, 24]]), hair, 3); if (qiu) { felt(p, oval(0, -82, 21, 19), hair, 2); felt(p, blob([[-46, -26], [-34, -66], [0, -76], [34, -66], [46, -26], [40, 4], [-40, 4]]), hair, 3); }
  felt(p, blob([[-66, 92], [-60, 50], [-24, 32], [24, 32], [60, 50], [66, 92], [0, 104]]), top, 4); if (lu) { p.line('M-26 38Q0 62 26 38', mix(top, C.night, 0.3), 8); p.line('M-10 54L-12 78M10 54L12 78', C.cream, 4); } if (qiu) for (const [x, y] of [[-34, 66], [2, 76], [36, 64], [-14, 58], [22, 54]] as P2[]) p.fill(oval(x, y, 4.6), C.sun); if (!lu && !qiu) { sew(p, 'M0 44L0 92', C.cream, 3, 6, 6); patch(p, box(32, 66, 26, 20, 4), C.sun, 32, 66, C.night, 0.7, 1); }
  p.line('M0 26L0 42', mix(C.skin, C.night, 0.2), 28); felt(p, blob([[-34, -44], [0, -56], [34, -44], [39, -10], [28, 22], [0, 34], [-28, 22], [-39, -10]]), C.skin, 2); for (const e of [-1, 1]) { felt(p, oval(e * 39, -10, 8, 10), C.skin, 0); p.fill(oval(e * 24, 6, 8.5, 6), '#f08a78', { a: 0.55, blur: 3 }); }
  const e0 = -13; for (const e of [-1, 1]) { const x = e * 15; if (mood === 1) p.line(`M${x - 8} ${e0 + 2}Q${x} ${e0 - 8} ${x + 8} ${e0 + 2}`, C.night, 4); else if (mood === 2) p.line(`M${x - 8} ${e0 - e * 2}L${x + 8} ${e0 + e * 2}`, C.night, 4); else { p.fill(oval(x, e0, 5, 6.2), C.night); p.fill(oval(x + 1.7, e0 - 2.4, 1.8), '#ffffff'); } p.line(`M${x - 9} ${e0 - 14 + (mood === 2 ? e * 3 : 0)}Q${x} ${e0 - 19} ${x + 9} ${e0 - 14 - (mood === 2 ? e * 3 : 0)}`, lu ? HAIR : '#b9b3bd', 3.6, { thin: 0.3 }); }
  p.line('M-1 -6Q5 2 -2 3', mix(C.skin, C.night, 0.4), 3); if (mood === 1) { p.fill('M-13 12Q0 17 13 12Q11 27 0 27Q-11 27 -13 12Z', '#7a2630'); p.fill(oval(0, 25, 7, 3.5), '#ff7f8a'); } else p.line(mood === 2 ? 'M-9 18Q-3 12 2 17Q6 21 10 16' : 'M-10 13Q0 21 10 13', C.night, 3.6);
  if (lu) { felt(p, blob([[-38, -30], [-32, -60], [0, -70], [34, -60], [40, -30], [22, -42], [4, -38], [-18, -42]]), hair, 1.5); if (mood === 2) for (const [a, b] of [[-26, -92], [-4, -100], [22, -94]] as P2[]) p.line(`M${a * 0.7} -66Q${a} -80 ${a + 8} ${b}`, hair, 7, { thin: 0.5 }); }
  if (qiu) { p.line(oval(-15, e0 + 1, 12.5) + oval(15, e0 + 1, 12.5) + 'M-3 -13L3 -13', '#c8463f', 3.2); p.line('M-30 -42Q-12 -58 0 -50Q14 -58 30 -42', hair, 11); } if (who === 'bai') { felt(p, blob([[-22, 10], [0, 3], [22, 10], [16, 19], [0, 14], [-16, 19]]), hair, 1); felt(p, blob([[-42, -36], [-36, -66], [0, -78], [36, -66], [42, -36]]), top, 2); felt(p, blob([[-46, -36], [0, -46], [46, -36], [36, -28], [0, -34], [-36, -28]]), mix(top, C.night, 0.3), 2); p.fill(oval(0, -58, 9), C.sun); }
}
for (const w of ['lu', 'qiu', 'bai']) { add('who-' + w, 150, 200, (p) => bust(p, w, 0)); add('who-' + w + '-glad', 150, 200, (p) => bust(p, w, 1)); } add('who-lu-out', 150, 220, (p) => p.at(0, 8, 0, 1, 1, () => bust(p, 'lu', 2)));

// ───────── What dogs want: food, ball, shade, other dogs, puddles, cats ─────────
export const WANTS = ['food', 'ball', 'shade', 'friend', 'puddle', 'cat'] as const;
add('e-food', 100, 90, (p) => { p.at(0, 0, -18, 1, 1, () => { felt(p, box(0, 8, 78, 34, 17), '#e9a55a', 4); p.line('M-40 0L40 0', '#8f2f22', 22); p.line('M-40 0L40 0', '#e2503f', 17); p.line('M-34 -2q8 -9 16 0t16 0t16 0t16 0', C.sun, 5); }); });
add('e-ball', 90, 90, (p) => { felt(p, oval(0, 0, 33), '#ff5470', 5); p.within(oval(0, 0, 33), () => { p.line('M-40 -14Q0 14 40 -14', C.cream, 11); sew(p, 'M-40 -25Q0 3 40 -25', C.cream, 2.4); sew(p, 'M-40 -3Q0 25 40 -3', C.cream, 2.4); }); });
add('e-shade', 110, 100, (p) => { p.line('M0 44L0 6', '#6b3f28', 13); patch(p, blob([[-40, 8], [-44, -16], [-22, -40], [4, -44], [30, -36], [45, -10], [36, 14], [0, 18]]), '#57b86a', 0, -14, '#256b46', 0.8, 5); });
add('e-friend', 100, 100, (p) => { p.at(0, 4, 0, 0.56, 0.56, () => { const e = (s: number): void => felt(p, blob([[s * 40, -50], [s * 70, -30], [s * 66, 24], [s * 44, 20]]), '#c2547d', 3); felt(p, oval(0, 0, 58, 54), '#ffb3c8', 5); e(1); e(-1); p.fill(oval(0, 20, 28, 20), C.cream); for (const x of [-22, 22]) p.fill(oval(x, -8, 8, 10), C.night); p.fill(oval(0, 10, 11, 8), C.night); p.line('M-12 24Q0 36 12 24', C.night, 5); felt(p, 'M-6 -56L-34 -74L-34 -42ZM6 -56L34 -74L34 -42Z', C.sun, 2); }); });
add('e-puddle', 110, 80, (p) => { felt(p, blob([[-46, 4], [-30, -20], [4, -24], [36, -16], [47, 8], [20, 24], [-22, 24]]), '#5cc3ee', 3); p.line('M-28 -4Q-14 -14 2 -12', '#e4f8ff', 5, { thin: 0.4 }); p.line('M10 12Q22 12 30 5', '#e4f8ff', 4, { thin: 0.4 }); for (const [x, y] of [[-14, -36], [16, -38]] as P2[]) p.fill(`M${x} ${y - 10}Q${x + 9} ${y + 4} ${x} ${y + 7}Q${x - 9} ${y + 4} ${x} ${y - 10}Z`, '#5cc3ee'); });
add('e-cat', 100, 100, (p) => { p.line('M26 34Q52 30 42 0', '#3b3550', 11, { thin: 0.2 }); felt(p, blob([[-22, 6], [0, 0], [22, 6], [28, 42], [-28, 42]]), '#5b5478', 4); felt(p, 'M-28 -6L-30 -42L-10 -30Q0 -33 10 -30L30 -42L28 -6Q20 16 0 16Q-20 16 -28 -6Z', '#5b5478', 3); for (const x of [-11, 11]) { p.fill(oval(x, -9, 7.5, 8), '#ffe25a'); p.fill(oval(x, -9, 2.4, 7), C.night); } p.fill('M-4 1L4 1L0 6Z', '#ff9db0'); p.line('M-10 9Q-5 13 0 7Q5 13 10 9', C.night, 2.6); });

// ───────── The park ─────────
// One tile of the way, 700 by 960; its lower edge fits its upper edge.
add('ground', 700, 960, (p) => {
  p.fill(box(0, 0, 702, 962), C.grass, { grain: 0.09, patch: 3 }); const wrap = (fn: () => void): void => { const s = seed; for (const y of [-960, 0, 960]) { seed = s; p.at(0, y, 0, 1, 1, fn); } };
  const edge = (s: number): string => { const l: P2[] = []; for (let y = -520; y <= 520; y += 40) l.push([s * (236 + 9 * Math.sin((y / 960) * 6.2832 * 3 + s)), y]); return curve(l); }; const road = edge(-1) + 'L' + edge(1).slice(1).split('C')[0] + 'Z'; void road;
  const way: P2[] = []; for (let y = -520; y <= 520; y += 40) way.push([-(236 + 9 * Math.sin((y / 960) * 6.2832 * 3 - 1)), y]); for (let y = 520; y >= -520; y -= 40) way.push([236 + 9 * Math.sin((y / 960) * 6.2832 * 3 + 1), y]); const d = 'M' + way.map((q) => q.join(' ')).join('L') + 'Z'; p.fill(d, '#0a1f1e', { a: 0.3, blur: 5, dy: 2 }); p.fill(d, C.path, { grain: 0.08, patch: 3 });
  for (const s of [-1, 1]) sew(p, edge(s).replace(/-?\d+\.\d+/g, (v) => v), '#8fd0b0', 3, 13, 11);
  seed = 3; wrap(() => { for (let i = 0; i < 16; i++) { const s = i % 2 ? 1 : -1, x = s * (276 + rnd() * 52), y = -480 + i * 60 + rnd() * 30, k = 0.7 + rnd() * 0.5, kind = i % 4; p.at(x, y, rnd() * 360, k, k, () => { if (kind === 0) for (let j = 0; j < 5; j++) p.at(0, 0, j * 72, 1, 1, () => felt(p, oval(0, -12, 7, 9), '#ff8fa3', 1)); else if (kind === 2) for (let j = 0; j < 5; j++) p.at(0, 0, j * 72, 1, 1, () => felt(p, oval(0, -10, 6, 8), C.cream, 1)); else { const leaf = 'M0 24C-18 8 -14 -14 0 -26C14 -14 18 8 0 24Z'; felt(p, leaf, kind === 1 ? '#3f9a68' : '#2f8274', 2); sew(p, 'M0 -18L0 18', '#a6dcae', 2, 4, 4); } if (kind % 2 === 0) p.fill(oval(0, 0, 5.5), C.sun); }); } });
  seed = 12; wrap(() => { for (let i = 0; i < 26; i++) { const x = -205 + rnd() * 410, y = -480 + i * 37; p.line(`M${x} ${y}l${4 + rnd() * 5} ${-3 + rnd() * 6}`, '#4a9680', 3.4); } });
}, 1);
/** The gate at the end: two posts and a board. */
add('gate', 560, 190, (p) => { for (const s of [-1, 1]) { felt(p, box(s * 236, 16, 46, 150, 8), '#d9643f', 6); sew(p, `M${s * 236 - 14} -44L${s * 236 - 14} 78M${s * 236 + 14} -44L${s * 236 + 14} 78`, C.cream, 2.6, 8, 7); felt(p, oval(s * 236, -66, 26), C.sun, 4); } patch(p, blob([[-250, -20], [-120, -58], [0, -68], [120, -58], [250, -20], [238, 14], [110, -16], [0, -24], [-110, -16], [-238, 14]]), '#f28a4c', 0, -26, C.cream, 0.95, 6); });
// The first page: a hill of warm yellow felt.
add('morning', 700, 1000, (p) => { p.fill(box(0, 0, 702, 1002), '#ffc53d', { grain: 0.08, patch: 3 }); for (let i = 0; i < 9; i++) p.at(0, -230, i * 40 + 8, 1, 1, () => p.fill('M-34 -200L34 -200L74 -760L-74 -760Z', '#ffd668', { grain: 0.07, patch: 3 })); const h = blob([[-420, 90], [-200, 10], [0, -14], [200, 12], [420, 80], [420, 620], [-420, 620]]); felt(p, h, C.path, 8); sew(p, 'M-352 84Q-180 22 0 8Q180 22 352 78', '#8fd0b0', 4, 16, 13); seed = 8; for (let i = 0; i < 20; i++) { const s = i % 2 ? 1 : -1, x = s * (190 + rnd() * 140), y = 90 + i * 20, k = 0.8 + rnd() * 0.5; p.at(x, y, rnd() * 360, k, k, () => { if (i % 3) for (let j = 0; j < 5; j++) p.at(0, 0, j * 72, 1, 1, () => felt(p, oval(0, -11, 7, 9), i % 3 === 1 ? C.cream : '#ff8fa3', 1)); else felt(p, 'M0 24C-18 8 -14 -14 0 -26C14 -14 18 8 0 24Z', '#3f9a68', 2); if (i % 3) p.fill(oval(0, 0, 5.5), C.sun); }); } }, 1);
// The board with sixteen hooks: raspberry felt with a sewn frame.
add('board', 700, 1000, (p) => { p.fill(box(0, 0, 702, 1002), '#a92f55', { grain: 0.08, patch: 3 }); for (let y = -500; y <= 500; y += 100) p.fill(box(0, y, 702, 50), '#b83a60', { grain: 0.06, patch: 3 }); }, 1);
add('dusk', 700, 1000, (p) => { p.fill(box(0, 0, 702, 1002), '#2a3f7a', { grain: 0.08, patch: 3 }); const h = blob([[-420, 0], [-200, -40], [60, -20], [240, -60], [420, -30], [420, 620], [-420, 620]]); felt(p, h, '#1d5a4f', 6); sew(p, 'M-352 6Q-200 -26 60 -4Q240 -44 352 -26', '#8fd0b0', 4, 16, 13); felt(p, oval(210, -340, 52), '#ffe9a8', 4); seed = 4; for (let i = 0; i < 24; i++) p.line(`M${-330 + rnd() * 660} ${-480 + rnd() * 380}l0.1 0`, '#cfe0ff', 4 + rnd() * 3); }, 1);

// ───────── Small things ─────────
add('spot', 90, 90, (p) => { felt(p, oval(0, 0, 41), C.cream, 4); p.fill(oval(0, 0, 36.5), '#1b4a43'); sew(p, oval(0, 0, 33), '#7fb8a4', 2, 5, 5); });
add('spot-on', 110, 110, (p) => { p.fill(oval(0, 0, 50), C.sun, { a: 0.55, blur: 7 }); felt(p, oval(0, 0, 44), C.sun, 3); p.fill(oval(0, 0, 37), '#1b4a43'); });
add('ring', 110, 90, (p) => { p.line(oval(0, 0, 46, 36), '#0c2524', 10, { a: 0.6 }); sew(p, oval(0, 0, 46, 36), C.sun, 6, 13, 9); });
add('ring-pick', 120, 100, (p) => { p.line(oval(0, 0, 50, 40), '#0c2524', 15, { a: 0.6 }); p.line(oval(0, 0, 50, 40), '#ffffff', 8); });
add('glow', 120, 100, (p) => p.fill(oval(0, 0, 40, 32), '#fff3b0', { blur: 14, a: 0.95 }));
add('puff', 60, 60, (p) => { p.fill('M0 -26L6 -6L26 0L6 6L0 26L-6 6L-26 0L-6 -6Z', '#fff3b0'); });
add('whistle', 70, 60, (p) => { p.line('M-6 -14Q-18 -30 -28 -18', C.rose, 5); felt(p, 'M-10 -14L30 -14L30 2L12 2Q12 22 -6 22Q-26 20 -24 0Q-22 -13 -10 -14Z', C.sun, 3); p.fill(oval(-6, 4, 8), C.night); p.fill(box(18, -12, 7, 8), C.night); });
add('arrow', 60, 60, (p) => { p.line('M-16 -20L10 0L-16 20', '#0c2524', 20); p.line('M-16 -20L10 0L-16 20', C.sun, 12); });
add('down', 60, 60, (p) => { p.line('M-18 -10L0 12L18 -10', '#0c2524', 20); p.line('M-18 -10L0 12L18 -10', C.sun, 12); });
add('treat', 60, 60, (p) => { p.at(0, 0, 35, 1, 1, () => { felt(p, blob([[-20, -8], [-6, -10], [8, -7], [21, -10], [22, 6], [8, 9], [-8, 7], [-21, 10]]), '#b5482f', 3); p.line('M-13 0Q-4 -5 4 0Q10 4 16 0', '#e88a5f', 3); }); });
add('heart', 60, 60, (p) => { patch(p, 'M0 22C-30 2 -26 -20 -12 -20C-4 -20 0 -13 0 -9C0 -13 4 -20 12 -20C26 -20 30 2 0 22Z', C.rose, 0, 0, '#ffd3cf', 0.74, 3); });
add('clip', 60, 90, (p) => { p.line('M0 -34L0 -8', '#7b5414', 12); p.line('M0 -34L0 -8', '#ffd76a', 7); p.line('M0 -8C-20 0 -18 34 0 34C16 34 18 14 10 2', '#7b5414', 13); p.line('M0 -8C-20 0 -18 34 0 34C16 34 18 14 10 2', '#f2b434', 8); p.line('M-10 4Q-12 20 -4 28', '#fff1b8', 3, { thin: 0.4 }); });
add('hook', 60, 50, (p) => { felt(p, oval(0, -10, 14), '#7e1f3f', 3); p.line('M0 -10L0 8Q0 18 10 14', '#5a1530', 9); p.line('M0 -10L0 8Q0 18 10 14', C.sun, 5.5); });
/** A lead hanging from its hook with 0 to 5 crossings left in it. */
for (let n = 0; n < 6; n++) add('hang-' + n, 70, 110, (p) => { const m = Math.max(1, n), a: P2[] = [], b: P2[] = [], h = 78 / (m + 0.0), w = 14; for (let i = 0; i <= m * 6; i++) { const t = i / 6, x = w * Math.cos(t * Math.PI), y = -40 + t * h; a.push([x, y]); b.push([-x, y]); } const one = (l: P2[], c: string): void => { p.line(curve(l), '#4a1029', 11); p.line(curve(l), c, 7.5); }; one([...a, [a[a.length - 1][0] * 0.6, 48]], CORD[1][0]); one([...b, [b[b.length - 1][0] * 0.6, 48]], CORD[3][0]); for (let i = 1; i < m; i += 2) { const l = a.slice(i * 6 - 1 - 3, i * 6 + 3); p.line(curve(l), '#4a1029', 11); p.line(curve(l), CORD[1][0], 7.5); } p.line('M-14 -40Q0 -58 14 -40', '#4a1029', 11); p.line('M-14 -40Q0 -58 14 -40', C.cream, 7.5); });
const disc = (p: Pic, c: string): void => { felt(p, oval(0, 0, 34), c, 4); sew(p, oval(0, 0, 29), mix(c, C.night, 0.35), 2, 6, 5); };
add('b-pause', 80, 80, (p) => { disc(p, C.cream); p.line('M-8 -12L-8 12M8 -12L8 12', C.night, 8); }); add('b-back', 80, 80, (p) => { disc(p, C.cream); p.line('M6 -14L-9 0L6 14', C.night, 8); });
add('b-over', 110, 80, (p) => { p.line('M-46 0L46 0', '#8a9a95', 15); p.line('M-46 0L46 0', '#dfe8e2', 10); p.line('M-28 34C-20 4 20 -4 28 -34', C.night, 26); p.line('M-28 34C-20 4 20 -4 28 -34', C.rose, 17); });
add('b-under', 110, 80, (p) => { p.line('M-28 34C-20 4 20 -4 28 -34', mix(C.rose, C.night, 0.4), 21); p.line('M-28 34C-20 4 20 -4 28 -34', C.rose, 17); p.line('M-46 0L46 0', C.night, 24); p.line('M-46 0L46 0', '#dfe8e2', 15); });
add('finger', 90, 110, (p) => { const d = 'M-10 6L-10 -34Q-10 -44 0 -44Q10 -44 10 -34L10 -8Q30 -8 34 6L30 36Q26 46 6 46Q-10 46 -18 34L-32 14Q-28 0 -10 6Z'; p.line(d, C.night, 9); p.fill(d, C.cream); });

/** The picture for the list of games: the title without its words. */
add('cover', 836, 470.5, (p) => {
  p.fill(box(0, 0, 838, 472), '#ffc53d', { grain: 0.08, patch: 3 }); for (let i = 0; i < 9; i++) p.at(0, -40, i * 40 + 8, 1, 1, () => p.fill('M-34 -90L34 -90L120 -760L-120 -760Z', '#ffd668', { grain: 0.07, patch: 3 })); felt(p, blob([[-520, 40], [-240, -36], [0, -52], [240, -34], [520, 30], [520, 420], [-520, 420]]), C.path, 8); sew(p, 'M-430 34Q-220 -18 0 -32Q220 -18 430 28', '#8fd0b0', 4, 16, 13);
  seed = 8; for (let i = 0; i < 12; i++) { const s = i % 2 ? 1 : -1, x = s * (330 + rnd() * 70), y = 60 + i * 14; p.at(x, y, rnd() * 360, 1.2, 1.2, () => { if (i % 3) { for (let j = 0; j < 5; j++) p.at(0, 0, j * 72, 1, 1, () => felt(p, oval(0, -11, 7, 9), i % 3 === 1 ? C.cream : '#ff8fa3', 1)); p.fill(oval(0, 0, 5.5), C.sun); } else felt(p, 'M0 24C-18 8 -14 -14 0 -26C14 -14 18 8 0 24Z', '#3f9a68', 2); }); }
  const L = 132, H = 64, base = 168, rows: [number, number][][] = [[[0, 1], [2, -1]], [[1, 1], [3, 1]], [[0, -1], [2, 1]]], o = [0, 1, 2, 3, 4], X = (i: number): number => (i - 2) * L; for (let i = 0; i < 5; i++) cord(p, `M0 262L0 246C0 200 ${X(i)} 214 ${X(i)} ${base - 2}`, i, false, 25);
  rows.forEach((r, k) => { const y0 = base - k * H, y1 = y0 - H, busy = new Set(r.flatMap(([i]) => [i, i + 1])); for (let i = 0; i < 5; i++) if (!busy.has(i)) cord(p, `M${X(i)} ${y0}L${X(i)} ${y1}`, o[i], false, 25); for (const [i, s] of r) { const a = (n: number, u: number, v: number, top: boolean): void => cord(p, `M${X(u)} ${y0}C${X(u)} ${y0 - 34} ${X(v)} ${y1 + 34} ${X(v)} ${y1}`, n, top, 25), l = o[i], g = o[i + 1]; if (s > 0) { a(g, i + 1, i, false); a(l, i, i + 1, true); } else { a(l, i, i + 1, false); a(g, i + 1, i, true); } o[i] = g; o[i + 1] = l; } if (k < 2) o.forEach((d, i) => p.line(`M${X(i)} ${y1 + 7}L${X(i)} ${y1 - 7}`, CORD[d][0], 21, { grain: 0.1, patch: 2 })); });
  o.forEach((d, i) => p.at(X(i), -104 + (i % 2 ? 6 : 0), 0, 1.16, 1.16, () => sitter(p, d, true)));
});

export const PICTURE_NAMES = Object.keys(list);
export function drawing(name: string): Pic { const l = list[name], p = new Pic(l.width, l.height, l.k); l.draw(p); return p; }
export const sizeOf = (name: string): { width: number; height: number } => ({ width: list[name].width, height: list[name].height });
const made = new Set<string>();
/** Makes sure that these pictures exist; draws the ones that no painter has made. */
export function need(ctx: Ctx, names: string[]): void { const tool = paint(ctx); for (const n of names) if (list[n] && !PICTURES[n] && !made.has(n)) { tool.write(n, drawing(n).bytes(), sizeOf(n)); made.add(n); } }
