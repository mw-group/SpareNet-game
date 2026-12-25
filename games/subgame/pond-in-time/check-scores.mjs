// Finds for each of the twenty ripple scores a seating that sings it, and how often it falls into step.
// node --experimental-transform-types check-scores.mjs
import { CELLS, PULL, Pond, SCORES, alike } from './rules.ts';
let seed = 11; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647), pick = (l) => l[Math.floor(rnd() * l.length)];
const T0 = new Pond(rnd), H = CELLS.map((_, a) => CELLS.map((_, b) => T0.hears(a, b)));
/** One group grown leaf by leaf, each leaf in a part that fits all its neighbours. */
function grow(parts, sizes, ban) {
  const left = [...sizes], part = new Map(), first = pick([...CELLS.keys()].filter((c) => !ban.has(c))); part.set(first, 0); left[0]--;
  while (left.some((n) => n > 0)) { const c = []; for (let v = 0; v < CELLS.length; v++) { if (part.has(v) || ban.has(v)) continue; for (let g = 0; g < parts; g++) { if (left[g] <= 0) continue; let near = false, ok = true; for (const [u, h] of part) { const x = H[u][v]; if (!x) continue; near = true; if (x === 1 ? h === g : h !== g) ok = false; } if (near && ok) c.push([v, g]); } } if (!c.length) return null; const [v, g] = pick(c); part.set(v, g); left[g]--; }
  return part;
}
SCORES.forEach((S, n) => {
  let best = 0, seats = null; const end = Date.now() + 2300;
  while (Date.now() < end && best < 0.8) {
    const all = [], ban = new Set(); let ok = true; for (let q = 0; q < S.parts.length && ok; q++) { const g = grow(S.parts[q], [...S.sizes[q]].sort(() => rnd() - 0.5), ban); if (!g) { ok = false; break; } for (const c of g.keys()) { all.push(c); ban.add(c); CELLS.forEach((_, v) => { if (H[c][v]) ban.add(v); }); } } if (!ok) continue;
    let won = 0; for (let k = 0; k < 10; k++) { const P = new Pond(rnd); P.pull = PULL[2]; all.forEach((c, i) => P.add(i, c, 1.2 + (rnd() - 0.5) * 0.02)); let held = 0; for (let t = 0; t < 40 && held < 5; t += 1 / 20) { P.step(1 / 20); held = alike(P.groups().map((l) => P.heard(l)), S.sizes) ? held + 1 / 20 : 0; } if (held >= 5) won++; if (k === 2 && !won) break; } if (won / 10 > best) { best = won / 10; seats = all; }
  }
  console.log(n + 1, JSON.stringify(S.sizes), best ? `${best * 100}% alone` : 'NOTHING FOUND', JSON.stringify((seats ?? []).map((c) => CELLS[c])));
});
