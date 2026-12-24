// Which Stamp Went First: puts the cover together from the pictures of the game, every dot a whole number of pixels.
//   node --experimental-strip-types --no-warnings cover.mjs     writes cover.png, 1200 x 675
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
registerHooks({ resolve: (s, c, next) => s.includes('engine/api') ? { url: 'data:text/javascript,export const paint=()=>null;export const fx=()=>null', shortCircuit: true } : next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { ART, Dots, print, PAPER, SHADE } = await import('./art.ts'), { SAMPLES } = await import('./levels.ts'), { picture } = await import('./rules.ts');
const { writePng } = await import('../art-tool/png.mjs');
const W = 1200, H = 675, out = new Uint8ClampedArray(W * H * 4).fill(255);
/** Lays dots on the cover, upper left corner at x, y, each dot u pixels wide. */
function lay(d, x, y, u) { const p = d.pixels(u); for (let j = 0; j < p.height; j++) for (let i = 0; i < p.width; i++) { const X = x + i, Y = y + j; if (X < 0 || Y < 0 || X >= W || Y >= H) continue; const s = (j * p.width + i) * 4, o = (Y * W + X) * 4, a = p.data[s + 3] / 255; if (a) for (let n = 0; n < 3; n++) out[o + n] = out[o + n] * (1 - a) + p.data[s + n] * a; } }
const get = (name) => { const a = ART[name], d = new Dots(a.w, a.h); a.draw(d); return d; };
lay(get('bg-title'), -52, -800, 7); lay(get('bg-title'), -52, -1180, 7);
const cy = 268 * 7 - 1180 - 60;
const s = SAMPLES[15], sheet = new Dots(94, 96); sheet.box(3, 4, 90, 90, '#0f0e22aa'); sheet.box(0, 0, 90, 90, PAPER); sheet.box(0, 89, 90, 1, SHADE); print(sheet, picture(s.hand, s.way), 10, 5, 5);
lay(sheet, 384, 60, 5);
['who-0', 'who-1-glad', 'who-2', 'who-3-glad'].forEach((n, i) => lay(get(n), [30, 196, 836, 1000][i], 706 - 38 * 5 - 40 - (i % 2 ? 40 : 0), 5));
lay(get('knob-1'), 640, 20, 7); void cy;
writeFileSync(new URL('cover.png', import.meta.url), writePng({ w: W, h: H, data: out }));
