// node --experimental-transform-types check-homes.mjs [runs]: three kinds of players move through all twelve shells.
import { SHELLS, THINGS, thing, arrange, total, enough, taken, freeWait, wash, heir } from './rules.ts';
const runs = Number(process.argv[2] ?? 8); let seed = 1; const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return (seed >>> 8) / 0x7fffff; };
for (const [name, tries, blunder] of [['good', 14, 0], ['usual', 5, 0.15], ['new', 2, 0.55]]) {
  const rounds = new Array(12).fill(0), most = new Array(12).fill(0), power = new Array(12).fill(0); let lost = 0, stuck = 0;
  for (let r = 0; r < runs; r++) {
    let ids = []; const heirs = [];
    for (let h = 0; h < 12; h++) {
      const s = SHELLS[h], k = s.need[0]; let all = arrange(s, ids, k, tries, rnd), n = 0, waited = 0;
      for (; n < 40; n++) {
        if (n >= 2) { if (enough(s, all)) break; if (!freeWait(all, waited)) { const t = taken(s, all, k); if (t) { all = all.filter((p) => p.id !== t); ids = ids.filter((q) => q !== t); lost++; } } waited++; }
        const three = wash(h, n, ids, rnd, h >= 7 && heirs.length ? heirs[Math.floor(rnd() * heirs.length)] : null).filter(Boolean); if (!three.length) continue;
        const value = (id) => thing(id).pts[k] + 0.3 * (thing(id).pts[SHELLS[Math.min(11, h + 1)].need[0]]) - 0.15 * thing(id).cells.length;
        const pick = rnd() < blunder ? three[Math.floor(rnd() * three.length)] : three.sort((a, b) => value(b) - value(a))[0];
        const next = arrange(s, [...ids, pick], k, tries, rnd); if (next.length >= all.length || total(s, next, k) > total(s, all, k)) all = next; ids = all.filter((p) => p.id !== 'bed').map((p) => p.id);
      }
      if (n >= 40) stuck++; rounds[h] += n / runs; most[h] = Math.max(most[h], n); power[h] += total(s, all, k) / runs;
      if (h < 11) { const nk = SHELLS[h + 1].need[0], go = arrange(SHELLS[h + 1], ids, nk, tries, rnd).filter((p) => p.id !== 'bed').map((p) => p.id); const left = ids.filter((q) => !go.includes(q)); const e = heir(left); if (e < 4) heirs.push(e); ids = go; }
    }
  }
  console.log(name, 'tides', rounds.reduce((a, b) => a + b, 0).toFixed(1), 'lost', (lost / runs).toFixed(1), 'stuck', stuck, '\n  ', rounds.map((v, i) => `${SHELLS[i].id} ${v.toFixed(1)}/${most[i]} ${power[i].toFixed(0)}≥${SHELLS[i].need[1]}`).join('  '));
}
if (new Set(THINGS.map((q) => q.id)).size !== 30) throw new Error('things');
