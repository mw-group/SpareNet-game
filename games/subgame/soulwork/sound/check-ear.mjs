// Lets the real fights and the real land be heard without a screen: node games/subgame/soulwork/sound/check-ear.mjs [folder for the logs]
// Every name must be there, a blow must be heard when it lands, no moment may be a heap of noise. With a folder it writes
// what sounded when, and mix.py makes a file out of it that one can listen to.
import { writeFileSync } from 'node:fs';
const P = await import('../gear/check-play.mjs'), G = await import('../gear/gear.ts'), F = await import('../fight/index.ts');
const { Yard } = await import('../fight/yard.ts'), { Pack } = await import('../foes/pack.ts'), { Ear, LATER_HEARD, VOICES, DOES, placed, saysOf, voices } = await import(process.env.EAR ?? './ear.ts'), { SOUNDS, MUSIC } = await import('../sounds.ts');
const { parts } = await import('../parts.ts'), { World, fresh, still } = await import('../world.ts');
const get = async (n) => (await import(`../content/${n}.ts`)).default;
const [areas, gears, blows, SORTS] = await Promise.all(['areas', 'gear', 'blows', 'foes'].map(get)), DT = 1 / 60, folder = process.argv[2];
let faults = 0, checks = 0; const ok = (v, what) => { checks++; if (!v) { faults++; console.log('FAULT', what); } };

/** Stands in for the engine: writes down what is played, and when. `gone` is what is not in memory: at first all that comes later,
 *  but not the voices of the foes that are there. A released sound stays silent; music and loops fetch themselves. */
function listener(kinds = []) {
  const log = [], loops = [], here = [...kinds.flatMap(voices), ...areas.filter((a) => a.foes.some((f) => kinds.includes(f.kind))).flatMap((a) => placed(a.id)), ...kinds.flatMap((k) => (['gatherer', 'knotter', 'inverted', 'sweeper'].includes(k) ? placed('high') : []))], gone = new Set(LATER_HEARD.filter((n) => !here.includes(n))); let t = 0, song = null;
  const ctx = { load: async (names) => { for (const n of names) gone.delete(n); }, release: (names) => { for (const n of names) { ok(n !== song && !loops.some((l) => l.n === n && l.to === null), 'let go while it is heard: ' + n); gone.add(n); } }, audio: {
    play: (n, o = {}) => { ok(SOUNDS[n], 'no sound ' + n); ok(!gone.has(n), 'played, but not in memory: ' + n); ok(!(o.volume > 1) && o.volume > 0, `volume of ${n}: ${o.volume}`); log.push({ t, n, v: o.volume ?? 1, r: o.rate ?? 1 }); },
    music: (n, o = {}) => { song = n; gone.delete(n); ok(n === null || MUSIC[n], 'no music ' + n); log.push({ t, music: n, v: o.volume ?? 1, fade: o.fade ?? 0 }); },
    loop: (n, o = {}) => { gone.delete(n); ok(SOUNDS[n], 'no loop ' + n); const l = { n, from: t, to: null, line: [], volume: o.volume ?? 1, rate: 1, playing: true, stop() { l.to ??= t; } }; loops.push(l); ok(loops.filter((q) => q.to === null).length <= 8, 'more than 8 loops'); return l; },
    echo: (e, fade = 1.5) => { ok(!e || e.seconds > 0 && e.level > 0 && e.level <= 4, 'echo'); log.push({ t, echo: e, fade }); },
  } };
  return { ctx, log, loops, gone, at: (now) => { t = now; for (const l of loops) if (l.to === null && (!l.line.length || Math.abs(l.line.at(-1)[1] - l.volume) > 0.01)) l.line.push([+t.toFixed(2), +l.volume.toFixed(3)]); } };
}
const keep = (name, q, seconds) => { if (folder) writeFileSync(`${folder}/${name}.json`, JSON.stringify({ seconds, log: q.log, loops: q.loops })); };

/** What was heard in any of the fights. */
const all = new Set();
for (const [kind, s] of Object.entries(SORTS)) {
  const own = voices(kind), files = (n) => Object.keys(SOUNDS).filter((f) => f === n || f.replace(/\d+$/, '') === n), later = new Set(Object.keys(VOICES).flatMap(voices));
  for (const n of VOICES[kind] ?? []) ok(files(n).length, `${kind}: no file ${n}`);
  for (const [m, mv] of Object.entries(s.moves)) { const says = saysOf(kind, m); ok(says, `${kind} ${m}: nothing is heard before it`); for (const [n, before, , rate = 1] of says ?? []) { ok(files(n).length && files(n).every((f) => own.includes(f) || !later.has(f)), `${kind} ${m}: ${n} is not fetched with it`); ok(before === 9 || mv.hit - before / rate >= -0.02, `${kind} ${m}: ${n} would begin before the move`); } }
}

function fight(name, kinds, who, seed, weapon, style) {
  const r = P.rnd(seed), boss = kinds.some((k) => SORTS[k].boss), d = P.deeds(weapon, {}), build = G.build(d), field = new Yard(build, SORTS, [], seed, boss ? 12 : 9), h = field.hero;
  kinds.forEach((k, i) => field.call(k, { x: (i - (kinds.length - 1) / 2) * 2.2, y: 0, z: 7 }, 180));
  const pack = new Pack(SORTS, P.rnd(seed + 11)), mind = P.fighter(who, style, r), q = listener(kinds), lamps = [];
  const heard = Object.assign(field, { areas: [{ doors: [], links: [], lamps }], deeds: d, boss: boss ? field.foes[0] : null, lifts: new Map(), parts: { phase: (b) => pack.phase(b.id) } }), ear = new Ear(q.ctx, heard);
  if (boss) ear.tell({ t: 'room', room: 'x', boss: field.foes[0] });
  const lands = []; let end = 0;
  while (field.now < 240 && (!end || field.now < end + 12)) {
    const up = field.foes.filter((b) => b.stance !== 'dead'), over = !up.length || h.stance === 'dead'; if (over && !end) end = field.now;
    const orders = pack.step(DT, h, field.foes, field), w = over ? still() : mind({ field, h, up, build, lumps: [] });
    for (const f of field.foes) { const n = orders.get(f.id)?.drop; if (n) ear.tell({ t: 'shed', who: f, count: n }); }
    field.step(w, orders); q.at(field.now);
    for (const n of field.take()) { ear.tell(n); if (n.t === 'swing' && n.who === h) lands.push(field.now); if (n.t === 'died' && SORTS[n.who.sort]?.boss) { ear.tell({ t: 'weight', count: 60 }); ear.tell({ t: 'won', room: 'x', boss: n.who }); } else if (n.t === 'died' && n.who !== h) ear.tell({ t: 'weight', count: 3 }); }
    ear.update(DT, false);
  }
  for (const l of q.log) if (l.n) all.add(l.n); for (const l of q.loops) all.add(l.n);
  // The air of every blow of the hero is heard before it lands, the loudest of it about when it lands.
  const air = q.log.filter((l) => /^swing|-air/.test(l.n ?? '')); for (const t of lands) ok(air.some((l) => t - l.t > -0.02 && t - l.t < (l.n.startsWith('maul-air') ? 0.62 : 0.2)), `blow at ${t.toFixed(2)} without air in ${name}`);
  let most = 0; const s = q.log.filter((l) => l.n); for (const a of s) most = Math.max(most, s.filter((b) => b.t >= a.t && b.t < a.t + 0.25).length); ok(most <= (kinds.length > 2 ? 8 : 7), `${name}: ${most} sounds within a quarter of a second`);
  console.log(`${name}: ${end.toFixed(0)} s, ${h.stance === 'dead' ? 'lost' : 'won'}, ${s.length} sounds (${(s.length / field.now).toFixed(1)} a second, at most ${most} in 0.25 s), music ${q.log.filter((l) => 'music' in l).map((l) => l.music ?? 'none').join(' ')}`);
  keep(name, q, field.now); return h.stance !== 'dead';
}
for (const [name, ...of] of [['one-tethered', ['tethered'], 'usual', 5, 'sword', 'roll'], ['leadback', ['leadback'], 'usual', 9, 'sword', 'guard'], ['maul-tethered', ['tethered'], 'usual', 5, 'maul', 'roll'], ['pole-tethered', ['tethered'], 'usual', 5, 'pole', 'guard'], ['hook-and-tethered', ['hookarm', 'tethered'], 'skilled', 4, 'sword', 'guard']]) fight(name, ...of);
for (let s = 1; s < 12; s++) if (fight('swallower', ['swallower'], 'skilled', s * 31, 'sword', 'roll')) break;
for (const [name, kinds, style] of [['shutin', ['shutin'], 'roll'], ['catcher', ['catcher'], 'roll'], ['rummagers', ['rummager', 'rummager', 'rummager'], 'roll'], ['leaner', ['leaner'], 'roll'], ['recarver', ['recarver'], 'roll'], ['caller', ['caller', 'tethered'], 'roll'], ['strikers', ['striker', 'striker'], 'roll'], ['ladler', ['ladler'], 'roll'], ['miscast', ['miscast'], 'roll'], ['trimmer', ['trimmer'], 'guard'], ['weighers', ['weigher', 'weigher'], 'roll'], ['underfloor', ['underfloor'], 'roll'], ['hungout', ['hungout'], 'roll'], ['paving', ['paving'], 'roll'], ['turntaker', ['turntaker'], 'roll'], ['sunk', ['sunk'], 'roll'], ['foundry', ['ladler', 'miscast', 'trimmer'], 'roll']]) for (const seed of [5, 77]) fight(`${name}-${seed}`, kinds, 'skilled', seed, 'sword', style);
for (const [name, kinds, style] of [['inverted', ['inverted', 'inverted'], 'roll'], ['sweeper', ['sweeper'], 'roll'], ['knotters', ['knotter', 'knotter'], 'roll'], ['listener', ['listener'], 'roll'], ['linked', ['linked'], 'roll'], ['linked-ones', ['linked-one', 'linked-one', 'linked-one'], 'roll'], ['scrapers', ['scraper', 'scraper'], 'roll'], ['high', ['sweeper', 'knotter', 'inverted'], 'roll']]) for (const seed of [5, 77]) fight(`${name}-${seed}`, kinds, 'skilled', seed, 'sword', style);
for (const [name, kinds, style] of [['unsettled', ['unsettled', 'unsettled'], 'roll'], ['planted', ['planted'], 'roll'], ['copyist', ['copyist'], 'roll'], ['copyist-still', ['copyist-still'], 'roll'], ['paper', ['copyist', 'copyist'], 'guard']]) for (const seed of [5, 77]) fight(`${name}-${seed}`, kinds, 'skilled', seed, 'sword', style);
for (const kind of ['household', 'straightener', 'allbearer', 'gatherer', 'shadow']) for (let s = 1; s < 9; s++) if (fight(`${kind}-${s}`, [kind], 'skilled', s * 31, 'sword', 'roll')) break;
// Every move of every foe once, begun by order: each of its sounds comes at its time, also those that hardly ever happen in a fight
for (const [kind, sort] of Object.entries(SORTS)) for (const move of Object.keys(sort.moves)) {
  const field = new Yard(G.build(P.deeds('sword', {})), SORTS, [], 7, 12), q = listener([kind]), f = field.call(kind, { x: 0, y: 0, z: 9 }, 180), ear = new Ear(q.ctx, Object.assign(field, { areas: [], deeds: P.deeds('sword', {}), boss: null, lifts: new Map() })), go = (o = {}) => new Map([[f.id, { vx: 0, vz: 0, face: 180, turn: 0, ...o }]]);
  field.hero.x = -11; field.hero.z = 0; f.stance = 'idle'; let begun = -1; const times = [];
  for (let i = 0; i < 7 * 60; i++) { field.step(still(), go(i === 30 ? { begin: move, pace: 1 } : {})); q.at(field.now); for (const n of field.take()) { ear.tell(n); if (n.t === 'windup' && n.who === f && n.move === move) begun = field.now; } if (f.stop > 0) f.stop = 0; ear.update(DT, false); if (f.stance !== 'act' && begun > 0) break; }
  ok(begun > 0, `${kind} ${move} never began`); const plain = (n) => n.replace(/\d+$/, ''), left = q.log.filter((l) => l.n);
  for (const [n, before, , rate = 1] of saysOf(kind, move) ?? []) { const at = begun + (before === 9 ? 0 : Math.max(0, sort.moves[move].hit - before / rate)), i = left.findIndex((l) => (l.n === n || plain(l.n) === n) && Math.abs(l.t - at) < 0.05); ok(i >= 0, `${kind} ${move}: ${n} is not heard at ${(at - begun).toFixed(2)}`); if (i >= 0) { all.add(left[i].n); left.splice(i, 1); } }
}
{ // Nobody has noticed anything yet: each is heard by what it does all day, and the Household counts itself
  for (const kind of ['shutin', 'catcher', 'rummager', 'leaner', 'recarver', 'caller', 'household', 'ladler', 'miscast', 'trimmer', 'turntaker', 'weigher', 'underfloor', 'hungout', 'inverted', 'sweeper', 'knotter', 'listener', 'linked', 'scraper', 'unsettled', 'planted', 'copyist', 'copyist-still']) {
    const field = new Yard(G.build(P.deeds('sword', {})), SORTS, [], 7, 12), q = listener([kind]), f = field.call(kind, { x: 0, y: 0, z: 9 }, 180), ear = new Ear(q.ctx, Object.assign(field, { areas: [], deeds: P.deeds('sword', {}), boss: null, lifts: new Map() })); f.stance = 'idle';
    for (let i = 0; i < 24 * 60; i++) { q.at(i * DT); ear.update(DT, false); } const own = voices(kind), heard = q.log.filter((l) => own.includes(l.n) || own.some((n) => n.replace(/\d+$/, '') === l.n)); for (const l of q.log) if (l.n) all.add(l.n);
    ok(kind === 'household' ? heard.length === 28 : heard.length >= 2, `${kind} waits: heard ${heard.length} times in 24 s`);
  }
}
{ const kinds = ['shutin', 'catcher', 'rummager', 'household', 'leaner', 'recarver', 'caller', 'straightener', 'striker', 'ladler', 'miscast', 'trimmer', 'paving', 'turntaker', 'sunk', 'weigher', 'underfloor', 'hungout', 'inverted', 'sweeper', 'knotter', 'gatherer', 'listener', 'linked', 'linked-one', 'scraper', 'unsettled', 'planted', 'copyist', 'shadow'], never = kinds.flatMap(voices).map((n) => n.replace(/\d+$/, '')).filter((n) => ![...all].some((x) => x.replace(/\d+$/, '') === n)); console.log('  in none of these fights: ' + ([...new Set(never)].join(', ') || 'nothing')); }

