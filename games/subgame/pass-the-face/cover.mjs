// Pass the Face On: puts the cover together from the pictures of the game.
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

const { FaceView } = await import('./face.ts');
const stage = { art: { need: (n) => n }, ctx: { world: { spawn: () => ({ visible: true, setImage(n) { this.image = n; } }) } } };
/** A face of the game, laid on the cover part by part. */
function face(x, y, k, f, how) { const v = new FaceView(stage, x, y, k, 0, f, how); for (const a of v.actors) if (a.visible) put(a.image, a.x, a.y, a.scaleX, 0, a.scaleY); }
put('bg-station', 0, -260, 1.25); 
const row = [[1, 3, 3, 1, 2, 1, 1, 3], [1, 4, 4, 3, 3, 2, 2, 3], [2, 4, 4, 4, 4, 4, 4, 0]];
row.forEach((f, i) => { const x = (i - 1) * 385; put(art.sheet(350, 440, i === 1 ? '#fbe9c6' : '#f3dcae'), x, -18, 1, (1 - i) * 3); face(x, -14, 0.9, f, { coat: [4, 0, 5][i] }); });
for (const x of [-192, 192]) put('arrow', x, 20, 1.3); put('umb-0', -520, 235, 0.95, 14); put('umb-6', 530, 235, 0.95, -12); put('ring', 385, 20, 0.95); put('stamp-4', -90, -255, 0.9); put('stamp-0', 300, -255, 0.9);
writeFileSync(new URL('cover.png', import.meta.url), writePng({ w: W, h: H, data: out }));
