// Plays the real fight (fight/), the real heads of the foes (foes/) and the real gear against each other, without a screen:
//   node gear/check-play.mjs [runs] [foes, e.g. swallower or tethered+hookarm] [weapon] [carried]
// Four players: masher never defends, first is new to such games, usual, skilled. What they can do is assumed, not measured on people;
// it says whether a fight can be won and whether one weapon or one burden is worth less than another, not whether it is fun.
import { registerHooks } from 'node:module';
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
registerHooks({ resolve: (name, from, next) => {
  if (!/^\.\.?\/(.*\/)?[\w-]+$/.test(name)) return next(name, from);
  const at = fileURLToPath(new URL(name, from.parentURL));
  return next(existsSync(at + '.ts') ? name + '.ts' : name + '/index.ts', from);
} });
const F = await import('../fight/fight.ts');
const { Pack, bearing, angle } = await import('../foes/pack.ts');
const G = await import('./gear.ts');
const gear = (await import('../content/gear.ts')).default, blows = (await import('../content/blows.ts')).default;
const SORTS = existsSync(fileURLToPath(new URL('../content/foes.ts', import.meta.url))) ? (await import('../content/foes.ts')).default : (await import('../foes/grey.ts')).GREY;
G.learn(gear, blows);
F.learn?.(blows.common ?? blows);

const DT = 1 / 60, DEG = 180 / Math.PI;
const LOAD = { light: 0, even: 1, heavy: 2, pressed: 3 };
const rnd = (seed) => () => (seed = (seed * 48271) % 2147483647) / 2147483647;
/** read: share of blows seen in time. late: seconds of error. greed: chance to strike into a windup. knows: has learnt the answer to this foe. */
export const WHO = {
  masher: { read: 0, late: 0, greed: 1, knows: 0 }, first: { read: 0.55, late: 0.1, greed: 0.35, knows: 0.3 },
  usual: { read: 0.75, late: 0.07, greed: 0.15, knows: 0.7 }, skilled: { read: 0.9, late: 0.04, greed: 0.04, knows: 1 },
};

export function deeds(weapon, { shield = 'lid', weight = 0, clothes = 'rags', stats = {}, up = 0 } = {}) {
  const g = G.freshGear();
  let d = { weight, drop: null, ...g, stats: { ...g.stats, ...stats }, up: up ? { [weapon]: up } : {} };
  d = G.wear(d, 'right', weapon);
  if (shield && !gear.weapons[weapon].both) d = G.wear(d, 'left', shield);
  for (const [id, c] of Object.entries(gear.clothes)) if (id.startsWith(clothes + '-')) d = G.wear(d, c.slot, id);
  return d;
}

/** A flat yard with a wall round it. */
function yard(size) {
  const cut = (v) => Math.max(-size, Math.min(size, v));
  return { floorAt: () => 0, blocked: (x, z) => Math.abs(x) > size || Math.abs(z) > size, move: (x, z, y, dx, dz) => ({ x: cut(x + dx), z: cut(z + dz) }), ray: () => 1, open() {}, mist() {} };
}

