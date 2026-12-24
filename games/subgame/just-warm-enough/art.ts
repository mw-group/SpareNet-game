// Just Warm Enough, every picture: a tea house at night, lacquer and gold line, cups that glow with the warmth of their water.
// A file of the same name in assets/ (listed in files.ts, see files.mjs) takes the place of the painting.

import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { blend, blob, box, Brush, curve, ell, glow, grad, move, poly, type Path, type Pt } from './brush';
import { FILES } from './files';
import { shares, type Brew } from './rules';

export const NIGHT = '#141a33', LACQUER = '#4a1626', GOLD = '#dcae52', CREAM = '#f7ecd0', INK = '#241019', CELADON = '#8fb9a6', EMBER = '#ea6a37', ICE = '#6fbbe6';
interface Item { w: number; h: number; k: number; draw: (b: Brush) => void }
export const ART: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: (b: Brush) => void, k = 2): void => { ART[name] = { w: w, h: h, k: k, draw: draw }; };
const seg = (...p: number[]): Pt[] => { const o: Pt[] = []; for (let i = 0; i < p.length; i += 2) o.push([p[i], p[i + 1]]); return o; };
const bow = (...p: number[]): Pt[] => curve(seg(...p));
const lump = (...p: number[]): Path => blob(...seg(...p));
const ring = (b: Brush, r: number, width: number, color: string, alpha = 1): void => { b.line([...ell(0, 0, r)[0], ell(0, 0, r)[0][0]], width, color, { alpha: alpha }); };
/** A sprinkle of gold dust. */
const dust = (b: Brush, w: number, h: number, count: number, seed: number, alpha = 0.5): void => { let s = seed; const r = (): number => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < count; i++) b.fill(ell((r() - 0.5) * w, (r() - 0.5) * h, 0.7 + 1.1 * r() * r()), GOLD, { alpha: alpha * (0.3 + 0.7 * r()) }); };

/** The colour of water of so many degrees. */
export function warmth(t: number): string {
  const stops: [number, string][] = [[0, '#4fa6e6'], [20, '#86cde6'], [40, '#cfe0cc'], [52, '#f3dca6'], [70, '#f5ac5c'], [100, '#ea5630']];
  for (let i = 1; i < stops.length; i++) if (t <= stops[i][0]) return blend(stops[i - 1][1], stops[i][1], (t - stops[i - 1][0]) / (stops[i][0] - stops[i - 1][0]));
  return stops[stops.length - 1][1];
}

// ── The room ──
const room = (b: Brush, moon: boolean): void => {
  b.fill(box(0, 0, 760, 1440), grad(0, 720, 0, -720, '#0f1430', '#1d2348', '#2a1c38', '#1c1022'));
  // A round window with the night outside.
  const wx = moon ? 0 : 150, wy = moon ? 190 : 470, r = moon ? 300 : 250, w = move(ell(0, 0, r), wx, wy);
  b.fill(move(ell(0, 0, r + 60), wx, wy), glow(wx, wy, r + 60, '#6a78b066', '#6a78b033', '#6a78b000'));
  b.fill(w, grad(0, wy + r, 0, wy - r, '#1b2a5c', '#33457c', '#5a628e'));
  b.within(w, () => {
    const mx = wx + r * 0.36, my = wy + r * 0.4;
    b.fill(move(ell(0, 0, 130), mx, my), glow(mx, my, 130, '#fff0c0aa', '#fff0c044', '#fff0c000')); b.fill(move(ell(0, 0, 46), mx, my), glow(mx - 12, my + 14, 80, '#fffbe6', '#f6e2a4'));
    b.fill(blob([wx - r, wy - r * 0.55], [wx - r * 0.5, wy - r * 0.2], [wx - r * 0.1, wy - r * 0.42], [wx + r * 0.4, wy - r * 0.12], [wx + r, wy - r * 0.5], [wx + r, wy - r * 1.3], [wx - r, wy - r * 1.3]), '#1c2a55');
    b.fill(blob([wx - r, wy - r * 0.8], [wx - r * 0.3, wy - r * 0.52], [wx + r * 0.3, wy - r * 0.7], [wx + r, wy - r * 0.46], [wx + r, wy - r * 1.3], [wx - r, wy - r * 1.3]), '#131d42');
    // A pine branch reaches in.
    b.line(bow(wx - r - 10, wy + r * 0.3, wx - r * 0.6, wy + r * 0.34, wx - r * 0.25, wy + r * 0.2, wx - r * 0.05, wy + r * 0.24), (k) => 13 - 9 * k, '#0d1228');
    for (const [x, y, s] of [[-0.72, 0.42, 1], [-0.46, 0.4, 0.9], [-0.28, 0.26, 0.8], [-0.08, 0.3, 0.65], [-0.6, 0.22, 0.7]]) { const p = move(lump(-70, 0, -44, 26, 0, 34, 46, 24, 70, 0, 30, -9, -30, -9), wx + x * r, wy + y * r, s * r / 280); b.fill(p, '#16264a'); for (let i = -2; i <= 2; i++) b.line(bow(wx + x * r + i * 17 * s, wy + y * r - 2, wx + x * r + i * 24 * s, wy + y * r + 16 * s), 1.6, GOLD, { alpha: 0.5 }); }
  });
  const edge = [...w[0], w[0][0]];
  b.line(edge, 22, '#120a18'); b.line(edge, 13, '#3a1c2a'); b.line(edge, 2.4, GOLD, { alpha: 0.75 });
  for (const s of [-1, 1]) { b.fill(box(s * 372, 0, 38, 1440), '#150b1a'); b.line(seg(s * 353, 720, s * 353, -720), 2, GOLD, { alpha: 0.35 }); }
  dust(b, 740, 1420, 260, 77, 0.45);
};
add('bg-room', 760, 1440, (b) => room(b, false), 1);
add('bg-title', 760, 1440, (b) => room(b, true), 1);
add('bg-wood', 760, 1440, (b) => {
  b.fill(box(0, 0, 760, 1440), grad(0, 720, 0, -720, '#101a3a', '#182a4c', '#1c3a4c', '#12242e'));
  b.fill(ell(210, 560, 190), glow(210, 560, 190, '#fff0c088', '#fff0c033', '#fff0c000')); b.fill(ell(210, 560, 58), glow(196, 576, 90, '#fffbe6', '#f6e2a4'));
  for (let i = 0; i < 5; i++) { const y = 380 - i * 210; b.fill(blob([-420, y - 20], [-200, y + 34], [20, y - 12], [220, y + 30], [420, y - 10], [420, y - 900], [-420, y - 900]), blend('#1c3558', '#0c1a24', i / 4)); b.line(bow(-420, y - 20, -200, y + 34, 20, y - 12, 220, y + 30, 420, y - 10), 1.8, GOLD, { alpha: 0.4 }); }
  dust(b, 740, 1420, 300, 5, 0.6);
}, 1);

