// A whole journey without a picture: node gear/check-way.mjs [runs] [weapon] [first|usual|skilled]
// From waking to the fallen boss through the real world, by the real rules. He always goes to the nearest thing he has
// not seen yet, fights whoever comes, drinks, rests, levels, dies, comes back for his heap. LOG=1 tells every event.
// It knows the map, so it says nothing about getting lost; it says where the deaths, the long walks and the empty
// stretches are, how heavy he goes, and what he has when he stands before the boss.
// Of every death it also says whether he could have known better: how long the blow that killed him was in the picture
// (the real eye of camera.ts, locked on the nearest foe, 16:9), and whether he had his body to himself in that time.
import { registerHooks } from 'node:module';
registerHooks({ resolve(spec, ctx, next) { return next(spec.startsWith('.') && !/\.(ts|mjs|json)$/.test(spec) ? spec + '.ts' : spec, ctx); } });
const { fighter, rnd } = await import('./check-play.mjs');
const { parts } = await import('../parts.ts'), { World, fresh, still } = await import('../world.ts'), gear = await import('./gear.ts');
const { Eye } = await import('../camera.ts'), { asOf } = await import('../borders.ts'), her = await import('../guide.ts'), { Folk } = await import('../talk.ts');
const get = async (n) => (await import(`../content/${n}.ts`)).default;
// NOSHIELD=1: he never takes one up. DONE=beam-shadow,beam-out: these lie behind him already. HITS=1 tells every blow that lands on him.
const DONE = (process.env.DONE ?? '').split(',').filter(Boolean);
// HIGH=1: he would rather not go down into the dark under the heap.
// AREA=field plays the second one, with what one has who comes out of the first: LEVELS, UP and WEAR change that.
// START=88,8,52,90 puts him there for as long as no lamp is lit: for an area whose neighbour is not built yet. An area without a boss ends when nothing is left to see; NOBOSS=1 does so in any.
// AREA=gate,field,pillar plays them one after another in this order, in one save: nothing is given to him on the way.
const ROUTE = (process.env.AREA ?? 'gate').split(','), AREA = ROUTE[0], known = (await get('areas')).map((a) => asOf(a, { step: +(process.env.STEP ?? 1), done: DONE })), AREAS = ROUTE.map((id, i) => { const a = known.find((q) => q.id === id); return a && !i && process.env.START ? { ...a, start: process.env.START.split(',').map(Number) } : a; }).filter(Boolean), T = { gear: await get('gear'), blows: await get('blows'), foes: await get('foes') };

const G = 0.5, R = 0.35, HZ = 60, every = (k) => AREAS.flatMap((a) => a[k] ?? []);
/** How many of the areas he has been sent to by now; what lies in the later ones he passes by, but for lamps and doors. */
let sent = 1; const all = (k) => (sent > 1 && (k === 'rests' || k === 'doors') ? AREAS : AREAS.slice(0, sent)).flatMap((a) => a[k] ?? []);
if (AREAS.length < ROUTE.length) throw new Error(`no area ${ROUTE.filter((id) => !known.some((a) => a.id === id))} yet`);
const far = (a, b) => Math.hypot(a[0] - b[0], a[2] - b[2]) + Math.abs(a[1] - b[1]) * 2, pos = (b) => [b.x, b.y, b.z];

