// Plays the real fight (fight/), the real heads of the foes (foes/) and the real gear against each other, without a screen:
//   node gear/check-play.mjs [runs] [foes, e.g. swallower or tethered+hookarm] [weapon] [carried]
// CORDS=6: ropes of others stand round the boss of the high pan, and everybody but the masher cuts them.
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
const F = await import('../fight/index.ts'), { Yard, still } = await import('../fight/yard.ts');
const { Pack, bearing, angle } = await import('../foes/pack.ts');
const G = await import('./gear.ts');
const gear = (await import('../content/gear.ts')).default, blows = (await import('../content/blows.ts')).default;
const SORTS = existsSync(fileURLToPath(new URL('../content/foes.ts', import.meta.url))) ? (await import('../content/foes.ts')).default : (await import('../foes/grey.ts')).GREY;
// GEAR='{"hook":{"damage":17}}' for a weapon.
for (const [id, change] of Object.entries(JSON.parse(process.env.GEAR ?? '{}'))) Object.assign(gear.weapons[id], change);
G.learn(gear, blows);
// Trying a number without touching anybody's table: TRY='{"calm":8}' for the common ones, FOE='{"swallower":{"poise":120}}' for a foe.
Object.assign(blows.common, JSON.parse(process.env.TRY ?? '{}'));
// `harder` there makes all its blows so much stronger.
for (const [id, { harder, moves = {}, ...change }] of Object.entries(JSON.parse(process.env.FOE ?? '{}'))) { Object.assign(SORTS[id], change); for (const [k, v] of Object.entries(moves)) Object.assign(SORTS[id].moves[k], v); if (harder) for (const m of Object.values(SORTS[id].moves)) m.damage = Math.round(m.damage * harder); }
F.prepare(blows.common);

const DT = 1 / 60, DEG = 180 / Math.PI;
export const rnd = (seed) => () => (seed = (seed * 48271) % 2147483647) / 2147483647;
/** read: share of blows seen in time. late: seconds of error. greed: chance to strike into a windup. knows: has learnt the answer to this foe.
 *  Only against the one who is he himself: fooled: goes by the usual time of a blow and not by his eyes; jumpy: rolls as soon as anything moves. Both grow less by a fifth every time it has cost him something, down to a third. A guess, like all of this. */
export const WHO = {
  masher: { read: 0, late: 0, greed: 1, knows: 0, fooled: 0, jumpy: 0 }, first: { read: 0.55, late: 0.1, greed: 0.35, knows: 0.3, fooled: 0.9, jumpy: 0.25 },
  usual: { read: 0.75, late: 0.07, greed: 0.15, knows: 0.7, fooled: 0.7, jumpy: 0.12 }, skilled: { read: 0.9, late: 0.04, greed: 0.04, knows: 1, fooled: 0.4, jumpy: 0.04 },
};

export function deeds(weapon, { shield = 'lid', weight = 0, clothes = 'rags', stats = {}, up = 0, cut = '', done = [], flask } = {}) {
  const g = G.freshGear();
  let d = { weight, drop: null, done, ...(flask ? { flask } : {}), ...g, stats: { ...g.stats, ...stats }, up: up ? { [weapon]: up } : {}, ...(cut ? { cuts: { [weapon]: cut } } : {}) };
  d = G.wear(d, 'right', weapon);
  if (shield && !gear.weapons[weapon].both) d = G.wear(d, 'left', shield);
  for (const [id, c] of Object.entries(gear.clothes)) if (id.startsWith(clothes + '-')) d = G.wear(d, c.slot, id);
  return d;
}

