// The whole game without a picture: node games/subgame/soulwork/check-world.mjs
// It wakes in the pit, takes what lies there, climbs, fights, dies, comes back for its weight, rests, saves and goes on.
import { registerHooks } from 'node:module';
registerHooks({ resolve(spec, ctx, next) { return next(spec.startsWith('.') && !/\.(ts|mjs|json)$/.test(spec) ? spec + '.ts' : spec, ctx); } });
const { parts } = await import('./parts.ts'), { World, fresh, still } = await import('./world.ts'), gear = await import('./gear/gear.ts');
const { STEALS } = await import('./foes/pack.ts');
const get = async (n) => (await import(`./content/${n}.ts`)).default;
const areas = await get('areas'), all = () => parts({ gear: tables[0], blows: tables[1], foes: tables[2] }), tables = [await get('gear'), await get('blows'), await get('foes')];
let faults = 0, checks = 0; const ok = (v, what) => { checks++; if (!v) { faults++; console.log('FAULT', what); } };
const DEG = 180 / Math.PI, flat = (a, b) => Math.hypot(a.x - b[0], a.z - b[2]);
const begin = (deeds) => { const p = all(); return new World(p, [areas[0]], deeds ?? { ...fresh(''), ...gear.freshGear() }); };
const news = []; const run = (w, seconds, wish = () => ({})) => { for (let i = 0; i < seconds * 60; i++) { w.step({ ...still(), ...wish(w, i) }); news.push(...w.take()); } };
const to = (at, more = {}) => (w) => { const h = w.hero, d = flat(h, at); return { x: (at[0] - h.x) / Math.max(1, d), z: (at[2] - h.z) / Math.max(1, d), ...more }; };
const had = (t) => news.some((n) => n.t === t);
const teleport = (w, at, face = 0) => { w.walk.put(w.hero, at[0], at[1], at[2], face); w.foes = []; run(w, 0.4); };