/** How far down he lets himself fall on purpose: it hurts, but he gets up. DROP=4.4 where a floor is left only that way. */
const DROP = +(process.env.DROP ?? 3.4);
/** The shortest walk over a grid half a metre wide, ladders and lifts included. */
function guide(w) {
  let grid = new Map(), marks = '';
  /** Walks there straight from where he stands, in steps, without catching on anything. */
  const reaches = (x, z, y, X, Z) => { const n = Math.ceil(Math.hypot(X - x, Z - z) / 0.1); for (let k = 0; k < n; k++) { const m = w.ground.move(x, z, y, (X - x) / (n - k), (Z - z) / (n - k), R), g = w.ground.floorAt(m.x, m.z, y); if (g === null) return false; x = m.x; z = m.z; y = g; } return Math.hypot(X - x, Z - z) < 0.1; };
  const near = ([x, y, z], wide = 3, walks = false) => {
    let best = null, d = 9;
    for (let u = -wide; u <= wide; u++) for (let v = -wide; v <= wide; v++) {
      const i = Math.round(x / G) + u, j = Math.round(z / G) + v, g = w.ground.floorAt(i * G, j * G, y + 0.3), q = Math.hypot(i * G - x, j * G - z);
      if (g !== null && Math.abs(g - y) < 1 && q < d && !w.ground.blocked(i * G, j * G, g, R) && (!walks || reaches(x, z, y, i * G, j * G))) { d = q; best = [i, j, g]; }
    }
    return best;
  };
  const steps = (i, j, y) => {
    const k = `${i},${j},${Math.round(y * 2)}`; let l = grid.get(k); if (l) return l; l = [];
    let edge = 0;
    for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) {
      const x = (i + u) * G, z = (j + v) * G, to = w.ground.move(i * G, j * G, y, u * G, v * G, R), g = w.ground.floorAt(x, z, y);
      if (g === null || y - g > 1) { edge++; if (g === null || y - g > DROP) continue; }
      if (Math.hypot(to.x - x, to.z - z) > 0.02 || w.ground.blocked(x, z, g, R)) continue;
      // The side of a slope: a long step gets over it, his feet do not.
      if (g - y > 0.15 && !reaches(i * G, j * G, y, x, z)) continue;
      l.push({ bears: w.ground.under(x, z, g + 0.1)?.floor.bears, at: [i + u, j + v, g], cost: Math.hypot(u, v) * G + (y - g > 3.4 ? 25 : y - g > 1 ? 6 : 0) });
    }
    for (const s of l) s.cost += edge * 0.4 + (process.env.HIGH && s.at[2] < -0.5 ? 40 : 0);
    grid.set(k, l); return l;
  };
  return (from, goals) => {
    const now = w.deeds.done.length + ':' + w.gone.size; if (now !== marks) { marks = now; grid = new Map(); }
    const heavy = w.hero.load > 0;
    const jumps = new Map(), k = (n) => `${n[0]},${n[1]},${Math.round(n[2] * 2)}`;
    for (const l of every('links')) for (const [a, b, low] of [[l.low, l.high, true], [l.high, l.low, false]]) {
      if (l.first && !w.did(l.id) && (l.first === 'low') !== low) continue;
      // One he has to start himself goes up under anybody; those that feel the load rise only under a light one.
      if (l.needs && (w.parts.grade(w.deeds, 0) < l.needs) !== low && (l.self || !low)) continue;
      // Up there without him it does not come down for anybody who waits below.
      if (l.self && low && (w.lifts.get(l.id) ?? 1) > 0.5) continue;
      const p = near(a), q = near(b); if (p && q) jumps.set(k(p), { link: l, low, at: q, cost: 6 + Math.abs(l.high[1] - l.low[1]) });
    }
    // Whoever is heavy goes down with a platform that sinks by itself: he walks round it while there is a way round.
    const traps = w.areas.flatMap((a) => a.links).filter((l) => l.self && l.needs !== undefined && w.parts.grade(w.deeds, 0) >= l.needs);
    const ends = new Map(); for (const g of goals) { const n = near(g.at, 4); if (n) ends.set(k(n), g); }
    const s = near(pos(from), 4, true) ?? near(pos(from), 4); if (!s) return null;
    const cost = new Map([[k(s), 0]]), back = new Map(), buckets = [[s]];
    for (let c = 0; c < buckets.length; c++) for (const n of buckets[c] ?? []) {
      const kn = k(n), cn = cost.get(kn); if (Math.floor(cn * 2) !== c) continue;
      if (ends.has(kn)) { const way = []; let q = kn; while (back.has(q)) { const b = back.get(q); way.unshift({ at: b.at, link: b.link, low: b.low }); q = b.from; } way.unshift({ at: s }); return { goal: ends.get(kn), way, long: cn }; }
      const go = (at, more, link, low) => { const q = k(at), v = cn + more; if (v < (cost.get(q) ?? 1e9) - 1e-6) { cost.set(q, v); back.set(q, { from: kn, at, link, low }); (buckets[Math.floor(v * 2)] ??= []).push(at); } };
      for (const e of steps(...n)) go(e.at, (traps.some((l) => Math.abs(e.at[2] - l.high[1]) < 1 && Math.hypot(e.at[0] * G - l.high[0], e.at[1] * G - l.high[2]) < 1.5) ? 200 : 0) + e.cost + (heavy && e.bears !== undefined ? 60 : 0));
      const j = jumps.get(kn); if (j && (!j.link.door || w.did(j.link.door))) go(j.at, j.cost, j.link, j.low);
    }
    return null;
  };
}

const LIKES = { sword: ['bone', 'arm', 'breath'], maul: ['shoulder', 'arm', 'bone'], pole: ['breath', 'arm', 'bone'], hook: ['arm', 'bone', 'breath'], rule: ['shoulder', 'arm', 'bone'], shears: ['hand', 'breath', 'bone'] };

/** Follows every blow that is on its way to the hero: seconds since it began, seconds in the picture, seconds in which he could have rolled. */
function witness(w) {
  const eye = new Eye(), h = w.hero, blows = new Map(), wide = Math.tan(29 / 57.2958), DT = 1 / HZ; eye.behind(h); let last = null;
  const shows = (b) => {
    const { eye: e, at } = eye.look, f = [at.x - e.x, at.y - e.y, at.z - e.z], n = Math.hypot(...f); f.forEach((v, i) => (f[i] = v / n));
    const flat = Math.hypot(f[0], f[2]), side = [-f[2] / flat, 0, f[0] / flat], up = [-f[0] * f[1] / flat, flat, -f[2] * f[1] / flat], dot = (a, c) => a[0] * c[0] + a[1] * c[1] + a[2] * c[2];
    let why = 'out'; const seen = [0.55, 0.85].some((k) => { const d = [b.x - e.x, b.y + b.tall * k - e.y, b.z - e.z], z = dot(d, f); return z > 0.2 && Math.abs(dot(d, side)) < z * wide * 16 / 9 && Math.abs(dot(d, up)) < z * wide && (why = 'hidden') && w.ground.ray(e, { x: b.x, y: b.y + b.tall * k, z: b.z }) >= 0.97; }); return seen ? '' : why;
  };
  // Out of being hurt he may roll before it is over.
  const up = (b) => (b.stance !== 'hurt' && b.stance !== 'down') || b.t >= (T.blows.common.acts[b.move]?.roll ?? 9);
  return {
    again: () => { eye.behind(h); blows.clear(); last = null; },
    step(target) {
      const held = target && target.stance !== 'dead' ? target : null; eye.update(DT, h, w.ground, held, { x: 0, y: 0 }, false, held ? Math.max(0, held.y - h.y) : 0);
      for (const b of w.foes) {
        const m = b.stance === 'act' ? T.foes[b.sort].moves[b.move] : null, k = blows.get(b.id);
        if (!m?.damage) { if (k && w.now - k.now > 0.5) blows.delete(b.id); continue; }
        const q = k && k.move === b.move && b.t >= k.t ? k : { move: b.move, long: 0, seen: 0, free: 0 }; q.t = b.t; q.now = w.now;
        if (b.t <= m.hit) { q.long += DT; const no = shows(b); if (no) q.no = no + (b === held ? ', locked on' : ', another one'); else q.seen += DT; if (up(h)) q.free += DT; q.busy = h.busy; }
        blows.set(b.id, q);
      }
    },
    /** What is to be said about the blow that just landed. */
    of(b) {
      const q = b && blows.get(b.id), wall = b ? w.ground.ray({ x: h.x, y: h.y + 1.1, z: h.z }, { x: b.x, y: b.y + 1.1, z: b.z }) < 0.95 : false, since = last === null ? 9 : w.now - last; last = w.now;
      return { seen: q?.seen ?? 0, free: q?.free ?? 0, long: q?.long ?? 0, no: q?.no ?? '', room: eye.room, busy: q?.busy ?? '?', since, wall };
    },
  };
}
/** Why a death was not his own fault, or ''. Half a second is what a slow hand needs to see a blow and roll; the second blow of a row is shorter and must be seen nearly whole. */
/** How long before it lands somebody notices that something is coming down on him, in seconds. A guess. */
const NOTICE = { masher: 0.5, first: 1, usual: 1.6, skilled: 2.5 };
const unfair = (d) => (d.by === 'fall' || d.by === 'from above' || !d.sight ? '' : d.sight.wall ? 'through a wall' : d.sight.seen < Math.min(0.5, d.sight.long * 0.8) ? `not in the picture (${d.sight.no})` : d.sight.free < 0.25 ? 'still reeling from the last blow' : '');

