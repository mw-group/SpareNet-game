// node --experimental-transform-types check.mjs [matches] : three linesmen call every match, with and without tapes; then whole careers.
import { MATCHES, plan, make, wish, seems, lineAt, target, place, passer, rounds, lineMan, GOAL, SPEED } from './flag.ts';
const N = Number(process.argv[2] ?? 200), r = rounds(77), bell = () => (r() + r() + r() + r() - 2) * 1.73;
/** off: metres beside the line; late: seconds the picture is read too early or late; lost: looks at the wrong forward. */
export const EYES = { weak: { off: 2.4, late: 0.15, lost: 0.14 }, usual: { off: 1.3, late: 0.085, lost: 0.06 }, good: { off: 0.65, late: 0.045, lost: 0.02 } };
export function call(w, p, e, seen) {
  const a = make(wish(w, p, seen), r), s = seen.includes(p.kind), sky = w.sky === 'night' ? 1.2 : w.sky === 'dusk' ? 1.4 : 1; if (a.thrown) return [r() > 0.04, a];
  const off = e.off * bell() * (s ? 0.7 : 1) * (p.kind === 'dummy' ? 1.15 : 1), late = e.late * bell() * (s ? 0.75 : 1) * sky, me = lineAt(a, a.kick) + off;
  if ((p.kind === 'two' || p.kind === 'dummy') && r() < e.lost * (s ? 0.4 : 1)) return [r() < 0.5, a];
  return [(seems(a, me, a.kick + late) > 0) === a.offside, a];
}
export function match(w, e, seen = []) { let ok = 0; for (const p of plan(w, r)) ok += call(w, p, e, seen)[0]; return ok; }
if (process.argv[1].endsWith('check.mjs')) {
  let bad = 0; const pc = (x) => String(Math.round(x * 100)).padStart(3), top = (w, k) => [...w.kinds].sort((a, b) => b[1] - a[1]).slice(0, k).map((x) => x[0]);
  // The attacks themselves: truth as wished, on the pitch, the line can be followed, the passer is in the picture.
  let far = 0, wide = 0, all = 0, share = 0; for (const w of MATCHES) for (let i = 0; i < 40; i++) for (const p of plan(w, r)) { const a = make(wish(w, p, []), r), l = lineAt(a, a.kick), x = place(target(a), a.kick), y = place(passer(a), a.kick); all++; if (p.offside) share++; const real = !a.thrown && x > l; if (real !== a.offside || Math.abs(Math.abs(x - l) - Math.abs(a.gap)) > 0.02) { bad++; if (bad < 6) console.log('WRONG truth', w.n + 1, p, a.gap, x - l); } for (const o of a.men) for (let t = 0; t < a.kick; t += 0.2) if (place(o, t) > GOAL || place(o, t) < -40) { bad++; if (bad < 6) console.log('off the pitch', w.n + 1, p.kind, o.role, place(o, t)); } let v = 0; for (let t = 0.2; t < a.kick - 0.6; t += 0.1) v = Math.max(v, Math.abs(lineAt(a, t + 0.1) - lineAt(a, t)) / 0.1); if (v > SPEED) far++; if ((Math.abs(y - l) * 600) / passer(a).z > 575) wide++; if (!lineMan(a, a.kick) && !p.half) bad++; }
  console.log(`${all} attacks, offside ${pc(share / all)}%, line faster than the legs in ${far}, passer outside a phone's picture in ${wide}`);
  for (const w of MATCHES) { const go = (k) => Object.values(EYES).map((e) => { let c = 0; for (let i = 0; i < N; i++) c += match(w, e, top(w, k)) >= w.need; return pc(c / N); }).join('/'); console.log(String(w.n + 1).padStart(2), w.need, w.near, w.fast, '| none', go(0), '| one', go(1), '| three', go(3)); }
  for (const [name, e] of Object.entries(EYES)) { let games = 0, sec = 0, last = 0; const G = 40; for (let g = 0; g < G; g++) { let tapes = 0; for (let n = 0; n < 16;) { const w = MATCHES[n], use = Math.min(tapes, n < 6 ? 1 : n < 12 ? 2 : 3), ok = match(w, e, top(w, use)) >= w.need; tapes += 2 - use; games++; sec += 142 + 12 + use * 15; if (n === 15) last++; if (ok) n++; if (games > G * 200) { bad++; break; } } } console.log(`${name}: ${(games / G).toFixed(1)} matches, ${(sec / G / 60).toFixed(0)} min, final ${(last / G).toFixed(1)} times`); }
  if (bad) { console.log('WRONG', bad); process.exitCode = 1; }
}
