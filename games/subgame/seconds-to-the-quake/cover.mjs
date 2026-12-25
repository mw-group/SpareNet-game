// Count to the Second Wave: puts the cover together from the pictures of the game.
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

// The folded land seen close, two rings that meet at the star, the second wave on its way; bowl and telephone in front.
const { Brush: B2, ell: E } = await import('./brush.ts');
put('land-0', 40, 60, 1.75);
const ringOf = (name, r, w, c) => { const b = new B2(r * 2 + 40, r * 2 + 40, 1); b.line(E(0, 0, r)[0], w, c, {}, true); made.set(name, { p: b.pixels(), w: r * 2 + 40, h: r * 2 + 40 }); };
ringOf('r1', 235, 9, '#d1452f'); ringOf('r2', 190, 9, '#2368a2'); ringOf('w1', 118, 26, '#cf3f2c'); ringOf('w2', 206, 7, '#2368a2');
put('peak', -420, 210, 2.2); put('peak', 470, 215, 2); put('peak', 60, 250, 1.7); put('r1', -190, 95); put('r2', 220, 128); put('w2', 40, 95); put('w1', 40, 95); put('true', 40, 95, 2);
put('post-0', -190, 105, 1.9); put('post-1', 220, 138, 1.9); for (const [x, y, w] of [[-330, 20, 3], [390, 10, 1], [-60, 265, 6]]) { put('town-1', x, y, 1.9); put('ware-' + w, x + 62, y + 46, 1.6); }
const live = art.strip('cover', 1300, 210, 150, { first: 1.7, second: 4.75, long: 9, wind: 0.02, seed: 5, bad: false }); put(live, 0, -245, 1, -2); put('line-0', -392, -222, 1.2, -2); put('line-1', 65, -238, 1.2, -2);
put('phone', -455, -130, 2.4, -4); put('bowl', 420, -160, 2, 11); put('needle', 330, -330, 0.1);
writeFileSync(new URL('cover.png', import.meta.url), writePng({ w: W, h: H, data: out }));