const PEOPLE = await get('people');
/** Out of the first area he comes with five levels, a stranger to such games with ten; the weapon once made better, the lid, the coat, two rivets left; FLASK=1,1 are the steps of the flask, more sips and better ones. */
const FLASK = (process.env.FLASK ?? '1,1').split(',').map(Number);
function begins(who, weapon) {
  const g = gear.freshGear(); if (AREA === 'gate') return { ...g, flask: null };
  const n = +(process.env.LEVELS ?? (who === 'first' ? 10 : 5)), l = LIKES[weapon], stats = { ...g.stats }; for (let i = 0; i < n; i++) stats[l[i % l.length]]++;
  const wear = (process.env.WEAR ?? 'coat') + '-', cloth = Object.fromEntries(Object.keys(T.gear.clothes).filter((k) => k.startsWith(wear)).map((k) => [k, 1]));
  return { ...g, stats, up: { [weapon]: +(process.env.UP ?? 1) }, bag: { ...g.bag, ...cloth, [weapon]: 1, lid: 1, rivet: 2 }, flask: { more: FLASK[0], better: FLASK[1] }, weight: +(process.env.WEIGHT ?? 0) };
}
export function journey(who, seed, weapon, { minutes = 90, style = 'roll', log = false } = {}) {
  sent = 1; const w = new World(parts(T), AREAS, { ...fresh(''), ...begins(who, weapon), done: [...DONE] }, seed), r = rnd(seed), way = guide(w), mind = fighter(who, style, r), h = w.hero, folk = new Folk(PEOPLE); w.folk = folk;
  const out = { won: false, deaths: [], levels: 0, falls: 0, drinks: 0, quiet: [], grades: [0, 0, 0, 0], times: {}, lost: 0, bossTries: 0, seen: new Set(), stuck: [] };
  let since = { s: 0, deaths: 0, tries: 0, drinks: 0, hits: 0 }; out.stages = [];
  const stage = () => { const d = w.deeds; out.stages.push({ id: AREAS[sent - 1].id, s: w.now - since.s, deaths: out.deaths.length - since.deaths, tries: out.bossTries - since.tries, drinks: out.drinks - since.drinks, hits: (out.hits?.length ?? 0) - since.hits, levels: out.levels, up: Math.max(0, ...Object.values(d.up ?? {})), bowls: gear.build(d).drinks ?? h.drinks, worn: Object.values(d.worn).filter(Boolean).join(' '), bag: { ...d.bag }, weight: d.weight, stats: { ...d.stats }, left: [...AREAS[sent - 1].items, ...AREAS[sent - 1].signs].filter((q) => !w.did(q.id) && !given.has(q.id)).map((q) => q.id) }); since = { s: w.now, deaths: out.deaths.length, tries: out.bossTries, drinks: out.drinks, hits: out.hits?.length ?? 0 }; };
  const lead = [], clock = () => `${Math.floor(w.now / 60)}:${String(Math.floor(w.now % 60)).padStart(2, '0')}`;
  const say = (...s) => { if (log) console.log(clock().padStart(6), `hp ${Math.round(h.hp)}/${h.hpMax} drinks ${h.drinks} weight ${w.deeds.weight} grade ${h.load}`.padEnd(48), ...s); };
  const eyes = witness(w); let sight = null;
  const given = new Set(); let plan = null, planT = 0, lastFight = 0, build = gear.build(w.deeds), stood = 0, last = pos(h), home = false, step = 0, by = '', careful = 0, aside = 0, shutOut = -1, hole = '', held = [0, 0], pressed = 0, round = 0, turned = 1.6;
  const dress = () => {
    let d = w.deeds; const bag = d.bag;
    const want = bag[weapon] ? weapon : ['sword', 'hook', 'pole', 'maul', 'shears'].find((k) => bag[k]);
    const put = (slot, id) => { if (id && bag[id] && d.worn[slot] !== id) { const n = gear.wear(d, slot, id); if (n) d = n; } };
    put('right', want); if (want && !T.gear.weapons[want].both && !process.env.NOSHIELD) put('left', 'lid');
    // Better clothes only as long as he stays in the same grade with some room to carry.
    for (const [id, c] of Object.entries(T.gear.clothes)) if (bag[id] && c.less > (T.gear.clothes[d.worn[c.slot]]?.less ?? -1)) { const n = gear.wear(d, c.slot, id); if (n && (gear.wornWeight(n) + 15) / gear.bears(n) < 0.7) d = n; }
    if (d !== w.deeds) { w.deeds = d; w.changed(); say('wears', JSON.stringify(d.worn)); } build = gear.build(w.deeds);
  };
  const raise = () => {
    for (let n = 0; ; n++) { const l = LIKES[weapon], d = gear.raise(w.deeds, l[out.levels % l.length]); if (!d) break; w.deeds = d; out.levels++; w.changed(); }
    for (;;) { const d = gear.improve?.(w.deeds, w.deeds.worn.right); if (!d) break; w.deeds = d; w.changed(); say('improves', w.deeds.worn.right); }
    build = gear.build(w.deeds);
  };
  // What the one with the bowls would take and give something for; and what he has for the flask, which goes over when he sits down at a lamp and she is there.
  const BOWLS = { fish: 'bowls-fish', leek: 'bowls-leek', tomato: 'bowls-tomato', jam: 'bowls-jam' }, bowls = () => { if (Object.entries(BOWLS).some(([k, m]) => w.deeds.bag[k] && !w.deeds.done.includes(m))) for (const q of all('people')) if (q.who === 'bowls') given.delete(q.id); };
  const chance = rnd(seed + 5), hands = (sits) => {
    const d = () => w.deeds, f = out.flask ??= { sat: 0, met: 0, gave: [], first: null };
    if (sits) { f.sat++; if (her.present(d())) { f.met++; for (const of of ['more', 'better']) for (let n; (n = gear.better(d(), of)); ) { w.deeds = n; f.gave.push(w.now); say('gives her', of, JSON.stringify(n.flask)); } w.changed(); h.drinks = gear.build(d()).drinks; build = gear.build(d()); } }
    her.roll(d(), chance); her.turned(d());
  };
  const goals = () => {
    if (w.deeds.drop && !(out.laid && [...all('items'), ...all('people'), ...all('links').filter((q) => q.first)].some((q) => Math.abs((q.at ?? q.low)[1] - h.y) < 1 && far(q.at ?? q.low, pos(h)) < 45 && far(q.at ?? q.low, w.deeds.drop.at) > 8 && !w.did(q.id) && !given.has(q.id) && !out.seen.has(q.id)))) return [{ id: 'weight', at: w.deeds.drop.at }];
    const lamps = all('rests').filter((q) => w.deeds.lit.includes(q.id));
    if (home && lamps.length) return lamps.map((q) => ({ id: q.id, at: q.at, rest: true }));
    // A lamp in sight draws him before anything else.
    const light = all('rests').filter((q) => !w.deeds.lit.includes(q.id) && far(q.at, pos(h)) < 30 && Math.abs(q.at[1] - h.y) < 3); if (light.length && !out.dark) return light.map((q) => ({ id: q.id, at: q.at }));
    const l = [...all('rests').filter((q) => !w.deeds.lit.includes(q.id)), ...all('items').filter((q) => !w.did(q.id)), ...all('doors').filter((q) => !w.did(q.id) && (!q.key || w.deeds.bag[q.key])).flatMap((q) => (q.side ? [{ ...q, at: q.side }] : [0.7, -0.7].map((d) => ({ ...q, door: q.at, at: [q.at[0] + Math.sin(q.yaw * Math.PI / 180) * d, q.at[1], q.at[2] + Math.cos(q.yaw * Math.PI / 180) * d] })))), ...all('signs'), ...all('people').filter((q) => !q.stage), ...all('links').filter((q) => q.first && (!q.door || w.did(q.door)) && !w.did(q.id) && !out.seen.has(q.id)).map((q) => ({ id: q.id, at: q.first === 'low' ? q.low : q.high, link: q }))].filter((q) => !given.has(q.id) && !out.seen.has(q.id));
    return l;
  };
  dress();
  while (w.now < minutes * 60) {
    step++;
    if (h.stance === 'dead') { w.step(still()); if (w.dead > 2) { out.deaths.push({ s: w.now, by, many: out.many ?? 0, sight, at: pos(h).map(Math.round), left: h.drinks, area: AREAS[sent - 1].id }); w.wake(); hands(false); eyes.again(); sight = null; out.laid = null;
      // Twice down the same hole after the same thing: he leaves it there.
      if (hole && (by === 'from above' || by === 'fall')) { (out.holes ??= {})[hole] = (out.holes[hole] ?? 0) + 1; if (out.holes[hole] >= 2) { out.seen.add(hole); say('gives up', hole); } } hole = ''; build = gear.build(w.deeds); plan = null; home = false; by = ''; dress(); } }
    else {
      out.grades[h.load] += 1 / HZ;
      const rests = w.foes.find((b) => w.parts.lain?.(b)), up = w.foes.filter((b) => b.stance !== 'dead' && b !== rests && b.way !== 'fall' && Math.abs(b.y - h.y) < 1.8 && Math.hypot(b.x - h.x, b.z - h.z) < (w.room ? 30 : 9) && (w.parts.awake(b) || Math.hypot(b.x - h.x, b.z - h.z) < 4.5) && !(T.foes[b.sort].under && b.stance === 'idle') && w.ground.ray({ x: h.x, y: h.y + 1.2, z: h.z }, { x: b.x, y: b.y + 1.2, z: b.z }) >= 0.99);
      let wish;
      if (up.length && h.way === 'ground') {
        if (w.now - lastFight > 60) out.quiet.push([Math.round(lastFight), Math.round(w.now - lastFight), AREAS[sent - 1].id, ...pos(h).map(Math.round)]); lastFight = w.now; out.many = up.length; out.fights = out.fights ?? {}; out.fights[up.length] = (out.fights[up.length] ?? 0) + 1 / HZ; wish = mind({ field: w, h, up, build, lumps: lead.filter((l) => !w.did(l.id)) });
        // SETDOWN=2 or 3: from this grade on he sets his load down before a fight, as the game lets him, and takes it back afterwards.
        if (process.env.SETDOWN && h.load >= +process.env.SETDOWN && w.deeds.weight && !w.deeds.drop && !w.room && h.stance === 'idle' && up.every((b) => Math.hypot(b.x - h.x, b.z - h.z) > 3)) { w.layDown(1); build = gear.build(w.deeds); out.eased = (out.eased ?? 0) + 1; say('sets it down before the fight, grade now', h.load); }
        // He sees the shadow of what comes down, sooner or later as his eyes are, and walks out of it unless he is in the middle of something.
        const over = w.falls.find((q) => q.at > w.now && q.at - w.now < NOTICE[who] && Math.hypot(q.x - h.x, q.z - h.z) < q.r + 0.6);
        if (over && h.stance === 'idle') { const d = Math.hypot(h.x - over.x, h.z - over.z) || 1; wish.x = (h.x - over.x) / d || 1; wish.z = (h.z - over.z) / d; wish.light = wish.heavy = wish.drink = false; if (over.at - w.now < 0.7) wish.roll = true; }
        // He sees the edge: whatever he does, he does it towards the floor.
        const n = Math.hypot(wish.x, wish.z), reach = wish.roll ? 4.2 : 1, holds = (a) => { for (let q = 0.5; q <= reach; q += 0.5) { const f = w.ground.floorAt(h.x + Math.sin(a) * q, h.z + Math.cos(a) * q, h.y + 0.3); if (f === null || h.y - f > 1.2) return false; } return true; };
        if (n > 0.1) { const a = Math.atan2(wish.x, wish.z), turn = [0, 0.6, -0.6, 1.2, -1.2, 1.9, -1.9, 2.6, -2.6, Math.PI].find((q) => holds(a + q)); if (turn === undefined) { wish.roll = false; wish.x = wish.z = 0; } else { wish.x = Math.sin(a + turn) * n; wish.z = Math.cos(a + turn) * n; } }
        // Something stands between him and the foe: he walks round it.
        const pushes = !wish.roll && Math.hypot(wish.x, wish.z) > 0.5 && h.stance === 'idle'; if (pushes && Math.hypot(h.x - held[0], h.z - held[1]) < 0.02) pressed++; else if (w.now > round) pressed = 0; held = [h.x, h.z];
        if (pressed > 40) { round = w.now + 1.2; turned = -turned; pressed = 0; } if (w.now < round && pushes) { const a = Math.atan2(wish.x, wish.z) + turned; wish.x = Math.sin(a); wish.z = Math.cos(a); }
        plan = null;
      } else {
        wish = still();
        if (h.way === 'climb') { const l = w.walk.ride?.link; if (l) { const k = w.walk.ride.up ? 1 : -1; wish.x = Math.sin(l.yaw * Math.PI / 180) * k; wish.z = Math.cos(l.yaw * Math.PI / 180) * k; } }
        else if (h.way === 'still') w.free();
        // The last one has sat down and waits to be lifted.
        else if (rests && h.stance === 'idle') { const d = Math.hypot(rests.x - h.x, rests.z - h.z) || 1; if (w.near?.what === 'raise') { if (step % 20 === 0) wish.use = true; } else { wish.x = (rests.x - h.x) / d * 0.5; wish.z = (rests.z - h.z) / d * 0.5; } }
        else if (h.way === 'ground' && h.stance === 'idle') {
          if (h.hp < h.hpMax * 0.5 && h.drinks > 0 && !w.room) wish.drink = true;
          else {
            if (!home && shutOut !== w.deeds.done.length && !w.deeds.drop && w.deeds.lit.length && ((h.drinks === 0 && h.hp < h.hpMax * 0.7) || w.deeds.weight >= gear.levelPrice(w.deeds) * (who === 'first' ? 1 : 1.5))) { home = true; plan = null; }
            if (!plan || --planT < 0) {
              let l = goals(); plan = l.length ? way(h, l) : null; planT = 600;
              if (!plan && !home && !w.deeds.drop) { out.dark = true; l = goals(); out.dark = false; plan = l.length ? way(h, l) : null; }
              if (!plan && home) { home = false; shutOut = w.deeds.done.length; if (out.noHome?.at(-1) !== shutOut) { (out.noHome ??= []).push(shutOut); say('NO WAY BACK to a lamp from here'); } }
              else if (!plan && w.deeds.drop) { say('cannot reach the heap'); out.stuck.push('heap ' + w.deeds.drop.at.map(Math.round)); w.deeds.drop = null; }
              else if (!plan) {
                const boss = process.env.NOBOSS ? undefined : all('foes').find((q) => q.room && !w.did(q.id)); if (!boss) { const left = [...all('items'), ...all('signs')].filter((q) => !w.did(q.id) && !given.has(q.id)).map((q) => q.id); out.ready ??= { left }; stage(); if (sent === AREAS.length) { out.won = true; break; } sent++; out.ready = undefined; shutOut = -1; continue; }
                // Nothing left to see: once more to the lamp, then the boss.
                if (!out.ready) { out.ready = { s: w.now, levels: out.levels, up: w.deeds.up ?? {}, worn: { ...w.deeds.worn }, deaths: out.deaths.length, left: [...all('items'), ...all('signs')].filter((q) => !w.did(q.id) && !given.has(q.id)).map((q) => q.id) }; home = true; continue; }
                plan = way(h, [{ id: boss.id, at: boss.at }]); if (!plan) { out.stuck.push('boss from ' + pos(h).map(Math.round)); break; }
              }
            }
            const thin = plan?.way.slice(0, 5).some((n) => !n.link && (w.ground.under(n.at[0] * G, n.at[1] * G, n.at[2] + 0.2)?.floor.bears ?? 9) < h.load);
            const bare = thin && out.knows ? w.parts.grade({ ...w.deeds, weight: 0 }, 0) : 0;
            if (thin && out.knows && plan.way.slice(0, 5).some((n) => !n.link && (w.ground.under(n.at[0] * G, n.at[1] * G, n.at[2] + 0.2)?.floor.bears ?? 9) < bare)) { say('too heavy for the boards by what he wears', plan.goal.id); (out.heavy ??= new Set()).add(plan.goal.id); out.seen.add(plan.goal.id); if (w.deeds.drop) w.deeds.drop = null; plan = null; continue; }
            if (thin && out.knows && w.deeds.weight && !out.laid) { w.layDown(1); build = gear.build(w.deeds); out.laid = [...w.deeds.drop.at]; say('lays it all down before the boards', 'grade now', h.load); }
            if (plan) {
              while (plan.way.length && !plan.way[0].link && Math.hypot(plan.way[0].at[0] * G - h.x, plan.way[0].at[1] * G - h.z) < (w.now < careful ? 0.12 : 0.35)) plan.way.shift();
              const n = plan.way[0];
              if (n?.link) { const e = n.low ? n.link.low : n.link.high; if (w.near?.id === n.link.id) { if (step % 20 === 0) wish.use = true; if (h.way !== 'ground') plan = null; } else { const d = Math.max(0.3, Math.hypot(e[0] - h.x, e[2] - h.z)); wish.x = (e[0] - h.x) / d * 0.5; wish.z = (e[2] - h.z) / d * 0.5; } }
              // Caught on an edge: a few steps some other way, then once more.
              else if (n && careful - w.now > 2) { const a = [0, 1, -1, 2, -2, 3].map((q) => aside + q).find((q) => (w.ground.floorAt(h.x + Math.sin(q) * 1.2, h.z + Math.cos(q) * 1.2, h.y + 0.3) ?? -99) > h.y - 1); if (a !== undefined) { wish.x = Math.sin(a) * 0.5; wish.z = Math.cos(a) * 0.5; } }
              else if (n) { const d = Math.hypot(n.at[0] * G - h.x, n.at[1] * G - h.z) || 1; wish.x = (n.at[0] * G - h.x) / d; wish.z = (n.at[1] * G - h.z) / d; wish.run = home || !!w.deeds.drop; }
              else {
                const g = plan.goal, d = Math.hypot(g.at[0] - h.x, g.at[2] - h.z) || 1;
                if (w.near?.id === g.id || (d <= 0.6 && w.near && ['item', 'chest'].includes(w.near.what))) { if (step % 20 === 0) { wish.use = true; if (g.rest) { home = false; } } } else if (d <= 0.5 && g.door) { const e = Math.hypot(g.door[0] - h.x, g.door[2] - h.z) || 1; wish.x = (g.door[0] - h.x) / e * 0.5; wish.z = (g.door[2] - h.z) / e * 0.5; } else if (d > 0.5) { wish.x = (g.at[0] - h.x) / d * 0.5; wish.z = (g.at[2] - h.z) / d * 0.5; }
              }
            }
          }
        }
      }
      if (h.way !== 'ground' && plan?.way[0]?.link) plan = null;
      const wasStill = h.way, was = [...pos(h), h.stance, h.busy];
      w.step(wish); eyes.step(up.length ? wish.target : null);
      if (h.way === 'fall' && wasStill === 'ground') { hole = up.length ? '' : plan?.goal.id ?? ''; say('steps off at', was.slice(0, 3).map((v) => v.toFixed(1)).join(' '), was[3], was[4], up.length ? 'fighting ' + up.map((b) => b.sort + '.' + (b.move || b.stance)) : 'walking to ' + plan?.goal.id, 'wish', wish.x.toFixed(1), wish.z.toFixed(1), wish.roll ? 'roll' : ''); }
      if (h.way === 'still' && wasStill !== 'still') plan = null;
      // A platform that went down under him on the way to the lamp would do so every time: he goes on without the lamp.
      if (h.way === 'lift' && wasStill === 'ground' && home && !w.deeds.drop && w.areas.some((q) => (q.doors ?? []).concat(q.links ?? []).some((l) => l.self && Math.hypot(l.high[0] - h.x, l.high[2] - h.z) < 2))) { out.sank = true; plan = null; }
      if (home && out.sank && h.load > 1) home = false;
      if (far(pos(h), last) > 1 || up.length || h.way !== 'ground') { stood = 0; last = pos(h); } else if (++stood % (HZ * 3) === HZ) { careful = w.now + 3; aside = r() * 6.28; plan = null; } else if (stood > HZ * 12) { const g = plan?.goal; out.stuck.push(`${g?.id} at ${pos(h).map((v) => v.toFixed(1))} way ${plan?.way.length} near ${w.near?.id}`); say('stuck', out.stuck.at(-1)); if (g) out.seen.add(g.id); plan = null; home = false; stood = 0; if (out.stuck.length > 30) break; }
    }
    for (const n of w.take()) {
      if (n.t === 'hit' && n.who === h) { sight = eyes.of(n.by); if (n.by) (out.hits ??= []).push({ by: `${n.by.sort}.${n.by.move || '?'}`, sight }); }
      if (n.t === 'hit' && n.who === h) by = n.by ? `${n.by.sort}.${n.by.move || '?'}` : 'from above';
      if (n.t === 'drank' || n.t === 'drink') out.drinks++;
      if (n.t === 'found') { say('found', n.item); bowls(); out.times[n.item] ??= w.now; dress(); plan = null; }
      if (n.t === 'read') { given.add(n.id); say('reads', n.id); plan = null; }
      if (n.t === 'talk') { given.add(w.near?.id); given.add(all('people').find((q) => q.who === n.who && far(q.at, pos(h)) < 6)?.id); say('talks', n.who); w.free(); if (n.who !== 'guide') { folk.speak(n.who, w.deeds); w.changed(); } if (n.who === 'bowls') { bowls(); dress(); } plan = null; }
      if (n.t === 'lit') { say('lamp', n.rest); if (w.handFlask()) { build = gear.build(w.deeds); say('she gives him the flask'); } out.times[n.rest] = w.now; plan = null; home = true; }
      if (n.t === 'rested') { hands(true); raise(); say('rests, levels', out.levels); w.free(); plan = null; home = false; }
      if (n.t === 'opened') { say('opens', n.id); plan = null; } if (n.t === 'other-side' || n.t === 'locked' || n.t === 'too-light') { say(n.t, n.id); out.seen.add(n.id); plan = null; }
      if (n.t === 'moved') { given.add(n.id); }
      if (n.t === 'carried-off') { out.stolen = (out.stolen ?? 0) + 1; say('his heap is carried off by', w.place(n.who)?.id ?? n.who.sort, 'he is', Math.round(far(pos(n.who), pos(h))), 'm away'); plan = null; } if (n.t === 'set-down') { out.back = (out.back ?? 0) + 1; say('his heap is set down'); plan = null; }
      if (n.t === 'died' && n.who !== h) { say('beats', n.who.sort, w.place(n.who)?.id ?? ''); }
      if (n.t === 'died' && n.who === h) say('DIES by', by, 'at', pos(h).map(Math.round).join(' '), sight ? `seen ${sight.seen.toFixed(2)} of ${sight.long.toFixed(2)} s, free ${sight.free.toFixed(2)}, last blow ${sight.since.toFixed(1)} s ago, ${sight.busy}${sight.wall ? ', THROUGH A WALL' : ''}` : '');
      if (n.t === 'landed' && n.who === h && n.deep > 3) { out.falls++; by = 'fall'; say('falls', n.deep.toFixed(1)); }
      if (n.t === 'dropped') { build = gear.build(w.deeds); } if (n.t === 'lost-weight') { out.lost += n.count; say('loses for good', n.count); }
      if (n.t === 'picked-up') { out.laid = null; say('takes back', n.count); build = gear.build(w.deeds); plan = null; } if (n.t === 'weight') build = gear.build(w.deeds);
      if (n.t === 'room') { out.bossTries++; if (out.bossFrom === undefined) { out.bossFrom = w.now; out.bossFlask = `${w.deeds.flask?.more},${w.deeds.flask?.better}`; out.bossLevels = out.levels; out.bossDeaths = out.deaths.length; out.bossUp = Math.max(0, ...Object.values(w.deeds.up ?? {})); } say('the mist shuts'); } if (n.t === 'won') { say('THE BOSS FALLS'); stage(); if (sent === AREAS.length) out.won = true; else { sent++; out.ready = undefined; shutOut = -1; home = true; plan = null; } }
      if (n.t === 'sat') say('it has sat down'); if (n.t === 'lifted') { w.released(n.who); w.free(); say('lifts it down'); }
      if (n.t === 'hit' && n.who === h && process.env.HITS) say('hit by', n.by?.sort, n.by?.move, 'free', sight?.free.toFixed(2));
      if (n.t === 'broke') { say('a board breaks'); out.broke = (out.broke ?? 0) + 1; out.knows = true; }
    }
    if (out.won) break;
  }
  return { ...out, s: w.now, deeds: w.deeds, clock: clock() };
}

