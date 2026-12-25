// Two machines play the areas together over a line that is made up: node check-together.mjs [runs] [lag] [jitter] [loss] [areas]
// With LEVELS=1 only that darkness is played, without the special cases.
// Proves that both agree about doors, candles, keys, who lies and how it ends, also when a page is opened again, when
// the lead goes and when one stays alone; and measures how it feels: how long until the lead confirms a hit, and how
// far the dead ever jump on the follower's screen.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?\w+$/.test(name) ? name + '.ts' : name, from) });
const { lay } = await import('./maps.ts');
const AREAS = (await import('./content/areas.ts')).default.map(lay);
(await import('./rules.ts')).arm((await import('./content/numbers.ts')).default);
const { World, FOES } = await import('./rules.ts');
const { Together, crowd, begin } = await import('./together.ts');
const { player, ORDINARY } = await import('./check-bot.mjs');

const [runs, lag, jitter, loss] = [2, 3, 4, 5].map((i, n) => +(process.argv[i] ?? [4, 80, 40, 0.1][n])), only = process.argv[6]?.split(',');
const seeded = (n) => () => { n = (n * 1664525 + 1013904223) % 4294967296; return n / 4294967296; };
const FRAME = 1000 / 60;
let bad = 0;
const fail = (text) => { bad++; console.log('  WRONG ' + text); };
const middle = (l, part = 0.5) => (l.length ? [...l].sort((a, b) => a - b)[Math.min(l.length - 1, Math.floor(l.length * part))] : NaN);

/** The relay: everything takes `lag` to `lag + jitter` up and again down; reports get lost, deeds only come later. */
class Relay {
  t = 1e6; log = []; peers = []; host = 0;
  constructor(random) { this.random = random; }
  way() { return lag + this.random() * jitter; }
  line(seat, replay) {
    const relay = this, h = {}, inbox = [];
    const me = { seat, id: 'p' + seat, name: 'P' + (seat + 1), here: true, me: true, ready: true, get host() { return relay.host === seat; } };
    this.peers[seat] = { seat, name: me.name, here: true, get host() { return relay.host === seat; }, inbox, last: 0 };
    if (replay) for (const e of this.log) inbox.push({ ...e, due: 0 });
    return {
      me, now: () => relay.t, get peers() { return relay.peers.filter(Boolean); },
      send(type, d) { relay.up(seat, type, d); },
      share(d) { if (relay.random() < loss) return; const at = relay.t, go = at + relay.way(), v = JSON.stringify(d); relay.size = Math.max(relay.size ?? 0, v.length); relay.bytes = (relay.bytes ?? 0) + v.length; for (const p of relay.peers) if (p && p.seat !== seat && relay.random() >= loss) p.inbox.push({ share: true, d: v, at, from: seat, due: go + relay.way() }); },
      on(type, fn) { h[type] = fn; }, onShare(fn) { h.share = fn; }, onHost(fn) { h.host = fn; }, onGone(fn) { h.gone = fn; }, onLine(fn) { h.line = fn; },
      pump() {
        for (let i = 0; i < inbox.length;) {
          const e = inbox[i];
          if (e.due > relay.t) { if (!e.share) { const k = inbox.findIndex((q, j) => j > i && q.share && q.due <= relay.t); if (k < 0) break; const [q] = inbox.splice(k, 1); h.share(JSON.parse(q.d), { seat: q.from }, q.at); continue; } i++; continue; }
          inbox.splice(i, 1);
          if (e.share) h.share(JSON.parse(e.d), { seat: e.from }, e.at); else h[e.type]?.(JSON.parse(e.d), { seat: e.from });
        }
      },
      hosted() { h.host?.(me); },
    };
  }
  up(seat, type, d) { const last = this.peers[seat], due = Math.max(last.last, this.t + this.way()); last.last = due; this.later.push({ due, seat, type, d: JSON.stringify(d) }); }
  later = [];
  tick() {
    this.t += FRAME;
    this.later.sort((a, b) => a.due - b.due);
    while (this.later.length && this.later[0].due <= this.t) {
      const m = this.later.shift(), e = { type: m.type, d: m.d, from: m.seat };
      this.log.push(e);
      for (const p of this.peers) if (p) { p.low = Math.max(p.low ?? 0, this.t + this.way()); p.inbox.push({ ...e, due: p.low }); }
    }
  }
}

