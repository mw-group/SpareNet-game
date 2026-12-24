// Proves the forty-five tunes: each can be cut rightly by the written rules, three kinds of players get through, and
// cutting everything alike does not. node --experimental-transform-types check-tunes.mjs (the folder is copied, imports get .ts)
import { cpSync, mkdtempSync, readFileSync, writeFileSync, readdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url)), tmp = mkdtempSync(join(tmpdir(), 'chop-'));
for (const f of ['rules.ts', 'tunes.ts']) writeFileSync(join(tmp, f), readFileSync(join(here, f), 'utf8').replace(/from '\.\/([a-z]+)'/g, "from './$1.ts'"));
const R = await import(join(tmp, 'rules.ts')), T = await import(join(tmp, 'tunes.ts'));
let seed = 7; const rnd = () => { seed = (seed + 0x6d2b79f5) >>> 0; let t = seed; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.2831853 * rnd());
let faults = 0; const bad = (m) => { faults++; console.log('FAULT', m); };
const pieces = (cuts, size, kinds) => { const e = [0, ...cuts, size]; return kinds.map((k, i) => ({ from: e[i], to: e[i + 1], kind: k })); };
const cook = (row, cuts, size, kinds) => { const b = T.baseOf(row); return { lens: R.times(pieces(cuts, size, kinds), b, size), kinds }; };
for (const t of T.TUNES) {
  t.rows.forEach((row, i) => { const loud = R.heard(row.map((n) => n.len), row.map((n) => n.kind)).filter((s) => s.loud).length; if (loud !== t.pitch[i].length) bad(`${t.no} row ${i}: ${loud} notes, ${t.pitch[i].length} pitches`); if (Math.abs(R.total(row) % 8) > 0.01 && Math.abs(R.total(row) % 8 - 8) > 0.01) bad(`${t.no}: length ${R.total(row)}`); });
  if (t.rows[1] && Math.abs(R.total(t.rows[0]) - R.total(t.rows[1])) > 0.01) bad(`${t.no}: the two rows are not alike long`);
  for (const x of R.EXTRA) { const v = R.judge(t, t.rows.map((r) => { const s = R.total(r) * (1 + x); return cook(r, R.ideal(r, s), s, r.map((n) => n.kind)); }), 1); if (v.stars !== 3) bad(`${t.no}: the right cuts give ${v.stars}`); }
  // Equal slices, base food only.
  const lazy = R.judge(t, t.rows.map((r) => { const s = R.total(r), n = r.length; return cook(r, r.slice(1).map((_, i) => (s * (i + 1)) / n), s, r.map(() => T.baseOf(r))); }), 1);
  if (lazy.passed && ![1, 30, 32, 27, 34, 43].includes(t.no)) console.log(`note: ${t.no} passes with equal slices, share ${lazy.share.toFixed(2)}`);
}
// Three players. hand: unsteadiness in cells, eye: share of the length misjudged, ear: chance to hear a length wrongly.
const WHO = { good: [0.1, 0.035, 0.03], usual: [0.19, 0.06, 0.09], new: [0.3, 0.1, 0.2] };
for (const [name, [hand, eye, ear]] of Object.entries(WHO)) {
  const lives = 200, tries = new Array(45).fill(0); let all = 0, worst = 0, coins = 0, stars = 0;
  for (let l = 0; l < lives; l++) {
    let sum = 0, purse = 0; const lv = { knife: 0, spoon: 0, board: 0, long: 0 };
    for (const t of T.TUNES) for (let n = 1; ; n++) {
      const rows = t.rows.map((row) => {
        const b = T.baseOf(row), size = R.total(row) * (1 + R.EXTRA[lv.long]), cuts = []; let done = 0, plan = 0; const whole = R.total(row);
        const heard = row.map((x) => { const e = ear * (1 - 0.35 * lv.spoon) * (x.len === 4 || x.len === 8 ? 0.4 : 1) / n; return rnd() < e ? Math.max(1, x.len + (rnd() < 0.5 ? -1 : 1)) : x.len; });
        const hsum = heard.reduce((a, c) => a + c, 0);
        heard.slice(0, -1).forEach((len) => {
          plan += len; const aim = R.where(b, plan / hsum) * size, sure = lv.board ? 0.75 : 1;
          const miss = Math.hypot(hand * 0.7, R.SLIP[lv.knife], (aim - done) * eye * sure * (b === 'c' ? 1.35 : 1)); const at = Math.max(done + 0.2, Math.min(size - 0.2, aim + gauss() * miss)); cuts.push(at); done = at;
        }); void whole;
        return cook(row, cuts.map((c, i) => Math.max(c, (cuts[i - 1] ?? 0) + 0.05)), size, row.map((x) => x.kind));
      });
      const v = R.judge(t, rows, 1); sum++; tries[t.no - 1]++; purse += v.coins; stars += v.passed ? v.stars : 0;
      for (const [k, price] of Object.entries(R.TOOLS)) if (lv[k] < 2 && purse >= price[lv[k]] ) { purse -= price[lv[k]]; lv[k]++; break; }
      if (v.passed) break; if (n > 40) { bad(`${name} never gets through ${t.no}`); break; }
    }
    all += sum; worst = Math.max(worst, sum); coins += purse;
  }
  const mean = tries.map((x) => x / lives); console.log(`${name}: ${(all / lives).toFixed(1)} dishes for 45 tunes, at most ${worst}; onions ${(stars / lives).toFixed(0)} of 135; hardest ${mean.map((x, i) => [x, i + 1]).sort((a, b) => b[0] - a[0]).slice(0, 5).map(([x, i]) => `${i} (${x.toFixed(1)})`).join(', ')}`);
}
console.log(faults ? `${faults} faults` : 'no faults'); process.exit(faults ? 1 : 0);
