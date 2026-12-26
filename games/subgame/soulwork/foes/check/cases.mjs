// The particular habits of the foes of the second and the third area, each tried in the real fight without a picture.
// node foes/check/cases.mjs : prints one line for each, "no" where it does not do what docs/FOES.md says.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const { Ring, NO, bearing } = await import('./ring.mts'), { Pack, STEALS } = await import('../pack.ts'), foes = (await import('../../content/foes.ts')).default;
let bad = 0;
const say = (what, ok, more = '') => { if (!ok) bad++; console.log(`${ok ? 'yes' : 'no '}  ${what}  ${more}`); };
const make = (place, seed = 7) => {
  const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647, ring = new Ring(foes, place, rnd), pack = new Pack(foes, rnd), seen = [];
  const run = (secs, each = () => {}, wish = () => NO) => {
    for (let i = 0; i < secs * 60; i++) {
      each(ring); const o = pack.step(1 / 60, ring.hero, ring.foes, ring.field); ring.step(wish(ring), o);
      for (const f of ring.foes) if (f.stance === 'act' && f.t < 1 / 50 + 1 / 60 && seen.at(-1)?.move !== f.move) seen.push({ id: f.id, move: f.move, at: ring.now });
      for (const [id, q] of o) if (q.take) seen.push({ id, move: 'take', at: ring.now });
    }
  };
  return { ring, pack, run, seen };
};
const well = (r) => { r.hero.hp = r.hero.hpMax = 9999; };