function machine(relay, area, level, seat, random, from, kept) {
  const line = relay.line(seat, !!kept), world = new World(area, kept?.state ?? begin(area, level, seat, from), random), two = new Together(world, line, 1e6, kept ?? null);
  const m = { line, world, two, seat, bot: null, hits: new Map(), sure: [], jumps: [], still: [], downs: 0, ups: 0, over: '' };
  const plain = two.act.bind(two);
  two.act = (a) => { plain(a); if (a[0] === 1 && !two.lead) m.hits.set(two.count, relay.t); };
  m.think = () => { m.bot = player(world, random, ORDINARY, () => (two.mate.here && two.body.hp <= 0 ? two.body : null)); };
  m.think();
  m.frame = () => {
    line.pump();
    const before = world.s.foes.map((f) => [f.x, f.z]), epoch = two.epoch;
    let w = m.bot.next();
    if (w.done) { m.over = w.value; m.think(); w = { value: { x: 0, z: 0, yaw: 0, pitch: 0 } }; }
    two.update(FRAME / 1000, !!w.value.help);
    // How far each of the dead moved in this picture, more than the fastest of them can.
    if (!two.lead && epoch === two.epoch) world.s.foes.forEach((f, i) => { if (f.state === 'puddle' || f.state === 'dead') return; const d = Math.hypot(f.x - before[i][0], f.z - before[i][1]); if (d > 0) m.jumps.push(d); if (d > 0.12 && process.env.WHO) console.log(f.kind, f.state, d.toFixed(2), i, world.s.time.toFixed(1)); });
    for (const [n, t] of m.hits) if (!two.mine.some((a) => a[0] === n)) { m.sure.push(relay.t - t); m.hits.delete(n); }
    world.step(1 / 60, w.value);
    for (const e of world.events) { if (e.t === 'down') m.downs++; if (e.t === 'up') m.ups++; }
    world.events.length = 0;
  };
  return m;
}
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const facts = (m) => { const { s } = m.world; return { goal: s.goal, opened: s.opened, zones: s.zones, flags: s.flags, told: s.told ?? [], keys: s.player.keys, epoch: m.two.epoch }; };

/** what: '' | 'fall-0' | 'fall-1' | 'fall-2' (both) | 'reload-0' | 'reload-1' | 'gone-0' | 'gone-1' | 'away-0' */
function match(area, level, seed, what, from = []) {
  const random = seeded(seed), relay = new Relay(random), many = crowd(area);
  const m = [0, 1].map((seat) => machine(relay, many, level, seat, random, from[seat]));
  let away = null, frames = 0, done = null;
  for (; relay.t < 1e6 + 900e3 && !done; frames++) {
    relay.tick();
    const t = (relay.t - 1e6) / 1000, [kind, who] = what.split('-');
    if (kind === 'fall') {
      if (!away && t > 45) { away = { back: true }; for (const q of m) if (+who === 2 || q.seat === +who) q.world.wound(999, 0, 0); }
    } else if (kind && !away && t > 45) {
      const p = relay.peers[+who];
      away = { t, seat: +who, kept: JSON.parse(JSON.stringify(m[+who].two.keep())) };
      m[+who].off = true; p.here = false; p.inbox.length = 0;
      if (kind === 'gone') { relay.peers[+who] = null; if (relay.host === +who) { relay.host = 1 - who; m[1 - who].line.hosted(); } }
    }
    if (away && !away.back) {
      if (kind === 'away' && t > away.t + 8 && relay.host === away.seat) { relay.host = 1 - away.seat; m[1 - away.seat].line.hosted(); }
      if ((kind === 'reload' && t > away.t + 3) || (kind === 'away' && t > away.t + 15)) { away.back = true; const n = machine(relay, many, level, away.seat, random, undefined, away.kept); n.downs = m[away.seat].downs; m[away.seat] = n; }
    }
    for (const q of m) if (!q.off) q.frame();
    const there = m.filter((q) => !q.off);
    if (there.every((q) => q.two.over || q.world.s.over)) done = there[0].two.over || there[0].world.s.over;
  }
  const there = m.filter((q) => !q.off), name = `${area.id} level ${level} ${what || 'plain'} seed ${seed}`;
  if (!done) fail(`${name}: not finished; ${there.map((q) => `${q.seat}: ${q.over} hp ${q.world.s.player.hp.toFixed(0)} goal ${q.world.s.goal} leaving ${q.world.leaving} epoch ${q.two.epoch}`).join(' | ')}`);
  if (there.length > 1) {
    const [a, b] = there.map(facts);
    for (const k in a) if (!same(a[k], b[k])) fail(`${name}: ${k} differs: ${JSON.stringify(a[k])} / ${JSON.stringify(b[k])}`);
    if (there[0].two.lead === there[1].two.lead) fail(`${name}: two leads or none`);
  }
  return { m, there, done, time: (relay.t - 1e6) / 1000, size: relay.size, rate: relay.bytes / ((relay.t - 1e6) / 1000) };
}

