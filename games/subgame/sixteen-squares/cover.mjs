// Sixteen Squares of Me: puts the cover together from the pictures of the game, every dot a clean square.
//   node --experimental-strip-types --no-warnings cover.mjs     writes cover.png, 1200 x 675
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
registerHooks({ resolve: (s, c, next) => s.includes('engine/api') ? { url: 'data:text/javascript,export const paint=()=>null;export const fx=()=>null', shortCircuit: true } : next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { ART, Dots } = await import('./art.ts'), { writePng } = await import('../art-tool/png.mjs');
// 200 x 112 dots of 6 pixels; the last half row is cut.
const d = new Dots(200, 113), put = (name, x, y, cut = 999) => { const a = ART[name], q = new Dots(a.w, a.h); a.draw(q); for (let j = 0; j < a.h; j++) for (let i = 0; i < Math.min(a.w, cut); i++) { const c = q.at(i, j); if (c) d.dot(x + i, y + j, c.slice(0, 7)); } };
put('sky-1', -70, -45); put('far-1', -60, -12); put('water-1', -20, 101); put('top-1', -4, 86); put('top-1', -48, 86); put('top-1', 164, 38);
for (const [x, y] of [[54, 82], [82, 66], [108, 48]]) put('stone', x, y);
put('me-16-stand', 6, 57); put('me-13-up', 62, 34); put('me-9-up', 112, 8); put('gate', 170, -22); put('flag-0', 34, 54); put('p-girl', 184, 18);
const U = 6, W = 1200, H = 675, p = d.pixels(U), out = new Uint8ClampedArray(W * H * 4); out.set(p.data.subarray(0, W * H * 4)); writeFileSync(new URL('cover.png', import.meta.url), writePng({ w: W, h: H, data: out }));