export function play(kinds, who, seed, d, { picks = true, seconds = 480 } = {}) {
  const r = rnd(seed), p = WHO[who], boss = kinds.some((k) => SORTS[k].boss);
  let build = G.build(d), stale = false;
  const news = [], lumps = [];
  const field = { now: 0, hero: null, foes: [], ground: yard(boss ? 12 : 9), rnd: rnd(seed + 7), tell: (n) => news.push({ ...n, at2: field.now }), weight: d.weight, call: () => null, place: () => null };
  field.hero = F.heroBody(build); field.hero.x = 0; field.hero.z = 0; field.hero.face = 0; field.hero.load = LOAD[build.load];
  kinds.forEach((k, i) => { const b = F.foeBody(SORTS[k]); Object.assign(b, { id: i + 1, sort: k, key: k + i, x: (i - (kinds.length - 1) / 2) * 2.2, y: 0, z: (boss ? 7 : 6) + (k === 'hookarm' ? 2 : 0), face: 180 }); field.foes.push(b); });
  const pack = new Pack(SORTS, rnd(seed + 11)), plans = new Map(), h = field.hero, out = { rolls: 0, taken: 0, blows: 0, opened: 0, hits: {}, spent: 0 };
  let side = 1, was = '', rollFor = 0;
  const end = (won) => ({ won, s: field.now, hp: h.hp, drinks: h.drinks, weight: d.weight, ...out });
  while (field.now < seconds) {
    const up = field.foes.filter((b) => b.stance !== 'dead');
    if (h.stance === 'dead' || h.hp <= 0) return end(false);
    if (!up.length) return end(true);
    const orders = pack.step(DT, h, field.foes, field);
    const mv = (b) => (b.stance === 'act' ? SORTS[b.sort].moves[b.move] : null);
    const dist = (b) => Math.hypot(b.x - h.x, b.z - h.z) - b.r - h.r;
    const soft = (b) => { const m = mv(b); return b.stance === 'open' || b.stance === 'hurt' || (m && m.free - b.t > 0.55 && b.t > m.miss); };
    up.sort((a, b) => dist(a) - (soft(a) ? 2.5 : 0) - dist(b) + (soft(b) ? 2.5 : 0));
    const t = up[0], w = { x: 0, z: 0, run: false, light: false, heavy: false, heavyHold: false, guardPress: false, guard: false, roll: false, drink: false, use: false, target: t };
    const go = (a, k = 1) => { w.x = Math.sin(a) * k; w.z = Math.cos(a) * k; };
    const to = bearing(h, t) / DEG, gap = dist(t), able = h.stance === 'idle';
    const first = build.moves.light1, reach = first.reach - h.r - 0.25, near = Math.max(0.1, (first.tip ?? first.inner ?? 0) - h.r);

    let danger = null;
    for (const b of up) {
      const m = mv(b);
      if (!m || !m.damage || b.t > m.miss) continue;
      const pace = b.pace || 1, key = b.id + m.id + Math.round((field.now - b.t / pace) * 20);
      if (!plans.has(key)) plans.set(key, { read: r() < p.read, err: (r() * 2 - 1) * p.late, greed: r() < p.greed, know: r() < p.knows, side: r() < 0.5 ? 1 : -1, done: false });
      const left = (m.hit - b.t) / pace, range = dist(b) + b.r - (m.step ?? 0) < m.reach + 0.6;
      if (range && (!danger || left < danger.left)) danger = { b, m, left, plan: plans.get(key) };
    }
    if (danger && danger.plan.read && who !== 'masher') {
      const { b, m, left, plan } = danger, at = bearing(h, b) / DEG;
      if (m.parry && plan.know && build.shield?.parry && !m.grab) {
        if (!plan.done && left < 0.12 + plan.err) { w.guardPress = w.guard = true; plan.done = true; } else if (plan.done) w.guard = true; else if (dist(b) > 1) go(at, 0.3);
      } else if (left < 0.16 + plan.err && left > -0.12) {
        const wide = m.arc >= 150 || m.dir;
        w.roll = !plan.done; go(at + (wide ? Math.PI : m.inner && dist(b) < 4 ? 0.2 : plan.side * 1.75)); if (able) plan.done = true;
      } else if (left > 0.35 && m.arc >= 150) go(at + Math.PI);
    } else {
      const m = mv(t), pace = t.pace || 1, rest = m ? (m.free - t.t) / pace : 0, left = m ? (m.hit - t.t) / pace : 9;
      const s = SORTS[t.sort], behind = Math.abs(angle(bearing(t, h) - t.face)) > 100;
      const plate = s.plate && t.stance !== 'down' && t.stance !== 'open' && !(m && m.open) && behind;
      const breath = h.stamina > (first.cost ?? 18) + 4;
      const lump = picks && lumps.find((l) => !l.gone && Math.hypot(l.x - h.x, l.z - h.z) < 6);
      if (who === 'masher') { if (gap > reach) go(to); else if (h.stamina > 5) w.light = true; }
      else {
        const calm = !danger || danger.left > 1.1, open = soft(t) || (t.stance === 'idle' && r() < 0.03);
        const leave = t.sort === 'tethered' && m && m.id === 'stonefall' && t.t > 1.35 && p.knows > r() * 0.9;
        if (h.hp < h.hpMax * 0.5 && h.drinks > 0 && calm && (gap > 3.4 || (rest > 1.5 && m && t.t > m.miss))) w.drink = true;
        else if (h.hp < h.hpMax * 0.35 && h.drinks > 0 && gap < 3.6 && !soft(t)) go(to + Math.PI);
        else if (leave) go(to + Math.PI);
        else if (lump && calm && !soft(t)) go(Math.atan2(lump.x - h.x, lump.z - h.z));
        else if (gap > (open ? reach : reach + 0.6)) go(to, open ? 1 : 0.8);
        else if (gap < near && !soft(t)) go(to + Math.PI, 0.8);
        else if (open && !plate && breath) { if (rest > build.moves.heavy.free + 0.3 && h.stamina > (build.moves.heavy.cost ?? 30) + 10 && t.stance !== 'open') w.heavy = true; else w.light = true; }
        else if (plate) go(to + 1.7);
        else if (left < 9 && left > 0.2 && danger?.plan.greed && breath) w.light = true;
        else { if (r() < 0.004) side = -side; go(to + 1.6 * side, 0.4); }
      }
    }
    // One order of steps, as in docs/CONTRACT.md.
    F.heroStep(field, w, DT);
    for (const b of field.foes) {
      const o = orders.get(b.id);
      if (o.drop) for (let i = 0; i < o.drop; i++) { const a = r() * 6.28; lumps.push({ x: b.x + Math.sin(a) * 2.4, z: b.z + Math.cos(a) * 2.4, n: 8, gone: false }); }
      F.foeStep(field, b, o, DT);
    }
    for (const b of [h, ...field.foes]) if (b.stop <= 0) { const q = field.ground.move(b.x, b.z, b.y, b.vx * DT, b.vz * DT, b.r); b.x = q.x; b.z = q.z; }
    const all = [h, ...field.foes].filter((b) => b.stance !== 'dead');
    for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) {
      const a = all[i], b = all[j], q = Math.hypot(b.x - a.x, b.z - a.z) || 0.01, over = a.r + b.r - q;
      if (over <= 0 || (a === h && h.busy === 'roll')) continue;
      const k = b.r > 1 ? 1 : 0.5, nx = (b.x - a.x) / q, nz = (b.z - a.z) / q;
      a.x -= nx * over * k; a.z -= nz * over * k; b.x += nx * over * (1 - k); b.z += nz * over * (1 - k);
    }
    F.land(field, DT);
    field.now += DT;
    for (const l of lumps) if (!l.gone && picks && Math.hypot(l.x - h.x, l.z - h.z) < 0.9) { l.gone = true; d = { ...d, weight: d.weight + l.n }; stale = true; }
    if (stale && h.stance === 'idle') { build = G.build(d); field.weight = d.weight; F.rebuild?.(h, build); h.load = LOAD[build.load]; stale = false; }
    if (h.busy === 'roll' && was !== 'roll') out.rolls++;
    was = h.busy;
    for (const n of news) {
      if (n.t === 'hit' && n.who === h) { out.taken += n.damage; const k = n.by ? n.by.sort + '.' + (n.by.move || '?') : '?'; out.hits[k] = (out.hits[k] ?? 0) + 1; }
      if (n.t === 'hit' && n.who !== h) out.blows++;
      if (n.t === 'opened-up' && n.who !== h) out.opened++;
    }
    news.length = 0;
    void rollFor;
  }
  return end(false);
}