// ── The table ──
const tray = (b: Brush, w: number, h: number): void => {
  const p = box(0, 0, w, h, 34);
  b.fill(p, '#05030a', { alpha: 0.6, blur: 22, dy: -14 });
  b.fill(box(0, -8, w, h, 34), '#1d070f'); b.fill(p, grad(-w / 2, h / 2, w / 2, -h / 2, '#74263a', LACQUER, '#34101d'));
  b.within(p, () => { b.fill(poly([-w / 2, h / 2], [-w * 0.1, h / 2], [-w * 0.42, -h / 2], [-w / 2, -h / 2]), '#ffffff', { alpha: 0.05, blur: 16 }); dust(b, w, h, w * h / 1500, 31, 0.5); });
  const q = box(0, 0, w - 22, h - 22, 25)[0]; b.line([...q, q[0]], 2, GOLD, { alpha: 0.85 });
  // Gold reeds in two corners.
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) b.line(bow(s * (w / 2 - 26), -s * (h / 2 - 20 - i * 3), s * (w / 2 - 34 - i * 9), -s * (h / 2 - 52 - i * 8), s * (w / 2 - 62 - i * 18), -s * (h / 2 - 60 - i * 13)), 1.7, GOLD, { alpha: 0.6 });
};
add('mat', 200, 200, (b) => { b.fill(ell(0, 0, 84), '#1c0a13', { alpha: 0.55 }); ring(b, 84, 1.8, GOLD, 0.75); ring(b, 76, 1, GOLD, 0.45); for (let i = 0; i < 24; i++) { const a = i * 15 * Math.PI / 180; b.line(seg(60 * Math.cos(a), 60 * Math.sin(a), 72 * Math.cos(a), 72 * Math.sin(a)), 1.2, GOLD, { alpha: 0.4 }); } });
add('mat-stove', 212, 212, (b) => {
  const p = box(0, 0, 192, 192, 26);
  b.fill(ell(0, 0, 105), glow(0, 0, 105, '#ff8a3caa', '#ff6a2c55', '#ff6a2c00')); b.fill(p, grad(0, 96, 0, -96, '#2c2430', '#171018')); b.line([...p[0], p[0][0]], 2.4, EMBER);
  b.within(p, () => { for (const [x, y, r] of [[-62, 58, 24], [60, 62, 22], [66, -52, 25], [-58, -62, 23], [0, 74, 18], [-76, 0, 18], [78, 6, 17], [4, -78, 19]]) { b.fill(ell(x, y, r + 9), glow(x, y, r + 9, '#ffb04dcc', '#ff6a2c00')); b.shape(move(lump(-r, 0, -r * 0.5, r * 0.8, r * 0.6, r * 0.7, r, -r * 0.1, r * 0.3, -r * 0.8, -r * 0.6, -r * 0.6), x, y), glow(x, y - 5, r * 1.3, '#ffd36a', '#f0692c', '#7c2320'), '#3a1015', 2, r); } });
  b.fill(ell(0, 0, 70), '#120a12', { alpha: 0.65, blur: 8 });
});
add('mat-ice', 212, 212, (b) => {
  const p = box(0, 0, 192, 192, 20);
  b.fill(ell(0, 0, 105), glow(0, 0, 105, '#8fd8ff88', '#8fd8ff33', '#8fd8ff00')); b.fill(p, grad(-96, 96, 96, -96, '#d3f1fb', '#7ec3e2', '#3f7fb0')); 
  b.within(p, () => { b.fill(poly([-96, 96], [-10, 96], [-96, -20]), '#ffffff', { alpha: 0.45 }); b.fill(poly([96, -96], [96, 10], [0, -96]), '#24588c', { alpha: 0.4 }); for (const l of [seg(-90, 30, -40, 62, -52, 92), seg(94, -30, 52, -58, 60, -94), seg(40, 94, 62, 50, 94, 44), seg(-94, -46, -56, -66, -30, -94)]) b.line(l, 2, '#ffffff', { alpha: 0.8 }); });
  b.line([...p[0], p[0][0]], 2.6, '#e8fbff');
  b.fill(ell(0, 0, 74), '#163a5c', { alpha: 0.4, blur: 8 });
});

