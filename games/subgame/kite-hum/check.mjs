// node --experimental-transform-types check.mjs : flies all songs with hands of different skill.
import { SONGS, phrases, Flight, Judge, KITES, unitsOf, heightAt, starsOf, toCode, fromCode, flyable } from './rules.ts';
let seed = 5; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
/** late: seconds behind; miss: chance that a note is remembered one step wrong; shake: unsteady hand */
function fly(i, kite, o) {
  const s = SONGS[i]; let closed = 0, power = 100, low = 1; const list = phrases(i), shares = [];
  for (const p of list) {
    const f = new Flight(KITES[kite], s.season === 1), n = p.options[0], T = unitsOf(n) / s.speed, j = new Judge(p.options, s.speed), off = n.map(() => (rnd() < o.miss ? (rnd() < 0.5 ? 1 : -1) * (rnd() < 0.3 ? 2 : 1) : 0)); f.power = Math.max(power, Math.min(80, power + 40 * T)); f.h = n[0].from;
    const wob = rnd() * 9;
    for (let t = 0; t < T; t += 1 / 60) {
      const u = Math.max(0, t - o.late) * s.speed; let k = 0, at = 0; for (; k < n.length - 1 && u >= at + n[k].units; k++) at += n[k].units;
      const aim = o.flat ?? heightAt(n, u) + off[k] + o.shake * Math.sin(t * 5 + wob), rest = o.rest && f.power < 34 && f.h < 6.5 ? 1 : 0; if (rest) f.resting = true; if (f.power > 55) f.resting = false;
      const hold = !f.resting; f.step(1 / 60, hold, o.random ? 1 + 7 * Math.abs(Math.sin(t * 2.1 + wob)) : aim); j.add(t, 1 / 60, f.h, hold);
    }
    power = f.power; low = Math.min(low, j.share); shares.push(j.share); if (j.closed) closed++;
  }
  return { stars: starsOf(closed, list.length), closed: closed / list.length, low };
}
const people = { exact: { late: 0.05, miss: 0, shake: 0, rest: true }, good: { late: 0.1, miss: 0.06, shake: 0.15, rest: true }, usual: { late: 0.14, miss: 0.14, shake: 0.22, rest: true }, new: { late: 0.18, miss: 0.24, shake: 0.3, rest: true }, wave: { random: true, late: 0, miss: 0, shake: 0 } };
let bad = 0;
for (const [who, o] of Object.entries(people)) console.log(who.padEnd(6), SONGS.map((s, i) => { let c = 0; const N = who === 'exact' ? 1 : 40; for (let k = 0; k < N; k++) c += fly(i, 0, o).closed; c /= N; if (who === 'exact' && c < 1) bad++; if (who === 'wave' && c >= 0.5) bad++; return c.toFixed(2); }).join(' '));
for (let k = 0; k < 8; k++) { const r = SONGS.map((_, i) => fly(i, k, people.exact)); console.log(KITES[k].id.padEnd(10), r.map((v) => v.low.toFixed(2)).join(' ')); // The slow carp cannot leap like a frog: no kite suits every song, that is intended.
  if (r.some((v, i) => v.stars < 1 && !(KITES[k].id === 'carp' && SONGS[i].id === 'frogs'))) { bad++; console.log('  too hard with this kite'); } }
for (let h = 1; h < 9; h++) { const r = SONGS.map((_, i) => fly(i, 0, { ...people.exact, flat: h })).map((v, i) => [i, v.stars]).filter((v) => v[1]); if (r.length) { bad++; console.log('standing still at', h, 'gives stars', r.join(' ')); } }
const own = { season: 2, kite: 5, speed: 4, name: 137, lines: [[1, 2, 3, 3, 5, 5], [8, 7, 6, 6, 5, 1], [2, 2, 2, 3, 4, 8], [1, 8, 1, 8, 1, 1]] }, back = fromCode(toCode(own)); if (JSON.stringify(back) !== JSON.stringify(own) || !flyable(own) || fromCode('ABCDEFGHJ')) { bad++; console.log('code broken', toCode(own), back); }
console.log(bad ? bad + ' things wrong' : 'all well', 'stars needed', SONGS.map((s) => s.need).join(' '));
