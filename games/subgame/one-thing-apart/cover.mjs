// One Thing Apart: puts the cover together from the pictures of the game.
//   node --experimental-strip-types --no-warnings cover.mjs     writes cover.png, 1200 x 675
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
registerHooks({ resolve: (s, c, next) => s.includes('engine/api') ? { url: 'data:text/javascript,export const paint=()=>null;export const fx=()=>null', shortCircuit: true } : next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { Brush } = await import('./brush.ts'), { ART } = await import('./art.ts');
const { writePng } = await import('../art-tool/png.mjs');

const W = 1200, H = 675, out = new Uint8ClampedArray(W * H * 4).fill(255), made = new Map();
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

/** A whole musician, feet at y. */
const man = (code, x, y, k, mood = '') => { for (const n of ['body-' + code[1] + mood, 'tool-' + code[2], 'hat-' + code[0], 'pet-' + code[3]]) put(n, x, y + 86 * k, k); };

put('bg-title', 0, 62, 1); put('street-0', 0, -58, 1);
const line = ['2000', '2010', '2110', '1110', '1112', '1212'];
line.forEach((c, i) => man(c, -500 + i * 200, -286, 2.02, i === 2 ? '-glad' : ''));
['link-2', 'link-1', 'link-0', 'link-3', 'link-1'].forEach((n, i) => put(n, -400 + i * 200, -294, 1.35));
for (const [n, x, y, k, a] of [['note', -190, 180, 1.7, -10], ['note-2', -20, 232, 1.5, 12], ['note', 120, 190, 1.2, 8]]) put(n, x, y, k, a);
writeFileSync(new URL('cover.png', import.meta.url), writePng({ w: W, h: H, data: out }));