// ── Cups. The water lies on top as a picture of its own. ──
add('cup', 200, 200, (b) => {
  b.fill(ell(4, -14, 80), '#05030a', { alpha: 0.55, blur: 12 });
  b.fill(ell(0, -7, 80), blend(CELADON, INK, 0.5)); b.fill(ell(0, 0, 80), grad(-60, 70, 50, -80, '#d5ecdc', CELADON, '#5c8b7d'));
  for (const [x, y] of [[-50, -52], [58, -36], [-66, 24]]) b.fill(ell(x, y, 9, 5, 40), '#5c8b7d', { alpha: 0.5, blur: 3 });
  ring(b, 80, 2, '#2c4a48', 0.9); ring(b, 69, 2.2, GOLD); b.fill(ell(0, 0, 68), '#234744');
  b.line(bow(-68, 32, -48, 58, -18, 73), 4, '#ffffff', { alpha: 0.75 });
});
add('cup-thick', 210, 210, (b) => {
  const p = move(ell(0, 0, 90)[0].length ? [ell(0, 0, 90)[0].map(([x, y], i): Pt => { const k = 1 + (i % 3 ? 0 : 0.025); return [x * k, y * k]; })] : [], 0, 0);
  b.fill(move(p, 4, -16), '#05030a', { alpha: 0.6, blur: 12 }); b.fill(move(p, 0, -9), '#15131d'); b.fill(p, grad(-60, 80, 60, -90, '#77768a', '#474557', '#282534'));
  for (let i = 0; i < 40; i++) { const a = i * 9 * Math.PI / 180; b.fill(ell(82 * Math.cos(a), 82 * Math.sin(a), 3), i % 2 ? '#8d8ca0' : '#33303f'); }
  ring(b, 71, 3, '#1c1926'); b.fill(ell(0, 0, 68), '#1c1926');
  // Mended with gold: this one stays where it is.
  b.line(seg(-90, -14, -80, -6, -76, -12, -69, -2), 3.4, GOLD); b.line(seg(60, 66, 54, 56, 48, 56), 3.2, GOLD);
  b.line(bow(-74, 36, -52, 64, -20, 80), 4, '#ffffff', { alpha: 0.4 });
});
const water = (b: Brush, t: number): void => {
  const c = warmth(t), p = ell(0, 0, 66);
  b.fill(p, glow(-14, 18, 104, blend(c, '#ffffff', 0.45), c, blend(c, INK, 0.3)));
  b.within(p, () => { b.fill([ell(0, 0, 66)[0], ell(3, -5, 62)[0].slice().reverse()], INK, { alpha: 0.22, blur: 3 }); b.line(bow(-50, 22, -34, 44, -8, 54), 5, '#ffffff', { alpha: 0.8 }); b.fill(ell(26, -44, 12, 4, 24), '#ffffff', { alpha: 0.35, blur: 2 }); if (t < 18) for (const [x, y, a] of [[-44, -30, 20], [40, 34, 60], [46, -20, 10]]) { b.fill(move(box(0, 0, 20, 18, 4), x, y, 1, a), '#e8fbff', { alpha: 0.8 }); b.line(move(box(0, 0, 20, 18, 4), x, y, 1, a)[0], 1.4, '#ffffff', {}, true); } });
};
add('swirl', 140, 140, (b) => { for (let k = 0; k < 3; k++) { const pts: Pt[] = []; for (let i = 0; i <= 26; i++) { const a = (k * 120 + i * 13) * Math.PI / 180, r = 8 + i * 2.1; pts.push([r * Math.cos(a), r * Math.sin(a)]); } b.line(pts, (u) => 3 + 9 * Math.sin(u * Math.PI), '#ffffff', { alpha: 0.7 }); } });
add('steam', 44, 90, (b) => { b.line(bow(0, -42, -9, -20, 7, 2, -5, 22, 4, 42), (k) => 3 + 12 * Math.sin(k * Math.PI), '#ffffff', { alpha: 0.8, blur: 5 }); });
add('aim', 200, 200, (b) => { ring(b, 88, 14, '#ffe9a0', 0.25); ring(b, 88, 5, '#ffe9a0'); });
add('drop', 22, 30, (b) => { b.fill(lump(0, 13, 7, 0, 6, -9, 0, -12, -6, -9, -7, 0), grad(0, 12, 0, -12, '#ffffff', '#b8e2f0')); });
/** The ring of shares round a cup: every colour one water of the start. */
const share = (b: Brush, brew: Brew, r: number, wide: number, thin = false): void => {
  const list = [...shares(brew)].sort((p, q) => q[1] - p[1]);
  let at = 90;
  if (!thin) ring(b, r, wide + 4, '#12060e');
  for (const [t, part] of list) { const n = Math.max(2, Math.ceil(part * 60)), pts: Pt[] = []; for (let i = 0; i <= n; i++) { const a = (at - part * 360 * i / n) * Math.PI / 180; pts.push([r * Math.cos(a), r * Math.sin(a)]); } b.line(pts, wide, warmth(t)); at -= part * 360; }
  if (list.length > 1) { at = 90; for (const [, part] of list) { const a = at * Math.PI / 180; b.line(seg((r - wide / 2 - 1) * Math.cos(a), (r - wide / 2 - 1) * Math.sin(a), (r + wide / 2 + 1) * Math.cos(a), (r + wide / 2 + 1) * Math.sin(a)), 3, '#12060e'); at -= part * 360; } }
};

