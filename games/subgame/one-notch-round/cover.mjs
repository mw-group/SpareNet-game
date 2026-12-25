// One Notch Round: puts the cover together from the pictures of the game.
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

// The ring fills the middle, thieves come from all sides, everything tilted as if the ring had just been turned.
put('night-0', 0, -100, 1.7); put('ring', 40, -20, 1.95, 12);
['bow', 'fan', 'magnet', 'can', 'whistle', 'hammer', 'bow', 'can'].forEach((t, i) => { const a = (90 - i * 45 + 12) * Math.PI / 180; put('t-' + t, 40 + Math.cos(a) * 218, -20 + Math.sin(a) * 218, 1.62, 12 - i * 45); });
put('plate', 40, -20, 1.9); for (let i = 0; i < 10; i++) { const a = Math.PI / 2 - i * Math.PI / 5; if (i !== 2) put('cake', 40 + Math.cos(a) * 82, -20 + Math.sin(a) * 82, 1.75); } put('cake', 40, -20, 2.6);
put('m-boss-0', -440, -130, 2.1, 6); put('m-runner-0', -390, 185, 1.9, -8); put('m-jumper-1', 480, 150, 1.95, 8); put('m-shell-0', 470, -190, 1.9, -5); put('m-swarm-0', -170, 265, 1.8, -10); put('m-swarm-1', -245, 215, 1.8, 6); put('s-hammer', -205, -170, 1.1); put('s-bow', 130, 262, 1.9, 0);
writeFileSync(new URL('cover.png', import.meta.url), writePng({ w: W, h: H, data: out }));