console.log(`line: ${lag} to ${lag + jitter} ms each way to the relay and from it, ${loss * 100} % of the reports lost`);
for (const area of AREAS) {
  if (only && !only.includes(area.id)) continue;
  for (const level of process.env.LEVELS?.split(',').map(Number) ?? [0, 1, 2]) {
    const sure = [], jumps = [], sum = { ok: 0, time: 0, again: 0, downs: 0, ups: 0, kills: [0, 0], ammo: [] };
    let size = 0, rate = 0;
    for (let n = 0; n < runs; n++) {
      const r = match(area, level, n * 7919 + level * 13 + 1, '');
      if (r.done) sum.ok++;
      sum.time += r.time; sum.again += r.m[0].two.falls; size = Math.max(size, r.size); rate += r.rate / runs;
      r.m.forEach((q, i) => { sure.push(...q.sure); for (const j of q.jumps) jumps.push(j); sum.downs += q.downs; sum.ups += q.ups; sum.kills[i] += q.world.s.kills; sum.ammo.push(q.world.s.player.ammo.pistol); });
    }
    const top = Math.max(...Object.values(FOES).map((f) => f.speed)) * 1.5 / 60;
    let most = 0, over = 0;
    for (const j of jumps) { most = Math.max(most, j); if (j > 0.12) over++; }
    console.log(`${area.id} level ${level}: ${sum.ok}/${runs} done, ${(sum.time / runs / 60).toFixed(1)} min, fell ${(sum.downs / runs).toFixed(1)} times, helped up ${(sum.ups / runs).toFixed(1)}, both down ${(sum.again / runs).toFixed(1)}, killed ${sum.kills.join('+')}, pistol rounds left ${middle(sum.ammo)}; hit confirmed after ${middle(sure).toFixed(0)} ms (9 in 10: ${middle(sure, 0.9).toFixed(0)}, longest ${middle(sure, 1).toFixed(0)}); dead move at most ${(most * 100).toFixed(1)} cm in one picture (own pace ${(top * 100).toFixed(0)}), over 12 cm ${over} of ${jumps.length}; largest report ${size} bytes, ${(rate / 1000).toFixed(1)} kB/s`);
  }
  if (!process.env.LEVELS) for (const what of ['fall-0', 'fall-1', 'fall-2', 'reload-0', 'reload-1', 'gone-0', 'gone-1', 'away-0']) { const r = match(area, 0, 77, what); console.log(`   ${what}: ${r.done || 'NOT DONE'} after ${(r.time / 60).toFixed(1)} min, both down ${r.there[0].two.falls}, helped ${r.m[0].ups + r.m[1].ups}`); }
}
console.log(bad ? `${bad} problems` : 'all good');
process.exit(bad ? 1 : 0);
