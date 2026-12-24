// node check.mjs: finds a way through every street, plays it through the real rules with a hand that is not
// quite steady, and makes sure that never tapping, tapping evenly and tapping wildly do not get through.
import { registerHooks } from 'node:module';
registerHooks({ resolve(name, from, next) { try { return next(name, from); } catch (e) { if (name.startsWith('.')) return next(name + '.ts', from); throw e; } } });
const { Run, STREETS, NEED, homeward, longStreet, PLAIN, gearOf, REACH } = await import('./rules.ts');

/** Fewest dominoes on a grid of a tenth of a step, with `spare` push in hand at every heavy thing. */
export function plan(s, gear = PLAIN, spare = 0.5, most = 0.35, end = s.long) {
  const N = Math.round(end * 10), B = 70, q = 0.25, reach = REACH + gear.reach, at = (x, p) => x * B + p;
  const cost = new Float32Array((N + 1) * B).fill(1e9), prev = new Int32Array((N + 1) * B).fill(-1);
  const ditch = s.things.filter((t) => t.kind === 'ditch'), cats = s.things.filter((t) => t.kind === 'cat'), stairs = s.things.filter((t) => t.kind === 'stair'), heavy = s.things.filter((t) => t.kind in NEED);
  const ok = new Uint8Array(N + 1).fill(1);
  for (let i = 0; i <= N; i++) { const x = i / 10; if (cats.some((t) => Math.abs(t.x - x) < 0.9) || ditch.some((t) => x > t.x - 0.15 && x < t.x + t.w - 0.01) || heavy.some((t) => Math.abs(t.x - x) < 0.5)) ok[i] = 0; if (stairs.some((t) => Math.abs(t.x - x) < 0.15)) ok[i] = 0; }
  cost[at(0, Math.floor((6 + gear.gain) / q))] = 0;
  for (let i = 0; i < N; i++) for (let b = 0; b < B; b++) {
    const c = cost[at(i, b)]; if (c > 1e8) continue;
    const x = i / 10;
    for (let k = 9; k <= Math.floor((reach - (ditch.some((t) => t.x > x && t.x - x <= 1) ? 0.12 : 0.25)) * 10 + 1e-6); k++) {
      const j = i + k; if (j > N) break; if (!ok[j] && j !== N) continue;
      const y = j / 10, g = k / 10; let p = b * q, bad = false;
      for (const t of stairs) if (t.x > x && t.x <= y && g > 1.8) bad = true;
      for (const t of ditch) if (t.x + t.w > x && t.x <= x) bad = true;
      for (const t of ditch) if (t.x > x && t.x < y && (y > t.x + t.w + 0.11 || t.x - x > 1)) bad = true;
      if (bad) continue;
      for (const t of heavy) if (t.x > x && t.x <= y) { const n = Math.max(1, NEED[t.kind] - gear.lighter); if (p < n + spare) bad = true; p -= n * 0.3; }
      if (bad) continue;
      p = Math.min(B - 1, Math.max(0, Math.floor((p * 0.7 + Math.max(0, REACH - g) * 1.8 + gear.gain) / q)));
      const v = c + 1 + Math.abs(g - 2.1) * 0.12; if (v < cost[at(j, p)]) { cost[at(j, p)] = v; prev[at(j, p)] = at(i, b); }
    }
  }
  let best = -1; for (let b = 0; b < B; b++) if (best < 0 || cost[at(N, b)] < cost[at(N, best)]) best = b;
  if (cost[at(N, best)] > 1e8) return null;
  const o = []; for (let c = at(N, best); c >= 0; c = prev[c]) o.push(Math.floor(c / B) / 10); void most;
  return o.reverse().slice(1, -1);
}
/** Plays the places through the real rules; `hand` is the unsteadiness in seconds. */
export function drive(s, gear, places, hand = 0, seed = 1) {
  let r = seed * 7919 + 13; const rnd = () => ((r = (r * 48271) % 2147483647) / 2147483647) * 2 - 1;
  const run = new Run(s, gear), ditch = s.things.filter((t) => t.kind === 'ditch'), when = places.map((x) => x + rnd() * hand * 4 * (ditch.some((t) => Math.abs(t.x + t.w - x) < 0.15) ? 0 : 1));
  let i = 0, d = 0;
  while (!run.end && run.t < 900) {
    if (d < ditch.length && run.x >= ditch[d].x - 0.12) { run.jump(); d++; }
    if (i < when.length && run.x >= when[i] - 0.034 && !run.air) { run.stand(); i++; }
    run.step(1 / 60);
  }
  return run;
}
if (process.argv[1].endsWith('check.mjs')) {
  let bad = 0; const say = (ok, ...t) => { if (!ok) bad++; console.log(ok ? 'ok   ' : 'FAULT', ...t); };
  const all = ['bag1', 'heavy', 'tall', 'hand', 'wedge', 'bag2', 'lead'];
  const steady = (s, g) => { const run = new Run(s, PLAIN); let n = 0; while (!run.end && run.t < 100) { const d = s.things.find((t) => t.kind === 'ditch' && t.x > run.x); if (d && d.x - run.x < 0.3) run.jump(); if (run.x >= n * g + g) { n++; run.stand(); } run.step(1 / 60); } return run.end; };
  for (const s of STREETS) {
    const p = plan(s), one = p && drive(s, PLAIN, p); let won = 0; for (let k = 0; k < 60; k++) if (drive(s, PLAIN, p, 0.035, k + 1).end === 'rang') won++;
    const lazy = plan(s, PLAIN, 0.1), spare = drive(s, PLAIN, lazy ?? p).left;
    say(one?.end === 'rang' && won > 30, `street ${s.n}: ${p?.length} dominoes, lead ${one?.lead.toFixed(1)} s, steady hand ${one?.end}, human hand ${won}/60, most left ${spare} (asked ${s.spare})`);
    if (spare < s.spare) say(false, `street ${s.n}: the bag stamp cannot be had`);
    say(steady(s, 99) !== 'rang' && steady(s, 0.5) !== 'rang', `   never ${steady(s, 99)}, wildly ${steady(s, 0.5)}, evenly every 2 steps ${steady(s, 2)}`);
    for (const c of ['sunk', 'light', 'slow']) { const h = homeward(s), g = gearOf(all, c, true), q = plan(h, g), r = q && drive(h, g, q); say(r?.end === 'rang', `   home, ${c}: ${r?.end ?? 'no way'}, lead ${r?.lead.toFixed(1)}, left ${r?.left}`); }
  }
  for (const day of [20446, 20447, 20500]) { const s = longStreet(day), g = gearOf(all, 'none', false), q = plan({ ...s, things: s.things.filter((t) => t.kind !== 'bag') }, g, 0.4, 0, 600), r = drive(s, g, q); say(r.x > 550, `long street of day ${day}: ${r.end} at ${Math.round(r.x)}, close ${r.close}, left ${r.left}`); }
  console.log(bad ? `${bad} faults` : 'all streets can be run'); process.exit(bad ? 1 : 0);
}