// ── Lantern, flowers, small things ──
add('lantern', 124, 140, (b) => {
  b.fill(ell(0, -4, 60), glow(0, -4, 62, '#ffd98aaa', '#ffb85a44', '#ffb85a00')); b.line(seg(0, 70, 0, 52), 3, GOLD);
  const p = box(0, -4, 100, 88, 34); b.fill(p, glow(0, -6, 66, '#fff8dc', '#fbdc9a', '#e09a4c'));
  for (let i = -2; i <= 2; i++) b.line(bow(-49, -4 + i * 17, 0, -8 + i * 17, 49, -4 + i * 17), 1.4, '#b86a30', { alpha: 0.45 });
  for (const s of [-1, 1]) { b.fill(box(0, -4 + s * 46, 58, 11, 4), '#2c0f1a'); b.line(seg(-28, -4 + s * 46, 28, -4 + s * 46), 1.6, GOLD); }
  b.line(seg(0, -56, 0, -68), 4, EMBER);
});
add('pot', 110, 90, (b) => { b.fill(ell(0, -36, 48, 8), '#05030a', { alpha: 0.5, blur: 6 }); b.fill(poly([-42, 26], [42, 26], [30, -36], [-30, -36]), grad(-40, 0, 40, 0, '#3d5fa0', '#24407c', '#182a58')); b.fill(box(0, 28, 96, 16, 7), '#35569a'); b.line(seg(-46, 21, 46, 21), 2, GOLD); b.line(bow(-26, -10, -12, 4, 0, -10, 12, 4, 26, -10), 2, GOLD); b.fill(ell(0, 34, 40, 6), '#1a0d12'); });
for (let n = 0; n < 3; n++) add('flower-' + n, 60, 110, (b) => {
  const c = ['#f5b7a8', '#f7ecd0', '#e98f6a'][n], lean = [-8, 5, 10][n];
  b.line(bow(0, -54, lean * 0.3, -14, lean, 22), 3.6, '#5f9a72'); b.fill(lump(1, -26, 18, -12, 24, -18, 14, -30), '#5f9a72'); b.fill(lump(0, -16, -18, -2, -24, -8, -14, -20), '#4c8462');
  for (let i = 0; i < 5; i++) b.fill(move(ell(0, 12, 9, 12), lean, 30, 1, i * 72 + n * 20), glow(lean, 30, 26, blend(c, EMBER, 0.35), c)); b.fill(ell(lean, 30, 5.5), GOLD);
});
add('coin', 44, 44, (b) => { b.fill(ell(1, -3, 18), '#05030a', { alpha: 0.5, blur: 3 }); b.fill(ell(0, 0, 18), glow(-6, 7, 28, '#fff3c0', GOLD, '#8c5c1e')); ring(b, 13.5, 1.6, '#8c5c1e'); b.fill(box(0, 0, 9, 9, 1), '#5a3512'); });
add('i-pause', 44, 44, (b) => { for (const s of [-8, 8]) b.line(seg(s, -12, s, 12), 7, CREAM); });
add('i-back', 60, 60, (b) => { b.line([seg(12, 20, -10, 0), seg(-10, 0, 12, -20)].flat(), 7, CREAM); });
add('i-next', 60, 60, (b) => { b.line([seg(-10, 20, 12, 0), seg(12, 0, -10, -20)].flat(), 7, CREAM); });
add('i-undo', 60, 60, (b) => { b.line(bow(-10, -18, 14, -16, 20, 2, 8, 14, -14, 13), 6, CREAM); b.fill(poly([-26, 13], [-9, 27], [-9, -1]), CREAM); });
add('ladle', 90, 90, (b) => { b.line(bow(34, 36, 14, 12, -4, -6), 8, '#c98d4a'); b.line(bow(34, 36, 14, 12, -4, -6), 2, '#f0cf8a'); b.fill(ell(-16, -16, 24), grad(-30, 0, 0, -36, '#e4b26a', '#8a5526')); b.fill(ell(-16, -14, 17), glow(-20, -8, 24, '#d5f0f4', '#7fc2d4')); });
add('slate', 90, 90, (b) => { b.fill(box(0, 0, 76, 62, 8), '#9a6434'); b.fill(box(0, 0, 64, 50, 4), '#24403c'); b.line(seg(-22, 8, -10, 8), 3.4, CREAM); b.line(seg(0, 14, 0, 0), 3.4, CREAM); b.line(bow(12, 12, 24, 10, 14, 0, 24, -2), 3.4, CREAM); b.line(seg(-22, -12, 18, -12), 3, CREAM, { alpha: 0.5 }); });
add('tray', 90, 90, (b) => { for (const [x, y] of [[8, 10], [-8, -8]]) { b.fill(box(x, y - 4, 64, 46, 10), '#1d070f'); b.fill(box(x, y, 64, 46, 10), grad(x - 30, y + 20, x + 30, y - 20, '#8c3048', LACQUER)); b.line(box(x, y, 54, 36, 7)[0], 1.8, GOLD, {}, true); } b.fill(ell(-8, -8, 11), CELADON); b.fill(ell(-8, -8, 7), '#f3dca6'); });
add('ruler', 90, 90, (b) => { const p = move(box(0, 0, 82, 26, 4), 0, 0, 1, 28); b.fill(move(p, 2, -4), '#05030a', { alpha: 0.5, blur: 3 }); b.fill(p, '#e2b869'); for (let i = -3; i <= 3; i++) { const c = Math.cos(28 * Math.PI / 180), s = Math.sin(28 * Math.PI / 180), h = i ? 9 : 22; b.line(seg(i * 11 * c - 12 * s, i * 11 * s + 12 * c, i * 11 * c - (12 - h) * s, i * 11 * s + (12 - h) * c), i ? 2.2 : 3.4, i ? '#5a3512' : EMBER); } });
add('shadow', 90, 90, (b) => { for (const [x, y, a] of [[-18, 14, 0.35], [18, 14, 0.35], [0, -16, 1]]) { b.fill(ell(x, y, 21), blend(NIGHT, '#8fa0d8', 0.4 + a * 0.4), { alpha: 0.35 + a * 0.6 }); b.line([...move(ell(0, 0, 21), x, y)[0], [x + 21, y]], 2, '#dfe6ff', { alpha: 0.5 + a * 0.5 }); } });
add('lock', 50, 56, (b) => { b.line(bow(-11, 2, -11, 16, 0, 22, 11, 16, 11, 2), 5, '#c9c0b4'); b.fill(box(0, -8, 36, 28, 6), GOLD); b.fill(ell(0, -5, 4), INK); b.line(seg(0, -6, 0, -14), 3.4, INK); });
add('glow', 200, 200, (b) => { b.fill(ell(0, 0, 98), glow(0, 0, 98, '#ffe9a0cc', '#ffd27a55', '#ffd27a00')); });
add('hand', 64, 64, (b) => { b.shape(lump(-6, 24, 0, 28, 6, 22, 6, 4, 18, 2, 22, -6, 16, -24, -6, -26, -18, -10, -20, 0, -12, 0, -6, -4), CREAM, INK, 3); });