/** One who plays: is asked every step what he does now. `up`: the foes he has to do with. */
export function fighter(who, style, r) {
  const p = WHO[who], plans = new Map(), knowers = new Map(), runs = new Map(), burnt = { holds: 0, turns: 0 }; let side = 1, bound = 9, round = 0, seen = null, waited = 0, blood = 0; const beat = { t: 9, err: 0 };
  return ({ field, h, up, build, lumps, cords = [] }) => {
    const mv = (b) => (b.stance === 'act' ? SORTS[b.sort].moves[b.move] : null);
    const dist = (b) => Math.hypot(b.x - h.x, b.z - h.z) - b.r - h.r;
    // Behind closed doors nothing touches it: only while they stand open.
    const shut = (b) => { const s = SORTS[b.sort], m = mv(b); return !!s.plate?.front && !['open', 'down', 'hurt'].includes(b.stance) && Math.abs(angle(bearing(b, h) - b.face)) < s.plate.front && !(m?.bare && b.t >= m.bare[0] && b.t < m.bare[1]); };
    const soft = (b) => { const m = mv(b); return !shut(b) && (b.stance === 'open' || b.stance === 'hurt' || (m && (m.free - b.t) / Math.min(1, b.pace || 1) > 0.55 && b.t > m.miss)); };
    up.sort((a, b) => dist(a) - (soft(a) ? 2.5 : 0) - dist(b) + (soft(b) ? 2.5 : 0));
    const t = up[0], w = { ...still(), target: t };
    // Whoever does nothing to him for a while, he begins with.
    if (t !== seen || t.hp < blood || Math.abs(angle(bearing(t, h) - t.face)) < 40 && t.stance === 'act') waited = 0; else waited += DT; seen = t; blood = t.hp;
    const go = (a, k = 1) => { w.x = Math.sin(a) * k; w.z = Math.cos(a) * k; };
    const to = bearing(h, t) / DEG, gap = dist(t), able = h.stance === 'idle';
    const first = build.moves.light1, reach = first.reach - h.r - 0.25, near = Math.max(0.1, (first.tip ?? first.inner ?? 0) - h.r);

    // So early that the safe part of the roll lies around the blow: whoever rolls less far has learnt to roll later.
    // An edge that sweeps comes by at one moment; anything else has to be outlasted.
    const comes = (b, m) => {
      if (m.shape !== 'sweep') return { at: m.hit, long: m.miss - m.hit };
      const off = angle(bearing(b, h) - b.face), k = Math.max(0, Math.min(1, (off - m.path[0]) / (m.path[1] - m.path[0])));
      return { at: m.hit + (m.miss - m.hit) * (0.5 + (k - 0.5) * 0.8), long: 0.06 };
    };
    const early = (m, pace) => Math.max(0.03, Math.min(0.16, (blows.common.grades[build.load].safe - comes(danger.b, m).long / pace) / 2 + 0.02));
    // A line on the ground does not turn: he sees whether he stands on it, and which one comes down next.
    const from = (b, e) => { const [u, v] = e.at ?? [0, 0], s = Math.sin(b.face / DEG), c = Math.cos(b.face / DEG); return { x: b.x + s * v + c * u, z: b.z + c * v - s * u }; };
    const off = (b, e) => angle(bearing(from(b, e), h) - b.face - e.path[0]);
    const lined = (b, e) => { const o = from(b, e), q = off(b, e) / DEG, far = Math.hypot(h.x - o.x, h.z - o.z); return Math.cos(q) > -0.1 && far < e.reach + 0.5 && Math.abs(Math.sin(q)) * far < h.r + 0.45; };
    let danger = null;
    for (const b of up) {
      let m = mv(b);
      if (m?.path && m.path[0] === m.path[1]) { const e = [m, ...(m.more ?? [])].find((q) => b.t < q.miss && lined(b, q)); if (!e) continue; m = { ...m, ...e, line: true, id: m.id + e.hit }; }
      // A noose flies: it is there a moment after the hand has let go, and over once it has gone by.
      if (m?.ropes && !F.rope(h)) { const by = m.hit + dist(b) / m.lob.speed; m = { ...m, reach: m.ropes.long, hit: by, miss: by + 0.15 }; }
      if (!m || (!m.damage && !m.ropes && !m.force) || (m.ropes && F.rope(h)) || b.t > m.miss) continue;
      const pace = b.pace || 1, own = SORTS[b.sort].mirrors; let run = null;
      if (own) { run = runs.get(b.id); if (!run || run.id !== m.id || b.t < run.t) { if (run?.early && run.t < run.hit) burnt.turns++; runs.set(b.id, run = { id: m.id, n: (run?.n ?? 0) + 1, from: field.now - b.t / pace, usual: m.hit / pace, hit: m.hit, early: false, held: false }); } run.t = b.t; if (b.pace < 0.1 && !run.held) { run.held = true; burnt.holds++; } }
      const key = run ? b.id + 'own' + run.n : b.id + m.id + Math.round((field.now - b.t / pace) * 20);
      if (!plans.has(key)) plans.set(key, { read: r() < p.read, err: (r() * 2 - 1) * p.late, greed: r() < p.greed, know: r() < p.knows, side: r() < 0.5 ? 1 : -1, done: false });
      const plan = plans.get(key); if (own && plan.clock === undefined) { const less = (n) => Math.max(0.33, 0.8 ** n); plan.clock = r() < p.fooled * less(burnt.holds); plan.jump = r() < p.jumpy * less(burnt.turns) ? 0.2 + r() * 0.2 : 0; }
      let left = (m.hit - b.t) / pace; const range = m.line ? true : m.at && Math.abs(m.at[1]) > 2 ? Math.hypot(b.x + Math.sin(b.face / DEG) * m.at[1] - h.x, b.z + Math.cos(b.face / DEG) * m.at[1] - h.z) < m.reach + 0.6 : dist(b) + b.r - (m.step ?? 0) < m.reach + 0.6;
      // By the clock it would be there now. Having rolled for nothing, he looks.
      if (plan.clock) { left = run.usual - (field.now - run.from); if (left < -0.2) { plan.clock = false; plan.done = false; left = (m.hit - b.t) / pace; } }
      if (range && (!danger || left < danger.left)) danger = { b, m, left, plan, run };
    }
    // Tied: a heavy blow as soon as the rope is tight. Slack, he pulls it tight first, unless it leads to the one he wants to strike anyway.
    // One that has grown into the ground turns slowly: whoever knows that walks round behind it, close by, and strikes from there.
    if (t.sort === 'planted' && who !== 'masher') {
      if (!knowers.has(t.id)) knowers.set(t.id, (r(), r(), r(), r(), r() < p.knows)); // the first draws of a seed are always small
      if (knowers.get(t.id)) {
        const m = mv(t), at = bearing(t, h), out = angle(at - t.face), from = m?.path ? Math.sign(m.path[0]) : 0, turn = m && from && t.t < m.miss ? -from : out < 0 ? -1 : 1, R = Math.hypot(h.x - t.x, h.z - t.z);
        if (h.hp < h.hpMax * 0.5 && h.drinks > 0) { if (R > 4.3) w.drink = able; else go(to + Math.PI); return w; }
        if (danger && danger.plan.read && danger.left < 0.18 + danger.plan.err && danger.left > -0.1 && Math.abs(out) < 100 && !danger.plan.done) { w.roll = true; go((at + 90 * turn) / DEG); if (able) danger.plan.done = true; return w; }
        if (R > 4.4 && !m) { go(to); return w; }
        if (R > 2.1) { if (m && t.t < m.miss && Math.abs(out) < 100) go(to + Math.PI); else go(to); return w; }
        if (Math.abs(out) > 65 && h.stamina > (first.cost ?? 18) + 4 && R < reach + t.r + h.r) { w.light = true; go(to, 0.05); return w; }
        go((at + 90 * turn) / DEG + (R > 1.75 ? turn * 0.6 : R < 1.35 ? -turn * 0.5 : 0), 1); return w;
      }
    }
    const tie = F.rope(h), pressed = danger && danger.plan.read && danger.left < 0.5; if (!tie) bound = 9;
    if (tie && bound > 8) bound = r() < p.knows ? p.late * 2 : 0.6;
    // Ropes of others: he goes to the next one whenever nothing comes, and strikes it through.
    const cord = cords.filter((c) => !c.cut).sort((a, b) => Math.hypot(a.x - h.x, a.z - h.z) - Math.hypot(b.x - h.x, b.z - h.z))[0], busy = t.stance === 'open' || soft(t);
    if (tie && who !== 'masher' && !pressed && (bound -= DT) < 0 && (tie.hauls || tie.by !== t)) { if (tie.taut || (tie.hauls && tie.t > 0.05)) w.heavy = able; else go(bearing(tie, h) / DEG); }
    else if (cord && who !== 'masher' && !pressed && !busy && able) { w.target = null; const at = bearing(h, cord) / DEG; go(at); if (Math.hypot(cord.x - h.x, cord.z - h.z) < 1.3 && h.stamina > 35) w.heavy = true; }
    else if (danger && danger.plan.read && who !== 'masher') {
      const { b, m, left, plan } = danger, pace = b.pace || 1, at = bearing(h, b) / DEG;
      if (m.line) { const q = (b.face + m.path[0] + (off(b, m) > 0 ? 90 : -90)) / DEG; if (left > 0.3) go(q); else if (left < 0.16 + plan.err && left > -0.12) { w.roll = !plan.done; go(q); if (able) plan.done = true; } }
      else if (m.parry && plan.know && build.shield?.parry && !m.grab) {
        if (!plan.done && left < 0.12 + plan.err) { w.guardPress = w.guard = true; plan.done = true; } else if (plan.done) w.guard = true; else if (dist(b) > 1) go(at, 0.3);
      } else if (style === 'guard' && build.shield && !m.grab && !m.pierce && h.stamina > m.guard * (1 - build.shield.steady)) {
        if (left < 0.45 + plan.err) w.guard = true; else if (left > 0.7 && dist(b) > reach) go(at, 0.5);
      } else if (plan.jump && !plan.done && left < plan.jump + 0.12 && left > 0.1) { w.roll = true; go(at + plan.side * 1.75); if (able) { plan.done = true; danger.run.early = true; }
      } else if (plan.clock ? left + comes(b, m).at - m.hit < early(m, 1) + plan.err : (comes(b, m).at - b.t) / pace < early(m, pace) + plan.err && (comes(b, m).at - b.t) / pace > -0.12) {
        const wide = m.arc >= 150 || m.dir;
        w.roll = !plan.done; go(at + (wide ? Math.PI : m.inner && dist(b) < 4 ? 0.2 : plan.side * 1.75)); if (able) plan.done = true;
      } else if (left > 0.35 && m.arc >= 150) go(at + Math.PI);
    } else {
      const m = mv(t), pace = t.pace || 1, rest = m ? (m.free - t.t) / pace : 0, left = m ? (m.hit - t.t) / pace : 9;
      const s = SORTS[t.sort], behind = Math.abs(angle(bearing(t, h) - t.face)) > 100;
      const plate = s.plate && t.stance !== 'down' && t.stance !== 'open' && !(m && m.open) && behind;
      const breath = h.stamina > (first.cost ?? 18) + 4;
      const lump = lumps.find((l) => !l.gone && Math.hypot(l.x - h.x, l.z - h.z) < 6);
      if (who === 'masher') { if (gap > reach) go(to); else if (h.stamina > 5) w.light = true; }
      else {
        const calm = !danger || danger.left > 1.1, open = soft(t) || waited > 4 || (t.stance === 'idle' && r() < 0.03 && !(shut(t) && p.knows > r()));
        const leave = t.sort === 'tethered' && m && m.id === 'stonefall' && t.t > 1.85 && p.knows > r() * 0.9;
        if (h.hp < h.hpMax * 0.5 && h.drinks > 0 && calm && (gap > 3.4 || (rest > 1.5 && m && t.t > m.miss))) w.drink = true;
        else if (h.hp < h.hpMax * 0.35 && h.drinks > 0 && gap < 3.6 && !soft(t)) go(to + Math.PI);
        else if (leave) go(to + Math.PI);
        else if (lump && calm && !soft(t)) go(Math.atan2(lump.x - h.x, lump.z - h.z));
        else if (gap > (open ? reach : reach + 0.6)) go(to, open ? 1 : 0.8);
        else if (gap < near && !soft(t)) go(to + Math.PI, 0.8);
        else if (open && !plate && breath) { if (rest > build.moves.heavy.free + 0.3 && h.stamina > (build.moves.heavy.cost ?? 30) + 10 && t.stance !== 'open') w.heavy = true; else w.light = true; }
        // Whoever stands there and has noticed nothing, or cannot be walked round, is struck on the lead: it wakes him.
        else if (plate) { if (++round % 260 > 200) w.light = true; else go(to + 1.7); }
        // The door swings open for a blow: whoever knows that strikes in once and is gone before it bites.
        else if (m?.bare && s.plate?.front && left > first.hit + 0.35 && left < 9 && !shut(t) && danger?.plan.know && breath) { if (gap > reach) go(to); else w.light = true; }
        else if (left < 9 && left > 0.2 && danger?.plan.greed && breath) w.light = true;
        else { if (r() < 0.004) side = -side; go(to + 1.6 * side, 0.4); }
      }
    }
    // What is thrown: from afar as long as they hold in the foe and he has any weight; close by only the quick stabs. STYLE=far keeps away and never does anything else.
    if (build.thrown) {
      w.heavy = false; const ok = field.weight >= build.thrown.price && (style === 'far' || F.stuckIn(t) < build.thrown.most);
      if (!danger && able && !w.roll && ok && gap > 2.2) { w.x = w.z = 0; w.light = false; w.heavy = true; }
      else if (style === 'far' && !w.roll) { w.light = false; if (!danger) go(to + (gap < 5 ? Math.PI : 1.6 * side), 0.9); }
    }
    // A weapon with its own beat: he waits for it, as well as he can.
    const own = h.stance === 'act' ? build.moves[h.move] : null;
    if (own?.beat && w.light && who !== 'masher') { if (h.t < beat.t) beat.err = (r() * 2 - 1) * p.late * 1.6; beat.t = h.t; if (h.t < (own.next ?? own.free) + beat.err) w.light = false; }
    return w;
  };
}

