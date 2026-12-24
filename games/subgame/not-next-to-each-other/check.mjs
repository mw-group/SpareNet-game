// node --no-warnings --experimental-transform-types check.mjs [mixes]   walks every written evening; `mixes` looks for fair new orders of the guests
import { evening, fits, dice, GATES, hall, kin, MIXES, mixed, place, REPAIRS, seated, SHOWS, talk, wished } from './rules.ts';
let bad = 0; const say = (ok, t) => { if (!ok) { bad++; console.log('FAULT', t); } };
for (const s of SHOWS) {
  const a = hall(s), bench = new Map(), queue = s.guests.slice(); let peak = 0;
  for (const w of s.way.split(' ')) { const [k, to] = w.split('='), n = +k; let g = bench.get(n); if (g) bench.delete(n); else { while (queue.length && queue[0].n !== n) queue.shift(); g = queue.shift(); } say(g, `show ${s.id}: guest ${n}`); if (to === 'b') { bench.set(n, g); peak = Math.max(peak, bench.size); continue; } const [r, c] = to.split('-').map((q) => q - 1); say(fits(s, a, g, { r, c }), `show ${s.id}: ${w} does not fit`); say(!talk(s, a, g, { r, c }).length, `show ${s.id}: ${w} talks`); place(a, g, { r, c }); say(kin(s, a, { r, c }).length < 3, 'kin'); }
  say(peak <= s.bench, `show ${s.id}: bench ${peak}`); say(seated(a) === s.most && s.most >= s.full && s.full > s.need, `show ${s.id}: seats ${seated(a)} of ${s.most}`); say(s.guests.reduce((n, g) => n + (g.m === '2' ? 2 : 1), 0) > s.need, 'enough guests');
}
say(SHOWS.reduce((a, s) => a + s.need, 0) === 793, 'tickets ' + SHOWS.reduce((a, s) => a + s.need, 0)); say(GATES.length === 12 && REPAIRS.length === 5, 'tables');
const t0 = Date.now(); console.log('own usher, share of evenings that are enough:', SHOWS.map((s) => { const r = dice(s.id); let ok = 0; for (let i = 0; i < 30; i++) if (evening(s, s.guests, r) >= s.need) ok++; return (ok / 30).toFixed(1); }).join(' '), Date.now() - t0, 'ms');
if (process.argv[2] === 'mixes') { const out = SHOWS.map((s) => { const found = []; for (let seed = 1; seed < 60 && found.length < 5; seed++) { const g = mixed(s.guests, seed * 31 + s.id), r = dice(seed); let ok = 0; for (let i = 0; i < 40; i++) if (evening(s, g, r) >= s.need) ok++; if (ok < 12) continue; for (let i = 0; i < 160; i++) if (evening(s, g, r) >= s.need) ok++; if (ok >= 60) found.push(seed * 31 + s.id); } return found; }); console.log('MIXES', JSON.stringify(out)); }
else SHOWS.forEach((s, i) => say(MIXES[i]?.length >= 3, `show ${s.id}: mixes`));
const o = wished({ rows: 5, cols: 6, aisle: true, two: false, pairs: 3, hats: 2, kids: 2, seed: 4 }); say(o.guests.length > 20, 'own show');
console.log(bad ? `${bad} faults` : 'all well'); process.exit(bad ? 1 : 0);
