// Teaches all thirty nights, once by search (is every night possible?) and by ordinary people (how often do they start again?).
// node --experimental-transform-types check-nights.mjs [people]
import { NIGHTS, Search, none, overnight, shout, works, wrongness } from './rules.ts';
let seed = 11; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
let w = none(), slow = 0; const line = [];
NIGHTS.forEach((n, i) => { for (let k = Math.max(1, n.par - 0); k < 6; k++) { const s = new Search(w, n.songs, k, n.lung, n.sounds, rnd); const t = Date.now(); s.go(400000); slow = Math.max(slow, Date.now() - t); if (s.found) { line.push(`${i + 1}:${k}${k > n.par ? '!' : ''}(${s.tries})`); let q = w; for (const x of s.found) q = shout(q, x); if (!works(q, n.songs)) throw 'wrong'; w = overnight(q); return; } } line.push(`${i + 1}:NONE`); });
console.log('by search, shouts needed', line.join(' '), 'longest', slow, 'ms');
const people = +(process.argv[2] ?? 40), tries = Array(30).fill(0), par = Array(30).fill(0), stars = Array(30).fill(0); let late = 0;
for (let p = 0; p < people; p++) { let h = none(); NIGHTS.forEach((n, i) => {
  // Would the number for three stars be fair from this person's own habits?
  const f = new Search(h, n.songs, n.par, n.lung, n.sounds, rnd); if (!f.go(30000)) par[i]++;
  for (let t = 1; t < 400; t++) { let q = h; let k = 0; for (; k < 4; k++) { let best = null, least = 1e9; for (let c = 0; c < 12; c++) { const src = n.songs[Math.floor(rnd() * n.songs.length)], l = 2 + Math.floor(rnd() * (n.lung - 1)), a = Math.floor(rnd() * src.length); const s = src.slice(a, a + l); while (s.length < l) s.push(rnd() < 0.7 ? n.songs[Math.floor(rnd() * n.songs.length)][Math.floor(rnd() * 4)] : Math.floor(rnd() * n.sounds)); const e = wrongness(shout(q, s), n.songs) + rnd() * 0.5; if (e < least) { least = e; best = s; } } q = shout(q, best); if (works(q, n.songs)) break; }
    if (k < 4) { h = overnight(q); tries[i] += t; stars[i] += Math.max(1, 3 - Math.max(0, k + 1 - n.par)); return; } if (t === 60) { h = none(); late++; } } }); }
console.log('rounds an ordinary person needs', tries.map((t, i) => `${i + 1}:${(t / people).toFixed(1)}`).join(' '), 'slept', late);
console.log('three stars out of reach from own habits, %', par.map((t, i) => `${i + 1}:${Math.round((t / people) * 100)}`).join(' '));
console.log('stars on average', stars.map((t) => (t / people).toFixed(1)).join(' '), 'sum', (stars.reduce((a, b) => a + b) / people).toFixed(0));