if (process.argv[1].endsWith('check-play.mjs')) {
  const runs = +(process.argv[2] ?? 40), foes = process.argv[3], arm = process.argv[4], carried = process.argv[5];
  const sets = foes ? [foes.split('+')] : [['tethered'], ['leadback'], ['hookarm'], ['tethered', 'tethered'], ['leadback', 'hookarm'], ['swallower']];
  const arms = arm ? [arm] : Object.keys(blows.arms), loads = carried !== undefined ? [+carried] : [0, 25, 50];
  for (const set of sets) for (const a of arms) for (const weight of loads) {
    let line = `${set.join('+').padEnd(20)} ${a.padEnd(6)} ${String(weight).padStart(2)} ${G.build(deeds(a, { weight })).load.padEnd(6)}`;
    for (const who of Object.keys(WHO)) {
      const l = Array.from({ length: runs }, (_, i) => play(set, who, 1000 + i * 37, deeds(a, { weight })));
      const won = l.filter((x) => x.won), mean = (q, f) => (q.length ? q.reduce((n, x) => n + f(x), 0) / q.length : 0);
      line += `| ${who} ${String(Math.round(won.length / runs * 100)).padStart(3)}% ${mean(won.length ? won : l, (x) => x.s).toFixed(0).padStart(3)}s ${mean(l, (x) => x.blows).toFixed(0).padStart(2)}b d${mean(won, (x) => x.drinks).toFixed(1)} `;
      if (process.env.WHY && who === process.env.WHY) { const all = {}; for (const x of l) for (const [k, v] of Object.entries(x.hits)) all[k] = (all[k] ?? 0) + v; line += JSON.stringify(all); }
    }
    console.log(line);
  }
}
