// node check.mjs : weaves the twenty samples and compares them with the written ones, solves them by trying, looks at the charts.
import { register } from 'node:module';
register('data:text/javascript,export async function resolve(s,c,n){return s.startsWith(".")&&!/\\.\\w+$/.test(s)?n(s+".ts",c):n(s,c)}', import.meta.url);
const { SAMPLES, CHARTS } = await import('./samples.ts'), C = await import('./cloth.ts'), fs = await import('node:fs');
const text = fs.readFileSync(new URL('../prompts-100/samples-0617.md', import.meta.url), 'utf8'), drawn = [...text.matchAll(/```\n((?:[■□]{8}\n){8})```/g)].map((m) => m[1].trim().split('\n'));
let bad = 0; SAMPLES.forEach((s, i) => { const f = C.face(C.draftOf(s)).map((r) => r.map((v) => (v ? '□' : '■')).join('')), q = C.floats(C.draftOf(s)); if (f.join() !== drawn[i].join()) { bad++; console.log('sample', i + 1, 'differs'); } if (Math.max(q.across, q.along) > 4) { bad++; console.log('sample', i + 1, 'floats', q.across, q.along); } });
CHARTS.forEach((s, i) => { if (!C.obeys(i, C.draftOf(s))) { bad++; console.log('chart', i + 1, 'answer refused'); } if (C.obeys(i, C.startOf(s, true))) { bad++; console.log('chart', i + 1, 'is solved before one begins'); } });
console.log(SAMPLES.length, 'samples', CHARTS.length, 'charts', bad, 'faults');
// Somebody who changes one square at a time and keeps what looks better; `eyes` is how many changes are compared each time.
let seed = 5; const rnd = () => ((seed = (Math.imul(seed, 1103515245) + 12345) >>> 0) >>> 8) / 16777216;
function solve(s, eyes) { const goal = C.face(C.draftOf(s)), d = C.startOf(s); let n = 0, now = C.match(C.face(d), goal).wrong, stuck = 0; while (now && n < 3000) { let best = null; for (let k = 0; k < eyes; k++) { const row = s.open[Math.floor(rnd() * s.open.length)], i = Math.floor(rnd() * 8), v = (d[row][i] + 1 + Math.floor(rnd() * (C.HOW_MANY[row] - 1))) % C.HOW_MANY[row], old = d[row][i]; d[row][i] = v; const w = C.match(C.face(d), goal).wrong; d[row][i] = old; if (!best || w < best.w) best = { row, i, v, w }; } if (best.w < now || rnd() < 0.12 + stuck * 0.02) { d[best.row][best.i] = best.v; now = best.w; stuck = 0; } else stuck++; n++; } return n; }
// Whoever only follows what Master Mei says must arrive as well.
function told(s) { const goal = C.face(C.draftOf(s)), d = C.startOf(s); let n = 0; while (C.match(C.face(d), goal).wrong && n < 400) { const l = C.truths(s, d), q = l.find((x) => 'is' in x || 'dark' in x); if (!q) return -1; d[q.row][q.i] = 'is' in q ? q.is : q.dark ? 0 : 1; n++; } return n; }
if (process.argv[2] !== 'quick') for (const [i, s] of SAMPLES.entries()) { const m = (e) => { const l = Array.from({ length: 9 }, () => solve(s, e)).sort((a, b) => a - b); return l[4]; }; console.log(String(i + 1).padStart(2), 'good', m(30), 'plain', m(10), 'new', m(3), 'by hints', told(s)); }
const days = new Set(); for (let d = 0; d < 400; d++) days.add(JSON.stringify(C.dailySample(d))); console.log('400 days,', days.size, 'different');
