// Last One Lays the Road: puts the cover together from the pictures of the game.
//   node --experimental-strip-types --no-warnings cover.mjs     writes cover.png, 1200 x 675
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
registerHooks({ resolve: (s, c, next) => s.includes('engine/api') ? { url: 'data:text/javascript,export const paint=()=>null;export const fx=()=>null', shortCircuit: true } : next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { Brush } = await import('./brush.ts'), { ART, Art } = await import('./art.ts');
const { writePng } = await import('../art-tool/png.mjs');

const W = 1200, H = 675, out = new Uint8ClampedArray(W * H * 4).fill(255), made = new Map();
// The class paints plates and buttons into the engine; here it keeps what it painted.
const art = new Art({});
art.tool = { write: (name, p, size) => { made.set(name, { p: p, w: size.width, h: size.height }); return name; } };
/** Lays a picture on the cover: middle, size, turn in degrees; y up from the middle. */
function put(name, x, y, k = 1, angle = 0, ky = Math.abs(k)) {
  const flip = k < 0 ? -1 : 1; k = Math.abs(k);
  if (!made.has(name)) { const a = ART[name], b = new Brush(a.w, a.h, 2); a.draw(b); made.set(name, { p: b.pixels(), w: a.w, h: a.h }); }
  const { p, w, h } = made.get(name), sx = p.width / w, sy = p.height / h, c = Math.cos(angle * Math.PI / 180), s = Math.sin(angle * Math.PI / 180), mx = W / 2 + x, my = H / 2 - y, r = Math.hypot(w, h) * Math.max(k, ky) / 2 + 2;
  for (let j = Math.max(0, my - r | 0); j < Math.min(H, my + r); j++) for (let i = Math.max(0, mx - r | 0); i < Math.min(W, mx + r); i++) {
    const u = i + 0.5 - mx, v = -(j + 0.5 - my), px = (flip * (u * c + v * s) / k + w / 2) * sx - 0.5, py = (h / 2 - (v * c - u * s) / ky) * sy - 0.5;
    if (px < 0 || py < 0 || px >= p.width - 1 || py >= p.height - 1) continue;
    const a = px | 0, b = py | 0, fx = px - a, fy = py - b, q = [0, 0, 0, 0];
    for (const [dx, dy, g] of [[0, 0, (1 - fx) * (1 - fy)], [1, 0, fx * (1 - fy)], [0, 1, (1 - fx) * fy], [1, 1, fx * fy]]) { const o = ((b + dy) * p.width + a + dx) * 4, m = p.data[o + 3] * g; for (let n = 0; n < 3; n++) q[n] += p.data[o + n] * m; q[3] += m; }
    const o = (j * W + i) * 4, al = q[3] / 255;
    if (al) for (let n = 0; n < 3; n++) out[o + n] = out[o + n] * (1 - al) + q[n] / 255;
  }
}

put('floor', 0, 0, 0.75);
const T = 214, col = [0, 1, 2, 2, 2, 1, 0, -1, -2, -2, -2, -1], row = [1, 1, 1, 0, -1, -1, -1, -1, -1, 0, 1, 1], turn = [0, 0, 0, -90, -90, 180, 180, 180, 180, 90, 90, 0], kinds = ['plain', 'plank', 'plank', 'ice', 'ice', 'spring', 'spring', 'mud', 'mud', 'log', 'log', 'plain'], k = T / 236;
for (const r of [1, 0, -1]) for (let i = 0; i < 12; i++) if (row[i] === r) put('block-' + kinds[i], col[i] * T, row[i] * T, k);
for (let i = 0; i < 12; i++) put(([2, 4, 8, 10].includes(i) ? 'c-' : 's-') + kinds[i] + (kinds[i] === 'mud' ? '-1' : ''), col[i] * T, row[i] * T + 5, k, turn[i]);
put('line', -T / 2, T + 5, k);
for (const [w, m, x, y, a] of [[0, 0, T * 1.5, T + 14, 0], [2, 2, T * 2, 0, -90], [3, 3, T * 0.35, -T - 6, 180], [1, 1, -T * 1.25, -T - 12, 180]]) { put('car-shade', x + 7, y - 12, 1.5, a); put('car-' + m + '-0', x, y, 1.5, a); const r = a / 57.3; put('face-' + w + (w ? '' : '-glad'), x - Math.cos(r) * 13, y - Math.sin(r) * 13 + 18, 0.64); }
put('helmet', -T * 1.25 + 13, -T + 42, 1.05);
// In the middle: the bear's hand of cards.
[['mud', -190, 10], ['ice', 0, 0], ['spring', 190, -10]].forEach(([n, x, a]) => { put('block-' + n, x, n === 'ice' ? 12 : 0, 0.7, a); put('s-' + n + (n === 'mud' ? '-1' : ''), x, n === 'ice' ? 16 : 4, 0.65, a); }); put('pointer', 40, -56, 1.05);
writeFileSync(new URL('cover.png', import.meta.url), writePng({ w: W, h: H, data: out }));
