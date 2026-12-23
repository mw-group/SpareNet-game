// Runs the ground without an engine: node check-ground.mjs [picture folder]. Proves that everything comes to rest, that water stands level and
// that nothing is lost, and measures what a step costs.
import { registerHooks } from 'node:module'; import { existsSync, writeFileSync } from 'node:fs'; import { fileURLToPath } from 'node:url';
registerHooks({ resolve: (s, c, n) => { if (s.startsWith('.') && !/\.\w+$/.test(s) && existsSync(fileURLToPath(new URL(s + '.ts', c.parentURL)))) s += '.ts'; return n(s, c); } });
const G = await import('./ground.ts'), { paint, PW, PH } = await import('./paint.ts'), { writePng } = await import('../art-tool/png.mjs');
const { Ground, W, H, EARTH, SAND, STONE, WATER, SNOW, AIR } = G, dir = process.argv[2];
const count = (g, m) => g.mat.reduce((n, v) => n + (v === m), 0), rest = (g, most = 4000) => { let n = 0; while (g.busy && n < most) { g.step(); n++; } return n; };
const shot = (g, name) => { if (!dir) return; const p = new Uint8Array(PW * PH * 4); g.dirty.fill(1); paint(g, p); for (let i = 0; i < p.length; i += 4) { const a = p[i + 3] / 255; p[i] = p[i] * a + 206 * (1 - a); p[i + 1] = p[i + 1] * a + 226 * (1 - a); p[i + 2] = p[i + 2] * a + 226 * (1 - a); p[i + 3] = 255; } writeFileSync(`${dir}/${name}.png`, writePng({ w: PW, h: PH, data: Buffer.from(p) })); };
const say = (ok, text) => { console.log(ok ? 'ok   ' : 'FAULT', text); if (!ok) process.exitCode = 1; };

const g = new Ground();
for (let k = 0; k < 420; k++) { g.pour(70 + 24 * Math.sin(k / 40), 20, 6, EARTH, 0.35); g.pour(222, 16, 5, SAND, 0.4); if (k % 3 === 0) g.pour(178, 10, 4, STONE, 0.3); g.step(); g.step(); }
const before = [EARTH, SAND, STONE].map((m) => count(g, m)); let n = rest(g);
say(!g.busy, `earth, sand and pebbles lie still after ${n} more steps`);
say([EARTH, SAND, STONE].every((m, i) => count(g, m) === before[i]), 'no grain was lost');
shot(g, '1-heaps');
for (let k = 0; k < 500; k++) { g.pour(140, 12, 4, WATER, 0.6); g.step(); g.step(); if (k === 250) shot(g, '2-pouring'); }
const water = count(g, WATER); n = rest(g);
say(!g.busy, `the water lies still after ${n} more steps`); say(count(g, WATER) === water, `no water was lost (${water} cells)`);
shot(g, '3-lake');
// A dam with a gap at the floor: both sides end equally high.
const u = new Ground(); for (let y = 30; y < H - 3; y++) for (let x = 138; x < 142; x++) u.set(x, y, G.SOLID);
for (let k = 0; k < 700; k++) { u.pour(60, 10, 5, WATER, 0.6); u.step(); u.step(); } n = rest(u);
const high = (x) => { let y = 0; while (y < H && u.mat[y * W + x] !== WATER) y++; return H - y; };
say(!u.busy && Math.abs(high(20) - high(260)) <= 1, `on both sides of a dam: ${high(20)} and ${high(260)} cells`);
// A day of growing.
for (let k = 0; k < 2400; k++) { g.soak(1); if (g.busy) g.step(); } rest(g);
say(g.grass.some((v) => v > 5), 'grass has come up'); shot(g, '4-grass');
for (let k = 0; k < 300; k++) { for (let i = 0; i < 6; i++) g.set((g.rnd() * W) | 0, 0, SNOW); g.step(); g.step(); g.step(); } rest(g); shot(g, '5-snow');
const text = g.pack(), back = new Ground(); back.unpack(text);
say(back.mat.every((v, i) => v === g.mat[i]) && back.pack() === text, `kept and opened again: ${(text.length / 1024).toFixed(1)} kB`);
const big = new Ground(); let worst = 0, sum = 0, out = new Uint8Array(PW * PH * 4);
for (let k = 0; k < 900; k++) { big.pour(60 + (k % 160), 10, 9, k % 3 ? WATER : SAND, 0.5); const t = performance.now(); big.step(); big.step(); paint(big, out); const ms = performance.now() - t; if (k > 60) { sum += ms; worst = Math.max(worst, ms); } }
console.log(`     two steps and painting while pouring hard: ${(sum / 840).toFixed(2)} ms on average, ${worst.toFixed(2)} at worst`);