if (process.argv[1].endsWith('check-way.mjs')) {
  const runs = +(process.argv[2] ?? 5), weapon = process.argv[3] ?? 'sword', whos = process.argv[4] ? [process.argv[4]] : ['first', 'usual', 'skilled'], count = (l) => Object.entries(l.reduce((o, k) => ((o[k] = (o[k] ?? 0) + 1), o), {})).sort((a, b) => b[1] - a[1]).map(([k, n]) => `${k} ${n}`).join(', ');
  for (const who of whos) {
    const l = Array.from({ length: runs }, (_, i) => journey(who, 501 + i * 91, weapon, { style: process.env.STYLE ?? 'roll', minutes: +(process.env.MIN ?? 90), log: !!process.env.LOG })), mid = (f) => { const q = l.map(f).filter((v) => v !== undefined && v !== null && !Number.isNaN(v)).sort((a, b) => a - b); return q.length ? q[q.length >> 1] : NaN; }, m = (s) => (s / 60).toFixed(1);
    const g = [0, 1, 2, 3].map((k) => l.reduce((n, x) => n + x.grades[k], 0)), sum = g.reduce((a, b) => a + b, 0);
    console.log(`\n${who} with ${weapon}: ${l.filter((x) => x.won).length}/${runs} reach the end, middle ${m(mid((x) => x.s))} min, deaths ${mid((x) => x.deaths.length)}, boss tries ${mid((x) => x.bossTries)} (mean ${(l.reduce((n, x) => n + x.bossTries, 0) / runs).toFixed(1)}, most ${Math.max(...l.map((x) => x.bossTries))}), boss first met at ${m(mid((x) => x.bossFrom))} min after ${mid((x) => x.bossDeaths)} deaths with ${mid((x) => x.bossLevels)} levels, weapon +${mid((x) => x.bossUp)}`);
    console.log('  grades light/even/heavy/pressed %:', g.map((v) => Math.round(v / sum * 100)).join(' / '), ' lost for good', mid((x) => x.lost));
    console.log('  first found at min:', (AREA === 'gate' ? ['gate-lamp', 'sword', 'hook', 'lid', 'maul', 'pole', 'coat-body', 'apron-body', 'shears', 'gate-lamp2'] : [...all('rests').map((q) => q.id), ...(AREA === 'pillar' ? ['dial', 'robe-body', 'plumb'] : ['umbrella', 'coat-stand', 'beam-star', 'pendulum', 'mover-body', 'gown-body'])]).map((k) => `${k} ${m(mid((x) => x.times[k]))}`).join(', '));
    console.log('  deaths by:', count(l.flatMap((x) => x.deaths.map((d) => d.by))));
    console.log('  foes at once when he died:', count(l.flatMap((x) => x.deaths.filter((d) => !T.foes[d.by.split('.')[0]]?.boss && d.by !== 'fall').map((d) => d.many + ' foes'))), ' minutes of fight against 1/2/3/4:', [1, 2, 3, 4].map((k) => (l.reduce((n, x) => n + (x.fights?.[k] ?? 0), 0) / 60 / l.length).toFixed(1)).join(' / '));
    const dead = l.flatMap((x) => x.deaths).filter((d) => d.sight), hits = l.flatMap((x) => x.hits ?? []);
    console.log(`  not his fault: ${dead.filter(unfair).length} of ${dead.length} deaths, ${hits.filter(unfair).length} of ${hits.length} blows. Deaths:`, count(dead.filter(unfair).map((d) => `${unfair(d)}: ${d.by}`)), ' Blows:', count(hits.filter(unfair).map((d) => `${unfair(d)}: ${d.by}`)));
    const tight = (d) => d.sight.room < 1.3 && !d.by.startsWith('fall');
    console.log(`  eye pressed against a wall (under 1.3 m from his head): ${dead.filter(tight).length} of ${dead.length} deaths, ${hits.filter(tight).length} of ${hits.length} blows. Deaths:`, count(dead.filter(tight).map((d) => d.by + ' at ' + d.at.join(' '))));
    { const f = l.map((x) => x.flask).filter(Boolean), sum = (k) => f.reduce((n, x) => n + x[k], 0); console.log(`  flask: sat down ${sum('sat')} times, she was there ${sum('met')}; first thing given to her at min ${f.map((x) => x.gave.length ? m(x.gave[0]) : '-').join(' ')}; steps (more,better) before the first boss ${l.map((x) => x.bossFlask ?? '-').join(' ')}, at the end ${l.map((x) => `${x.deeds.flask?.more},${x.deeds.flask?.better}`).join(' ')}`); }
    if (l.some((x) => x.stolen)) console.log('  heap carried off:', l.reduce((n, x) => n + (x.stolen ?? 0), 0), 'got back:', l.reduce((n, x) => n + (x.back ?? 0), 0));
    console.log('  what he was doing when he died:', count(dead.map((d) => d.sight.busy)));
    console.log('  deaths at:', count(l.flatMap((x) => x.deaths.map((d) => d.at.map((v) => Math.round(v / 6) * 6).join(' ')))));
    if (AREAS.length > 1) for (const [i, a] of AREAS.entries()) {
      const q = l.map((x) => x.stages[i]).filter(Boolean), md = (f) => { const v = q.map(f).sort((x, y) => x - y); return v.length ? v[v.length >> 1] : NaN; }; if (!q.length) continue;
      console.log(`  ${a.id}: ${q.length} through, middle ${m(md((x) => x.s))} min (${m(Math.min(...q.map((x) => x.s)))} to ${m(Math.max(...q.map((x) => x.s)))}), deaths ${md((x) => x.deaths)}, boss tries ${md((x) => x.tries)}, drinks ${md((x) => x.drinks)}, blows taken ${md((x) => x.hits)}; comes out with ${md((x) => x.levels)} levels, weapon +${md((x) => x.up)}, bowls ${md((x) => x.bowls)}, weight ${md((x) => x.weight)}, wears ${count(q.map((x) => x.worn))}; not seen: ${count(q.flatMap((x) => x.left))}`);
      const d = l.flatMap((x) => x.deaths).filter((x) => x.area === a.id); console.log(`    died with bowls left/none: ${d.filter((x) => x.left > 0).length} / ${d.filter((x) => !x.left).length}; over a minute without a fight: ${count(l.flatMap((x) => x.quiet.filter((v) => v[2] === a.id).map((v) => v[1] + ' s to ' + v.slice(3).map((c) => Math.round(c / 6) * 6).join(' '))))}`);
    }
    if (l.some((x) => x.heavy || x.holes)) console.log('  turned back before boards that break, too heavy by what he wears:', count(l.flatMap((x) => [...(x.heavy ?? [])])), ' fell twice and gave up:', count(l.flatMap((x) => Object.entries(x.holes ?? {}).filter(([, n]) => n > 1).map(([k]) => k))));
    console.log('  over a minute without a fight:', JSON.stringify(l[0].quiet), ' stuck:', count(l.flatMap((x) => x.stuck.map((s) => s.slice(0, 70)))), ' never seen:', count(l.flatMap((x) => x.ready?.left ?? [])));
  }
}