{ // The land: which air is where, and a walk with steps, doors, a lamp, a lift
  const w = new World(parts({ gear: gears, blows, foes: SORTS }), [areas[0]], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener(areas[0].foes.map((f) => f.kind)), ear = new Ear(q.ctx, w); let t = 0; w.all = [];
  const run = async (seconds, wish = {}) => { for (let i = 0; i < seconds * 60; i++) { w.step({ ...still(), ...wish }); t += DT; q.at(t); for (const n of w.take()) ear.tell(n); ear.update(DT, h.way === 'still'); await null; await null; if (h.way === 'still' && i % 180 === 179) w.free(); } };
  const s = areas[0].start, rests = areas[0].rests; await run(3, { z: 1 });
  for (const [what, at, want] of [['pit', [0, -10, -112], 'air-pit'], ['first lamp', rests[0].at, 'air-gate'], ['open ground', [0, 2, -170], 'air-gate'], ['hall', [0, 2, -214], 'air-hall'], ['cliff', [35, 9, -205], 'air-cliff']]) {
    const y = w.ground.floorAt(at[0], at[2], at[1] + 1); if (y === null) { console.log(`  no ground at the ${what}`); continue; }
    w.walk.put(h, at[0] + (what === 'first lamp' ? 1.2 : 0), y, at[2], 0); w.foes = []; await run(4); console.log(`  ${what}: ${ear.air}`); ok(ear.air === want, `air at the ${what}: ${ear.air}`);
    if (what === 'first lamp') { await run(1 / 60, { use: true }); await run(2); await run(1 / 60, { use: true }); await run(4); await run(3, { x: 1 }); }
  }
  const l = areas[0].links.find((x) => x.kind === 'lift' && x.needs === undefined); w.walk.put(h, ...l.high, 0); await run(0.5); await run(1 / 60, { use: true }); await run(16);
  const load = h.load; w.deeds.weight = 400; w.changed(); await run(2); ok(h.load > load, 'carries more'); w.deeds.weight = 0; w.changed(); await run(2);
  const had = (n) => q.log.some((x) => x.n?.replace(/\d$/, '') === n); ok(had('step-earth') || had('step-mud'), 'no step on earth'); for (const n of ['lamp-lit', 'rest', 'lift-stop', 'heavier', 'lighter']) ok(had(n), 'not heard: ' + n);
  ok(!q.gone.has('lift'), 'the lift is ready while he stands by it'); w.walk.put(h, l.high[0] - 60, l.high[1], l.high[2], 0); for (let i = 0; i < 60 * 13; i++) { h.x = l.high[0] - 60; h.y = l.high[1]; h.vy = 0; t += DT; q.at(t); ear.update(DT, false); await null; await null; }
  ok(q.gone.has('lift') && q.gone.has('air-pit'), 'the long ones are let go when nobody hears them');
  ok(q.loops.some((x) => x.n === 'lift' && x.to !== null), 'the lift ran and stopped'); ok(q.loops.some((x) => x.n === 'lamp-near'), 'the flame was heard'); keep('land', q, t); void s;
}
{ // The open waste land, made up: wind that comes and goes, things from above, rooms without walls, a heap one can stand on and fall into
  const flat = (x, z, X, Z, y, look, more = {}) => ({ p: [[x, z, y], [x, Z, y], [X, Z, y], [X, z, y]], look, thick: 0.3, ...more });
  const land = { id: 'field', next: [], start: [0, 0, 0, 0], floors: [flat(-90, -90, 90, 90, 0, 'earth'), flat(40, -10, 60, 10, 4, 'junk')], walls: [], rests: [{ id: 'f-rest', at: [-60, 0, -60] }], foes: [], items: [], people: [], doors: [], links: [], rooms: [], signs: [], lamps: [],
    falls: [{ id: 'f-one', at: [6, 0, 30], r: 1.4 }, { id: 'f-mattress', at: [-14, 0, 30], r: 1.4 }], airs: [{ air: 'home', at: [0, 0, -30], r: 4 }, { air: 'doors', at: [0, 0, 0], r: 25 }, { air: 'air-below-pan', at: [-60, 0, 40], r: 12 }] };
  const w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener(['shutin']), ear = new Ear(q.ctx, w), had = (n) => q.log.filter((x) => x.n?.replace(/\d$/, '') === n); let t = 0;
  const run = async (seconds) => { for (let i = 0; i < seconds * 60; i++) { h.hp = h.hpMax; w.step(still()); t += DT; q.at(t); for (const n of w.take()) ear.tell(n); ear.update(DT, false); await null; await null; if (h.way === 'still') w.free(); } }, put = (x, z, y = 0) => { w.walk.put(h, x, y, z, 0); };
  put(0, 0); await run(80); ok(ear.air === 'air-field', 'the open land: ' + ear.air); ok(had('gust').length >= 2 && had('gust').length <= 5, 'gusts in 80 s: ' + had('gust').length); ok(had('gust-doors').length > 0, 'the doors knock');
  const g = had('gust').map((x) => x.t); ok(g.every((x, i) => !i || x - g[i - 1] > 14), 'it is still between two gusts');
  put(0, 20); await run(40); const loose = had('drop-loose'), fall = had('drop-fall'), down = q.log.filter((x) => /^drop-(ward|bed|cha|mat)/.test(x.n ?? ''));
  ok(down.length >= 4 && had('drop-mattress').length > 0, 'things land: ' + down.length); for (const d of down) { ok(loose.some((x) => Math.abs(d.t - x.t - 3) < 0.05), `comes loose 3 s before ${d.n} at ${d.t.toFixed(2)}`); ok(fall.some((x) => Math.abs(d.t - x.t - 1.2) < 0.05), `falls 1.2 s before ${d.n} at ${d.t.toFixed(2)}`); }
  put(0, -30); await run(2); ok(had('home-in').length === 1, 'indoors without walls'); put(0, -20); await run(2); ok(had('home-out').length === 1, 'and out again');
  put(50, 0, 4); await run(4); ok(ear.air === 'air-heap-top', 'on the heap: ' + ear.air); put(50, 0, 0); await run(4); ok(ear.air === 'air-heap-in', 'in the heap: ' + ear.air); put(-60, 40); await run(4); ok(ear.air === 'air-below-pan', 'beneath the city: ' + ear.air);
  land.signs.push({ id: 'look-clocks', at: [0, 0, 60] }, { id: 'look-rope', at: [0, 0, 60] }); put(0, 55); await run(8); ok(q.loops.some((l) => l.n === 'clocks' && l.to === null), 'the clocks tick'); ok(had('anchor-rope').length === 1, 'the rope strains'); put(0, 0); await run(2); ok(q.loops.every((l) => l.n !== 'clocks' || l.to !== null), 'and are left behind'); land.signs.length = 0;
  put(0, -30); await run(30); for (const n of ['home-cup', 'home-chair', 'home-page']) ok(had(n).length === 1, `${n} once in each home: ${had(n).length}`); await run(20); ok(had('home-cup').length === 1, 'and not again');
  put(-100, -89); h.z = -112; await run(2); ok(ear.hush, 'the quiet path');
  put(0, 0); w.deeds.worn.ring1 = 'doorbell'; const { foeBody } = await import('../fight/index.ts'); const hid = foeBody('shutin', SORTS.shutin); hid.id = 991; hid.x = 5; w.foes = [hid]; for (let i = 0; i < 60; i++) ear.update(DT, false); ok(had('doorbell').length === 1, 'the bell rings once for one that hides: ' + had('doorbell').length); w.foes = [];
  w.deeds.worn.left = 'umbrella'; h.way = 'fall'; h.guard = true; ear.update(DT, false); ok(had('umbrella-opens').length === 1 && q.loops.some((l) => l.n === 'umbrella-falls' && l.to === null), 'the umbrella'); h.way = 'ground'; ear.update(DT, false); ok(q.loops.every((l) => l.n !== 'umbrella-falls' || l.to !== null), 'he stands again');
  console.log(`  waste land: ${had('gust').length} gusts, ${down.length} things from above in ${t.toFixed(0)} s, ${(q.log.length / t).toFixed(2)} sounds a second`); keep('field', q, t);
}
{ // The pillar, made up: a stair and a wide floor over the hollow; the two tones part with height; the Household counts before anybody comes in
  const flat = (x, z, X, Z, y, look) => ({ p: [[x, z, y], [x, Z, y], [X, Z, y], [X, z, y]], look, thick: 0.3 }), none = { next: [], start: [0, 0, 0, 0], walls: [], rests: [], items: [], people: [], doors: [], links: [], rooms: [], signs: [], lamps: [], foes: [] };
  const land = { ...none, id: 'pillar', rests: [{ id: 'p-rest', at: [0, 24, 0] }], floors: [flat(-30, -30, 30, 30, 24, 'stone'), flat(40, -10, 60, 10, 55, 'stone'), flat(40, -10, 60, 10, 62, 'stone'), flat(-60, -10, -40, 10, 96, 'stone')], airs: [{ air: 'props', at: [50, 55, 0], r: 8 }] };
  const w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener(['household']), ear = new Ear(q.ctx, w), rate = () => q.loops.filter((l) => l.n === 'tower').at(-1)?.rate; let t = 0;
  const run = async (seconds) => { for (let i = 0; i < seconds * 60; i++) { h.hp = h.hpMax; w.step(still()); t += DT; q.at(t); for (const n of w.take()) ear.tell(n); ear.update(DT, false); await null; await null; if (h.way === 'still') w.free(); } }, had = (n) => q.log.filter((x) => x.n?.replace(/\d$/, '') === n);
  w.walk.put(h, 5, 24, 5, 0); await run(5); ok(rate() === 1, 'at the foot the two tones are one: ' + rate()); w.walk.put(h, 50, 55, 0, 0); await run(40); const mid = rate(); ok(mid > 1.003 && mid < 1.008, 'half way they rub: ' + mid); ok(ear.air === 'air-stairs', 'under a storey: ' + ear.air); ok(had('props-creak').length >= 2, 'the props creak');
  w.walk.put(h, -50, 96, 0, 0); await run(60); ok(rate() > 1.009, 'on top most of all: ' + rate()); ok(ear.air === 'air-shaft', 'over the hollow: ' + ear.air); ok(had('above').length >= 1, 'somebody lives above'); ear.tell({ t: 'opened', id: 'pillar-plumb' }); await run(1); ok(had('plumb-falls').length === 1, 'the plumb falls');
  { const { foeBody } = await import('../fight/index.ts'), f = foeBody('leaner', SORTS.leaner); Object.assign(f, { id: 992, x: h.x, y: h.y, z: h.z, loose: true }); await q.ctx.load(voices('leaner')); ear.tell({ t: 'fell', who: f, deep: 0 }); ear.update(DT, false); ok(had('lean-over').length === 1, 'runs over the edge'); all.add('lean-over'); }
  const sign = { id: 'look-wedges', at: [5, 24, 5] }; land.signs.push(sign); w.walk.put(h, 5, 24, 5, 0); await run(2); ok(had('bowl-wood').length === 1, 'the bowl turns once'); land.signs.pop();
  keep('pillar', q, t);
}
{ // What his own weapons say: every message has a sound that is there in every area, and a foe that pours is not heard twice
  const w = new World(parts({ gear: gears, blows, foes: SORTS }), [areas[0]], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener([]), ear = new Ear(q.ctx, w), at = { x: h.x, y: h.y, z: h.z }, foe = {}; let t = 0;
  const says = (n) => { const from = q.log.length; q.at(t += 1); ear.tell(n); ear.update(DT, false); return q.log.slice(from).filter((x) => x.n).map((x) => x.n.replace(/\d$/, '')); };
  const NEEDS = { filled: 'ladle', cast: 'casting-spike', stuck: 'casting-spike', glanced: 'casting-spike', fetched: 'casting-spike', printed: 'half-mold', skimmed: 'hand-scale', planted: 'prop-post', 'post-hit': 'prop-post', toppled: 'prop-post', pulled: 'prop-post' };
  for (const [kind, want, more] of [['poured', 'ladle-pours'], ['filled', 'ladle-fills'], ['cast', 'spike-thrown'], ['stuck', 'spike-holds', { count: 3 }], ['glanced', 'spike-springs'], ['fetched', 'spikes-back', { count: 2 }], ['printed', 'mold-prints'], ['skimmed', 'pan-takes', { count: 1 }], ['planted', 'post-stands'], ['post-hit', 'post-struck'], ['toppled', 'post-falls'], ['pulled', 'post-out']]) {
    if (NEEDS[kind]) w.deeds.worn.right = NEEDS[kind]; ear.update(DT, false); const got = says({ t: kind, who: h, at, ...more }); ok(got.includes(want), `${kind}: ${got}`);
  }
  for (const [n, want] of [[{ t: 'flask-given' }, 'flask-passes'], [{ t: 'flask-raised', what: 'more', level: 3 }, 'flask-holds-more'], [{ t: 'flask-raised', what: 'better', level: 3 }, 'flask-does-more'], [{ t: 'travelled', from: 'a', to: 'b' }, 'way-goes'], [{ t: 'arrived', rest: 'b' }, 'way-comes']]) { const got = says(n); ok(got.length === 1 && got[0] === want, `${n.t}: ${got}`); }
  // Every weapon bites with its own voice, and a quilt takes a blow as a quilt.
  const was = { ...w.deeds.worn };
  for (const id of Object.keys(gears.weapons)) { w.deeds.worn.right = id; ear.update(DT, false); for (const way of ['plain', 'strong']) { const got = [ear.bite[way][0]]; ok(Object.keys(SOUNDS).some((n) => n.replace(/\d+$/, '') === got[0]) && ![...q.gone].some((n) => n.replace(/\d+$/, '') === got[0]) && (id === 'sword' || ['maul', 'pole', 'pendulum', 'coat-stand', 'hook', 'shears'].includes(id) || !['hit', 'hit-heavy'].includes(got[0])), `${id} bites: ${got}`); } }
  w.deeds.worn.left = 'quilt'; ear.update(DT, false); { const got = says({ t: 'guarded', who: h, by: foe, at }); ok(got.length === 1 && got[0] === 'quilt-takes', 'quilt: ' + got); } Object.assign(w.deeds.worn, was);
  ok(!says({ t: 'poured', who: foe, at }).includes('ladle-pours'), 'a foe that pours is heard twice'); keep('tools', q, t);
}
{ // The great swords and the axes, every stroke of them against one that stands still: the air before the blow, the bite in its frame, and what only one of them has
  const only = (n) => n.replace(/\d$/, ''), KIN = { rule: 'great', 'lead-cutter': 'great', hook: 'axe', 'kindling-axe': 'axe' };
  for (const [id, kin] of Object.entries(KIN)) for (const move of ['light1', 'heavy']) {
    const build = { hp: 100, stamina: 400, back: 200, breath: 0.1, load: 'even', absorb: 0, moves: blows.arms[id], shield: blows.shields.lid, drinks: 4, heal: 45 }, field = new Yard(build, SORTS), h = field.hero; field.walk.put(h, 0, 0, 0, 0); const f = field.call('tethered', { x: 0, y: 0, z: 1.6 }, 180); f.hp = f.full = 9000; f.sleeps = true;
    const q = listener(['tethered']), d = { ...fresh(''), ...G.freshGear() }; d.worn = { ...d.worn, right: id }; const heard = Object.assign(field, { areas: [], deeds: d, boss: null, lifts: new Map(), parts: { phase: () => 0 } }), ear = new Ear(q.ctx, heard), hits = [];
    for (let i = 0; i < 130; i++) { f.x = 0; f.z = h.z + 1.6; if (i === 20) { const w = still(); w[move === 'heavy' ? 'heavy' : 'light'] = true; field.step(w, new Map()); } else field.step(still(), new Map()); q.at(field.now); for (const n of field.take()) { if (n.t === 'hit' && n.who === f) hits.push(field.now); ear.tell(n); } ear.update(DT, false); await null; }
    const s = q.log.filter((x) => x.n), air = s.filter((x) => only(x.n) === kin + '-swing'), bite = s.filter((x) => only(x.n) === 'hit-' + kin), palm = s.filter((x) => only(x.n) === 'on-soft');
    if (folder) console.log(id, move, 'hits', hits.map((x) => x.toFixed(2)).join(' '), '|', s.map((x) => `${x.t.toFixed(2)} ${x.n} ${x.v.toFixed(2)}x${x.r.toFixed(2)}`).join(', '));
    ok(air.length === 1 && hits.length && air[0].t < hits[0], `${id} ${move}: air ${air.length}`); ok(bite.length === hits.length && hits.every((x, i) => Math.abs(bite[i].t - x) < 0.02), `${id} ${move}: bites ${bite.map((x) => x.t)} at ${hits}`);
    if (id === 'kindling-axe' && move === 'heavy') ok(hits.length === 2 && palm.length >= 1 && bite[1].v < bite[0].v, `the palm: ${hits.length} ${palm.length}`); ok(s.some((x) => x.n === 'axe-pulls') === (id === 'hook' && move === 'heavy') && s.some((x) => x.n === 'great-falls') === (kin === 'great' && move === 'heavy'), `${id} ${move}: ${s.map((x) => x.n)}`);
  }
}
{ // Pictures and models are let go of by name when their area is left: a sound of the same name would go with them, and the doors opened without a sound
  const { MODELS, IMAGES } = await import('../models.ts'), { SHEETS } = await import('../ui-atlas.ts'), { UI_NOW, UI_LATER } = await import('../slips.ts'), taken = new Set([MODELS, IMAGES, SHEETS, UI_NOW, UI_LATER].flatMap((o) => Object.keys(o))); ok(taken.size > 700, 'the names of the pictures are not there');
  for (const n of [...Object.keys(SOUNDS), ...Object.keys(MUSIC)]) ok(!taken.has(n), `${n} is the name of a picture or a model too`);
}
{ // What each is busy with while it knows of nobody, from the fourth area on: heard near by and not all the time, nothing the moment it looks up, and as long as its picture
  const { foeBody } = await import('../fight/index.ts'), { FIGURES } = await import('../models.ts'), { doing } = await import('../chores.ts'), many = [], base = (n) => n.replace(/\d$/, '');
  for (const [kind, c] of Object.entries(DOES)) {
    const ch = FIGURES[kind]?.foe?.chore; if (ch) ok(ch.does === c.clip && Math.abs(ch.every + ch.to / (ch.pace ?? 1) * (ch.back ? 2 : 1) - c.long) < 0.01, `${kind}: a round of ${c.long} s, the picture's is another`);
    const hears = (key, d, { from = 0, long = 45, seen = false } = {}) => { const q = listener([kind]), f = foeBody(kind, SORTS[kind]), h = { ...foeBody(kind, SORTS[kind]), id: 1, x: 0, y: 0, z: 0, stance: 'idle' }; Object.assign(f, { id: 7, key, x: d, y: 0, z: 0, stance: 'idle' }); for (const n of voices(kind)) q.gone.delete(n);
      const ear = new Ear(q.ctx, { hero: h, foes: [f], areas: [], deeds: { ...fresh(''), ...G.freshGear() }, boss: null, lifts: new Map(), walk: {}, ground: { under: () => null, floorAt: () => 0 }, parts: { phase: () => 0 }, now: 0 }), line = []; let up = -1;
      for (let i = 0; i < long * 60; i++) { const t = i * DT; q.at(t); if (seen) doing.set(f, { clip: c.clip, t: (from + t) % c.long }); if (up < 0 && t > long - 10) { up = t; ear.tell({ t: 'notice', who: f }); } ear.does.call(ear, f, c, ear.walks.get(f.id) ?? (ear.walks.set(f.id, { does: -1, round: f.id, x: d, z: 0, far: 0, t: 1 }), ear.walks.get(f.id)), 0, DT); for (const [n, o] of ear.now) if (n.startsWith('do-') && o.volume >= 0.03) line.push([t, n, o.volume]); ear.now.clear(); } return { line, up }; };
    const near = hears('low-x', 4), far = hears('low-x', 21), sees = hears('low-x', 4, { from: 0.01, seen: true }), n = near.line.length / 3.5; many.push(`${kind} ${n.toFixed(1)}`);
    ok(near.line.length >= 3 && n <= 12, `${kind}: ${near.line.length} sounds in 35 s`); ok(!near.line.some((l) => l[0] >= near.up), `${kind} goes on although it has seen him`); ok(!far.line.length, `${kind} is heard 21 m off`);
    for (const [t] of sees.line) ok(c.at.some(([at]) => { const e = ((0.01 + t) % c.long - at + c.long) % c.long; return e < 0.034 || c.long - e < 0.034; }), `${kind}: at ${((0.01 + t) % c.long).toFixed(2)} s of its round nothing is seen`);
    for (const [, name] of c.at) ok(voices(kind).some((v) => base(v) === name), `${kind}: ${name} is not fetched with it`);
  }
  console.log('  busy, sounds in ten seconds: ' + many.join(', '));
  // In the first three areas everything is as it was.
  for (const key of ['gate-x', 'field-x', 'pillar-x', 'low-x']) { const f = foeBody('leadback', SORTS.leadback), h = foeBody('leadback', SORTS.leadback), q = listener(['leadback']); Object.assign(f, { id: 7, key, x: 3, y: 0, z: 0, stance: 'idle' }); Object.assign(h, { id: 1, x: 0, y: 0, z: 0 }); const ear = new Ear(q.ctx, { hero: h, foes: [f], areas: [], deeds: { ...fresh(''), ...G.freshGear() }, boss: null, lifts: new Map(), walk: {}, ground: { under: () => null, floorAt: () => 0 }, parts: { phase: () => 0 }, now: 0 }), got = []; for (let i = 0; i < 1800; i++) { ear.goes(DT); got.push(...ear.now.keys()); ear.now.clear(); } ok(got.some((n) => n.startsWith('do-')) === (key === 'low-x'), `${key}: ${got}`); }
}
{ // The slab that sinks under whoever is heavy: heard from its first moment until it is down
  const land = areas.find((a) => a.id === 'low'), l = land.links.find((x) => x.self), w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener([]), ear = new Ear(q.ctx, w); let t = 0, down = 0; w.all = []; w.foes = []; await q.ctx.load(['street-sinks']);
  w.deeds.weight = 400; w.changed(); w.walk.put(h, ...l.high, 0); for (let i = 0; i < 60 * 14; i++) { w.step(still()); t += DT; q.at(t); for (const n of w.take()) ear.tell(n); ear.update(DT, false); await null; await null; if (!down && h.way === 'ground' && h.y < l.low[1] + 0.3) down = t; }
  const first = q.log.find((x) => x.n === 'street-sinks')?.t, run = q.loops.find((x) => x.n === 'lift'), stop = q.log.find((x) => x.n === 'lift-stop')?.t; ok(first !== undefined && run && run.to !== null && down && Math.abs(stop - down) < 0.4, `the slab: starts ${first}, stops ${stop}, down ${down}`); console.log(`  the slab: ${first?.toFixed(1)} to ${stop?.toFixed(1)} s, down at ${down.toFixed(1)}`); keep('slab', q, t);
}
// Every lift, ridden and called back: it begins, runs and lands in the frames in which it does so, is loud at him and soft far off
for (const land of areas) for (const l of land.links) {
  if (l.kind !== 'lift' || l.self || l.one || l.to) continue; const w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener([]), ear = new Ear(q.ctx, w); let t = 0; w.here = land.id; w.deeds.done.push(l.id); w.foes = []; w.all = []; w.lifts.set(l.id, 0);
  const said = (n, from) => q.log.filter((x) => x.t >= from && x.n?.replace(/\d$/, '') === n), step = async () => { const was = w.lifts.get(l.id); w.foes = []; w.step(still()); t += DT; q.at(t); for (const n of w.take()) ear.tell(n); ear.update(DT, false); await null; await null; return w.lifts.get(l.id) !== was; };
  const goes = async (use, most) => { const from = t; let first, last; use(); for (let i = 0; i < most * 60; i++) { if (await step()) { first ??= t; last = t; } else if (last !== undefined && t - last > 0.4) break; } return { from, first, last }; }, far = Math.hypot(...l.low.map((v, n) => v - l.high[n]));
  // Ridden, by the rule of the walk itself; one that lets nobody on now is only called.
  w.walk.put(h, ...l.low, 0); for (let i = 0; i < 30; i++) await step(); const a = await goes(() => w.walk.mount(h, l), 18), s1 = said('lift-start', a.from), e1 = said('lift-stop', a.from), ran = q.loops.find((x) => x.n === 'lift' && x.from >= a.from);
  ok(a.first && s1.length === 1 && Math.abs(s1[0].t - a.first) < 0.02, `${l.id}: begins ${s1[0]?.t - a.first}`); ok(e1.length === 1 && e1[0].t - a.last >= 0 && e1[0].t - a.last < 0.035 && e1[0].v > 0.5, `${l.id}: lands ${e1[0]?.t - a.last} at ${e1[0]?.v}`); ok(ran && ran.to >= a.last && ran.to - a.last < 0.035, `${l.id}: ran until ${ran?.to - a.last}`);
  w.walk.put(h, ...l.low, 0); h.y = l.low[1]; w.lifts.set(l.id, 1); for (let i = 0; i < 20; i++) await step(); const b = await goes(() => { w.called.set(l.id, 0); ear.tell({ t: 'moved', id: l.id }); }, 18), s2 = said('lift-start', b.from), e2 = said('lift-stop', b.from);
  ok(said('rope-pull', b.from).length === 1 && s2.length === 1 && e2.length === 1 && Math.abs(e2[0].t - b.last) < 0.02 && (far < 20 || s2[0].v < e2[0].v * 0.6), `${l.id} called: ${s2.map((x) => x.v)} ${e2.map((x) => x.v)} ${e2[0]?.t - b.last}`);
  console.log(`  ${l.id}: ${far.toFixed(0)} m, ridden ${(a.last - a.first).toFixed(1)} s, lands ${((e1[0]?.t - a.last) * 1000).toFixed(0)} ms after; called, it begins at ${s2[0]?.v.toFixed(2)} and lands at ${e2[0]?.v.toFixed(2)}`); ear.stop();
}
{ // The Chain: a knock on its iron is answered in the second link by one more, in the fourth by as many, elsewhere by nobody; never in a fight. The tube, the crumb of lead, the chair on the cable
  const none = { next: [], start: [0, 0, 0, 0], walls: [], rests: [{ id: 'x-rest', at: [0, 5, 0] }], items: [], people: [], doors: [], links: [], rooms: [], signs: [], lamps: [], foes: [] }, floor = (y) => ({ p: [[-30, -30, y], [-30, 30, y], [30, 30, y], [30, -30, y]], look: 'iron', thick: 0.3 }), at = (k) => 5 + 23.8 * (k - 1);
  const land = { ...none, id: 'chain', floors: [1, 2, 4, 6].map((k) => floor(at(k))), walls: [{ a: [-5, 3], b: [5, 3], y0: 0, y1: 200, look: 'iron' }, { a: [-5, -3], b: [5, -3], y0: 0, y1: 200, look: 'rail' }], links: [{ id: 'chain-cable', kind: 'lift', low: [40, 56, 3], high: [20, 150, 2], yaw: 270 }], airs: [] };
  const w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener([]), ear = new Ear(q.ctx, w), had = (n) => q.log.filter((l) => l.n?.replace(/\d+$/, '') === n).length; let t = 0, y = 5; w.here = 'chain'; w.foes = []; w.all = [];
  const run = async (s) => { for (let i = 0; i < s * 60; i++) { h.x = 0; h.y = y; h.z = 0; h.way = 'ground'; h.stance = 'idle'; t += DT; q.at(t); ear.update(DT, false); await null; await null; } }, knock = async (k, times, z = 3) => { y = at(k); await run(1); const was = [had('wall-knock'), had('wall-answer')]; for (let i = 0; i < times; i++) { ear.tell({ t: i % 2 ? 'clang' : 'scraped', who: h, at: { x: 0, y: y + 1.1, z } }); await run(0.7); } await run(7); return [had('wall-knock') - was[0], had('wall-answer') - was[1]].join(' '); };
  await run(2); for (const [k, times, want] of [[1, 2, '2 0'], [2, 1, '1 2'], [2, 3, '3 4'], [4, 2, '2 2'], [6, 3, '3 0']]) { const got = await knock(k, times); ok(got === want, `${times} knocks in link ${k}: ${got}, not ${want}`); }
  ok(await knock(2, 2, -3) === '0 0', 'a railing is no wall'); w.foes = [{ id: 5, sort: 'scraper', stance: 'act', x: 9, y, z: 9, lift: 0 }]; ok(await knock(2, 2) === '0 0', 'nobody knocks in a fight'); w.foes = [];
  w.deeds.worn.ring1 = 'ear-tube'; await run(0.5); for (let i = 0; i < 4; i++) { ear.tell({ t: 'overheard', at: h, far: 5 }); await run(2.2); } ok(had('tube-hears') === 2, 'the tube, one hearing after the other: ' + had('tube-hears'));
  ear.tell({ t: 'lead-fell', at: { x: 2, y, z: 2 } }); await run(0.5); ok(had('crumb-rings') === 1, 'the crumb rings');
  w.lifts.set('chain-cable', 1); ear.tell({ t: 'moved', id: 'chain-cable' }); const seat = { ...h }, [lo, hi] = [land.links[0].low, land.links[0].high], sit = async (k, s) => { for (let i = 0; i < s * 60; i++) { [h.x, h.y, h.z] = lo.map((v, n) => v + (hi[n] - v) * k); h.way = 'lift'; w.lifts.set('chain-cable', k); t += DT; q.at(t); ear.update(DT, false); await null; await null; } }; for (let i = 1; i < 600; i++) { if (i === 360) w.areas = []; await sit(1 - i / 600, 1 / 60); } ok(q.loops.filter((l) => l.n === 'cable-slide').length === 1 && !q.loops.some((l) => l.n === 'lift') && q.loops.some((l) => l.n === 'cable-slide' && l.to === null), 'the cable is heard all the way down'); await sit(0, 0.5); Object.assign(h, seat); ok(q.loops.every((l) => l.n !== 'cable-slide' || l.to !== null) && had('lift-stop') === 1, 'and the chair arrives');
  ear.stop(); keep('chain-knocks', q, t);
}
{ // The gate that nobody opens: silent while its keeper stands, a street near by once it has fallen, gone again from afar
  const land = areas.find((a) => a.id === 'pillar'), w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener(land.foes.map((f) => f.kind)), ear = new Ear(q.ctx, w); let t = 0; w.here = 'pillar'; w.all = []; w.foes = [];
  const street = () => q.loops.find((l) => l.n === 'street-behind' && l.to === null)?.volume ?? 0, at = async (z, s) => { for (let i = 0; i < s * 60; i++) { h.x = 0; h.y = 96; h.z = z; h.way = 'ground'; h.stance = 'idle'; t += DT; q.at(t); ear.update(DT, false); await null; await null; } return street(); };
  ok(await at(18.8, 6) === 0, 'no street while the keeper stands'); w.deeds.done.push('pillar-straightener');
  const near = await at(18.8, 6), half = await at(15, 6), far = await at(8, 8); ok(near > 0.8, 'the street behind the gate: ' + near); ok(half > 0.1 && half < near / 2, 'softer farther off: ' + half); ok(far === 0, 'not heard from afar: ' + far); console.log(`  the gate: ${near.toFixed(2)} close by, ${half.toFixed(2)} at five and a half metres, ${far} at twelve`);
}
{ // The lamplighter: comes and goes softly, is never heard when she is not there
  const land = areas.find((a) => a.id === 'gate'), w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener(land.foes.map((f) => f.kind)), ear = new Ear(q.ctx, w); let t = 0, leap = 0, was = 0; w.here = 'gate'; w.all = []; w.foes = []; const [x, y, z] = land.start;
  const cloth = () => q.loops.find((l) => l.n === 'guide-cloth' && l.to === null)?.volume ?? 0, had = (n) => q.log.filter((l) => l.n?.replace(/\d+$/, '') === n).length;
  const at = async (far, s, there = true) => { for (let i = 0; i < s * 60; i++) { h.x = x + far; h.y = y; h.z = z; h.way = 'ground'; h.stance = 'idle'; w.guest = there ? [x, y, z] : null; t += DT; q.at(t); ear.update(DT, false); await null; await null; const v = cloth(); leap = Math.max(leap, Math.abs(v - was)); was = v; } return cloth(); };
  ok(await at(2, 8, false) === 0 && !had('guide-turns'), 'nothing of the lamplighter while she is away'); ok(await at(2, 90) > 0.5, 'her dress'); ok(had('guide-turns') === 1, 'she turns once: ' + had('guide-turns')); ok(had('guide-cord') >= 2 && had('guide-cord') <= 6, 'the cord: ' + had('guide-cord'));
  const lamp = async (id) => { w.deeds.lit.push(id); ear.tell({ t: 'lit', id }); await at(2, 5); }; await lamp('a'); await at(2, 5); ok(!had('guide-slack'), 'the first lamp leaves her up'); await lamp('b'); ok(had('guide-slack') === 1, 'one lamp more and the cord goes slack'); for (let i = 0; i < 9; i++) w.deeds.lit.push('c' + i); await lamp('last'); ok(had('guide-toe') === 1, 'her toe'); 
  // Told what she does, each of it is heard at its moment, and nothing twice.
  const sum = () => ['guide-cord', 'guide-turns', 'guide-lifts', 'guide-sways'].map(had).join(' '); w.deeds.lit.length = 2; w.guestDoes = 'idle'; await at(2, 90); const idle = sum(); for (const n of ['up', 'cord', 'sway', 'raise', 'talk', 'talk2', 'nod', 'talk3']) { w.guestDoes = n; await at(2, 9); } const [c, u, l, s] = idle.split(' ').map(Number); ok(sum() === [c + 1, u + 5, l + 1, s + 1].join(' '), `her movements: ${idle}, then ${sum()}`); await at(2, 60); ok(sum() === [c + 1, u + 5, l + 1, s + 1].join(' '), 'nothing by itself any more');
  ok(await at(2, 8, false) === 0, 'gone with her'); ok(leap < 0.03, 'not at once: ' + leap); console.log(`  the lamplighter: cord ${had('guide-cord')} times in a minute and a half, at most ${leap.toFixed(3)} a frame`);
}
{ // Far down, on the real ground: the drops, the shelves that forget, the slope, two hammers before anybody sees them, lead on the legs, a street that sinks
  for (const id of ['foundry', 'low']) {
    const land = areas.find((a) => a.id === id); if (!land) continue; const w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener(land.foes.map((f) => f.kind)), ear = new Ear(q.ctx, w); let t = 0; w.here = id; const foes = w.all; w.all = []; w.foes = [];
    const had = (n) => q.log.filter((l) => l.n?.replace(/\d+$/, '') === n).length, on = (n) => q.loops.find((l) => l.n === n && l.to === null)?.volume ?? 0;
    const at = async ([x, y, z], s) => { for (let i = 0; i < s * 60; i++) { h.x = x; h.y = y; h.z = z; h.way = 'ground'; h.stance = 'idle'; t += DT; q.at(t); ear.update(DT, false); await null; await null; } }, airs = {};
    if (id === 'foundry') {
      await at([84.5, 8, 52], 30); ok(on('lead-runs') > 0.2, 'the slope creeps: ' + on('lead-runs')); const [slope] = [on('lead-runs')]; await at(land.rests[0].at, 60); ok(on('lead-runs') === 0, 'not heard from below'); const drops = had('lead-drips'); ok(drops >= 4 && drops <= 12, 'drops: ' + drops);
      for (const [n, wall] of [['shelf-1', (y) => y > 0], ['shelf-3', (y) => y < 0 && y > -20], ['shelf-5', (y) => y < -20]]) { const of = land.walls.filter((l) => l.look === 'shelf' && wall(l.y0)); ok(of.length, 'no wall for ' + n); for (const l of of) { const was = q.log.length, spot = [(l.a[0] + l.b[0]) / 2 + 2, l.y0, (l.a[1] + l.b[1]) / 2 - 2]; await at(spot, 3); await at(spot, 3); ok(q.log.slice(was).filter((x) => x.n === n).length === 1, `${n} once at ${spot}`); } }
      for (const p of land.foes) { await at(p.at, 6); (airs[ear.air] ??= []).push(p.id.replace('foundry-', '')); }
      // The hammers: soft from afar, gone as soon as those two have seen somebody.
      w.foes = foes.filter((f) => f.sort === 'striker'); ok(w.foes.length === 4, 'two pairs'); const [a] = w.foes; await at([a.x - 28, a.y, a.z], 8); const far = on('strike-far'); await at([a.x - 12, a.y, a.z], 6); const near = on('strike-far'); ok(far > 0.03 && near > far * 1.5, `the hammers come nearer: ${far} ${near}`); for (const f of w.foes) ear.tell({ t: 'notice', who: f }); await at([a.x - 12, a.y, a.z], 2); ok(on('strike-far') === 0, 'the far ones stop');
      h.mired = 2; ear.tell({ t: 'mired', who: h }); ear.tell({ t: 'step', who: h }); ear.update(DT, false); ok(had('lead-clings') === 1 && had('lead-step') === 1, 'in the lead'); h.mired = 0; ear.tell({ t: 'cracked', who: h }); ear.update(DT, false); ok(had('lead-cracks') === 1, 'it cracks');
      console.log(`  foundry: slope ${slope.toFixed(2)}, ${drops} drops in a minute and a half, hammers ${far.toFixed(2)} at 28 m, ${near.toFixed(2)} at 12 m`);
    } else {
      await at(land.foes[0].at, 120); ok(had('press-far') >= 2 && had('press-far') <= 6, 'beams: ' + had('press-far')); ok(had('below-lives') >= 1, 'somebody lives below'); const folk = had('folk-far') + had('shutter-far'); ok(folk >= 2 && folk <= 4, 'the homes round it: ' + folk); ok(q.log.every((l) => !/^(folk|shutter)-far/.test(l.n ?? '') || l.v <= 0.5), 'the homes are far away'); await at([land.foes[0].at[0], -116, land.foes[0].at[2]], 90); ok(had('folk-far') + had('shutter-far') === folk, 'not heard in the buried streets'); ok(!had('far-chain') && !had('far-rope'), 'nothing of the first area'); const sink = land.links.find((l) => l.self); if (sink) { ear.tell({ t: 'moved', id: sink.id }); ear.update(DT, false); ok(had('street-sinks') === 1, 'the street sinks'); }
      for (const p of land.foes) { await at(p.at, 6); (airs[ear.air] ??= []).push(p.id.replace('low-', '')); }
    }
    console.log(`  ${id}: ${Object.entries(airs).map(([n, of]) => n + ' at ' + of.join(' ')).join('; ')}`); keep(id, q, t);
  }
}
{ // The openings of the Chain, on the real map: the wind outside grows with every step nearer, sinks with his back to it, is gone from the next link; one loop at a time
  const land = areas.find((a) => a.id === 'chain'), holes = land.props.filter((p) => ['p-round', 'p-oval'].includes(p.model)); ok(holes.length >= 8, 'openings: ' + holes.length);
  const w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener([]), ear = new Ear(q.ctx, w); let t = 0; w.here = 'chain'; w.foes = []; w.all = [];
  const at = async (x, y, z, face, s = 4) => { for (let i = 0; i < s * 60; i++) { h.x = x; h.y = y; h.z = z; h.face = face; h.way = 'ground'; h.stance = 'idle'; t += DT; q.at(t); ear.update(DT, false); await null; await null; } return q.loops.find((l) => l.n === 'hole-wind' && l.to === null)?.volume ?? 0; };
  for (const p of holes) {
    const yaw = p.yaw / 180 * Math.PI, y = p.at[1] - 0.7; let best = [-1]; for (const s of [1, -1]) { const x = p.at[0] + Math.sin(yaw) * s * 1.5, z = p.at[2] + Math.cos(yaw) * s * 1.5, f = w.ground.floorAt(x, z, y + 0.3); if (f !== null && Math.abs(f - y) < 0.5) best = [s]; }
    ok(best[0] !== -1 || best.length === 1, 'nowhere to stand at ' + p.at); const s = best[0], go = (d) => [p.at[0] + Math.sin(yaw) * s * d, y, p.at[2] + Math.cos(yaw) * s * d], to = p.yaw + (s > 0 ? 180 : 0);
    const v = []; for (const d of [5, 3, 1.5]) v.push(await at(...go(d), to)); const back = await at(...go(1.5), to + 180); ok(v[0] < v[1] && v[1] < v[2] && v[2] > 0.35 && back < v[2] * 0.45 && back > 0.05, `${p.model} at ${p.at}: ${v.map((n) => n.toFixed(2)).join(' ')}, back ${back.toFixed(2)}`); console.log(`  ${p.model} ${p.at.map(Math.round)}: at 5, 3, 1.5 m ${v.map((n) => n.toFixed(2)).join(' ')}, with his back to it ${back.toFixed(2)}`);
  }
  ok(await at(300, 6, 0, 0, 8) === 0, 'not in the first link'); ok(q.loops.filter((l) => l.n === 'hole-wind' && l.to === null).length === 0, 'and it has ended'); ear.stop(); keep('chain-holes', q, t);
}
{ // Early Scale Street, made up: every house stops when he comes and goes on when he has passed; a shop puts out its hand
  const none = { next: [], start: [0, 0, 0, 0], walls: [], rests: [], items: [], people: [], doors: [], links: [], rooms: [], signs: [], lamps: [], foes: [] }, homes = ['a', 'b', 'c', 'd', 'e', 'f'];
  const land = { ...none, id: 'street', floors: [{ p: [[-10, -10, 0], [-10, 120, 0], [10, 120, 0], [10, -10, 0]], look: 'stone', thick: 0.3 }], rests: [{ id: 's-rest', at: [0, 0, 0] }], airs: homes.map((n, i) => ({ air: 'home-' + n, at: [3, 1, 10 + i * 9], r: 15 })), shops: [{ id: 'shop-a', at: [1, 1, 100], yaw: 270 }] };
  const w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener([]), ear = new Ear(q.ctx, w); let t = 0, most = 0, close = 0; w.here = 'street';
  const plain = (n) => q.log.filter((l) => l.n?.replace(/\d+$/, '') === n), on = () => q.loops.filter((l) => l.to === null && l.n.startsWith('home-')), step = async (z, face = 0) => { h.x = 0; h.y = 0; h.z = z; h.face = face; h.way = 'ground'; h.stance = 'idle'; t += DT; q.at(t); ear.update(DT, false); await null; await null; };
  for (let z = -8; z < 75; z += 3 * DT) { await step(z); most = Math.max(most, on().length); for (const l of on()) if (Math.hypot(3, 1.5, 10 + homes.indexOf(l.n.slice(-1)) * 9 - z) < 5) close++; }
  const kinds = new Set(q.loops.filter((l) => l.n.startsWith('home-')).map((l) => l.n)); ok(kinds.size === 6, 'houses heard: ' + [...kinds]); ok(!close, 'a house went on beside him, frames: ' + close); ok(most <= 3, 'houses at once: ' + most); ok(plain('home-stops').length === 6, 'houses that stopped: ' + plain('home-stops').length); ok(plain('home-again').length >= 4, 'houses that went on: ' + plain('home-again').length); const [stops, again] = [plain('home-stops').length, plain('home-again').length];
  for (let i = 0; i < 240; i++) await step(99.9, 90); ok(plain('hand-out').length === 1, 'the hand comes out: ' + plain('hand-out').length); w.deeds.done.push('sold-shop-a-tin', 'shop-a-1'); for (let i = 0; i < 240; i++) await step(99.9, 90); ok(plain('hand-takes').length === 1 && plain('hand-gives').length === 1 && plain('house-sinks').length === 1, 'bought, and the house sinks'); for (let i = 0; i < 60; i++) await step(90, 90); ok(plain('window-shuts').length === 1, 'the window shuts');
  w.deeds.done.push('shop-a-3'); ear.tell({ t: 'rested', rest: 's-rest' }); for (let i = 0; i < 400; i++) await step(90); ok(plain('house-lighter').length === 1, 'the house rises'); ok(!plain('far-chain').length && !plain('far-rope').length, 'nothing of the first area');
  console.log(`  the street: ${stops} houses stopped, ${again} went on, at most ${most} at once`); keep('street', q, t);
}
{ // The real street: every point of it has its air, the houses stop, the grinder stops for him, the bell and the horn are heard
  const land = areas.find((a) => a.id === 'street'); if (land) {
    const w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener(land.foes.map((f) => f.kind)), ear = new Ear(q.ctx, w); let t = 0; w.here = 'street'; w.all = []; w.foes = []; const seen = {}, plain = (n) => q.log.filter((l) => l.n?.replace(/\d+$/, '') === n).length;
    const at = async ([x, y, z], s) => { for (let i = 0; i < s * 60; i++) { h.x = x; h.y = y; h.z = z; h.way = 'ground'; h.stance = 'idle'; t += DT; q.at(t); ear.update(DT, false); await null; await null; } (seen[ear.air] ??= new Set()).add(`${x} ${y} ${z}`); };
    for (const p of [...land.rests, ...land.foes, ...land.items, ...land.signs]) await at(p.at, 5); const one = land.airs.find((q) => q.air === 'home-a').at; await at([one[0], one[1], one[2] + 9], 6); await at([one[0], one[1], one[2] + 3], 1); const man = land.people.find((p) => p.who === 'grinder'); if (man) { const [x, y, z] = man.at; await at([x, y, z + 7], 6); const on = q.loops.find((l) => l.n === 'grind' && l.to === null)?.volume ?? 0; ok(on > 0.15, 'the grinder: ' + on); await at([x, y, z + 1.5], 2); ok(plain('grind-stop') >= 1 && !q.loops.some((l) => l.n === 'grind' && l.to === null), 'he stops'); }
    ok(plain('bell-morning') >= 1, 'the bell'); ok(plain('horn') === 1, 'the horn once: ' + plain('horn')); ok(plain('door-scale') === 1, 'the pan at the door'); ok(plain('home-stops') >= 1, 'houses stop: ' + plain('home-stops')); ok(ear.air && ['air-street', 'air-under', 'air-well', 'air-turn'].every((n) => seen[n]), 'airs of the street: ' + Object.keys(seen));
    console.log(`  the real street: ${Object.entries(seen).map(([n, of]) => n + ' at ' + of.size).join(', ')}; bell ${plain('bell-morning')}, carts ${plain('street-far')}, houses stopped ${plain('home-stops')}`); keep('street-real', q, t);
  }
}
for (const id of ['high', 'chain']) { // The High Pan and the Chain, made up until they are built: airs, what is said once and what every time, the taut rope, iron against felt
  const flat = (x, z, X, Z, y, look) => ({ p: [[x, z, y], [x, Z, y], [X, Z, y], [X, z, y]], look, thick: 0.3 }), none = { next: [], start: [0, 0, 0, 0], walls: [], rests: [], items: [], people: [], doors: [], links: [], rooms: [], signs: [], lamps: [], foes: [] }, city = id === 'high';
  const land = { ...none, id, rests: [{ id: 'x-rest', at: [0, 0, 0] }], floors: [flat(-30, -30, 30, 30, 0, city ? 'stone' : 'iron'), flat(40, -10, 60, 10, 0, city ? 'stone' : 'felt'), flat(39, -11, 61, 11, 6, 'planks'), flat(-10, 60, 10, 80, 47.4, city ? 'stone' : 'iron')],
    signs: [{ id: city ? 'look-tautrope' : 'look-thin', at: [-20, 1, -20] }], airs: city ? [{ air: 'morning', at: [50, 0, 0], r: 4 }, { air: 'morning-lost', at: [44, 0, 0], r: 2 }, { air: 'air-dome', at: [0, 47.4, 70], r: 9 }] : [{ air: 'joint-bare', at: [50, 0, 0], r: 4 }] };
  const w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener([]), ear = new Ear(q.ctx, w), had = (n) => q.log.filter((l) => l.n === n || l.n?.replace(/\d+$/, '') === n).length; let t = 0; w.here = id; w.foes = []; w.all = [];
  const at = async (x, y, z, s) => { for (let i = 0; i < s * 60; i++) { h.x = x; h.y = y; h.z = z; h.way = 'ground'; h.stance = 'idle'; t += DT; q.at(t); ear.update(DT, false); await null; await null; } }, step = () => ear.tell({ t: 'step', who: h });
  const held = (n) => q.loops.find((l) => l.n === n && l.to === null)?.volume ?? 0, tone = city ? 'rope-down' : 'two-chain', said = city ? 'morning' : 'joint-bare';
  await at(0, 0, 0, 90); ok(ear.air === (city ? 'air-float' : 'air-link'), `${id}: outside ${ear.air}`); ok(city ? had('rope-hums') >= 3 : had('chain-bears') >= 2 && had('chain-drags') >= 1, `${id}: what hangs is heard now and then`); step(); await at(0, 0, 0, 0.1);
  await at(-19, 0, -19, 4); if (city) { ok(!held(tone), 'the rope is one of many while he lives'); w.deeds.done.push('high-gatherer'); await at(-19, 0, -19, 4); } ok(held(tone) > 0.5, `${id}: ${tone} ${held(tone)}`); await at(0, 0, 25, 4); ok(!held(tone), `${id}: ${tone} goes`);
  await at(50, 0, 0, 5); ok(had(said) === 1, `${said}: ${had(said)}`); ok(ear.air === (city ? 'air-rooms' : 'air-padded'), `${id}: inside ${ear.air}`); await at(44, 0, 0, 3); step(); await at(56, 0, 9, 40); await at(44, 0, 0, 2); await at(0, 0, 0, 3); await at(50, 0, 0, 2); ok(had(said) === 2, `${said} again: ${had(said)}`);
  if (city) { ok(had('morning-lost') === 1, 'only once in all'); ok(had('above-walks') >= 1, 'feet overhead'); } else ok(had('step-link') === 1 && had('step-felt') === 1 && !had('step-iron') && !had('step-stone'), 'iron and felt under his feet');
  await at(0, 47.4, 70, 14); const wind = q.loops.findLast((l) => l.n.startsWith('air-')); ok(city ? ear.air === 'air-dome' : wind.n === 'air-link' && wind.rate > 1.06, `${id}: high up ${wind.n} ${wind.rate}`); ok(!had('far-chain') && !had('far-rope'), 'nothing of the first area');
  if (city) { w.deeds.drop = { at: [2, 47.4, 70], count: 3 }; await at(0, 47.4, 70, 1); ok(!had('load-swept'), 'what lies is silent'); for (let i = 0; i < 40; i++) { w.deeds.drop.at = [2 + i * 0.05, 47.4, 70]; await at(0, 47.4, 70, 0.02); } ok(had('load-swept') === 1, 'swept along, heard once: ' + had('load-swept')); ear.tell({ t: 'cord-cut', id: 'x', at: { x: 1, y: 47.4, z: 70 } }); await at(0, 47.4, 70, 1); ok(had('noose-parts') === 1 && had('robe-rises') === 1, 'the rope is cut and the robe goes up'); w.deeds.drop = null; }
  if (!city) { ear.tell({ t: 'landed', who: h, deep: 5 }); ear.tell({ t: 'roll', who: h }); await at(0, 47.4, 70, 0.1); ok(had('land-link') === 1 && had('roll-link') === 1, 'the link rings when he lands and rolls'); }
  ear.stop(); ok(q.loops.every((l) => l.to !== null), `${id}: everything ends: ${q.loops.filter((l) => l.to === null).map((l) => l.n)}`); console.log(`  ${id}: ${q.log.length} sounds in ${t.toFixed(0)} s`); keep(id, q, t);
}
for (const id of ['mud', 'beam']) { // Below everything and above everything: nearly nothing, the tune whole and once, and no sound of other lands
  const none = { next: [], start: [0, 0, 0, 0], walls: [], rests: [], items: [], people: [], doors: [], links: [], rooms: [], signs: [], lamps: [], foes: [] }, bed = id === 'mud', land = { ...none, id, floors: [{ p: [[-60, -60, 0], [-60, 60, 0], [60, 60, 0], [60, -60, 0]], look: bed ? 'grass' : 'pan', thick: 0.3 }], airs: bed ? [] : [{ air: 'air-paper', at: [40, 0, 0], r: 6 }] };
  const w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener(['unsettled']), ear = new Ear(q.ctx, w), had = (n) => q.log.filter((l) => l.n === n || l.n?.replace(/\d+$/, '') === n).length; let t = 0; w.here = id; w.foes = []; w.all = [];
  const at = async (x, s) => { for (let i = 0; i < s * 60; i++) { h.x = x; h.y = 0; h.z = 0; h.way = 'ground'; h.stance = 'idle'; t += DT; q.at(t); ear.update(DT, false); await null; await null; } }, whole = () => q.log.filter((l) => l.music === 'whole').length;
  await at(0, 10); ok(ear.air === (bed ? 'air-bed' : 'air-beam'), `${id}: ${ear.air}`); ear.tell({ t: 'step', who: h }); ear.tell({ t: 'landed', who: h, deep: 4 }); await at(0, 200);
  ok(!had('far-chain') && !had('far-fall') && !had('far-rope') && !had('paper'), id + ': nothing of the first area'); ok(had(bed ? 'step-grass' : 'step-iron') === 1, id + ': one step');
  if (bed) { ok(whole() === 1 && ear.song === '', 'the tune, whole, once, and it ends'); ok(had('bed-water') >= 5 && had('far-iron') >= 1 && had('far-iron') <= 4, `water ${had('bed-water')}, iron ${had('far-iron')}`); ok(had('land-grass') === 1, 'he lands on grass');
    const f = { sort: 'unsettled', id: 991, x: 2, y: 0, z: 0, stance: 'dead', move: '', t: 0, lift: 0 }; w.foes = [f]; await at(0, 1); f.stance = 'rise'; await at(0, 1); ok(had('rest-rises') === 1, 'it stands up again'); ear.tell({ t: 'settled', who: f }); await at(0, 0.1); ok(had('earth-takes') === 1, 'the earth takes the weight'); w.foes = [];
  } else { ok(!q.log.some((l) => l.n && !/^(step|land|lighter|heavier)/.test(l.n)), 'nothing but himself: ' + q.log.map((l) => l.n).join(' ')); await at(40, 8); ok(ear.air === 'air-paper', 'among the paper: ' + ear.air); }
  ear.stop(); ok(q.loops.every((l) => l.to !== null), id + ': everything ends'); keep(id, q, t);
}
{ // The last one: drums as long as it wants to strike, its drawing back as long as it lasts today, and at the end nothing until he takes a step
  const land = { id: 'beam', next: [], start: [0, 0, 0, 0], walls: [], rests: [], items: [], people: [], doors: [], links: [], rooms: [], signs: [], lamps: [], foes: [], floors: [{ p: [[-60, -60, 0], [-60, 60, 0], [60, 60, 0], [60, -60, 0]], look: 'pan', thick: 0.3 }] };
  const w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, b = { sort: 'shadow', id: 992, x: 0, y: 0, z: 3, stance: 'idle', move: '', t: 0, pace: 1, hp: 100, hpMax: 100, lift: 0, moves: SORTS.shadow.moves }, q = listener(['shadow']), ear = new Ear(q.ctx, w); w.here = 'beam'; w.foes = [b]; Object.defineProperty(w, 'boss', { get: () => b }); let t = 0;
  const run = async (s, each) => { for (let i = 0; i < s * 60; i++) { h.x = h.y = h.z = 0; h.way = 'ground'; h.stance = 'idle'; if (b.stance === 'act') b.t += DT * b.pace; t += DT; q.at(t); each?.(); ear.update(DT, false); await null; await null; } }, act = (move, pace) => { Object.assign(b, { stance: 'act', move, t: 0, pace, fight: { mv: SORTS.shadow.moves[move] } }); ear.tell({ t: 'windup', who: b, move }); };
  await run(4); ear.tell({ t: 'room', room: 'x', boss: b }); await run(2); ok(ear.song === 'shade1', 'drums ' + ear.song);
  for (const [move, pace, name, long] of [['light1', 0.45, 'shade-draws', 0.61], ['light2', 0.52, 'shade-draws', 0.61], ['heavy', 0.6, 'shade-raises', 0.94], ['run-hit', 0.48, 'shade-draws', 0.61], ['heavy', 0.3, 'shade-raises', 0.94]]) {
    const from = q.log.length, t0 = t, hit = SORTS.shadow.moves[move].hit / pace; act(move, pace); await run(hit + 0.4); b.stance = 'idle'; const l = q.log.slice(from).find((x) => x.n === name); ok(l, `${move}: ${name}`); if (l) { const end = l.t - t0 + long / l.r; ok(Math.abs(end - hit) < 0.05, `${move} at ${pace}: loudest at ${end.toFixed(2)}, hits at ${hit.toFixed(2)}`); ok(l.r >= 0.69 && l.r < 1.6, `${move}: rate ${l.r.toFixed(2)}`); }
  }
  b.hp = 40; await run(1); ok(ear.song === 'shade2', 'the second drum ' + ear.song); act('asks', 1); const from = q.log.length; await run(3); ok(ear.song === '', 'no drum while it holds up its hands'); ok(!q.log.slice(from).some((l) => l.n), 'and no other sound'); b.stance = 'idle'; await run(1); ok(ear.song === 'shade2', 'then again');
  act('goes-down', 1); await run(3); act('waits', 1); await run(5); ok(ear.song === '', 'it sits'); const at = q.log.length; ear.tell({ t: 'lifted', who: b }); await run(0.1); ear.tell({ t: 'won', room: 'x', boss: b }); w.foes = []; await run(20); const last = q.log.slice(at).filter((l) => l.n).map((l) => l.n);
  ok(last.join(' ') === 'shade-lifted pan-last', 'after it: ' + last.join(' ')); const air = () => q.loops.findLast((l) => l.n.startsWith('air-')).volume; ok(air() < 0.01, 'no air either: ' + air()); ear.tell({ t: 'step', who: h }); await run(4); ok(air() > 0.3, 'the first step brings it back: ' + air()); ear.stop(); keep('shadow-end', q, t);
}
{ // The rope that is thrown over him, and the last piece of the great one
  const w = Object.assign(new Yard(G.build(P.deeds('sword', {})), SORTS, [], 7, 12), { areas: [], deeds: P.deeds('sword', {}), boss: null, lifts: new Map() }), q = listener(['knotter', 'gatherer']), ear = new Ear(q.ctx, w), at = { x: 1, y: 1, z: 0 }; let t = 0;
  const run = async (s) => { for (let i = 0; i < s * 60; i++) { t += DT; q.at(t); ear.update(DT, false); await null; await null; } };
  for (const [news, name] of [['roped', 'noose-lands'], ['taut', 'noose-tight'], ['rope-slid', 'knife-slides'], ['rope-cut', 'noose-parts'], ['rope-loose', 'noose-slack']]) { ear.tell({ t: news, who: w.hero, at }); await run(0.2); ok(q.log.filter((l) => l.n === name).length === 1, `${news}: ${name}`); }
  let line = { taut: true, hauls: { after: 0, speed: 9 } }; Object.defineProperty(w, 'rope', { get: () => line }); await run(0.5); const reel = () => q.loops.some((l) => l.n === 'gather-hauls' && l.to === null); ok(reel(), 'his drum turns while he draws'); line = null; await run(0.2); ok(!reel(), 'and stops');
  const boss = { sort: 'gatherer', id: 990, x: 0, y: 0, z: 4, stance: 'idle', hp: 1, hpMax: 1, lift: 0 }; ear.tell({ t: 'room', room: 'x', boss }); await run(2); boss.stance = 'dead'; ear.tell({ t: 'died', who: boss }); ear.tell({ t: 'won', room: 'x', boss }); await run(40);
  const songs = q.log.filter((l) => 'music' in l).map((l) => l.music ?? 'none'); ok(songs.join(' ').endsWith('gather1 none gather-end none'), 'the great one: ' + songs); for (const n of ['gather-rests', 'ropes-slacken']) ok(q.log.filter((l) => l.n === n).length === 1, n);
}
{ // The great scale moves when he sits down after one of the two has fallen, once each; the tune of the one who bore for all is heard once and ends
  const land = areas.find((a) => a.id === 'low'), { foeBody } = await import('../fight/index.ts'), w = new World(parts({ gear: gears, blows, foes: SORTS }), [land], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener(['allbearer']), ear = new Ear(q.ctx, w); let t = 0; w.here = 'low'; w.all = []; w.foes = []; const start = land.rests[0].at;
  const run = async (s) => { for (let i = 0; i < s * 60; i++) { [h.x, h.y, h.z] = start; h.way = 'ground'; h.stance = 'idle'; t += DT; q.at(t); ear.update(DT, false); await null; await null; } }, had = (n) => q.log.filter((l) => l.n === n).length, rest = async () => { ear.tell({ t: 'rested', rest: land.rests[0].id }); await run(6); };
  await rest(); ok(!had('scale-moves') && !had('scale-greater'), 'the scale stands'); w.deeds.done.push('gate-swallower'); await rest(); await rest(); ok(had('scale-moves') === 1 && !had('scale-greater'), 'one step, once');
  const boss = foeBody('allbearer', SORTS.allbearer); boss.id = 990; ear.tell({ t: 'won', room: 'x', boss }); w.deeds.done.push('low-bearer'); await run(30); const songs = q.log.filter((l) => 'music' in l).map((l) => l.music ?? 'none'); ok(songs.at(-2) === 'bear-end' && songs.at(-1) === 'none', 'his tune once and to its end: ' + songs.slice(-3)); ok(!had('scale-greater'), 'not before he rests'); await rest(); await rest(); ok(had('scale-greater') === 1, 'the great step, once');
}
{ // The fifteen pictures of the endings: every file is there and fetched, each picture has the sound that was made for it, nothing goes on after the last
  const { Shots, SHOTS, SHOT_FILES } = await import('./shots.ts'); const long = { given: [6, 6, 6, 6, 13], cut: [6, 6, 6, 6, 11], stood: [6, 6, 6, 6, 11] };
  for (const end of Object.keys(SHOTS)) {
    const q = listener([]), tracks = []; let t = 0; q.ctx.audio.track = (n, o = {}) => { ok(SOUNDS[n], 'no file ' + n); const l = { n, from: t, volume: o.volume ?? 1, stop(f) { l.to ??= t + (f ?? 0); } }; tracks.push(l); return l; };
    await q.ctx.load(SHOT_FILES(end)); ok(SHOTS[end].length === 5, end + ': five pictures'); const s = new Shots(q.ctx);
    for (let n = 1; n <= 5; n++) { s.show(end, n); const second = SHOTS[end][n - 1].second, had = tracks.length; for (let i = 0; i < long[end][n - 1] * 60; i++) { if (i === 150) { ok(!second || tracks.length === had, 'it waits for the second look'); s.turns(); ok(!second || tracks.length === had + 1, 'and begins with it'); } t += DT; q.at(t); s.update(DT); } ok(tracks.filter((l) => !(l.to <= t)).length <= 1, `${end} ${n}: two pictures at once`); }
    s.stop(); ok(q.loops.every((l) => l.to !== null) && tracks.every((l) => l.to !== undefined), end + ': something goes on'); const hand = s.hold(); hand.stop(); ok(tracks.at(-1).n === 'end-hold' && tracks.at(-1).to !== undefined, 'the hand');
    ok(q.log.length === SHOTS[end].flatMap((x) => x.also ?? []).length, end + ': ' + q.log.map((l) => l.n)); console.log(`  ending ${end}: ${[...tracks.slice(0, -1).map((l) => `${l.n} at ${l.from.toFixed(0)}`), ...q.log.map((l) => `${l.n} at ${l.t.toFixed(1)}`)].join(', ')}`);
  }
}
// From one land into the next, on the real ground and both ways: the air never breaks off and never leaps, though the files come late
for (const [from, to] of [['gate', 'field'], ['gate', 'pillar'], ['field', 'pillar']]) for (const back of [false, true]) {
  const all3 = areas.filter((a) => a.id === from || a.id === to), seam = all3[0].seams.find((q) => q.to === to) ?? all3[1].seams.find((q) => q.to === from), X = (seam.a[0] + seam.b[0]) / 2, Z = (seam.a[1] + seam.b[1]) / 2, along = Math.abs(seam.a[0] - seam.b[0]) < 0.1;
  const w = new World(parts({ gear: gears, blows, foes: SORTS }), all3, { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener(all3.flatMap((a) => a.foes.map((f) => f.kind))), late = []; let t = 0;
  // A file takes a second and a half to come.
  const load = q.ctx.load; q.ctx.load = (ns) => new Promise((done) => late.push([t + 1.5, () => { void load(ns); done(); }]));
  const ear = new Ear(q.ctx, w), sum = [], names = new Set(); w.all = []; w.foes = [];
  const loud = () => Math.sqrt(q.loops.filter((l) => l.to === null && l.n.startsWith('air-')).reduce((s, l) => s + l.volume ** 2, 0));
  let heard = 0, echoes = 0, least = 9, leap = 0, was = null; const lands = new Set(), side = back ? -1 : 1;
  for (let i = 0; i < 50 * 60; i++) {
    const d = Math.max(-26, Math.min(26, (i / 60 - 14) * 2.2)) * side, x = X + (along ? d : 0), z = Z + (along ? 0 : d), y = w.ground.floorAt(x, z, h.y + 0.5) ?? [seam.y0, seam.y0 + 1].map((v) => w.ground.floorAt(x, z, v + 0.6)).find((v) => v !== null && v !== undefined);
    if (y !== null && y !== undefined) { h.x = x; h.z = z; h.y = y; h.way = 'ground'; } w.here = w.areaAt(h.x, h.y, h.z, 6) || w.here; lands.add(w.here);
    t += DT; for (const l of late.filter((l) => l[0] <= t)) { late.splice(late.indexOf(l), 1); l[1](); } await null; await null;
    h.stance = 'idle'; q.at(t); ear.update(DT, false); const v = loud(); if (ear.air) names.add(ear.air); if (was !== null) leap = Math.max(leap, Math.abs(v - was)); was = v; if (t > 8) { heard++; least = Math.min(least, v); }
    // Whatever he came through, by a lamp or on foot: soon the echo is that of the air he stands in.
    if (t > 8 && ear.echoAt === ear.air) echoes++;
  }
  ok(echoes > 0, `${from} to ${to}: the echo never is that of the air`); { const air = ear.air; ear.echoAt = air === 'air-hall' ? 'air-bed' : 'air-hall'; for (let i = 0; i < 180; i++) ear.update(DT, false); ok(ear.echoAt === ear.air, `${from} to ${to}: he stands in ${ear.air} with the echo of ${ear.echoAt}`); }
  ok(lands.size === 2, `${from} to ${to}: he comes from one land into the other: ${[...lands]}`); ok(least > 0.2, `${from} to ${to}: the air breaks off (${least.toFixed(2)})`); ok(leap < 0.02, `${from} to ${to}: the air leaps by ${leap.toFixed(3)} in one frame`);
  console.log(`  ${back ? to + ' to ' + from : from + ' to ' + to}: ${[...names].join(', ')}; never below ${least.toFixed(2)}, at most ${leap.toFixed(3)} a frame`);
}
console.log(`${checks} checks, ${faults} faults`); process.exit(faults ? 1 : 0);
