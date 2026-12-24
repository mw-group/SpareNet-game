// Plays every yard by program. node check-yards.mjs [runs] [first] [last]
// "good" tries pairs of shots on a copy of the yard and takes the best; "plain" tries few and is slow with the hand;
// "hand" has no foresight at all: it throws the heaviest loose scrap in reach at the machine nearest to the gate;
// "near" always crashes the two nearest machines into each other, and must not get through the later yards.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\/\w+$/.test(name) ? name + '.ts' : name, from) });
export const R = await import('./rules.ts');

let seed = 5;
const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 2 ** 32; };
export const copy = (y) => ({ ...y, things: y.things.map((t) => ({ ...t })), coming: y.coming.map((c) => ({ ...c })), events: [] });
/** How well a yard stands: hardness still in it, weighted by nearness to the gate. */
export function value(y) {
  let s = y.plates * 14 - (y.over === 'lost' ? 900 : 0);
  for (const t of y.things) if (!t.gone && !R.isScrap(t.kind)) s -= (Math.max(t.hp, 0) + 3) * (1 + (R.fixed(t.kind) ? 0 : 0.8 * (1 - Math.min(1, Math.abs(t.x) / 620))));
  return s;
}
const targets = (y) => y.things.filter((t) => R.canAim(y, t) && t.kind !== 'rubber' && t.kind !== 'plusbot');
export const forward = (y, seconds) => { for (let i = 0; i < seconds * 30; i++) R.step(y, 1 / 30); };
function think(y, tries) {
  const list = targets(y), foes = list.filter((t) => !R.isScrap(t.kind)), base = copy(y);
  if (!list.length) return null;
  forward(base, 1.9);
  const v0 = value(base);
  let best = 0.6, plan = null;
  for (let k = 0; k < tries; k++) {
    const from = rnd() < 0.4 && foes.length ? foes : list, a = from[Math.floor(rnd() * from.length)];
    const b = rnd() < 0.15 ? null : list[Math.floor(rnd() * list.length)], turn = y.flips > 0 && rnd() < 0.25;
    if (b && Math.abs(b.x - a.x) > 430) continue;
    const c = copy(y);
    if (turn) R.flip(c);
    if (!R.shoot(c, a.id)) continue;
    if (b && b !== a) { forward(c, c.ready + 0.02); R.shoot(c, b.id); }
    forward(c, 1.9 + y.t - c.t);
    const gain = value(c) - v0;
    if (gain > best) { best = gain; plan = { a: a.id, b: b && b !== a ? b.id : 0, turn }; }
  }
  return plan;
}
/** `slip`: chance to hit another thing than meant; `lag`: seconds a hand takes. */
export function play(y, who, end = 420) {
  let queue = [], wait = 0;
  const lag = who === 'good' ? 0.25 : 0.55, tries = who === 'good' ? 30 : 10, slip = who === 'good' ? 0.02 : 0.1;
  while (!y.over && y.t < end) {
    R.step(y, 1 / 30); y.events.length = 0; wait -= 1 / 30;
    if (y.ready > 0 || wait > 0) continue;
    if (who === 'near') {
      const f = targets(y).filter((t) => !R.isScrap(t.kind) && !t.mark).sort((a, b) => Math.abs(a.x) - Math.abs(b.x));
      const m = y.things.find((t) => t.mark && t.mark !== y.sign && !R.isScrap(t.kind));
      const pick = m ? f.sort((a, b) => Math.abs(a.x - m.x) - Math.abs(b.x - m.x))[0] : f.length > 1 ? f[0] : null;
      if (pick) R.shoot(y, pick.id);
      wait = lag; continue;
    }
    if (who === 'hand') {
      const f = y.things.filter((t) => R.canAim(y, t) && !R.isScrap(t.kind) && (y.t > 0)).sort((a, b) => Math.abs(a.x) - Math.abs(b.x))[0];
      const have = f && y.things.find((t) => t.mark && t.mark !== y.sign && Math.abs(t.x - f.x) < 400 && t !== f);
      if (!f) { wait = 0.3; continue; }
      if (have && !['rubber', 'plusbot'].includes(f.kind)) { R.shoot(y, f.id); wait = 0.7; continue; }
      if (have) { const second = y.things.find((t) => R.isScrap(t.kind) && !t.mark && (t.x - f.x) * (have.x - f.x) < 0 && Math.abs(t.x - have.x) < 400); R.shoot(y, second?.id ?? 0); wait = 0.7; continue; }
      const s = y.things.filter((t) => R.isScrap(t.kind) && R.canAim(y, t) && !t.mark && t.kind !== 'cube' && Math.abs(t.x - f.x) > 60 && Math.abs(t.x - f.x) < 380).sort((a, b) => Math.abs(b.x - f.x) * Math.sqrt(R.SPEC[b.kind].mass) - Math.abs(a.x - f.x) * Math.sqrt(R.SPEC[a.kind].mass))[0];
      R.shoot(y, s?.id ?? 0); wait = 0.7; continue;
    }
    if (!queue.length) {
      const p = think(y, tries);
      if (!p) { wait = 0.25; continue; }
      if (p.turn) R.flip(y);
      queue = p.b ? [p.a, p.b] : [p.a];
    }
    let id = queue.shift();
    if (rnd() < slip) { const l = targets(y); id = l[Math.floor(rnd() * l.length)]?.id ?? id; }
    R.shoot(y, id);
    wait = lag;
  }
  return y;
}
/** Parts bought cheapest first with the money earned before yard n. */
export function gearAt(n) {
  const g = { ...R.NO_GEAR }; let money = 0;
  for (let i = 0; i < n; i++) money += R.prize(i);
  for (;;) {
    const c = R.PARTS.filter((p) => p.from <= n && g[p.id] < p.prices.length).map((p) => ({ p, cost: p.prices[g[p.id]] })).sort((a, b) => a.cost - b.cost)[0];
    if (!c || c.cost > money) return g;
    money -= c.cost; g[c.p.id]++;
  }
}
if (process.argv[1]?.endsWith('check-yards.mjs')) {
  const runs = Number(process.argv[2] ?? 3), first = Number(process.argv[3] ?? 1), last = Number(process.argv[4] ?? 15);
  let bad = 0;
  for (let n = first - 1; n < last; n++) {
    const line = [];
    for (const who of (process.argv[5] ?? 'good,plain,hand,near').split(',')) {
      let won = 0, t = 0, shots = 0, hard = 0, plates = 0, left = 0;
      const st = [0, 0, 0];
      for (let k = 0; k < runs; k++) {
        const y = play(R.openYard(n, gearAt(n), false, k * 991), who);
        if (y.over === 'won') { won++; plates += y.plates; R.starsOf(y).forEach((s, i) => { st[i] += s; }); } else left += R.progress(y);
        t += y.t; shots += y.shots; hard += y.hardest;
      }
      if (who === 'good' && !won) bad++;
      line.push(`${who} ${won}/${runs} ${Math.round(t / runs)}s ${Math.round(shots / runs)}sh hard${(hard / runs).toFixed(0)} pl${(plates / Math.max(1, won)).toFixed(1)} st${st.join('')}${won < runs ? ` lost@${(left / (runs - won)).toFixed(2)}` : ''}`);
    }
    console.log(String(n + 1).padStart(2), line.join(' | '));
  }
  console.log(bad ? `${bad} yards never passed` : 'every yard passed by the good player');
  process.exit(bad ? 1 : 0);
}