{ // Waking and walking
  const w = begin(), h = w.hero, s = areas[0].start ?? [0, 0, 0];
  ok(Math.hypot(h.x - s[0], h.z - s[2]) < 0.5 && Math.abs(h.y - s[1]) < 0.5, 'wakes at the start');
  ok(w.here === areas[0].id, 'knows its area'); ok(h.hp === h.hpMax && h.drinks > 0, 'is whole');
  run(w, 1, () => ({ z: 1 })); ok(Math.hypot(h.x - s[0], h.z - s[2]) > 2, 'walks');
}
{ // Where a ladder or a lift ends on the ground of another area it has to say which (`to`), or he gets there before that ground does and falls
  const { Land } = await import('./map/ground.ts');
  for (const a of areas) { const own = new Land([a], []); for (const l of a.links) if (!l.to) for (const [x, y, z] of [l.low, l.high]) ok([[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]].some(([u, v]) => Math.abs((own.floorAt(x + u, z + v, y + 0.5) ?? 1e9) - y) < 1), `${l.id} ends at ${[x, y, z]} on no ground of ${a.id} and has no 'to'`); }
}
{ // A ladder, up and down
  const w = begin(), h = w.hero, l = areas[0].links.find((q) => q.kind === 'ladder' && !q.first); w.all = []; teleport(w, [l.low[0], l.low[1], l.low[2]]); ok(w.near?.what === 'ladder', 'sees the ladder');
  run(w, 1 / 60, () => ({ use: true })); ok(h.way === 'climb', 'is on the ladder');
  const a = l.yaw / DEG; run(w, 12, () => (h.way === 'climb' ? { x: Math.sin(a), z: Math.cos(a) } : {})); ok(h.way === 'ground' && Math.abs(h.y - l.high[1]) < 0.6, 'is at the top: ' + h.y);
  run(w, 0.3); run(w, 1 / 60, () => ({ use: true })); run(w, 12, () => (h.way === 'climb' ? { x: -Math.sin(a), z: -Math.cos(a) } : {})); ok(Math.abs(h.y - l.low[1]) < 0.6, 'is down again: ' + h.y);
}
{ // Lifts
  for (const l of areas[0].links.filter((q) => q.kind === 'lift' && !q.self)) {
    const w = begin(), h = w.hero; w.all = []; w.deeds.weight = 400; w.changed(); teleport(w, l.high); ok(w.near?.what === 'lift', 'sees the lift ' + l.id);
    run(w, 1 / 60, () => ({ use: true })); run(w, 16); ok(Math.abs(h.y - l.low[1]) < 0.6, `rides ${l.id} down: ${h.y}`);
    run(w, 1 / 60, () => ({ use: true })); run(w, 16); ok(Math.abs(h.y - l.high[1]) < 0.6, `rides ${l.id} up: ${h.y}`);
  }
}
{ // Long lifts take some twelve seconds, and one is let go first without the hero
  for (const c of areas.slice(1)) for (const l of c.links.filter((q) => q.kind === 'lift' && q.needs === undefined && !q.one)) for (const alone of [false, true]) {
    const w = begin(); w.add([c]); const h = w.hero, k = c.links.indexOf(l), own = { ...l, ...(alone ? { alone: true, first: 'high' } : { first: undefined, alone: undefined }) }; c.links[k] = own; w.all = []; w.lifts.set(l.id, 1); w.deeds.bag.rule = 1; teleport(w, l.high); w.all = []; news.length = 0;
    run(w, 1 / 60, () => ({ use: true })); let s = 0;
    if (alone) { run(w, 1); ok(had('opened') && Math.abs(h.y - l.high[1]) < 0.6 && h.way === 'ground' && w.lifts.get(l.id) === 0, `lets ${l.id} go and stays`); run(w, 1 / 60, () => ({ use: true })); run(w, 16); ok(w.lifts.get(l.id) === 1 && Math.abs(h.y - l.high[1]) < 0.6, 'calls it up: ' + w.lifts.get(l.id)); run(w, 1 / 60, () => ({ use: true })); }
    while (h.way === 'lift' && s < 40) { run(w, 0.1); s += 0.1; } ok(Math.abs(h.y - l.low[1]) < 0.6 && s > 8 && s < 13.5, `rides ${l.id} down: ${h.y.toFixed(1)} after ${s.toFixed(1)} s`); c.links[k] = l;
  }
}
{ // One that runs a single time carries him there, and never again
  for (const c of areas) for (const l of c.links.filter((q) => q.kind === 'lift' && q.one)) { const w = begin(), h = w.hero, from = l.first === 'high' ? l.high : l.low, to = l.first === 'high' ? l.low : l.high; w.add([c]); w.all = []; teleport(w, from); w.all = []; run(w, 1 / 60, () => ({ use: true })); ok(h.way === 'ground' && !w.did(l.id), `${l.id} waits for what lies behind`); w.add(areas.filter((q) => q.id === l.to)); w.all = []; run(w, 1); let s = 0; while (h.way === 'lift' && s < 60) { run(w, 0.1); s += 0.1; } ok(Math.abs(h.y - to[1]) < 0.8, `rides ${l.id} once: ${h.y.toFixed(1)} after ${s.toFixed(1)} s`); ok(w.did(l.id), `${l.id} is done with`); { const out = Math.hypot(h.x - to[0], h.z - to[2]); ok(out > 0.7 && out < 1.3 && w.near?.id !== l.id, `${l.id}: he stands before the chair, not in it: ${out.toFixed(2)}`); } teleport(w, from); w.all = []; news.length = 0; run(w, 1 / 60, () => ({ use: true })); run(w, 2); ok(h.way === 'ground' && w.near?.id !== l.id, `${l.id} does not run again and does not ask to`); }
}
{ // Lifts let go once wait below after a rest, one never let go stays above
  const c = areas.find((a) => a.id === 'pillar'), low = c?.links.filter((l) => l.kind === 'lift' && l.first === 'high') ?? [];
  if (low.length > 1) { const w = begin(); w.add([c]); const r = c.rests[0]; w.all = []; w.deeds.done.push(low[0].id); w.deeds.lit.push(r.id); teleport(w, [r.at[0] + 1.2, r.at[1], r.at[2]]); w.all = []; run(w, 1 / 60, () => ({ use: true })); ok(w.hero.way === 'still' && w.lifts.get(low[0].id) === 0 && w.lifts.get(low[1].id) === 1, `lifts after a rest: ${w.hero.way} ${w.lifts.get(low[0].id)} ${w.lifts.get(low[1].id)}`); }
}
{ // The lines foes draw lie on the ground, sloping or in steps
  const { lay } = await import('./lines.ts'), at = (f) => lay({ floorAt: (x, z) => f(z) }, 0, f(0), 0, 0, 9.5, 0.4), over = (f, q) => { for (let k = 0; k <= 9.5; k += 0.2) { const d = q.y + q.rise * k - f(k); if (d < 0.02 || d > 0.45) return false; } return true; };
  for (const [name, f] of [['flat', () => 3], ['a slope', (z) => 3 + z * 0.08], ['stairs', (z) => 3 + Math.floor(z / 0.4) * 0.17], ['down stairs', (z) => 3 - Math.floor(z / 0.4) * 0.17]]) { const q = at(f); ok(over(f, q), `a line on ${name}: ${JSON.stringify(q)}`); }
  const w = begin(); if (areas[2]) { w.add([areas[2]]); const g = w.ground, y = g.floorAt(-9, 17.5, 83.3); for (let a = 0; a < 360; a += 30) { const q = lay(g, -9, y, 17.5, a, 6, 0.4); let bad = 0; for (let k = 0; k <= 6; k += 0.3) { const f = g.floorAt(-9 + Math.sin(a / DEG) * k, 17.5 + Math.cos(a / DEG) * k, y + 1); if (f !== null && Math.abs(f - y) < 1.2 && q.y + q.rise * k < f + 0.005) bad++; } ok(!bad, `a line at 83 m towards ${a}: ${bad} places under the floor`); } }
}
{ // Taking a sword, dying with weight, coming back for it
  const w = begin(), h = w.hero, i = areas[0].items.find((q) => q.item === 'sword'); w.all = []; teleport(w, i.at); ok(w.near?.what === 'item', 'sees the sword'); run(w, 1 / 60, () => ({ use: true })); ok(w.deeds.bag.sword === 1, 'has the sword');
  w.deeds = gear.wear(w.deeds, 'right', 'sword'); w.changed(); w.weight = 30; news.length = 0; run(w, 0.5); const at = [h.x, h.y, h.z];
  h.hp = 1; const f = w.call('tethered', { x: h.x, y: h.y, z: h.z + 2.5 }, 180); w.foes = [f]; run(w, 30); ok(w.dead > 0, 'dies'); ok(had('dropped') && w.deeds.drop?.weight === 30 && w.deeds.weight === 0, 'leaves its weight');
  ok(w.deeds.drop && Math.hypot(w.deeds.drop.at[0] - at[0], w.deeds.drop.at[2] - at[2]) < 6, 'near where it fell');
  w.wake(); ok(!w.dead && h.hp === h.hpMax && h.stance === 'idle', 'wakes whole'); w.all = []; teleport(w, w.deeds.drop.at); ok(w.near?.what === 'weight', 'sees the heap'); run(w, 1 / 60, () => ({ use: true })); ok(w.deeds.weight === 30 && !w.deeds.drop, 'has it back');
}
{ // The lamp, and the save
  const r = areas[0].rests[0], w = begin(); w.all = []; teleport(w, [r.at[0] + 1.2, r.at[1], r.at[2]]); run(w, 1 / 60, () => ({ use: true })); ok(w.deeds.lit.includes(r.id), 'the lamp burns');
  w.hero.hp = 20; w.hero.drinks = 0; run(w, 1 / 60, () => ({ use: true })); ok(w.hero.way === 'still' && w.hero.hp === w.hero.hpMax && w.hero.drinks > 0, 'rests'); ok(w.all.length > 5, 'all stand again'); w.free(); run(w, 0.5);
  const d = w.keep(), v = begin(d); ok(Math.hypot(v.hero.x - w.hero.x, v.hero.z - w.hero.z) < 1 && v.hero.drinks === w.hero.drinks, 'goes on where it stood');
}
{ // Falls: a little, a lot, into nothing
  const w = begin(), h = w.hero; w.all = []; const s = areas[0].floors.find((f) => f.look === 'planks' && f.bears !== undefined);
  if (s) { const x = (s.p[0][0] + s.p[1][0]) / 2, z = (s.p[0][1] + s.p[2][1]) / 2; w.deeds.weight = 400; w.changed(); teleport(w, [x, s.p[0][2], z]); news.length = 0; run(w, 6); ok(had('broke'), 'the board breaks under him'); ok(w.dead > 0, 'and he dies below'); w.wake(); ok(!w.gone.size, 'the board is there again'); }
}
{ // What comes down from above strikes whoever stands there; the first soon after he came
  const land = { ...areas[0], falls: [{ id: 'x', at: [0, 0, -136], r: 1.6, first: true }] }, w = new World(all(), [land], { ...fresh(''), ...gear.freshGear() }), h = w.hero; w.all = []; w.walk.put(h, 0.4, 0, -136, 0); w.foes = []; news.length = 0;
  run(w, 1); ok(w.falls.length === 1 && w.falls[0].at > w.now, 'the shadow is there first'); run(w, 3); ok(had('crashed') && h.hp < h.hpMax, 'it lands on him'); ok(!w.falls.length, 'and is over');
}
{ // The heap is carried off, laid down where the bearer dies, and lies in its old place after a rest
  if (tables[2].rummager && STEALS) {
    const w = begin(), h = w.hero; w.all = []; teleport(w, [0, 0, -136]); w.deeds.weight = 40; w.layDown(1); ok(!!w.heap, 'a heap lies there'); const at = [...w.deeds.drop.at]; w.walk.put(h, 0, 0, -126, 180);
    const off = () => { const f = w.call('rummager', { x: 3, y: 0, z: -137 }, 180); w.all = [f]; w.foes = [f]; run(w, 0.1); w.parts.rouse(f); news.length = 0; run(w, 12, () => { h.hp = h.hpMax; return {}; }); return f; };
    const f = off(); ok(w.bearer === f && !w.heap && had('carried-off'), 'it takes the heap'); f.x += 2; f.hp = 0; f.stance = 'dead'; w.tell({ t: 'died', who: f, by: h }); ok(!w.bearer && Math.hypot(w.deeds.drop.at[0] - f.x, w.deeds.drop.at[2] - f.z) < 0.1 && w.deeds.drop.weight === 40, 'the heap lies where it fell');
    w.deeds.drop.at = at; off(); ok(!!w.bearer, 'and again'); w.wake(); ok(!w.bearer && w.deeds.drop.at[0] === at[0] && w.deeds.drop.weight === 40, 'after a rest it lies in its old place');
  }
}
{ // The boss: the mist shuts, he loses, it stands again; it is beaten, the way is free
  const r = areas[0].rooms[0], w = begin(), h = w.hero, b = w.all.find((f) => w.place(f)?.room === r.id); w.all = [b]; ok(!!b, 'there is a boss');
  const mx = r.p.reduce((n, c) => n + c[0], 0) / r.p.length, mz = r.p.reduce((n, c) => n + c[1], 0) / r.p.length; w.walk.put(h, mx, b.y, mz, 0); run(w, 0.5); ok(w.room?.id === r.id, 'the mist is shut');
  h.hp = 1; run(w, 25); ok(w.dead > 0, 'the boss wins'); w.wake(); ok(!w.room, 'the mist is open again');
  const c = w.all.find((f) => w.place(f)?.room === r.id); w.all = [c]; w.walk.put(h, mx, c.y, mz, 0); run(w, 0.5); news.length = 0; c.hp = 0; c.stance = 'dead'; w.tell({ t: 'died', who: c, by: h }); ok(!w.room && w.did(w.place(c).id), 'the boss is down for good'); if (r.gives) ok(w.deeds.bag[r.gives] === 1, 'and leaves its thing'); w.wake(); ok(!w.all.some((f) => w.place(f)?.room === r.id), 'and does not come back');
}
{ // Talking: each talk once, the lines for afterwards, silence until he rests, what changes hands, who is gone, which foe is understood
  const { Folk } = await import('./talk.ts'), all = await get('people'), folk = new Folk(all), w = begin(), d = w.deeds, first = (who) => folk.speak(who, d)[0]?.[0], of = (who, id) => all.people[who].talks.find((t) => t.id === id); w.folk = folk; w.all = [];
  const p = areas[0].people.find((q) => q.who === 'scribe'); teleport(w, [p.at[0] + 1, p.at[1], p.at[2]]); ok(w.near?.what === 'talk', 'sees the scribe'); news.length = 0; run(w, 1 / 60, () => ({ use: true })); ok(had('talk') && w.hero.way === 'still', 'stands and listens'); w.free();
  ok(folk.cry('tethered', 'stonefall', d) === null, 'does not understand them yet'); ok(first('scribe') === of('scribe', 'scribe-first').lines[0][0], 'the first talk'); ok(!!folk.cry('tethered', 'stonefall', d) && !folk.cry('tethered', 'ropewhirl', d) && !folk.cry('leadback', 'haul', d), 'understands what was taught');
  ok(first('scribe') === of('scribe', 'scribe-first').again[0][0], 'the line for afterwards'); ok(folk.silent('scribe', d), 'then silence'); run(w, 0.1); ok(w.near?.what !== 'talk', 'no hint for the silent'); folk.rested(d); ok(!folk.silent('scribe', d), 'speaks again after a rest');
  first('bowls'); d.bag.fish = 2; ok(first('bowls') === of('bowls', 'bowls-fish').lines[0][0] && d.bag.fish === 1, 'takes one fish'); first('ahead'); ok(first('ahead') === of('ahead', 'ahead-first').lines[0][0], 'says it all once more');
  const a = areas[0].people.find((q) => q.who === 'ahead'); ok(w.there(a), 'sits there'); d.done.push('gate-swallower'); ok(!w.there(a), 'is gone after the gate'); const [ax, ay, az] = a.at; run(w, 0.5); if (areas[0].walls.some((q) => q.door === 'left-ahead')) ok(!w.ground.blocked(ax, az, ay, 0.3), 'and in nobody\'s way');
}
{ // A minute of aimless pushing about: never under the ground, never without a number
  const w = begin(), h = w.hero; let a = 0; for (let i = 0; i < 3600 * 4; i++) { if (i % 90 === 0) a = w.rnd() * 6.28; w.step({ ...still(), x: Math.sin(a), z: Math.cos(a), run: i % 400 > 250, roll: i % 97 === 0, light: i % 53 === 0, use: i % 41 === 0, heavy: i % 311 === 0 }); if (h.way === 'still') w.free(); if (w.dead > 3) w.wake(); if (![h.x, h.y, h.z, h.hp, h.stamina].every(Number.isFinite)) { ok(false, 'numbers stay numbers'); break; } } ok(true, '');
}
{ // Areas come and go (made up, map/strip.mjs): what was done there holds, nothing piles up
  const { strip, EAST, X } = await import('./map/strip.mjs'), land = strip(areas[0]), p = all(), w = new World(p, [land[0]], { ...fresh(''), ...gear.freshGear() }), h = w.hero, by = (id) => land.find((a) => a.id === id), hands = () => run(w, 1 / 60, () => ({ use: true }));
  const calm = () => { for (const f of w.foes) if (p.awake(f)) p.forget([f.id]); }, tend = () => { for (const id of w.stale()) w.remove(id); for (const id of w.wanted()) if (by(id)) w.add([JSON.parse(JSON.stringify(by(id)))]); };
  const go = (at, seconds = 9) => { h.hp = h.hpMax; w.walk.put(h, ...at, 90); for (let i = 0; i < seconds; i++) { h.hp = h.hpMax; run(w, 1); calm(); tend(); } }, s = land[0].start, spots = { a: [s[0], s[1], s[2]], b: [s[0] + EAST, s[1], s[2]], c: [X - 4, 0, 0], d: [X + 4, 0, 0] };
  w.add([by('b')]); go(spots.b); ok(w.here === 'b' && w.has('c') && w.has(land[0].id), 'b has both neighbours');
  go([X - 4, 0, 0], 2); ok(w.has(land[0].id), 'the first area lingers a little'); w.remove('d'); w.walk.put(h, X - 1.2, 0, 0, 90); news.length = 0; run(w, 0.3); hands(); ok(had('slow') && !w.did('door-cd'), 'the door waits for what is behind it'); run(w, 1); ok(!w.did('door-cd'), 'and goes on waiting');
  w.add([by('d')]); run(w, 0.2); ok(w.did('door-cd'), 'then it opens by itself'); w.remove('d'); run(w, 3, to([X + 6, 0, 0])); ok(h.x < X && !w.dead, 'nobody passes the open door while nothing is behind it: ' + h.x); w.add([JSON.parse(JSON.stringify(by('d')))]); run(w, 3, to([X + 6, 0, 0])); ok(h.x > X + 3, 'then he passes');
  const c1 = w.all.find((f) => f.key === 'c-1'); c1.hp = 0; c1.stance = 'dead'; w.tell({ t: 'died', who: c1, by: h }); go([X - 20, 0, 4]); w.walk.put(h, X - 20, 0, 4.4, 0); run(w, 0.3); hands(); ok(w.did('c-item'), 'took something'); w.deeds.drop = { weight: 12, at: [X - 25, 0, 0] };
  go(spots.c); go(spots.b); go(spots.a); ok(w.areas.map((a) => a.id).sort().join() === [land[0].id, 'b'].sort().join(), 'far back only two are there: ' + w.areas.map((a) => a.id)); ok(!w.all.some((f) => f.key.startsWith('c-') || f.key.startsWith('d-')), 'and none of their foes');
  go(spots.b); go(spots.c); ok(!w.all.some((f) => f.key === 'c-1') && w.all.some((f) => f.key === 'c-2'), 'who was struck down stays down, the other stands'); ok(w.did('door-cd') && !w.ground.blocked(X, 0, 0, 0.3), 'the door is still open'); ok(w.did('c-item'), 'what was taken is gone');
  w.walk.put(h, X - 25, 0, 0.5, 0); run(w, 0.3); ok(w.near?.what === 'weight', 'the heap still lies there'); hands(); ok(w.deeds.weight >= 12 && !w.deeds.drop, 'and is taken up'); w.weight = 0;
  w.walk.put(h, X - 10, 0, -6.6, 180); run(w, 0.3); hands(); run(w, 0.2); hands(); ok(w.all.some((f) => f.key === 'c-1'), 'after a rest it stands again'); w.free(); ok(w.deeds.restArea === 'c', 'the lamp is in c');
  go(spots.b); go(spots.a); ok(!w.has('c'), 'c is gone'); h.hp = 0; h.stance = 'dead'; h.t = 0; run(w, 0.5); ok(w.dead > 0 && w.wanted()[0] === 'c', 'dead, he asks for the area of his lamp first'); w.add([JSON.parse(JSON.stringify(by('c')))]); w.wake(); ok(w.here === 'c' && Math.abs(h.x - X + 10) < 3, 'and wakes there'); for (const id of w.stale(true)) w.remove(id); ok(!w.has(land[0].id) && w.has('b'), 'the first area went at once');
  let most = 0; const count = () => w.places.size + w.all.length + w.ground.uprights.length + w.areas.length; go(spots.b); go(spots.a); const first = count(); for (let i = 0; i < 30; i++) for (const k of ['b', 'c', 'd', 'c', 'b', 'a']) { go(spots[k], 9); most = Math.max(most, w.areas.length); }
  ok(count() === first, `thirty times there and back: ${first} things before, ${count()} after`); ok(most <= 3, 'never more than three areas at rest: ' + most);
}
{ // Sounds: whatever a kind of foe is heard with is there where it stands
  const { saysOf, VOICES, VOICED, voices } = await import('./sound/ear.ts'), { SOUNDS } = await import('./sounds.ts'), sorts = await get('foes'), files = (n) => Object.keys(SOUNDS).filter((k) => k.replace(/\d+$/, '') === n || k === n), miss = [];
  for (const [kind, s] of Object.entries(sorts)) { const own = voices(kind); for (const m of Object.keys(s.moves)) for (const [n] of saysOf(kind, m) ?? []) if (!files(n).length || files(n).some((f) => VOICED.includes(f) && !own.includes(f))) miss.push(`${kind} ${m} ${n}`); for (const n of VOICES[kind] ?? []) if (!files(n).length) miss.push(n); }
  // Whoever stands nowhere yet may still wait for his voice.
  const here = new Set(areas.flatMap((a) => a.foes.map((f) => f.kind))), now = miss.filter((m) => here.has(m.split(' ')[0]) || !m.includes(' '));
  ok(!now.length, 'sounds of foes missing: ' + now.join(', ')); if (miss.length > now.length) console.log('still without a voice: ' + miss.filter((m) => !now.includes(m)).join(', '));
}
console.log(`${checks} checks, ${faults} faults`); process.exit(faults ? 1 : 0);
