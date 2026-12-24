// Pull One Nail: puts the cover together from the pictures of the game.
//   node --experimental-strip-types --no-warnings cover.mjs     writes cover.png, 1200 x 675
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
registerHooks({ resolve: (s, c, next) => s.includes('engine/api') ? { url: 'data:text/javascript,export const paint=()=>null;export const fx=()=>null', shortCircuit: true } : next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { Brush } = await import('./brush.ts'), { ART } = await import('./art.ts'), { course, even, smooth, nailX } = await import('./rope.ts'), { toWord } = await import('./rules.ts');
const { writePng } = await import('../art-tool/png.mjs');

const W = 1200, H = 675, K = 1.033, CY = 118, out = new Uint8ClampedArray(W * H * 4).fill(255), made = new Map();
/** Lays a picture on the cover: middle, size, turn in degrees. */
function put(name, x, y, k = 1, angle = 0, ky = k) {
  if (!made.has(name)) { const a = ART[name], b = new Brush(a.w, a.h, 2); a.draw(b); made.set(name, { p: b.pixels(), w: a.w, h: a.h }); }
  const { p, w, h } = made.get(name), c = Math.cos(angle * Math.PI / 180), s = Math.sin(angle * Math.PI / 180), mx = W / 2 + x * K, my = H / 2 - (y - CY) * K, r = (Math.hypot(w * Math.abs(k), h * ky) / 2) * K + 2;
  for (let j = Math.max(0, my - r | 0); j < Math.min(H, my + r); j++) for (let i = Math.max(0, mx - r | 0); i < Math.min(W, mx + r); i++) {
    const u = (i + 0.5 - mx) / K, v = -(j + 0.5 - my) / K, px = ((u * c + v * s) / k + w / 2) * 2 - 0.5, py = (h / 2 - (v * c - u * s) / ky) * 2 - 0.5;
    if (px < 0 || py < 0 || px >= p.width - 1 || py >= p.height - 1) continue;
    const a = px | 0, b = py | 0, fx = px - a, fy = py - b, q = [0, 0, 0, 0];
    for (const [dx, dy, g] of [[0, 0, (1 - fx) * (1 - fy)], [1, 0, fx * (1 - fy)], [0, 1, (1 - fx) * fy], [1, 1, fx * fy]]) { const o = ((b + dy) * p.width + a + dx) * 4, m = p.data[o + 3] * g; for (let n = 0; n < 3; n++) q[n] += p.data[o + n] * m; q[3] += m; }
    const o = (j * W + i) * 4, al = q[3] / 255;
    if (al) for (let n = 0; n < 3; n++) out[o + n] = out[o + n] * (1 - al) + q[n] / 255;
  }
}

for (const x of [-758, 758, 0]) put('wall-0', x, 0);
put('frame', -440, 292); put('pic-umbrella', -440, 292); put('frame-gold', 440, 284); put('pic-train', 440, 284);
for (const x of [-520, 520, 0]) put('pillows-back', x, x ? -150 : -128);
put('frame', 0, 32); put('pic-cat', 0, 32);
const Y = 328, e = even(smooth(course(toWord('abAB'), 2)), 8).pts;
for (let i = 1; i < e.length; i++) { const [ax, ay] = e[i - 1], [bx, by] = e[i], d = Math.hypot(bx - ax, by - ay); put('rope-0', (ax + bx) / 2, Y + (ay + by) / 2, (d + 2.2) / 10, Math.atan2(by - ay, bx - ax) * 180 / Math.PI, 1); }
put('hole', nailX(0, 2), Y); put('nail-1', nailX(1, 2), Y); put('nail-0', -92, 372, 1.35, 32);
for (const s of [-1, 1]) put('ring', s * 104, 132);
put('pillows-front', 0, -210);
put('guest-grandpa-glad', -330, -58, 1.5, -4); put('guest-girl-glad', 330, -58, 1.5, 5);
[[-190, 40, 1.3, 30], [-150, -80, 1.5, -20], [182, 170, 1.2, 12], [160, -70, 1.6, 48], [-205, 200, 1, -40]].forEach((f) => put('feather', ...f));
writeFileSync(new URL('cover.png', import.meta.url), writePng({ w: W, h: H, data: out }));
