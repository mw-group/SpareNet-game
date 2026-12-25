// Lets stand-ins walk through the park: node check.mjs [lives]. They see what a player sees, a little late, and misjudge a little.
import { BELL, PLACES, PRICE, ROUND, WATCH, Walk, pay, REACH, WALL, CAVE, BEAM } from './coat.ts';
export const rng = (seed) => { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
export const KINDS = { good: { late: 0.1, slow: 0.12, off: 5, wait: 0.95, help: 5 / 6 }, usual: { late: 0.2, slow: 0.45, off: 11, wait: 0.82, help: 5 / 6 }, clumsy: { late: 0.32, slow: 0.8, off: 18, wait: 0.66, help: 5 / 6 } };
export function bot(kind, r, two = false) {
  let pause = 0, was = '', think = 0, h = { go: 0 }, limit = 70, slack = 0, brave = false, round = -1, lean = 0, leanFor = 0, rest = false;
  return (w, dt) => {
    h.up = h.down = false; if (two && (leanFor -= dt) <= 0) { leanFor = 0.3; lean = r() < kind.help ? -Math.sign(w.tilt) : Math.sign(w.tilt); } h.lean = two ? lean : undefined;
    const now = `${w.next}${w.act}${w.down > 0}`; if (now !== was) { was = now; pause = kind.slow * (0.5 + r()); } if ((pause -= dt) > 0) { h.go = 0; return h; }
    if ((think -= dt) > 0) return h; think = kind.late * (0.7 + r() * 0.6); const k = Math.floor(w.t / ROUND); if (k !== round) { round = k; brave = r() > kind.wait; } limit = 76 + (r() - 0.5) * kind.off * 2 - kind.off * 0.5;
    const next = w.place.things.filter((g) => g.x > w.x + 0.05 || (g === w.gate)), g = w.gate, first = (q, d) => next.find((z) => z.k === q && z.x - w.x < d && z.x >= w.x - 0.01), low = w.place.things.find((z) => z.k === 'low' && z.x + WALL > w.x && z.x - w.x < 3.2), beam = w.place.things.find((z) => z.k === 'beam' && z.x + BEAM + 0.3 > w.x && z.x - w.x < 1.2), free = w.watching ? 0 : w.wait, eye = w.place.things.some((z) => z.k === 'guard' && Math.abs(z.x - w.x) < REACH + 0.6);
    let want = 3; if (low) want = w.x > low.x - CAVE - 1.1 && w.x < low.x + CAVE + 0.4 ? 1 : w.x >= low.x + CAVE + 0.4 ? 3 : 3; if (beam && !low) want = 2;
    // Bare ground without anybody who looks: run apart, unless a gate or a guard is near.
    const far = !eye && !low && !beam && (!g || g.x - w.x > 9) && !w.place.things.some((z) => z.k === 'guard' && z.x > w.x && z.x - w.x < REACH + 8);
    if (far && w.n < 3) want = w.n; if (w.act || w.down > 0) { h.go = 0; return h; }
    if (want < w.n) { if (low || !eye || (free > 0.4 + (beam ? (BEAM * 2 + 0.8) / w.speed : 0) + r() * kind.late) || brave) h.down = true; h.go = 0; if (low && !h.down) h.go = w.x < low.x - CAVE - 1 ? 1 : 0; return h; }
    if (want > w.n) { h.up = true; h.go = 0; return h; }
    if (beam && w.n === 2 && eye && w.x < beam.x - BEAM && free < (BEAM * 2 + 0.6) / 3 && !brave) { h.go = 0; h.up = true; if (w.watching) return h; h.up = false; return h; }
    if (g && w.x >= g.x - 0.35) { h.go = 0; return h; }
    let push = 1; const sill = w.place.things.find((z) => z.k === 'sill' && z.x > w.x && z.x - w.x < 0.7), cap = (eye && (w.watching || w.wait < 0.7) ? 46 - kind.off * 0.35 : limit) - (g && g.k === 'ruler' && g.x - w.x < 1.4 ? 30 : 0), top = sill ? cap + (eye ? 30 : 12) - w.sill() : cap;
    if (rest) { if (w.sway < Math.max(3, top - 26)) rest = false; else push = 0; } else if (w.sway > top) { rest = true; push = 0; }
    h.go = push; return h;
  };
}
export const times = (nr, kit, kind, n) => Array.from({ length: n }, (_, i) => { const w = new Walk(nr, kit), b = bot(kind, rng(i * 31 + nr)); Object.defineProperty(w, 'rest', { value: 999 }); while (!w.over && w.t < 400) w.step(1 / 30, b(w, 1 / 30)); return w.over === 'won' ? w.t : 999; }).sort((a, b) => a - b);
export function walk(nr, kit, kind, r, two = false, order = 0) { const w = new Walk(nr, kit, order), b = bot(kind, r, two); while (!w.over && w.t < 400) w.step(1 / 30, b(w, 1 / 30)); return w; }
if (process.argv[1]?.endsWith('check.mjs')) {
  const N = Number(process.argv[2] ?? 20), none = { buttons: 0, soles: 0, hat: 0 }, full = { buttons: 4, soles: 4, hat: 4 }; let bad = 0;
  const rate = (nr, kit, kind, two, order) => { let k = 0, t = 0, fall = 0, seal = 0; for (let i = 0; i < N * 3; i++) { const w = walk(nr, kit, kind, rng(i * 77 + nr), two, order); k += w.over === 'won'; t += w.t; fall += w.falls; seal += w.seal; } return [k / N / 3, t / N / 3, fall / N / 3, seal / N / 3]; };
  if (process.argv[3]) for (let nr = 0; nr < 15; nr++) console.log(nr + 1, PLACES[nr].long, ['usual none', 'usual full', 'good full', 'clumsy full'].map((s) => { const [k, q] = s.split(' '), a = rate(nr, q === 'full' ? full : none, KINDS[k]); return `${s} ${(a[0] * 100).toFixed(0)}% ${a[1].toFixed(0)}s falls ${a[2].toFixed(1)} seal ${(a[3] * 100).toFixed(0)}`; }).join(' | '));
  if (process.argv[3]) { let m = 0; const kit = { ...none }; for (let nr = 0; nr < 15; nr++) { const f = (k) => { const l = times(nr, kit, KINDS[k], 40); return `${k} ${l[8].toFixed(0)} ${l[20].toFixed(0)} ${l[30].toFixed(0)}`; }; console.log(nr + 1, `${kit.buttons}${kit.soles}${kit.hat}`, BELL[nr], f('good'), '|', f('usual'), '|', f('clumsy')); m += pay(nr, true, true); for (;;) { const c = Object.keys(PRICE).filter((u) => (PRICE[u][kit[u]] ?? 1e9) <= m).sort((a, b) => PRICE[a][kit[a]] - PRICE[b][kit[b]])[0]; if (!c) break; m -= PRICE[c][kit[c]]; kit[c]++; } } }
  for (const [name, kind] of Object.entries(KINDS)) { let min = 0, tries = Array(15).fill(0), left = 0; for (let i = 0; i < N; i++) { const r = rng(i * 991 + 7), kit = { ...none }; let money = 0; for (let nr = 0; nr < 15; nr++) { for (let k = 0; k < 40; k++) { tries[nr]++; const q = 0.94 ** k, w = walk(nr, kit, { ...kind, late: kind.late * q, slow: kind.slow * q, off: kind.off * q, wait: 1 - (1 - kind.wait) * q }, r); min += (w.t + 12) / 60; money += pay(nr, !w.falls, w.over === 'won'); for (;;) { const c = Object.keys(PRICE).filter((u) => (PRICE[u][kit[u]] ?? 1e9) <= money).sort((a, b) => PRICE[a][kit[a]] - PRICE[b][kit[b]])[0]; if (!c) break; money -= PRICE[c][kit[c]]; kit[c]++; } if (w.over === 'won') break; if (k === 39) { bad++; console.log('FAULT stuck', name, nr + 1); } } } left += money; } console.log(`${name}: ${(min / N).toFixed(0)} min, tries ${tries.map((t) => (t / N).toFixed(1)).join(' ')}, tickets left ${(left / N).toFixed(0)}`); }
  { const w = new Walk(3, none); w.n = 3; for (let i = 0; i < 300; i++) w.step(1 / 30, { go: 0 }); if (w.falls || w.sway > 1) { bad++; console.log('FAULT falls while standing'); } } { const idle = walk(0, full, { late: 1e9 }, rng(1)); if (idle.over === 'won') bad++; }
  console.log(bad ? `${bad} FAULTS` : 'all right');
}
