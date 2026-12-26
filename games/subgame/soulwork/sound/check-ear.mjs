// Lets the real fights and the real land be heard without a screen: node games/subgame/soulwork/sound/check-ear.mjs [folder for the logs]
// Every name must be there, a blow must be heard when it lands, no moment may be a heap of noise. With a folder it writes
// what sounded when, and mix.py makes a file out of it that one can listen to.
import { writeFileSync } from 'node:fs';
const P = await import('../gear/check-play.mjs'), G = await import('../gear/gear.ts'), F = await import('../fight/index.ts');
const { Yard } = await import('../fight/yard.ts'), { Pack } = await import('../foes/pack.ts'), { Ear, LATER_HEARD, voices } = await import('./ear.ts'), { SOUNDS, MUSIC } = await import('../sounds.ts');
const { parts } = await import('../parts.ts'), { World, fresh, still } = await import('../world.ts');
const get = async (n) => (await import(`../content/${n}.ts`)).default;
const [areas, gears, blows, SORTS] = await Promise.all(['areas', 'gear', 'blows', 'foes'].map(get)), DT = 1 / 60, folder = process.argv[2];
let faults = 0, checks = 0; const ok = (v, what) => { checks++; if (!v) { faults++; console.log('FAULT', what); } };

/** Stands in for the engine: writes down what is played, and when. `gone` is what is not in memory: at first all that comes later,
 *  but not the voices of the foes that are there. A released sound stays silent; music and loops fetch themselves. */
function listener(kinds = []) {
  const log = [], loops = [], here = kinds.flatMap(voices), gone = new Set(LATER_HEARD.filter((n) => !here.includes(n))); let t = 0, song = null;
  const ctx = { load: async (names) => { for (const n of names) gone.delete(n); }, release: (names) => { for (const n of names) { ok(n !== song && !loops.some((l) => l.n === n && l.to === null), 'let go while it is heard: ' + n); gone.add(n); } }, audio: {
    play: (n, o = {}) => { ok(SOUNDS[n], 'no sound ' + n); ok(!gone.has(n), 'played, but not in memory: ' + n); ok(!(o.volume > 1) && o.volume > 0, `volume of ${n}: ${o.volume}`); log.push({ t, n, v: o.volume ?? 1, r: o.rate ?? 1 }); },
    music: (n, o = {}) => { song = n; gone.delete(n); ok(n === null || MUSIC[n], 'no music ' + n); log.push({ t, music: n, v: o.volume ?? 1, fade: o.fade ?? 0 }); },
    loop: (n, o = {}) => { gone.delete(n); ok(SOUNDS[n], 'no loop ' + n); const l = { n, from: t, to: null, line: [], volume: o.volume ?? 1, rate: 1, playing: true, stop() { l.to ??= t; } }; loops.push(l); ok(loops.filter((q) => q.to === null).length <= 8, 'more than 8 loops'); return l; },
  } };
  return { ctx, log, loops, gone, at: (now) => { t = now; for (const l of loops) if (l.to === null && (!l.line.length || Math.abs(l.line.at(-1)[1] - l.volume) > 0.01)) l.line.push([+t.toFixed(2), +l.volume.toFixed(3)]); } };
}
const keep = (name, q, seconds) => { if (folder) writeFileSync(`${folder}/${name}.json`, JSON.stringify({ seconds, log: q.log, loops: q.loops })); };

