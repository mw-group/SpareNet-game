// Proves the 36 plays: the way given works, how many pieces are needed at least, and that dressing without thinking stops working.
// node games/subgame/nine-layers/check-plays.mjs [wide]
import * as R from './rules.ts';
const wide = Number(process.argv[2] ?? 1500); let bad = 0, scenes = 0, sum = 0;
console.log('first pieces', R.FIRST.length, 'chests', R.CHESTS.map((c) => c.length));
R.PLAYS.forEach((p, n) => {
  const worn = p.way.flat(), rack = [...worn, ...p.more], e = R.evening(worn, p.roles, p.hands), says = [];
  if (e.length !== p.roles.length) says.push('the way fails at scene ' + e.length);
  if (worn.length !== p.least) says.push('way has ' + worn.length);
  if (new Set(rack).size !== rack.length) says.push('a piece twice'); if (rack.length > 24) says.push('rack ' + rack.length);
  if (p.way.slice(1).some((s) => s.length > p.hands)) says.push('too many hands');
  const t = Date.now(), best = R.dress(p.roles, p.hands, rack, wide, true, p.least); if (best && best.flat().length < p.least) says.push('possible with ' + best.flat().length + ': ' + JSON.stringify(best));
  // Somebody who takes any piece of the right colour for the role in hand, last role first, and never looks further.
  let ok = 0; const N = 300;
  for (let i = 0; i < N; i++) { const w = []; for (const r of [...p.roles].reverse()) for (let g = 0; g < 12 && !R.is(r, R.shown(w)); g++) { const want = R.ROLES[r], v = R.shown(w), c = rack.filter((x) => !w.includes(x) && R.PIECES[x].at.some((z) => want[z] === R.PIECES[x].color && !(v[z] >= 0 && R.PIECES[v[z]].color === want[z]))); if (!c.length) break; w.push(c[Math.floor(Math.random() * c.length)]); } if (R.evening(w, p.roles, p.hands).length === p.roles.length) ok++; }
  scenes += p.roles.length; sum += rack.length;
  console.log(String(n + 1).padStart(2), 'scenes', p.roles.length, 'hands', p.hands, 'least', p.least, 'rack', rack.length, 'unthinking', Math.round(ok / N * 100) + '%', (Date.now() - t) + 'ms', says.join('; ') || 'ok'); if (says.length) bad++;
});
console.log(scenes, 'scenes, rack', (sum / 36).toFixed(1), bad ? bad + ' FAULTS' : 'all right');
const all = R.PIECES.map((_p, i) => i); let worst = 0; for (let s = 0; s < 40; s++) { const t = Date.now(), p = R.tour(s % 14, all, Math.random); worst = Math.max(worst, Date.now() - t); if (R.evening(p.way.flat(), p.roles, p.hands).length !== p.roles.length) { bad++; console.log('tour wrong'); } } console.log('tour, slowest', worst, 'ms');
R.ROLES.forEach((_r, i) => { if (!R.is(i, R.shown(R.plain(i)))) console.log('plain wrong', i); });
process.exit(bad ? 1 : 0);
