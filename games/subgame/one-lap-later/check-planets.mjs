// Plays every planet by program. node check-planets.mjs [runs] [first] [last] [who,who]
// All three look ahead by trying a shot on a copy of the world; they differ in how well they time a jump and how often they forget one.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\/\w+$/.test(name) ? name + '.ts' : name, from) });
export const R = await import('./rules.ts');
let seed = 5; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return (seed >>> 8) / 2 ** 24; };
const copy = (w) => ({ ...w, peel: [...w.peel], bugs: w.bugs.map((b) => ({ ...b })), beans: w.beans.map((b) => ({ ...b })), volley: w.volley.map((v) => ({ ...v })), hand: [...w.hand], waves: [], events: [], safe: 99, over: '' });
const WHO = { good: { err: 0.03, forget: 0.015, tries: 6, lag: 0.05, wait: 4.4 }, plain: { err: 0.055, forget: 0.05, tries: 3, lag: 0.3, wait: 4 }, sense: { err: 0.075, forget: 0.09, lag: 0.75 }, hand: { err: 0.085, forget: 0.12, tries: 1, lag: 0.6, wait: 3.3 } };
const life = (w) => w.bugs.reduce((n, b) => n + (b.gone ? 0 : Math.max(0, b.hp) * (R.isBoss(b.kind) ? 1.8 : 1) + (b.kind === 'clump' ? 8 : 1) + (b.kind === 'mirror' && b.bare <= 0 ? 4 : 0) + (b.ate / R.SPEC[b.kind].gnaw) * 1.5), 0);
/** What a shot this way brings within a few seconds, less the trouble of one more bean. */
function worth(w, dir, high, who, base) {
  const c = copy(w); c.dir = dir; if (high) { c.air = R.jumpTime(c.gear) / 2; } else c.air = -1;
  c.wait = 0; if (!R.fire(c)) return -9;
  for (let i = 0; i < who.wait * 20; i++) { c.endless = false; c.wave = 9; if (c.over) break; R.step(c, 1 / 20); c.over = ''; }
  return base - life(c) - (high ? 0.25 : 0);
}
export function play(w, name) {
  const who = WHO[name]; let jumpAt = null, seen = new Set(), think = 0, plan = null, walk = 0, held = 0;
  const dt = 1 / 60;
  while (!w.over && w.t < 900) {
    // Jump over beans: aim to be in mid-air when they are at the feet.
    const T = R.jumpTime(w.gear); let next = 9, id = 0;
    for (const b of w.beans) if (b.lane === 0 && b.flown > 30) { const t = R.arrives(w, b) / (b.slow ? 0.6 : 1); if (t < next && !seen.has(b.id + ':' + Math.floor((b.flown + 60) / 360))) { next = t; id = b.id + ':' + Math.floor((b.flown + 60) / 360); } }
    if (jumpAt === null && next < T * 0.8 && w.air < 0) { seen.add(id); jumpAt = rnd() < who.forget ? 9 : Math.max(0, next - T * 0.42 + (rnd() + rnd() - 1) * who.err * 2); }
    if (jumpAt !== null) { jumpAt -= dt; if (jumpAt <= 0) { R.jump(w); jumpAt = null; } else if (jumpAt > 3) jumpAt = null; }
    // Walk away from what comes near; a drill wants distance.
    const near = w.bugs.filter((b) => b.falling <= 0.3 && b.kind !== 'lamp').sort((a, b) => Math.abs(R.gap(w.a, a.a)) - Math.abs(R.gap(w.a, b.a)))[0];
    if ((held -= dt) <= 0) {
      walk = 0; const d = near ? R.gap(w.a, near.a) : 180, room = near && R.isBoss(near.kind) ? 45 : 30;
      if (near && Math.abs(d) < room) { const other = w.bugs.filter((b) => b !== near && b.falling <= 0).some((b) => { const e = R.gap(w.a, b.a); return Math.sign(e) !== Math.sign(d) && Math.abs(e) < 22; }); walk = other ? 0 : -Math.sign(d); }
      else { const h = w.bugs.find((b) => R.hidden(w, b) && b.falling <= 0); if (h && w.bugs.every((b) => b.kind === 'drill' || Math.abs(R.gap(w.a, b.a)) > 40)) walk = -Math.sign(R.gap(w.a, h.a)) || 1; }
      held = walk ? 0.3 : 0.1;
    }
    // Shoot.
    think -= dt;
    if (name === 'sense') {
      // No foresight: knows what each bug is weak to and shoots at the nearest, one time in eight the wrong way.
      if (w.wait <= 0 && think <= 0 && R.inAir(w) < Math.min(4, w.limit)) {
        const l = w.bugs.filter((b) => b.falling < 0.3 && !(R.hidden(w, b))).sort((a, b) => Math.abs(R.gap(w.a, a.a)) - Math.abs(R.gap(w.a, b.a))), b = l[0];
        if (b) { think = who.lag * (0.6 + rnd() * 0.8); let d = Math.sign(R.gap(w.a, b.a)) || 1, h = b.kind === 'lamp' || (b.kind === 'moth' && b.lane === 1) || (b.kind === 'gnaw' && R.openSide(b) === 0); if (['shield', 'sucker', 'mirror'].includes(b.kind)) d = -d; if (b.kind === 'gnaw' && R.openSide(b) === d) d = -d; if (rnd() < 0.12) d = -d; plan = { d, h }; }
      }
    } else if (w.wait <= 0 && think <= 0 && w.bugs.some((b) => b.falling < 0.6) && R.inAir(w) < w.limit) {
      think = who.lag * (0.6 + rnd() * 0.8); const c = copy(w); c.air = -1; for (let i = 0; i < who.wait * 20; i++) { c.wave = 9; c.endless = false; R.step(c, 1 / 20); c.over = ''; }
      const base = life(c), list = [[1, 0], [-1, 0], [1, 1], [-1, 1]].map(([d, h]) => ({ d, h, v: worth(w, d, h, who, base) * (1 - rnd() * (name === 'hand' ? 0.6 : name === 'plain' ? 0.3 : 0.05)) })).sort((a, b) => b.v - a.v);
      if (list[0].v > 0.4) plan = list[0]; else think = 0.3;
    }
    if (plan) { R.turn(w, plan.d); if (plan.h && w.air < 0) R.jump(w); if (!plan.h && w.air >= 0 && R.height(w) > 0.35) { /* wait for the ground */ } else if (!plan.h || R.height(w) > 0.4) { R.fire(w); plan = null; } }
    R.step(w, dt, walk); w.events.length = 0;
  }
  return w;
}
export function gearAt(n) {
  const g = { ...R.NO_GEAR }; let money = 0; for (let i = 0; i < n; i++) money += R.prize(i);
  for (;;) { const c = R.PARTS.filter((p) => p.from <= n && g[p.id] < p.prices.length).map((p) => ({ p, cost: p.prices[g[p.id]] })).sort((a, b) => a.cost - b.cost)[0]; if (!c || c.cost > money) return g; money -= c.cost; g[c.p.id]++; }
}
if (process.argv[1]?.endsWith('check-planets.mjs') && process.argv[2] !== 'endless') {
  const runs = +(process.argv[2] ?? 4), first = +(process.argv[3] ?? 1), last = +(process.argv[4] ?? 12), who = (process.argv[5] ?? 'good,plain,hand').split(',');
  for (let n = first - 1; n < last; n++) {
    const out = [];
    for (const p of who) { let won = 0, t = 0, own = 0, bit = 0, reds = 0, hearts = 0; for (let i = 0; i < runs; i++) { const w = play(R.openPlanet(n, gearAt(n), i), p); won += w.over === 'won'; t += w.t; own += w.own; bit += w.bitten; reds += w.reds; hearts += w.hearts; } const f = (x) => (x / runs).toFixed(1); out.push(`${p} ${won}/${runs} ${f(t)}s own ${f(own)} bitten ${f(bit)} red ${f(reds)} left ${f(hearts)}`); }
    console.log(String(n + 1).padStart(2), out.join(' | '));
  }
}
/** node check-planets.mjs endless [runs]: how long the planet without an end is held with everything fitted. */
if (process.argv[2] === 'endless') for (const p of ['good', 'plain', 'sense']) { const l = []; for (let i = 0; i < (+process.argv[3] || 5); i++) l.push(play(R.openEndless({ chain: 3, soles: 3, laps: 1, peel: 2, glove: 1, back: 1, fork: 1 }, 50 + i * 77), p).t); console.log(p, l.map((t) => (t / 60).toFixed(1)).join(' '), 'minutes'); }