// ── The guests: seen across the table. mood 0 waits, 1 is happy, 2 is not content yet ──
type Mood = 0 | 1 | 2;
const LINE = '#2a1420';
const eyes = (b: Brush, m: Mood, y: number, gap: number, r = 5.4): void => { for (const s of [-1, 1]) { const x = s * gap; if (m === 1) b.line(bow(x - r - 3, y - 1, x, y + r + 1, x + r + 3, y - 1), 4, LINE); else { b.fill(ell(x, y, r, r * 1.2), LINE); b.fill(ell(x - r * 0.3, y + r * 0.45, r * 0.34), '#ffffff'); if (m === 2) b.line(seg(x - s * 10, y + r + 5, x + s * 8, y + r + 9), 3.4, LINE); } } };
const smile = (b: Brush, m: Mood, x: number, y: number, w: number): void => { if (m === 1) b.shape([bow(x - w, y + 2, x, y, x + w, y + 2, x + w * 0.5, y - w * 0.9, x, y - w * 1.05, x - w * 0.5, y - w * 0.9)], '#a03a38', LINE, 2.4); else b.line(m ? bow(x - w, y - 4, x - w * 0.3, y, x + w * 0.4, y - 3, x + w, y) : bow(x - w, y, x, y - 4, x + w, y), 3.4, LINE); };
const blush = (b: Brush, y: number, gap: number): void => { for (const s of [-1, 1]) b.fill(ell(s * gap, y, 10, 6), EMBER, { alpha: 0.4, blur: 4 }); };
const fur = (b: Brush, p: Path, c: string, seed = 1): void => { b.shape(p, grad(-40, 90, 50, -90, blend(c, '#ffffff', 0.3), c, blend(c, INK, 0.32)), LINE, 4, seed); };
const GUEST: Record<string, (b: Brush, m: Mood) => void> = {
  hedgehog: (b, m) => { const p: Pt[] = []; for (let i = 0; i <= 26; i++) { const a = (200 - i * 220 / 26) * Math.PI / 180, r = i % 2 ? 88 : 68; p.push([r * Math.cos(a), -8 + r * Math.sin(a)]); } b.shape([[...p, [70, -92], [-70, -92]]], grad(0, 80, 0, -80, '#a5764e', '#6d452f'), LINE, 4); fur(b, lump(-52, -18, -40, 30, 0, 42, 40, 30, 52, -18, 44, -92, -44, -92), '#f0d3a2'); eyes(b, m, 6, 21); b.fill(ell(0, -12, 9, 7), LINE); smile(b, m, 0, -28, 12); blush(b, -14, 36); },
  lizard: (b, m) => { fur(b, lump(-38, -92, -44, -40, -66, -6, -60, 36, -26, 58, 26, 58, 60, 36, 66, -6, 44, -40, 38, -92), '#6fae7c'); for (const s of [-1, 1]) { b.shape(ell(s * 34, 50, 20), '#8cc493', LINE, 4); if (m === 1) b.line(bow(s * 34 - 10, 50, s * 34, 58, s * 34 + 10, 50), 4, LINE); else { b.fill(ell(s * 34, 51, 9, 11), '#f7ecd0'); b.fill(ell(s * 34, 51, 3.4, 10), LINE); if (m === 2) b.line(seg(s * 22, 68, s * 48, 74), 4, LINE); } } for (const [x, y] of [[-20, 24], [14, 30], [0, 12]]) b.fill(ell(x, y, 6), '#4c8a62'); b.line(bow(-46, -8, 0, m === 2 ? -10 : -22, 46, -8), 4, LINE); if (m) return; b.line(bow(14, -20, 22, -40, 40, -46, 44, -34), 6, EMBER); },
  bear: (b, m) => { for (const s of [-1, 1]) { fur(b, ell(s * 52, 58, 23), '#8a5a44'); b.fill(ell(s * 52, 57, 12), '#c98f78'); } fur(b, lump(-74, -92, -78, -20, -60, 44, 0, 68, 60, 44, 78, -20, 74, -92), '#8a5a44'); b.shape(ell(0, -16, 34, 27), '#e0b896', LINE, 3); if (m === 0) for (const s of [-1, 1]) b.line(bow(s * 30 - 10, 22, s * 30, 16, s * 30 + 10, 22), 4, LINE); else eyes(b, m, 18, 30); b.fill(ell(0, -4, 11, 8), LINE); smile(b, m, 0, -22, 12); b.fill(poly([-34, 66], [40, 60], [58, 92], [30, 84]), '#4d6db0'); b.line(seg(-34, 66, 40, 60), 6, CREAM); b.fill(ell(58, 90, 8), CREAM); },
  penguin: (b, m) => { fur(b, lump(-66, -92, -70, -10, -50, 56, 0, 80, 50, 56, 70, -10, 66, -92), '#3c4a78'); b.shape(lump(-46, -92, -50, -24, -44, 24, -20, 36, 0, 22, 20, 36, 44, 24, 50, -24, 46, -92), CREAM, LINE, 3); eyes(b, m, 10, 20); b.shape(poly([-13, -4], [13, -4], [0, m === 1 ? -24 : -17]), '#f0a03c', LINE, 3); blush(b, -10, 34); b.shape(lump(-60, -46, 0, -60, 60, -46, 58, -72, 0, -84, -58, -72), EMBER, LINE, 3.4); b.shape(lump(20, -62, 42, -62, 46, -98, 22, -98), EMBER, LINE, 3.4); for (let i = -4; i <= 4; i++) b.line(seg(i * 12, -58 + Math.abs(i) * 2, i * 12, -78 + Math.abs(i) * 2), 2.4, CREAM, { alpha: 0.8 }); },
  duck: (b, m) => { fur(b, lump(-44, -92, -40, -46, -56, -4, -48, 44, 0, 66, 48, 44, 56, -4, 40, -46, 44, -92), '#f3d98a'); b.line(bow(-6, 62, -14, 82, -2, 88), 5, '#d9b04e'); eyes(b, m, 20, 26); b.shape(lump(-28, -6, 0, 8, 28, -6, 24, m === 1 ? -32 : -20, 0, m === 1 ? -38 : -24, -24, m === 1 ? -32 : -20), '#ef8f3c', LINE, 3.4); b.line(bow(-25, -10, 0, -4, 25, -10), 2.6, LINE); b.shape(ell(38, 48, 15, 10, -30), '#f5b7a8', LINE, 3); },
  drake: (b, m) => { fur(b, lump(-44, -92, -40, -46, -56, -4, -48, 44, 0, 66, 48, 44, 56, -4, 40, -46, 44, -92), '#3f8a78'); b.line(bow(-42, -56, 0, -66, 42, -56), 9, CREAM); eyes(b, m, 20, 26); if (m !== 1) for (const s of [-1, 1]) b.fill(ell(s * 26 - 2, 22, 2.4), '#ffffff'); b.shape(lump(-28, -6, 0, 8, 28, -6, 24, m === 1 ? -32 : -20, 0, m === 1 ? -38 : -24, -24, m === 1 ? -32 : -20), '#f0b84a', LINE, 3.4); b.line(bow(-25, -10, 0, -4, 25, -10), 2.6, LINE); b.shape(box(0, 66, 58, 16, 6), '#24386e', LINE, 3); b.shape(box(0, 80, 34, 22, 6), '#24386e', LINE, 3); },
  cat: (b, m) => { for (const s of [-1, 1]) { fur(b, poly([s * 22, 48], [s * 62, 84], [s * 66, 16]), '#b9b4c4'); b.fill(poly([s * 36, 50], [s * 56, 68], [s * 57, 34]), '#f5b7a8'); } fur(b, lump(-44, -92, -66, -30, -64, 18, -36, 52, 0, 56, 36, 52, 64, 18, 66, -30, 44, -92), '#b9b4c4'); for (const x of [-14, 0, 14]) b.line(seg(x, 52, x * 0.7, 34), 5, '#7d778e'); if (m === 0) for (const s of [-1, 1]) b.line(bow(s * 28 - 10, 12, s * 28, 6, s * 28 + 10, 12), 4, LINE); else eyes(b, m, 10, 28); b.fill(poly([-7, -6], [7, -6], [0, -14]), '#e0705a'); smile(b, m, 0, -20, 13); for (const s of [-1, 1]) for (const y of [-8, -18]) b.line(seg(s * 38, y, s * 74, y + (y + 13) * 0.8), 2, CREAM); },
  snail: (b, m) => { b.shape(ell(22, 4, 62), glow(2, 24, 100, '#f0c98a', '#c9834e', '#7a4030'), LINE, 4); const p: Pt[] = []; for (let i = 0; i <= 50; i++) { const a = (i * 16 - 40) * Math.PI / 180, r = 6 + i * 0.94; p.push([22 + r * Math.cos(a), 4 + r * Math.sin(a)]); } b.line(p, 4, '#7a4030'); fur(b, lump(-84, -92, -70, -30, -58, 8, -30, 12, -14, -20, 4, -58, 80, -80, 84, -98), '#d9c3a0'); for (const s of [0, 1]) { const x = -62 + s * 34; b.line(bow(x + 6, 2, x, 30, x - 4 + s * 8, 48), 7, '#d9c3a0'); b.shape(ell(x - 4 + s * 8, 54, 10), CREAM, LINE, 3); if (m === 1) b.line(bow(x - 10 + s * 8, 53, x - 4 + s * 8, 58, x + 2 + s * 8, 53), 3, LINE); else b.fill(ell(x - 3 + s * 8, 53, 4), LINE); } smile(b, m, -46, -20, 11); },
  whale: (b, m) => { fur(b, lump(-86, -92, -88, -18, -62, 36, 0, 54, 62, 36, 88, -18, 86, -92), '#5d86bf'); b.shape(lump(-72, -92, -60, -44, 0, -32, 60, -44, 72, -92), '#dfe9ef', LINE, 3); for (const x of [-34, -12, 12, 34]) b.line(seg(x, -50, x * 1.1, -90), 2, '#9db4cc'); eyes(b, m, 0, 46); smile(b, m, 0, -14, 16); blush(b, -18, 56); b.line(bow(0, 54, -4, 70, -18, 80), 7, '#bfe6f4'); b.line(bow(0, 54, 4, 72, 18, 84), 7, '#bfe6f4'); for (const [x, y] of [[-24, 82], [24, 88], [0, 88]]) b.fill(ell(x, y, 5), '#e8fbff'); },
  otter: (b, m) => { for (const s of [-1, 1]) fur(b, ell(s * 52, 40, 13), '#7c5340'); fur(b, lump(-58, -92, -62, -40, -58, 24, -34, 56, 0, 62, 34, 56, 58, 24, 62, -40, 58, -92), '#7c5340'); b.fill(lump(-40, -14, -28, 8, 0, 4, 28, 8, 40, -14, 26, -40, 0, -44, -26, -40), '#ead0ac'); eyes(b, m, 18, 25); b.fill(ell(0, 0, 12, 8), LINE); smile(b, m, 0, -16, 12); for (const s of [-1, 1]) for (const y of [-8, -18]) b.line(seg(s * 26, y, s * 56, y + (y + 13)), 2, CREAM); b.shape(poly([-46, -58], [46, -58], [58, -96], [-58, -96]), '#24386e', LINE, 3.4); b.line(seg(0, -58, 0, -96), 2, GOLD); b.shape(lump(-44, 50, 0, 70, 44, 50, 40, 40, 0, 56, -40, 40), CREAM, LINE, 3); },
};
export const GUESTS = Object.keys(GUEST);
for (const [n, draw] of Object.entries(GUEST)) (['', '-glad', '-hmm'] as const).forEach((x, m) => add('guest-' + n + x, 200, 200, (b) => draw(b, m as Mood)));
/** The cup every guest brings along after three visits. */
const OWN: Record<string, [string, string]> = { hedgehog: ['#a5764e', '#f0d3a2'], lizard: ['#6fae7c', '#ea6a37'], bear: ['#4d6db0', '#f7ecd0'], penguin: ['#ea6a37', '#f7ecd0'], duck: ['#f3d98a', '#f5b7a8'], cat: ['#b9b4c4', '#e0705a'], snail: ['#c9834e', '#7a4030'], whale: ['#5d86bf', '#dfe9ef'] };
for (const [n, [c, d]] of Object.entries(OWN)) add('own-' + n, 110, 110, (b) => { b.fill(ell(0, -44, 36, 7), '#05030a', { alpha: 0.6, blur: 5 }); b.shape(lump(-34, 36, -36, 0, -26, -42, 26, -42, 36, 0, 34, 36), grad(-34, 0, 34, 0, blend(c, '#ffffff', 0.35), c, blend(c, INK, 0.35)), LINE, 3); b.shape(ell(0, 36, 35, 10), '#f3dca6', LINE, 3); for (let i = -2; i <= 2; i++) b.fill(ell(i * 13, -8 + (i % 2) * 8, 5), d); b.line(bow(-30, -26, 0, -34, 30, -26), 3, GOLD); });

