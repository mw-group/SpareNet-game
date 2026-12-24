// Walks the known way of all 24 tables, tries the codes, and measures how often careless pouring comes out right.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, next) => next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { TABLES, tableOf, tip, WARES } = await import('./tables.ts'), R = await import('./rules.ts');
let faults = 0;
TABLES.forEach((r, i) => {
  let t = tableOf(i), ok = true;
  for (let k = 0; k < r.way.length; k += 2) { const a = +r.way[k], b = +r.way[k + 1]; if (!R.canPour(t, a, b)) { ok = false; console.log('cannot pour', i + 1, a, b); break; } t = R.pour(t, a, b); }
  const s = ok && R.ready(t) ? R.serve(t) : null;
  if (!s || s.off.some((v) => v)) { faults++; console.log('table', i + 1, 'fails', t.cups.map((c) => c && R.say(c.brew.t)).join(' ')); }
  if (r.guests.length !== r.wants.length) { faults++; console.log('guests', i + 1); }
  let hit = 0; const N = 20000;
  for (let n = 0; n < N; n++) { let u = tableOf(i); const steps = r.way.length / 2; for (let k = 0; k < steps; k++) { const m = []; for (let a = 0; a < u.cups.length; a++) for (let b = 0; b < u.cups.length; b++) if (R.canPour(u, a, b)) m.push([a, b]); if (!m.length) break; u = R.pour(u, ...m[Math.random() * m.length | 0]); } if (R.ready(u) && !R.serve(u).off.some((v) => v)) hit++; }
  console.log(String(i + 1).padStart(2), r.way.length / 2, 'pours, by chance', (hit / N * 100).toFixed(2) + '%');
});
for (let n = 0; n < 3000; n++) {
  const pick = (k) => Math.random() * k | 0, two = pick(2), cups = Array.from({ length: 6 }, () => pick(3) ? { thick: !pick(4), brew: { t: 0, from: pick(13) * 8 } } : null); cups[0] ??= { thick: false, brew: { t: 0, from: 8 } }; cups[1] ??= { thick: true, brew: { t: 0, from: 96 } };
  for (const c of cups) if (c) c.brew.t = c.brew.from * R.ONE;
  const t = { cols: 3, rows: 2, cups, tiles: cups.map(() => pick(3) - 1), wants: two ? [pick(101), pick(101)] : [pick(101)], spare: !!pick(2) }, c = R.toCode(t);
  if (c.length !== 12 || JSON.stringify(R.fromCode(c)) !== JSON.stringify(t)) { faults++; if (faults < 5) console.log('code', c); }
}
console.log('tips in all', TABLES.reduce((n, _r, i) => n + tip(i, 5), 0), 'wares', WARES.reduce((n, w) => n + w[1], 0), faults ? faults + ' faults' : 'all right');
process.exit(faults ? 1 : 0);
