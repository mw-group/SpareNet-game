// Stand-ins for people of four skills with a partner of the computer, against each strength of rivals:
// node --experimental-strip-types check-people.mjs [matches]. Run it after every change of match.ts or bot.ts.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, ctx, next) => next(/^\.\/[a-z]+$/.test(name) ? name + '.ts' : name, ctx) });
const { Match, TICK, REST } = await import('./match.ts'); const { Bot } = await import('./bot.ts');
const N = +(process.argv[2] ?? 10);
let seed = 5; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
const bell = () => (rnd() + rnd() + rnd() - 1.5) * 1.33;
/** Hands of a person: how late he sees, how well he times, how often he forgets to press, how well he aims. */
class Person {
  constructor(g, me, k) { Object.assign(this, { g, me, k, n: -1, done: false }); g.men[me].help = k.help; }
  hands() {
    const { g, me, k } = this, m = g.men[me], s = g.side(me), w = { ...REST };
    if (g.phase === 'serve' && g.server === me) { if (k.press === 0) { w.hit = g.t > 3 && !g.power; return w; } w.hold = g.t > 1 && (g.power < this.want); w.hit = g.t > 1 && !g.power; if (g.power === 0) this.want = Math.min(0.95, 0.25 + rnd() * k.wild); return w; }
    if (g.phase !== 'play' || k.press === 0) return w;
    if (this.n !== g.n) { this.n = g.n; this.done = rnd() > k.press; this.late = bell() * k.time; this.aim = [rnd() < k.aim ? 1 : 0, rnd() < k.aim ? (rnd() < 0.5 ? -1 : 1) : 0]; this.soft = rnd() < 0.12; }
    if (g.to === me && g.plan) {
      const p = g.plan, dx = p.x + s * 0.3 - m.x, dz = p.z - m.z, d = Math.hypot(dx, dz);
      if (g.t > k.see && d > 0.35) { w.x = (dx / d) * -s; w.z = dz / d; }
      if (!this.done && g.t > p.press + this.late) { this.done = true; if (this.soft && g.touches === 2) w.soft = true; else w.hit = true; }
      if (this.done) { w.x = g.touches === 2 ? this.aim[0] : 0; w.z = g.touches === 2 ? this.aim[1] : 0; }
    } else if (g.to >= 0) { const h = g.home(me), dx = h.x - m.x, dz = h.z - m.z, d = Math.hypot(dx, dz); if (d > 0.6 && k.see < 0.4) { w.x = (dx / d) * -s; w.z = dz / d; } }
    return w;
  }
}
const KINDS = { 'hands off': { help: true, press: 0 }, 'first time': { help: true, press: 0.7, time: 0.22, see: 0.5, aim: 0.2, wild: 0.8 }, usual: { help: true, press: 0.93, time: 0.12, see: 0.32, aim: 0.6, wild: 0.6 }, 'usual, no help': { help: false, press: 0.95, time: 0.12, see: 0.32, aim: 0.6, wild: 0.6 }, good: { help: false, press: 1, time: 0.06, see: 0.22, aim: 0.9, wild: 0.5 } };
for (const [name, k] of Object.entries(KINDS)) for (const level of [0, 1, 2]) {
  let wins = 0, pts = [0, 0], len = [], time = 0;
  for (let i = 0; i < N; i++) {
    const g = new Match(7, i % 2, rnd), man = new Person(g, 0, k), bots = [new Bot(g, 1, Math.max(1, level), rnd, true), new Bot(g, 2, level, rnd), new Bot(g, 3, level, rnd)];
    let t = 0; while (g.phase !== 'over' && t < 1500) { g.update(TICK, [man.hands(), ...bots.map((b) => b.hands(TICK))]); t += TICK; for (const e of g.news.splice(0)) if (e.kind === 'point') len.push(e.touches); }
    if (g.winner < 0) console.log('STUCK', g.phase, g.t, g.server, g.power, g.to, g.score.join(':'), man.want); if (g.winner === 0) wins++; pts[0] += g.score[0]; pts[1] += g.score[1]; time += t;
  }
  len.sort((a, b) => a - b);
  console.log(name.padEnd(15), ['easy', 'good', 'strong'][level].padEnd(7), `won ${wins}/${N}  points ${pts.join(':')}  touches median ${len[len.length >> 1]} p90 ${len[(len.length * 0.9) | 0]}  ${(time / N / 60).toFixed(1)} min`);
}
