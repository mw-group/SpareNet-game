// Excuse Me, My Floor: puts the cover together from the pictures of the game.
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

for (let i = 0; i < W * H * 4; i += 4) { out[i] = 57; out[i + 1] = 67; out[i + 2] = 79; }
// The hall on the left, the lift with its open door, everybody on the way, and the one in orange at the very back.
const K = 0.86, S = 266 * K, X = 70, Y = -6; put('hall', -640, 0, 1); put('hall', -640 + 340, 0, 1);
put(art.cabin(1.6 * 266, 1.3 * 266, 0.55 * 266), X, Y, K); put('light', X - 1.6 * S - 12, Y, K, 0, 0.9);
for (const v of [-1, 1]) put('leaf', X - 1.6 * S - 12, Y + v * 0.55 * S * 1.45, K);
const at = (n, x, y, a = 180, k = K) => put(n, X + x * S, Y + y * S, k, a);
at('office-0', -2.05, 0.12, 178); at('child-1', -1.55, -0.12, 190); at('office-3', -1.15, 0.2, 200); at('strong-0', -0.95, -0.55, 150); at('cart-0', 0.05, 0.82, 0); at('lady-0', -0.95, 0.86, 230); at('vase-0', -0.42, -0.05, 180); at('twin-0', -0.3, -0.6, 160); at('twin-1', 0.12, -0.85, 160); at('sleepy-0', 0.4, -0.32, 90); at('choir-0', 0.28, 0.2, 180); at('choir-1', 0.95, 0.78, 180); at('water-0', 0.95, -0.88, 170); at('zzz', 0.62, -0.02, 0, 0.8);
at('me-0', 1.02, 0.02, 180, K * 1.12); put('badge', X + 1.02 * S, Y + 0.02 * S + 104, 1.1); put('call', X + 1.02 * S - 128, Y + 92, 0.62);
writeFileSync(new URL('cover.png', import.meta.url), writePng({ w: W, h: H, data: out }));