// The house runs to what falls and catches it.
{
  const { ring, run, seen } = make([{ sort: 'household', x: 0, z: 5 }]); ring.hero.x = 0; ring.hero.z = -4; ring.foes[0].hp = 1000;
  run(4, well); ring.field.falls = [{ x: 4, z: 2, r: 1.2, at: ring.now + 2.6 }]; let near = 99;
  run(4, (r) => { well(r); if (Math.abs(r.now - r.field.falls[0].at) < 0.05) near = Math.min(near, Math.hypot(r.foes[0].x - 4, r.foes[0].z - 2)); });
  const c = seen.find((q) => q.move === 'catch'); say('household catches what falls', !!c, c ? `at ${c.at.toFixed(1)} s, due ${ring.field.falls[0].at.toFixed(1)} s, ${near.toFixed(1)} m off, life ${ring.foes[0].hp.toFixed(0)} from 1000` : `${near.toFixed(1)} m off`);
}
// In phase two nobody catches any more.
{
  const { ring, run, seen } = make([{ sort: 'household', x: 0, z: 5 }]); ring.hero.x = 0; ring.hero.z = 0; ring.foes[0].hp = 600;
  run(8, well); ring.field.falls = [{ x: 4, z: 8, r: 1.2, at: ring.now + 2.6 }]; run(4, well);
  say('the family round the table lets it fall', seen.some((q) => q.move === 'collapse') && !seen.some((q) => q.move === 'catch'));
}
// The catcher: silent one is not noticed, a runner is, a falling one is taken out of the air.
{
  const a = make([{ sort: 'catcher', x: 0, z: 5 }]); a.ring.hero.x = 0; a.ring.hero.z = 1; a.run(12, well); say('catcher: who stands still 4 m off is left alone', !a.seen.length);
  const b = make([{ sort: 'catcher', x: 0, z: 5 }]); b.ring.hero.x = -4; b.ring.hero.z = 1; b.run(4, well, (r) => ({ ...NO, x: 1, run: true })); say('catcher: hears a runner', b.seen.some((q) => q.move === 'catch'), b.seen.map((q) => q.move).join(' '));
  const c = make([{ sort: 'catcher', x: 0, z: 5 }]); const h = c.ring.hero; h.x = 0; h.z = 3; h.y = 6; c.run(1.6, (r) => { h.way = r.now < 1.1 ? 'fall' : 'walk'; h.vy = 9; h.y = Math.max(0, 6 - 5 * r.now * r.now); }); say('catcher: catches one who falls past it', c.seen.some((q) => q.move === 'catch'), `life ${h.hp.toFixed(0)} of ${h.hpMax.toFixed(0)}, ${c.seen.map((q) => q.move).join(' ')}`);
}
// The rummager: leaves the heap alone as long as STEALS is off. With it on it takes the heap that lies about, is slower with it, and leaves it when it dies.
{
  const { ring, run, seen } = make([{ sort: 'rummager', x: 0, z: 5 }]); ring.hero.x = 0; ring.hero.z = -1; ring.field.heap = { x: 5, y: 0, z: 8 };
  run(10, (r) => { well(r); if (seen.some((q) => q.move === 'take')) r.field.heap = null; });
  const t = seen.find((q) => q.move === 'take'); say(STEALS ? 'rummager: takes the heap' : 'rummager: leaves the heap alone', !!t === STEALS, t ? `after ${t.at.toFixed(1)} s, then ${[...new Set(seen.filter((q) => q.at > t.at).map((q) => q.move))].join(' ')}` : '');
}
// Alone with one who waits by the wall: does a wardrobe look like a wardrobe?
{
  const { ring, run, seen } = make([{ sort: 'shutin', x: 0, z: 5 }]); ring.hero.x = 0; ring.hero.z = 0; run(10, well); say('wardrobe: still while nobody comes near', !seen.length && Math.hypot(ring.foes[0].x, ring.foes[0].z - 5) < 0.05);
  ring.hero.z = 2; run(6, well); say('wardrobe: opens when one stands before it', seen.length > 0, seen.map((q) => q.move).join(' '));
}
// The leaner: with a wall in its way it slides down, with nothing there it runs its nine metres.
{
  const go = (wall) => { const { ring, run, seen } = make([{ sort: 'leaner', x: 0, z: 9 }]); ring.hero.x = 0; ring.hero.z = 5; const mv = ring.field.ground.move; if (wall) ring.field.ground.move = (x, z, y, dx, dz, r) => (z + dz < 4 ? { x: x + dx, z: 4 } : mv(x, z, y, dx, dz, r)); ring.hero.r = 0.35;
    let from = null, far = 0; run(5, (r) => { well(r); const f = r.foes[0]; if (f.stance === 'act' && f.move === 'lean' && f.t > 0.96) { from ??= { x: f.x, z: f.z }; r.hero.x = 6; far = Math.max(far, Math.hypot(f.x - from.x, f.z - from.z)); } }); return { seen: seen.map((q) => q.move), far }; };
  const a = go(true), b = go(false); say('leaner: slides down at a wall', a.seen.includes('slump'), a.seen.join(' ')); say('leaner: runs past whoever steps aside', b.seen[0] === 'lean' && !b.seen.includes('slump') && b.far > 7, `${b.far.toFixed(1)} m`);
}
// The recarver: out of reach on its rope it goes on; hit by a thrown thing it falls and stays on the ground.
{
  const { ring, pack, run, seen } = make([{ sort: 'recarver', x: 0, z: 5 }]); ring.hero.x = 0; ring.hero.z = 1; run(5, well); const up = ring.foes[0].lift; pack.hear({ x: 0, y: 1, z: 5 }, ring.foes[0]); run(6, well);
  say('recarver: cut down it lies there', seen.some((q) => q.move === 'drop') && up > 1.4 && ring.foes[0].lift < 0.05, `${up.toFixed(1)} m up, then ${ring.foes[0].lift.toFixed(1)}: ${seen.map((q) => q.move).join(' ')}`);
}
// The caller: those a storey above turn round; whoever interrupts its breath hears nothing; from behind it does not notice.
{
  const go = (cut) => { const { ring, pack, run, seen } = make([{ sort: 'caller', x: 0, z: 5 }, { sort: 'leaner', x: 4, z: 9 }]); const [c, l] = ring.foes; l.y = 5; l.face = 0; ring.hero.x = 0; ring.hero.z = 0;
    run(6, (r) => { well(r); l.y = 5; if (cut && c.stance === 'act' && c.t > 0.8) { c.stance = 'hurt'; c.move = 'hurt'; c.t = 0; } }); return { turned: Math.abs(((l.face - bearing(l, c) + 540) % 360) - 180) < 5 && !pack.awake(l.id), n: seen.filter((q) => q.id === l.id).length }; };
  const a = go(false), b = go(true); say('caller: the one above turns to the stairs and stays there', a.turned && !a.n); say('caller: interrupted, nobody hears it', !b.turned);
  const { ring, run, seen } = make([{ sort: 'caller', x: 0, z: 5 }]); ring.hero.x = 0; ring.hero.z = 8.5; run(8, well); say('caller: does not notice one behind it', !seen.length);
}
// The straightener looks when the weight changes, three times and shorter each time, and after half its life it stands up and strikes from the other side.
{
  const { ring, run, seen } = make([{ sort: 'straightener', x: 0, z: 6 }]); ring.hero.x = 0; ring.hero.z = 1; ring.field.weight = 40; run(4, well);
  for (const w of [10, 40, 10, 40]) { ring.field.weight = w; run(9, well); }
  say('straightener: looks three times', seen.filter((q) => /^look/.test(q.move)).map((q) => q.move).join(' ') === 'look1 look2 look3', seen.filter((q) => /^look/.test(q.move)).map((q) => `${q.move} at ${q.at.toFixed(1)}`).join(', '));
  ring.foes[0].hp = 700; ring.hero.z = ring.foes[0].z - 3; ring.hero.x = ring.foes[0].x; run(12, well); const n = seen.findIndex((q) => q.move === 'stand'); say('straightener: stands up, then the other side', n >= 0 && seen[n + 1]?.move === 'level2', seen.slice(n, n + 3).map((q) => q.move).join(' '));
}
// The two strikers: 0.65 s between their blows, whatever happens; one turned aside puts both out; the last one keeps to the empty place until it is touched.
{
  const two = () => make([{ sort: 'striker', x: -1.5, z: 4 }, { sort: 'striker', x: 1.5, z: 4 }]);
  const a = two(); a.ring.hero.x = 0; a.ring.hero.z = 1.5; a.run(20, well); const bites = a.ring.news.filter((n) => n.t === 'swing' && n.who.sort === 'striker' && n.move !== 'ring').map((n) => ({ id: n.who.id, at: n.at2 }));
  const gaps = bites.slice(1).map((b, i) => (b.id !== bites[i].id ? +(b.at - bites[i].at).toFixed(2) : 0)).filter((q) => q > 0 && q < 1.2); say('strikers: one, the other, one, the other', gaps.length > 5 && gaps.every((q) => q > 0.6 && q < 0.78), gaps.join(' '));
  const b = two(); b.ring.hero.x = 0; b.ring.hero.z = 1.5; let done = false; b.run(9, well, (r) => { const f = r.foes[0], go = !done && f.move === 'first' && f.t > 0.68; if (go) { done = true; r.hero.face = bearing(r.hero, f); } return { ...NO, target: f, guardPress: go, guard: done && f.move === 'first' }; });
  const out = b.ring.news.some((n) => n.t === 'parried'), both = new Set(b.seen.filter((q) => q.move === 'amiss').map((q) => q.id)); say('strikers: one turned aside, both are out of the beat', out && both.size + (b.ring.news.some((n) => n.t === 'opened-up') ? 1 : 0) >= 2, `struck by the other: ${b.ring.news.some((n) => n.t === 'hit' && n.who.sort === 'striker' && n.by?.sort === 'striker')}`);
  const c = two(); c.ring.hero.x = 0; c.ring.hero.z = 1.5; c.run(1, well); c.ring.foes[1].hp = 0; c.ring.foes[1].stance = 'dead'; const spot = { ...c.ring.foes[1] }; c.ring.hero.z = -5; c.run(8, well);
  const f = c.ring.foes[0], n = c.ring.news.filter((q) => q.t === 'windup' && q.move === 'alone').length, far = Math.hypot(f.x - spot.x, f.z - spot.z); f.hp -= 5; c.run(6, well); say('strikers: the last one strikes at the empty place, and turns when it is touched', n >= 4 && far < 2.4 && c.seen.at(-1).move !== 'alone', `${n} times, ${far.toFixed(1)} m from it, then ${c.seen.slice(-3).map((q) => q.move).join(' ')}`);
}
// The ladler: pours, carries the empty ladle home, fills it, comes again. Caught empty it has only the bottom of the ladle.
{
  const { ring, pack, run, seen } = make([{ sort: 'ladler', x: 0, z: 9 }]); ring.hero.x = 0; ring.hero.z = 3; let empty = 0; run(16, (r) => { well(r); r.hero.z = 3; r.hero.x = 0; if (pack.phase(1) === 1) empty++; });
  const row = seen.map((q) => q.move).join(' '); say('ladler: pours, goes and fills, pours', /pour fill pour fill/.test(row) && empty > 60, row);
}
// The miscast: every time it has fallen apart it is another shape, and all three come.
{
  const { ring, pack, run } = make([{ sort: 'miscast', x: 0, z: 5 }]); const f = ring.foes[0], row = [0]; ring.hero.z = 1; run(1, well);
  for (let i = 0; i < 6; i++) { f.stance = 'open'; f.move = 'open'; f.t = 0; run(3.4, well); row.push(pack.phase(f.id)); }
  say('miscast: another shape every time', row.every((q, i) => !i || q !== row[i - 1]) && new Set(row).size === 3 && f.tall === foes.miscast.phases[row.at(-1)].tall, row.join(' '));
}
// The trimmer: two cuts and the shield is down; whoever keeps his hands to himself has peace for a good while; a crumb of lead brings it to its knees.
{
  const a = make([{ sort: 'trimmer', x: 0, z: 4 }]); a.ring.hero.z = 1; a.run(8, (r) => { r.hero.hp = r.hero.hpMax = 9999; }, (r) => ({ ...NO, target: r.foes[0], guard: true })); say('trimmer: opens a raised shield with two cuts', a.ring.news.some((n) => n.t === 'guard-broken') && a.seen[0].move === 'clip' && a.seen[1]?.move === 'clip2', a.seen.map((q) => q.move).join(' '));
  const b = make([{ sort: 'trimmer', x: 0, z: 4 }]); b.ring.hero.z = 1; b.run(12, well); say('trimmer: walks round one who does nothing', b.seen.length <= 3, `${b.seen.length} in 12 s`);
  const c = make([{ sort: 'trimmer', x: 0, z: 4 }]); c.ring.hero.z = 1; c.run(2, well); c.pack.hear({ x: 4, y: 0, z: 6 }); c.run(4, well); const t = c.seen.find((q) => q.move === 'tidy'); say('trimmer: a crumb of lead must be picked up', !!t, t ? `after ${(t.at - 2).toFixed(1)} s` : c.seen.map((q) => q.move).join(' '));
}
// The stone in the road: whoever is light is thrown off, whoever is heavy keeps it down; lying there nothing hurts it, and left alone it is a stone again.
{
  const on = (load) => { const q = make([{ sort: 'paving', x: 0, z: 4 }]); q.ring.hero.z = 4; q.ring.hero.x = 0.2; q.run(2.2, (r) => { well(r); r.hero.load = load; }); return q; };
  const a = on(0), b = on(3), moves = (q) => q.seen.map((e) => e.move).join(' '); say('paving: throws off a light one, stays under a heavy one', moves(a).startsWith('tremble heave') && moves(b) === 'tremble pinned' && a.ring.news.some((n) => n.t === 'hit') && !b.ring.news.some((n) => n.t === 'hit'), `${moves(a)} / ${moves(b)}`);
  const c = make([{ sort: 'paving', x: 0, z: 4 }]); c.ring.hero.z = 2.6; c.run(1.5, well, (r) => ({ ...NO, target: r.foes[0], light: r.foes[0].stance === 'idle' })); say('paving: the lying stone turns blades', c.ring.foes[0].hp > 110 && c.ring.news.some((n) => n.t === 'bounced' || n.t === 'clang'), `${c.ring.foes[0].hp.toFixed(0)} of 120`);
  const e = make([{ sort: 'paving', x: 0, z: 4 }]), touched = []; let next = 1; e.run(9, (r) => { well(r); r.hero.x = 0; r.hero.z = 0.4; if (r.now > next && touched.length < 3) { r.foes[0].hp -= 2; touched.push(r.now); next += 1.5; } }); const up = e.seen.find((q) => q.move === 'tremble'); say('paving: poked three times from afar it comes up', !!up && up.at > touched[2] && moves(e).startsWith('tremble heave'), `${up?.at.toFixed(1)} s, third at ${touched[2]?.toFixed(1)}`);
  a.ring.hero.z = -7; a.run(12, (r) => { well(r); r.hero.z = -7; r.hero.x = 0; }); say('paving: left alone it is a stone again', a.seen.at(-1).move === 'shell' && a.pack.phase(1) === 0 && a.ring.foes[0].tall < 0.4, moves(a));
}
// The two who carry each other: struck while they change over, there is hardly a second half.
{
  const { ring, pack, run, seen } = make([{ sort: 'turntaker', x: 0, z: 4 }]); ring.hero.z = 1; run(1, well); ring.foes[0].hp = 60; run(3, well); const k = seen.find((q) => q.move === 'kneel'); run(9, well);
  say('turntaker: changes over once, then the other one carries', !!k && pack.phase(1) === 1 && seen.filter((q) => q.move === 'kneel').length === 1 && /2$|sag/.test(seen.at(-1).move), seen.map((q) => q.move).join(' '));
}
// The sunk one: never leaves the lead; it draws a light one down, a heavy one draws it out.
{
  const at = (load, edge) => { const q = make([{ sort: 'sunk', x: 0, z: 6 }]); q.ring.hero.z = 1; q.ring.field.ground.under = (x, z) => ({ y: 0, floor: { look: z > edge ? 'lead' : 'stone' } }); let near = 9, seenAt = 0; q.run(8, (r) => { well(r); r.hero.load = load; if (r.hero.stance === 'idle') { r.hero.x = 0; r.hero.z = 1; } near = Math.min(near, r.foes[0].z); if (!r.foes[0].hidden) seenAt++; }); return { ...q, near, seenAt }; };
  const a = at(0, -9), b = at(3, -9), c = at(0, 3), has = (q, m) => q.seen.some((e) => e.move === m); say('sunk: draws a light one down, a heavy one draws it out', has(a, 'pull') && !has(a, 'hauled') && has(b, 'hauled') && !has(b, 'pull'), `${a.seen.map((q) => q.move).join(' ')} / ${b.seen.map((q) => q.move).join(' ')}`);
  say('sunk: stays in the lead and below it', c.near > 2.9 && !c.seen.length && c.seenAt < 5, `${c.near.toFixed(1)} m, the lead ends at 3`);
}
// The one who bears for all: takes the weight and gets heavier by it; an empty hand is looked at; what lies on the ground he fetches, three times; the floor goes twice; once he strikes past.
{
  const go = (secs, keep, prep = () => {}, things) => { const q = make([{ sort: 'allbearer', x: 0, z: 5 }]); q.ring.hero.z = 0; if (things) q.ring.field.place = () => ({ things }); prep(q); q.run(secs, (r) => { well(r); r.hero.hp = r.hero.hpMax = 9999; keep?.(r, q); }); return q; };
  const near = (r) => { if (r.hero.stance === 'idle' || r.hero.stance === 'down') { const b = r.foes[0], a = b.face * Math.PI / 180; r.hero.x = b.x + Math.sin(a) * 3; r.hero.z = b.z + Math.cos(a) * 3; } };
  const a = go(25, near, (q) => { q.ring.field.weight = 40; }), n = a.seen.filter((q) => q.move === 'offer').length; say('allbearer: takes all of it, and is heavier', a.ring.field.weight === 0 && a.ring.foes[0].holds === 40 && a.ring.foes[0].grown > 1.05 && n >= 1, `${n} offers, grown ${a.ring.foes[0].grown?.toFixed(2)}`);
  const b = go(40, near), i = b.seen.findIndex((q) => q.move === 'empty'); say('allbearer: the hand finds nothing, he looks at it', i >= 0 && b.seen[i + 1]?.move === 'gaze' && !b.seen.some((q) => q.move === 'offer'));
  const c = go(60, (r, q) => { near(r); if (!r.field.heap && q.seen.filter((e) => e.move === 'take').length < 5 && Math.floor(r.now) % 9 === 0) r.field.heap = { x: 5, y: 0, z: 9 }; if (r.foes[0].move === 'stoop' && r.foes[0].t > 0.6) r.field.heap = null; }), k = c.seen.filter((q) => q.move === 'take').length; say('allbearer: fetches what lies about, three times and no more', k === 3, `${k}`);
  let sinks = []; const d = go(14, (r) => { const b = r.foes[0]; if (r.now > 1 && r.now < 1.05) b.hp = 1200; if (r.now > 8 && r.now < 8.05) b.hp = 500; if (sinks.at(-1) !== r.size) sinks.push(r.size); }); say('allbearer: goes through the floor twice', d.seen.filter((q) => q.move === 'sink').length === 2 && sinks.join(' ').endsWith('11 9'), sinks.join(' '));
  const e = go(60, near, (q) => { q.ring.foes[0].hp = 400; }, [[0, 0], [3, 0], [-3, 0], [0, 4], [3, 4], [-3, 4], [0, 8], [3, 8], [-3, 8], [0, -4], [6, 4], [-6, 4]]), z = e.seen.filter((q) => q.move === 'spare').length; say('allbearer: once, late, a blow goes past', z === 1, `${z}`);
}
// The morning weigher: weighs first; who has nothing gets a nod and may pass, until he strikes; what lies about it goes and weighs; every second blow takes five.
{
  const go = (weight, secs, keep, wish) => { const q = make([{ sort: 'weigher', x: 0, z: 5 }]); q.ring.hero.z = 0; q.ring.field.weight = weight; q.run(secs, (r) => { well(r); keep?.(r, q); }, wish); return q; }, row = (q) => q.seen.map((e) => e.move).join(' ');
  const a = go(0, 12), b = go(20, 50), c = go(0, 9, (r) => { if (r.now > 7 && r.now < 7.02) r.foes[0].hp -= 5; }), d = go(20, 7, (r, q) => { r.field.weight = 0; r.field.heap = { x: 3, y: 0, z: 7 }; });
  say('weigher: nods to one who carries nothing', row(a) === 'weigh nod', row(a)); say('weigher: takes from one who does, five at a time and fifteen at most', row(b).startsWith('weigh ') && !row(b).includes('nod') && b.ring.foes[0].holds === 15 && b.ring.field.weight === 5 && b.ring.foes[0].pace < 0.8, `${b.ring.foes[0].holds}, pace ${b.ring.foes[0].pace.toFixed(2)}`);
  say('weigher: struck after the nod it fights', /^weigh nod (dip|kick|round|tail)/.test(row(c)), row(c)); say('weigher: bends over the heap first', row(d).startsWith('bend'), row(d));
}
// The one under the boards does not hear light steps; the washing keeps to its line.
{
  const go = (load) => { const q = make([{ sort: 'underfloor', x: 0, z: 4 }]); q.run(9, (r) => { well(r); r.hero.load = load; if (r.hero.stance === 'idle') { r.hero.x = 0; r.hero.z = 2; } }); return q.seen.length; }, a = go(0), b = go(1); say('underfloor: hears heavy steps only', a === 0 && b > 0, `${a} and ${b}`);
  const q = make([{ sort: 'hungout', x: 0, z: 6 }]); let off = 0; q.ring.hero.z = 5.2; q.run(20, (r) => { well(r); r.hero.x = 4; r.hero.z = 5; off = Math.max(off, Math.abs(r.foes[0].z - 6)); }); say('hungout: keeps to its line and comes along it', off < 0.3 && q.ring.foes[0].x > 3 && q.seen.length > 1, `${off.toFixed(2)} m off, ${q.seen.map((e) => e.move).join(' ')}`);
  const far = make([{ sort: 'hungout', x: 0, z: 6 }]); far.ring.hero.x = 0; far.run(15, (r) => { well(r); r.hero.x = 0; r.hero.z = 2.5; }); say('hungout: cannot reach one between the lines', !far.seen.length, far.seen.map((e) => e.move).join(' '));
}
// The other striker fell behind a bench: the one that is left does not walk against it for ever.
{ const q = make([{ sort: 'striker', x: -1.5, z: 4 }, { sort: 'striker', x: 1.5, z: 4 }]); q.ring.hero.z = 1; let n = 0; q.run(20, (r) => { well(r); const [a, b] = r.foes; if (r.now > 3 && b.stance !== 'dead') { b.x = 4; b.z = 9; b.hp = 0; b.stance = 'dead'; } if (r.now > 3) { if (a.stance === 'idle') { a.x = -1.5; a.z = 4; } else n++; } }); say('striker: the last one strikes though it cannot get there', n > 60, `${n}`); }
// The high pan. The one on the ceiling: comes above him and drops; aside, and it hangs there to be struck; at the end of the ceiling it leaps and lies in the open.
{
  const a = make([{ sort: 'inverted', x: 0, z: 6 }]), f = a.ring.foes[0]; a.ring.hero.z = 1; let low = 9, high = 0; a.run(6, (r) => { well(r); if (f.stance === 'idle') high = Math.max(high, f.lift); low = Math.min(low, f.lift); });
  say('inverted: along the ceiling, down on him', a.seen.some((q) => q.move === 'drop') && a.ring.news.some((q) => q.t === 'caught' || q.t === 'hit') && high > 2.4 && low < 1, `${a.seen.map((q) => q.move).join(' ')}, hangs ${high.toFixed(1)}, comes to ${low.toFixed(1)}`);
  const b = make([{ sort: 'inverted', x: 0, z: 6 }]), g = b.ring.foes[0]; b.ring.open = 8; b.ring.hero.z = 10.5; b.run(9, well, (r) => (g.move === 'leap' && g.stance === 'act' && g.t > 0.6 && g.t < 1.2 ? { ...NO, x: 1 } : NO));
  say('inverted: beyond the ceiling it leaps, clings and climbs again', ['leap', 'cling', 'climb'].every((n) => b.seen.some((q) => q.move === n)), `${b.seen.map((q) => q.move).join(' ')}, z ${g.z.toFixed(1)}`);
  let left = 0, long = 0; const c = make([{ sort: 'inverted', x: 0, z: 6 }]), k = c.ring.foes[0]; c.ring.open = 8; c.ring.hero.z = 9.2; c.run(40, (r) => { well(r); left = k.lift < 0.6 && k.stance === 'idle' ? left + 1 / 60 : 0; long = Math.max(long, left); });
  say('inverted: is never left on the floor beside its ceiling', long < 5, `at most ${long.toFixed(1)} s, ${c.seen.map((q) => q.move).join(' ')}`);
}
// The sweeper bows first, pushes and never hurts; blades spring off its board but not off its side.
{
  const { ring, run, seen } = make([{ sort: 'sweeper', x: 0, z: 5 }]); ring.hero.z = 1; const from = ring.hero.z; run(5); const h = ring.hero;
  say('sweeper: good morning, then five metres', seen[0]?.move === 'bow' && seen[1]?.move === 'sweep' && h.hp === h.hpMax && from - h.z > 3, `${seen.map((q) => q.move).join(' ')}, ${(from - h.z).toFixed(1)} m, life ${h.hp} of ${h.hpMax}`);
  const c = make([{ sort: 'sweeper', x: 0, z: 5 }]); c.ring.hero.z = -3; c.ring.field.heap = { x: 3, y: 0, z: 7 }; c.run(9, well, () => NO); say('sweeper: what lies about goes out first', c.seen[1]?.move === 'sweep' && Math.abs(c.ring.foes[0].face - 180) > 60, c.seen.map((q) => q.move).join(' '));
}
// The knotter ties him; not again while he is tied, and three seconds after.
{
  const { ring, run, seen } = make([{ sort: 'knotter', x: 0, z: 6 }]); ring.hero.z = 1; run(20, well); const n = ring.news.filter((q) => q.t === 'windup' && q.move === 'noose').map((q) => ({ at: q.at2 })), told = ring.news.filter((q) => q.t === 'roped').length;
  say('knotter: ties him, and waits', told >= 1 && n.length === 2 && n[1].at - n[0].at > 11, `${n.map((q) => q.at.toFixed(1)).join(' ')}, tied ${told}`);
}
// The one who holds them all: draws him in and strikes; cut, he staggers; somebody else's cut, he forgets everything; at the end he turns away.
{
  const a = make([{ sort: 'gatherer', x: 0, z: 9 }]); a.ring.hero.z = -2; a.run(12, well); const i = a.seen.findIndex((q) => q.move === 'noose'); say('gatherer: draws him in, then the arm', a.ring.news.some((q) => q.t === 'roped') && a.seen.some((q, n) => n > i && q.move === 'press'), a.seen.map((q) => q.move).join(' '));
  const b = make([{ sort: 'gatherer', x: 0, z: 9 }]); b.ring.hero.z = -2; let tied = -1; b.run(12, (r) => { well(r); if (tied < 0 && r.news.some((q) => q.t === 'roped')) tied = r.now; }, (r) => ({ ...NO, heavy: tied > 0 && r.now - tied > 0.1 && r.now - tied < 0.14 })); say('gatherer: cut while he draws', b.ring.news.some((q) => q.t === 'rope-cut') && b.seen.some((q) => q.move === 'snapped'), b.seen.map((q) => q.move).join(' '));
  const c = make([{ sort: 'gatherer', x: 0, z: 9 }]); c.ring.hero.z = 4; const cords = Array.from({ length: 6 }, (_, k) => ({ x: k, y: 0, z: 0, cut: false })); c.ring.field.cords = cords; c.run(48, (r) => { well(r); cords.forEach((q, k) => { if (r.now > 3 + k * 7) q.cut = true; }); });
  say('gatherer: runs after each rope that is not his, and at last only looks', c.seen.filter((q) => q.move === 'grasp').length === 4 && c.seen.filter((q) => q.move === 'glance').length === 2, c.seen.filter((q) => /grasp|glance/.test(q.move)).map((q) => q.at.toFixed(0)).join(' '));
  const d = make([{ sort: 'gatherer', x: 0, z: 9 }]); d.ring.hero.z = 4; d.run(1, well); d.ring.foes[0].hp = 80; let ends = 0; d.run(16, well); d.run(0.1, (r) => { well(r); }); const mv = d.seen.at(-1).move; say('gatherer: at the end he ties his knots', mv === 'ties', d.seen.map((q) => q.move).join(' '));
  const e = make([{ sort: 'gatherer', x: 0, z: 9 }]); e.ring.hero.z = 4; e.run(1, well); e.ring.foes[0].hp = 900; e.run(12, well); say('gatherer: late there is one rope left', e.seen.some((q) => q.move === 'gather') && e.seen.some((q) => q.move === 'tether'), e.seen.map((q) => q.move).join(' '));
}
// The hauling chain. The one who listens: nothing while he walks; a run on its iron, and it strikes there and not at him; felt stops it.
{
  const go = (wish, felt = () => false, each = () => {}) => { const q = make([{ sort: 'listener', x: 0, z: 14 }]); q.ring.felt = felt; q.ring.hero.z = 2; q.run(9, (r) => { well(r); each(r); }, wish); return q; }, told = (q, t) => q.ring.news.filter((n) => n.t === t).length;
  const a = go(() => ({ ...NO, x: 0.4 })), b = go((r) => ({ ...NO, x: r.now < 0.6 ? 1 : 0, run: r.now < 0.6 })), c = go((r) => ({ ...NO, x: r.now < 0.6 ? 1 : 0.45, run: r.now < 0.6 })), d = go((r) => ({ ...NO, x: r.now < 0.6 ? 1 : 0, run: r.now < 0.6 }), (x, z) => z > 5 && z < 7), e = go(() => NO, undefined, (r) => { r.hero.z = 13; });
  say('listener: does not hear one who walks', !a.seen.length, a.seen.map((q) => q.move).join(' ')); say('listener: strikes at one who ran and stands there', b.seen.length === 1 && told(b, 'hit') === 1, `${b.seen.map((q) => q.at.toFixed(1)).join(' ')}, hit ${told(b, 'hit')}`);
  say('listener: he walks on and it passes him', c.seen.length === 1 && !told(c, 'hit'), `${c.seen.length}, hit ${told(c, 'hit')}`); say('listener: felt in between stops it', d.seen.length === 1 && !told(d, 'hit'), `${d.seen.length}, hit ${told(d, 'hit')}`); say('listener: does nothing to one who stands before it', !e.seen.length);
}
// Hand over hand: heavy, he pulls it down; struck through, it falls apart; three each time, and they lie there first.
{
  const go = (load, each = () => {}) => { const q = make([{ sort: 'linked', x: 0, z: 4 }]); q.run(14, (r) => { well(r); r.hero.load = load; if (r.hero.stance === 'idle' && r.foes.length < 2) { r.hero.x = 0; r.hero.z = 2.6; } each(r); }); return q; };
  const a = go(3), b = go(0, (r) => { if (r.now > 3) r.foes[0].hp = Math.min(r.foes[0].hp, 90); }), first = (q) => q.seen.find((n) => n.move === 'clutch')?.at ?? 99, end = (q, n) => q.seen.find((m) => m.move === n)?.at ?? -99;
  say('linked: a heavy one pulls it down', a.seen.some((q) => q.move === 'pulled') && a.ring.foes.length === 4 && a.ring.foes[0].stance === 'dead' && first(a) - end(a, 'pulled') > 3.2, `${a.seen.map((q) => q.move + q.at.toFixed(1)).join(' ')}`);
  say('linked: struck through it falls apart', b.seen.some((q) => q.move === 'torn') && b.ring.foes.length === 4 && b.ring.foes[0].stance === 'dead', b.seen.map((q) => q.move + q.at.toFixed(1)).join(' '));
  const k = make([{ sort: 'linked', x: 0, z: 4 }]); k.run(4, (r) => { well(r); if (r.foes[0].stance !== 'dead') { r.foes[0].hp = 0; r.foes[0].stance = 'dead'; } });
  say('linked: killed at one blow it leaves its three all the same', k.ring.foes.length === 4, `${k.ring.foes.length - 1}`);
}
// The scraper: rust, and it strikes where he was; the bag, struck from behind, runs out for good.
{
  const a = make([{ sort: 'scraper', x: 0, z: 5 }]); a.run(40, well); const n = a.seen.filter((q) => q.move === 'puff').length; say('scraper: throws up rust', n >= 2 && n < 6, a.seen.map((q) => q.move).join(' '));
  const b = make([{ sort: 'scraper', x: 0, z: 6 }]); b.ring.hero.z = 0; let off = 0; b.run(8, (r) => { well(r); const f = r.foes[0]; if (r.now > 1) { r.clouds = [{ id: 1, x: 0, y: 0, z: f.z - 2, r: 2.5, secs: 3, left: 3 }]; if (r.now > 1.2) { r.hero.x = 6; r.hero.z = f.z - 4; } } if (r.now > 1.6 && r.now < 1.7) off = Math.abs(((bearing(f, r.hero) - f.face + 540) % 360) - 180); }); say('scraper: does not see him through the rust', off > 25, `${off.toFixed(0)} degrees past him`);
  const c = make([{ sort: 'scraper', x: 0, z: 5 }]); let hit = false; c.run(40, (r) => { well(r); const f = r.foes[0]; if (r.now > 3 && !hit && f.stance === 'idle') { f.face = bearing(f, r.hero) + 180; f.hp -= 32; hit = true; } }); const i = c.seen.findIndex((q) => q.move === 'burst'); say('scraper: the bag runs out, and there is no more rust', i >= 0 && !c.seen.slice(i).some((q) => q.move === 'puff') && c.seen.length > i + 4, c.seen.map((q) => q.move).join(' '));
}
// The mud: it minds nobody who stays away, holds on, comes again, and is gone with a little weight; the planted one likewise. The copyist dries its page. The shadow learns, asks, and goes back.
{
  const a = make([{ sort: 'unsettled', x: 0, z: 5 }]); a.run(6, well); const quiet = !a.seen.length; a.run(8, (r) => { well(r); if (r.hero.stance === 'idle') { r.hero.x = 0; r.hero.z = 4; } }); say('unsettled: only when one comes close', quiet && a.seen[0]?.move === 'hugs' && a.ring.news.some((q) => q.t === 'caught') && !a.ring.news.some((q) => q.t === 'hit' && q.who === a.ring.hero && q.damage > 1), a.seen.map((q) => q.move).join(' '));
  const b = make([{ sort: 'unsettled', x: 0, z: 9 }]); b.ring.foes[0].stance = 'dead'; b.ring.foes[0].hp = 0; b.run(16, well); say('unsettled: comes up again', b.ring.foes[0].stance === 'idle');
  for (const kind of ['unsettled', 'planted']) { const c = make([{ sort: kind, x: 0, z: 5 }]); c.ring.hero.z = -3; c.ring.field.heap = { x: 0, y: 0, z: 3.4 }; c.run(20, well); say(kind + ': takes the weight and is gone', c.seen.length === 1 && c.seen[0].move === 'settles' && c.ring.foes[0].stance === 'dead', c.seen.map((q) => q.move).join(' ')); }
  const p = make([{ sort: 'planted', x: 0, z: 5 }]); p.run(12, (r) => { well(r); if (r.hero.stance === 'idle') { r.hero.x = 0; r.hero.z = 2.4; } }); say('planted: mows round itself', p.seen.filter((q) => /mows/.test(q.move)).length > 2, p.seen.map((q) => q.move).join(' '));
  const d = make([{ sort: 'copyist', x: 0, z: 5 }]); d.run(25, well); const m = d.ring.news.filter((q) => q.t === 'windup').map((q) => q.move); say('copyist: stops to dry the page', m.includes('dries') && m.indexOf('dries') >= 3 && m.indexOf('dries') <= 5, m.join(' ')); const e = make([{ sort: 'copyist-still', x: 0, z: 5 }]); e.run(8, (r) => { well(r); r.hero.x = 0; r.hero.z = 3.6; }); say('copyist-still: goes on writing', !e.seen.length);
  const s = make([{ sort: 'shadow', x: 0, z: 7 }]); let hp = 1500; s.run(110, (r) => { well(r); const f = r.foes[0]; f.hp = Math.max(1, hp -= r.now > 6 ? 0.32 : 0); }, (r) => ({ ...NO, heavy: r.now > 2 && r.now < 78 && Math.floor(r.now * 60) % 150 === 0 })); const l = s.ring.news.filter((q) => q.t === 'windup' && q.who !== s.ring.hero).map((q) => q.move), f = s.ring.foes[0];
  say('shadow: lifts its hands five times, then goes back and waits', l.filter((q) => q === 'asks').length === 5 && l.at(-2) === 'goes-down' && l.at(-1) === 'waits' && Math.hypot(f.x, f.z - 7) < 0.4 && f.hidden, l.join(' '));
  const u = make([{ sort: 'shadow', x: 0, z: 7 }]); u.ring.foes[0].hp = 1; u.run(6, well); say('shadow: come back to when it had sat down, it sits there still', u.seen.map((q) => q.move).join() === 'waits' && u.ring.foes[0].hidden && Math.hypot(u.ring.foes[0].x, u.ring.foes[0].z - 7) < 0.1, u.seen.map((q) => q.move).join(' '));
  const t = make([{ sort: 'shadow', x: 0, z: 7 }]); t.run(40, (r) => { well(r); r.hero.load = 3; r.hero.stamina = 99; const f = r.foes[0]; if (r.now > 4 && r.now < 12 && f.stance === 'act' && f.t > 0.3) { f.landed = f.stance === 'act' && Math.floor(r.now * 3) % 3 === 0 ? 'parried' : ''; } }); say('shadow: turns aside as he does', t.seen.some((q) => q.move === 'ward' && q.at > 4), t.seen.map((q) => q.move).join(' '));
}
console.log(bad ? `${bad} wrong` : 'all right'); process.exitCode = bad ? 1 : 0;
