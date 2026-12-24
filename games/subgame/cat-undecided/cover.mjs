// The Cat Has Not Decided: puts the cover together from the pictures of the game.
//   node --experimental-strip-types --no-warnings cover.mjs     writes cover.png, 1200 x 675
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
registerHooks({ resolve: (s, c, next) => s.includes('engine/api') ? { url: 'data:text/javascript,export const paint=()=>null;export const fx=()=>null', shortCircuit: true } : next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { Brush } = await import('./brush.ts'), { ART, Art } = await import('./art.ts');
const { writePng } = await import('../art-tool/png.mjs');

const W = 1200, H = 675, out = new Uint8ClampedArray(W * H * 4).fill(255), made = new Map();
// The class paints rooms, houses and plates into the engine; here it keeps what it painted.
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

put('bg-title', 0, -80, 1.66);
const C = 5, R = 3, Q = 150, T = 12, lit = [2, 5, 8, 11, 14], things = [65, 20, 6, 34, 9, 3, 80, 12, 33, 66, 18, 68, 5, 24, 10];
put(art.house(C, R, Q, Q, T), 0, -40 + 85, 1);
for (let i = 0; i < C * R; i++) {
  const x = (i % C - (C - 1) / 2) * (Q + T), y = -40 + (1 - Math.floor(i / C)) * (Q + T), on = !lit.includes(i) || i === 8;
  put(art.room(things[i], !on), x, y, Q / 160);
  if (on && i !== 8) put('tail-' + [0, 1, 4, 3, 2, 0, 1, 3, 0, 4, 0, 1, 3, 2, 0][i], x + 6, y - 68, 1.05);
}
put('sit-0', 1 * (Q + T), -40 - 6, 1.06);
put('cat-1', -520, -262, 1.5); put('cat-4-smug', 520, -262, 1.5);
writeFileSync(new URL('cover.png', import.meta.url), writePng({ w: W, h: H, data: out }));