// ── A tree out of the way a cup was poured: the waters of the start are its crowns ──
export interface Leaf { x: number; y: number; t: number }
export function treeOf(b: Brush | null, brew: Brew, x: number, base: number, width: number, height: number, size: number, bare = false): Leaf[] {
  const leaves: Leaf[] = [], deep = (n: Brew): number => 'from' in n ? 0 : 1 + Math.max(deep(n.a), deep(n.b)), count = (n: Brew): number => 'from' in n ? 1 : count(n.a) + count(n.b);
  const D = Math.max(1, deep(brew)), N = count(brew);
  const grow = (n: Brew, from: number, to: number, px: number, py: number, part: number, level: number): void => {
    const mid = (from + to) / 2, nx = x + (mid / N - 0.5) * width + (level % 2 ? 1 : -1) * width * 0.012, y = 'from' in n ? base + height * (0.62 + 0.38 * (1 - Math.abs(mid / N - 0.5) * 1.4)) : base + height * (0.26 + 0.44 * level / D), thick = Math.max(2, size * 0.42 * Math.sqrt(part));
    if (b) b.line(bow(px, py, (px + nx) / 2 + (nx - px) * 0.18, (py + y) / 2 - height * 0.02, nx, y), (k) => thick * (1.15 - 0.3 * k), bare ? '#6c6a7c' : '#b98a4c');
    if ('from' in n) { leaves.push({ x: nx, y: y, t: n.from }); return; }
    const cut = from + count(n.a);
    grow(n.a, from, cut, nx, y, part / 2, level + 1); grow(n.b, cut, to, nx, y, part / 2, level + 1);
  };
  if (b) b.line(bow(x, base, x + 3, base + height * 0.12, x, base + height * 0.24), size * 0.5, bare ? '#6c6a7c' : '#b98a4c');
  grow(brew, 0, N, x, base + height * 0.2, 1, 0);
  if (b) for (const l of leaves) { const c = warmth(l.t), r = size; if (bare) { b.fill(ell(l.x, l.y, r * 0.55), '#6c6a7c'); continue; } b.fill(ell(l.x, l.y, r * 1.35), glow(l.x, l.y, r * 1.35, c + '88', c + '00')); b.fill(move(lump(-r, -r * 0.1, -r * 0.7, r * 0.7, 0, r, r * 0.75, r * 0.65, r, -r * 0.1, r * 0.4, -r * 0.8, -r * 0.4, -r * 0.8), l.x, l.y), glow(l.x - r * 0.3, l.y + r * 0.4, r * 1.7, blend(c, '#ffffff', 0.4), c, blend(c, INK, 0.3))); b.line(bow(l.x - r * 0.6, l.y + r * 0.1, l.x - r * 0.35, l.y + r * 0.6, l.x + r * 0.1, l.y + r * 0.72), 2, '#ffffff', { alpha: 0.6 }); }
  return leaves;
}

