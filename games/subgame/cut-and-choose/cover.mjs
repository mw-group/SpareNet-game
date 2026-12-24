// You Cut, I Choose: puts the cover together from the pictures of the game.
//   node --experimental-strip-types --no-warnings cover.mjs     writes cover.png, 1200 x 675
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
registerHooks({ resolve: (s, c, next) => s.includes('engine/api') ? { url: 'data:text/javascript,export const paint=()=>null;export const fx=()=>null', shortCircuit: true } : next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { Brush } = await import('./brush.ts'), { ART, Art } = await import('./art.ts');
const { pieces } = await import('./cake.ts'), { writePng } = await import('../art-tool/png.mjs');

const W = 1200, H = 675, out = new Uint8ClampedArray(W * H * 4).fill(255), made = new Map();
// The class paints plates and buttons into the engine; here it keeps what it painted.
const art = new Art({});
art.tool = { write: (name, p, size) => { made.set(name, { p: p, w: size.width, h: size.height }); return name; } };
/** Lays a picture on the cover: middle, size, turn in degrees; y up from the middle. */
function put(name, x, y, k = 1, angle = 0) {
  if (!made.has(name)) { const a = ART[name], b = new Brush(a.w, a.h, 2); a.draw(b); made.set(name, { p: b.pixels(), w: a.w, h: a.h }); }
  const { p, w, h } = made.get(name), sx = p.width / w, sy = p.height / h, c = Math.cos(angle * Math.PI / 180), s = Math.sin(angle * Math.PI / 180), mx = W / 2 + x, my = H / 2 - y, r = Math.hypot(w, h) * k / 2 + 2;
  for (let j = Math.max(0, my - r | 0); j < Math.min(H, my + r); j++) for (let i = Math.max(0, mx - r | 0); i < Math.min(W, mx + r); i++) {
    const u = i + 0.5 - mx, v = -(j + 0.5 - my), px = ((u * c + v * s) / k + w / 2) * sx - 0.5, py = (h / 2 - (v * c - u * s) / k) * sy - 0.5;
    if (px < 0 || py < 0 || px >= p.width - 1 || py >= p.height - 1) continue;
    const a = px | 0, b = py | 0, fx = px - a, fy = py - b, q = [0, 0, 0, 0];
    for (const [dx, dy, g] of [[0, 0, (1 - fx) * (1 - fy)], [1, 0, fx * (1 - fy)], [0, 1, (1 - fx) * fy], [1, 1, fx * fy]]) { const o = ((b + dy) * p.width + a + dx) * 4, m = p.data[o + 3] * g; for (let n = 0; n < 3; n++) q[n] += p.data[o + n] * m; q[3] += m; }
    const o = (j * W + i) * 4, al = q[3] / 255;
    if (al) for (let n = 0; n < 3; n++) out[o + n] = out[o + n] * (1 - al) + q[n] / 255;
  }
}

art.cloth(0); put('cloth-0', 0, -200, 1.62);
for (const [w, x, k] of [[0, -430, 1.25], [5, 430, 1.25]]) put(`who-${w}-yum`, x, -20, k);
const cake = { shape: 'round', slant: 0, to: 0, bits: [[0, -150, 90], [0, -120, -60], [0, -200, 0], [0, -60, 170], [0, -60, -180], [2, -70, 20], [3, 150, 90], [3, 100, -100], [3, 200, -10], [3, 50, 190], [1, 90, 10], [4, 60, -195]] .map(([k, x, y]) => ({ k: k, x: x, y: y })) }, cuts = [{ a: 0.12, d: 0, of: 0 }];
pieces(art, cake, cuts).forEach((n, i) => { const o = i ? 34 : -34; put(n, o, -28, 1.06); for (const b of cake.bits) if ((b.x > 0) === !!i) put('bit-' + b.k, o + b.x * 1.06, -28 + b.y * 1.06, 1.05); });
put('knife', 60, 120, 0.95, 12); put('heart', -300, 240, 1.3); put('heart', 290, 220, 1.1);
writeFileSync(new URL('cover.png', import.meta.url), writePng({ w: W, h: H, data: out }));