function fight(name, kinds, who, seed, weapon, style) {
  const r = P.rnd(seed), boss = kinds.includes('swallower'), d = P.deeds(weapon, {}), build = G.build(d), field = new Yard(build, SORTS, [], seed, boss ? 12 : 9), h = field.hero;
  kinds.forEach((k, i) => field.call(k, { x: (i - (kinds.length - 1) / 2) * 2.2, y: 0, z: 7 }, 180));
  const pack = new Pack(SORTS, P.rnd(seed + 11)), mind = P.fighter(who, style, r), q = listener(kinds), lamps = [];
  const heard = Object.assign(field, { areas: [{ doors: [], links: [], lamps }], deeds: d, boss: boss ? field.foes[0] : null, lifts: new Map() }), ear = new Ear(q.ctx, heard);
  if (boss) ear.tell({ t: 'room', room: 'x', boss: field.foes[0] });
  const lands = []; let end = 0;
  while (field.now < 240 && (!end || field.now < end + 12)) {
    const up = field.foes.filter((b) => b.stance !== 'dead'), over = !up.length || h.stance === 'dead'; if (over && !end) end = field.now;
    const orders = pack.step(DT, h, field.foes, field), w = over ? still() : mind({ field, h, up, build, lumps: [] });
    for (const f of field.foes) { const n = orders.get(f.id)?.drop; if (n) ear.tell({ t: 'shed', who: f, count: n }); }
    field.step(w, orders); q.at(field.now);
    for (const n of field.take()) { ear.tell(n); if (n.t === 'swing' && n.who === h) lands.push(field.now); if (n.t === 'died' && n.who.sort === 'swallower') { ear.tell({ t: 'weight', count: 60 }); ear.tell({ t: 'won', room: 'x', boss: n.who }); } else if (n.t === 'died' && n.who !== h) ear.tell({ t: 'weight', count: 3 }); }
    ear.update(DT, false);
  }
  // The air of every blow of the hero is heard before it lands, the loudest of it about when it lands.
  const air = q.log.filter((l) => /^swing/.test(l.n ?? '')); for (const t of lands) ok(air.some((l) => t - l.t > -0.02 && t - l.t < 0.2), `blow at ${t.toFixed(2)} without air in ${name}`);
  let most = 0; const s = q.log.filter((l) => l.n); for (const a of s) most = Math.max(most, s.filter((b) => b.t >= a.t && b.t < a.t + 0.25).length); ok(most <= 7, `${name}: ${most} sounds within a quarter of a second`);
  console.log(`${name}: ${end.toFixed(0)} s, ${h.stance === 'dead' ? 'lost' : 'won'}, ${s.length} sounds (${(s.length / field.now).toFixed(1)} a second, at most ${most} in 0.25 s), music ${q.log.filter((l) => 'music' in l).map((l) => l.music ?? 'none').join(' ')}`);
  keep(name, q, field.now); return h.stance !== 'dead';
}
for (const [name, ...of] of [['one-tethered', ['tethered'], 'usual', 5, 'sword', 'roll'], ['leadback', ['leadback'], 'usual', 9, 'sword', 'guard'], ['maul-tethered', ['tethered'], 'usual', 5, 'maul', 'roll'], ['pole-tethered', ['tethered'], 'usual', 5, 'pole', 'guard'], ['hook-and-tethered', ['hookarm', 'tethered'], 'skilled', 4, 'sword', 'guard']]) fight(name, ...of);
for (let s = 1; s < 12; s++) if (fight('swallower', ['swallower'], 'skilled', s * 31, 'sword', 'roll')) break;

{ // The land: which air is where, and a walk with steps, doors, a lamp, a lift
  const w = new World(parts({ gear: gears, blows, foes: SORTS }), [areas[0]], { ...fresh(''), ...G.freshGear() }), h = w.hero, q = listener(areas[0].foes.map((f) => f.kind)), ear = new Ear(q.ctx, w); let t = 0; w.all = [];
  const run = (seconds, wish = {}) => { for (let i = 0; i < seconds * 60; i++) { w.step({ ...still(), ...wish }); t += DT; q.at(t); for (const n of w.take()) ear.tell(n); ear.update(DT, h.way === 'still'); if (h.way === 'still' && i % 180 === 179) w.free(); } };
  const s = areas[0].start, rests = areas[0].rests; run(3, { z: 1 });
  for (const [what, at, want] of [['pit', [0, -10, -112], 'air-pit'], ['first lamp', rests[0].at, 'air-gate'], ['open ground', [0, 2, -170], 'air-gate'], ['hall', [0, 2, -214], 'air-hall'], ['cliff', [35, 9, -205], 'air-cliff']]) {
    const y = w.ground.floorAt(at[0], at[2], at[1] + 1); if (y === null) { console.log(`  no ground at the ${what}`); continue; }
    w.walk.put(h, at[0] + (what === 'first lamp' ? 1.2 : 0), y, at[2], 0); w.foes = []; run(4); console.log(`  ${what}: ${ear.air}`); ok(ear.air === want, `air at the ${what}: ${ear.air}`);
    if (what === 'first lamp') { run(1 / 60, { use: true }); run(2); run(1 / 60, { use: true }); run(4); run(3, { x: 1 }); }
  }
  const l = areas[0].links.find((x) => x.kind === 'lift' && x.needs === undefined); w.walk.put(h, ...l.high, 0); run(0.5); run(1 / 60, { use: true }); run(16);
  const load = h.load; w.deeds.weight = 400; w.changed(); run(2); ok(h.load > load, 'carries more'); w.deeds.weight = 0; w.changed(); run(2);
  const had = (n) => q.log.some((x) => x.n?.replace(/\d$/, '') === n); for (const n of ['step-earth', 'lamp-lit', 'rest', 'lift-stop', 'heavier', 'lighter']) ok(had(n), 'not heard: ' + n);
  ok(q.gone.has('lift') && q.gone.has('air-pit'), 'the long ones are let go when nobody hears them');
  ok(q.loops.some((x) => x.n === 'lift' && x.to !== null), 'the lift ran and stopped'); ok(q.loops.some((x) => x.n === 'lamp-near'), 'the flame was heard'); keep('land', q, t); void s;
}
console.log(`${checks} checks, ${faults} faults`); process.exit(faults ? 1 : 0);