// ── Paper-free sheets and buttons: lacquer with a gold line ──
const sheet = (b: Brush, w: number, h: number, c: string): void => {
  const p = box(0, 2, w, h, 26); b.fill(p, '#05030a', { alpha: 0.6, blur: 14, dy: -8 }); b.fill(p, grad(0, h / 2, 0, -h / 2, blend(c, '#ffffff', 0.1), c));
  if (h > 150) b.within(p, () => dust(b, w, h, w * h / 2200, w + h, 0.45));
  b.line(box(0, 2, w - 3, h - 3, 25)[0], 2.6, GOLD, {}, true); if (h > 150) b.line(box(0, 2, w - 20, h - 20, 18)[0], 1.2, GOLD, { alpha: 0.6 }, true);
};
export const KINDS: Record<string, string> = { red: '#a82f3a', blue: '#2c4584', green: '#2f6d62', gold: '#b07c2c', dark: '#332640' };
const button = (b: Brush, w: number, h: number, c: string): void => {
  const a = w - 10, t = h - 14, r = Math.min(t / 2, 40), top = box(0, 4, a, t - 2, r);
  b.fill(box(0, 0, a, t, r), '#05030a', { alpha: 0.55, blur: 8, dy: -6 }); b.fill(box(0, -3, a, t, r), blend(c, '#05030a', 0.6)); b.fill(top, grad(0, t / 2, 0, -t / 2, blend(c, '#ffffff', 0.24), c, blend(c, INK, 0.2)));
  b.within(top, () => b.fill(ell(0, t * 0.56, a * 0.56, t * 0.42), '#ffffff', { alpha: 0.1, blur: 3 })); b.line(top[0], 2.2, GOLD, {}, true);
};

