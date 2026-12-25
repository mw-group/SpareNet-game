// Track Ahead Taken: puts the cover together from the pictures of the game.
//   node --experimental-strip-types --no-warnings cover.mjs     writes cover.png, 1200 x 675
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
registerHooks({ resolve: (s, c, next) => s.includes('engine/api') ? { url: 'data:text/javascript,export const paint=()=>null;export const fx=()=>null', shortCircuit: true } : next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { Brush } = await import('./brush.ts'), { ART, Art } = await import('./art.ts');
const { along, HOUSE, KIND, track } = await import('./nets.ts'), { NETS } = await import('./line.ts');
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

// Net two seen close, four trains on their own colours, yellow in front.
const n = 1, at = (line, d) => along(n, line, track(n, line).long * d), K = 1.22, OX = 40, OY = 10;
put('table', 0, 0, 0.9); put('map-1', OX, OY, K);
const band = (line, who) => { const b = art.band(n, line, who); put(b.name, OX + b.x * K, OY + b.y * K, K); };
for (const [line, who] of [[7, 0], [4, 0], [1, 2], [6, 1], [9, 3]]) band(line, who);
NETS[n].spots.forEach((p, i) => put('house-' + KIND[n][i], OX + (p[0] + HOUSE[n][i][0]) * K, OY + (p[1] + HOUSE[n][i][1]) * K, K * 1.15));
const train = (line, d, who, back, k) => { const [x, y, a] = at(line, d), t = a + (back ? 180 : 0), c = Math.cos(t * Math.PI / 180), s = Math.sin(t * Math.PI / 180); put('wagon-' + who, OX + x * K - c * 78 * k, OY + y * K - s * 78 * k, k, t); put('loco-' + who, OX + x * K, OY + y * K, k, t); };
train(1, 0.62, 2, false, 1.7); train(6, 0.4, 1, false, 1.6); train(9, 0.62, 3, true, 1.5); train(7, 0.42, 0, false, 2.5);
{ const [x, y] = at(4, 0.62); put('plate-0', OX + x * K, OY + y * K, 2.2); }
put('lamp-0', OX + 175 * K, OY - 320 * K + 120, 2.2); put('finger', 150, -330, 2.1, 8); put('smoke', -250, 90, 1.5); put('smoke', -225, 140, 1);
writeFileSync(new URL('cover.png', import.meta.url), writePng({ w: W, h: H, data: out }));