export function play(kinds, who, seed, d, { picks = true, seconds = 480, style = 'roll', cords: many = 0 } = {}) {
  const r = rnd(seed), boss = kinds.some((k) => SORTS[k].boss);
  let build = G.build(d), stale = false;
  const lumps = [], field = new Yard(build, SORTS, [], seed + 7, boss ? 12 : 9), h = field.hero; field.weight = d.weight;
  kinds.forEach((k, i) => field.call(k, { x: (i - (kinds.length - 1) / 2) * 2.2, y: 0, z: (boss ? 7 : 6) + (k === 'hookarm' ? 2 : 0) }, 180));
  // Ropes of others round the middle, two and two.
  const cords = Array.from({ length: many }, (_, i) => { const a = (Math.floor(i / 2) * 120 + (i % 2 ? 100 : 60)) / DEG; return { x: Math.sin(a) * 5, y: 0, z: 7 + Math.cos(a) * 4.5, cut: false }; });
  field.cords = cords;
  const pack = new Pack(SORTS, rnd(seed + 11)), mind = fighter(who, style, r), out = { rolls: 0, taken: 0, blows: 0, opened: 0, roped: 0, freed: 0, hits: {}, spent: 0 };
  let was = '';
  const end = (won) => ({ won, s: field.now, hp: h.hp, drinks: h.drinks, weight: d.weight, ...out });
  while (field.now < seconds) {
    const up = field.foes.filter((b) => b.stance !== 'dead');
    if (h.stance === 'dead' || h.hp <= 0) return end(false);
    if (!up.length || up.every((b) => SORTS[b.sort].last && b.hp <= 1)) return end(true);
    const orders = pack.step(DT, h, field.foes, field);
    if (field.foes.some((b) => orders.get(b.id)?.ends)) return end(true);
    const w = mind({ field, h, up, build, lumps: picks ? lumps : [], cords });
    for (const b of field.foes) for (let i = 0; i < (orders.get(b.id)?.drop ?? 0); i++) { const a = r() * 6.28; lumps.push({ x: b.x + Math.sin(a) * 2.4, z: b.z + Math.cos(a) * 2.4, n: gear.lump, gone: false }); }
    field.step(w, orders); F.fly(field, DT);
    const cuts = h.stance === 'act' && h.move === 'heavy' ? build.moves.heavy : null;
    if (cuts && h.t >= cuts.hit) for (const c of cords) if (!c.cut && Math.hypot(c.x - h.x, c.z - h.z) < 1.9) { c.cut = true; out.cut = (out.cut ?? 0) + 1; }
    for (const l of lumps) if (!l.gone && picks && Math.hypot(l.x - h.x, l.z - h.z) < 0.9) { l.gone = true; d = { ...d, weight: d.weight + l.n }; stale = true; field.weight = d.weight; }
    // What was taken off him, or thrown, he no longer carries.
    if (field.weight !== d.weight) { d = { ...d, weight: field.weight }; stale = true; }
    if (stale && h.stance === 'idle') { build = G.build(d); field.weight = d.weight; F.refit(h, build); stale = false; }
    if (h.busy === 'roll' && was !== 'roll') out.rolls++;
    was = h.busy;
    for (const n of field.take()) {
      if (n.t === 'hit' && n.who === h) { out.taken += n.damage; const k = n.by ? n.by.sort + '.' + (n.by.move || '?') : '?'; out.hits[k] = (out.hits[k] ?? 0) + 1; }
      if (n.t === 'hit' && n.who !== h) out.blows++;
      if (n.t === 'opened-up' && n.who !== h) out.opened++;
      if (n.t === 'roped') out.roped++; if (n.t === 'rope-cut') out.freed++;
    }
  }
  return end(false);
}