const made = new Set<string>();
export class Art {
  private tool;
  constructor(ctx: Ctx) { this.tool = paint(ctx); }
  make(name: string, w: number, h: number, k: number, draw: (b: Brush) => void, again = false): string {
    if (FILES.includes(name) || (made.has(name) && !again)) return name;
    const b = new Brush(w, h, k);
    draw(b);
    this.tool.write(name, b.pixels(), { width: w, height: h });
    made.add(name);
    return name;
  }
  need(name: string): string { const a = ART[name]; if (!a) throw new Error('no picture ' + name); return this.make(name, a.w, a.h, a.k, a.draw); }
  sheet(w: number, h: number, color = '#241c40'): string { return this.make(`sheet-${w}-${h}-${color.slice(1)}`, w + 40, h + 40, w * h > 200000 ? 1.3 : 2, (b) => sheet(b, w, h, color)); }
  button(w: number, h: number, kind: string): string { return this.make(`button-${kind}-${w}-${h}`, w + 14, h + 14, 2, (b) => button(b, w, h, KINDS[kind])); }
  tray(w: number, h: number): string { return this.make(`table-${w}-${h}`, w + 60, h + 60, 1.4, (b) => tray(b, w, h)); }
  water(t: number): string { const n = Math.round(t); return this.make('water-' + n, 140, 140, 2, (b) => water(b, n)); }
  /** The ring of a place on the table; it is painted anew whenever the cup changes. */
  share(place: number, brew: Brew): string { return this.make('share-' + place, 210, 210, 2, (b) => share(b, brew, 95, 11), true); }
  /** Where the waters of the start stand in such a tree. */
  leaves(brew: Brew, x: number, base: number, w: number, h: number, size: number): Leaf[] { return treeOf(null, brew, x, base, w, h, size); }
  tree(name: string, brews: Brew[], w: number, h: number, size: number, bare = false, k = 2): string {
    return this.make(name, w, h, k, (b) => brews.forEach((q, i) => { treeOf(b, q, ((i + 0.5) / brews.length - 0.5) * w * 0.94, -h / 2 + 4, w * 0.8 / brews.length, h - size * 1.6 - 8, size, bare); }), true);
  }
}