if (process.argv[1].endsWith('check-play.mjs')) {
  const stats = JSON.parse(process.env.STATS ?? '{}'), more = { stats, up: +(process.env.UP ?? 0), cut: process.env.CUT ?? '', done: (process.env.DONE ?? '').split(',').filter(Boolean), flask: process.env.FLASK ? { more: +process.env.FLASK.split(',')[0], better: +process.env.FLASK.split(',')[1] } : undefined, clothes: process.env.WEAR ?? 'rags', shield: process.env.SHIELD ?? 'lid' }, picks = process.env.PICKS !== '0', runs = +(process.argv[2] ?? 40), foes = process.argv[3], arm = process.argv[4], carried = process.argv[5];
  const sets = foes ? [foes.split('+')] : [['tethered'], ['leadback'], ['hookarm'], ['tethered', 'tethered'], ['leadback', 'hookarm'], ['swallower']];
  const arms = arm ? [arm] : Object.keys(blows.arms).filter((k) => gear.weapons[k]), loads = carried !== undefined ? [+carried] : [0, 25, 50];
  for (const set of sets) for (const a of arms) for (const weight of loads) for (const style of (process.env.STYLE ?? 'roll,guard').split(',')) {
    let line = `${set.join('+').padEnd(20)} ${a.padEnd(6)} ${String(weight).padStart(2)} ${G.build(deeds(a, { ...more, weight })).load.padEnd(7)} ${style.padEnd(5)}`;
    for (const who of Object.keys(WHO)) {
      const l = Array.from({ length: runs }, (_, i) => play(set, who, 1000 + i * 37, deeds(a, { ...more, weight }), { style, picks, cords: +(process.env.CORDS ?? 0) }));
      const won = l.filter((x) => x.won), mean = (q, f) => (q.length ? q.reduce((n, x) => n + f(x), 0) / q.length : 0);
      line += `| ${who} ${String(Math.round(won.length / runs * 100)).padStart(3)}% ${mean(won.length ? won : l, (x) => x.s).toFixed(0).padStart(3)}s ${mean(l, (x) => x.blows).toFixed(0).padStart(2)}b o${mean(l, (x) => x.opened).toFixed(1)} d${mean(won, (x) => x.drinks).toFixed(1)} `;
      if (l.some((x) => x.roped)) line += `tied ${mean(l, (x) => x.roped).toFixed(1)}/${mean(l, (x) => x.freed).toFixed(1)} `;
      if (process.env.WHY && who === process.env.WHY) { const all = {}; for (const x of l) for (const [k, v] of Object.entries(x.hits)) all[k] = (all[k] ?? 0) + v; line += JSON.stringify(all); }
    }
    console.log(line);
  }
}
