// The flask, what is given for it, and the ways between the lamps, with the real rules and the real areas. node --experimental-strip-types check-lamps.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(name.startsWith('.') && !/\.(ts|mjs|json)$/.test(name) ? name + '.ts' : name, from) });
const { parts } = await import('./parts.ts'), { World, fresh, still } = await import('./world.ts'), gear = await import('./gear/gear.ts');

const get = async (n) => (await import(`./content/${n}.ts`)).default, areas = await get('areas'), data = { gear: await get('gear'), blows: await get('blows'), foes: await get('foes') };
parts(data); let checks = 0, faults = 0; const ok = (yes, what) => { checks++; if (!yes) { faults++; console.log('FAULT  ' + what); } };
const copy = (v) => JSON.parse(JSON.stringify(v)), known = areas.map((a) => ({ id: a.id, next: a.next, rests: a.rests.map((r) => r.id) })), by = (id) => copy(areas.find((a) => a.id === id)), of = (rest) => known.find((k) => k.rests.includes(rest)).id;
const news = [], had = (t) => news.filter((n) => n.t === t);
const run = (w, seconds, more = {}) => { for (let i = 0; i < seconds * 60; i++) { w.step({ ...still(), ...more }); news.push(...w.take()); } };
const begin = (deeds, ...ids) => { const w = new World(parts(data), ids.map(by), deeds); w.known = known; news.length = 0; return w; };
const now = (over = {}) => ({ ...fresh(''), ...gear.freshGear(), ...over }), T = data.gear;

{ // A new game: nothing to drink from until she gives it
  let w = begin(now({ flask: null }), areas[0].id), h = w.hero; ok(h.drinks === 0, 'a new game has a flask'); h.hp = 40; run(w, 1.5, { drink: true }); ok(h.hp === 40 && !had('empty').length && !had('drank').length, 'without a flask the key does nothing');
  ok(!w.fillFlask('more'), 'nothing can be done for a flask he has not'); w = begin(copy(w.keep()), areas[0].id); h = w.hero; ok(w.deeds.flask === null && h.drinks === 0, 'saved before that he still has none');
  ok(w.handFlask() && h.drinks === 4 && had('flask-given').length === 0, 'she gives it full: ' + h.drinks); news.push(...w.take()); ok(had('flask-given').length === 1 && !w.handFlask(), 'once only'); h.drinks = 2; w = begin(copy(w.keep()), areas[0].id); ok(w.hero.drinks === 2 && w.deeds.flask.more === 0, 'and it is in the save');
}
{ // Only she takes something for it
  const more = T.flask.more.item, better = T.flask.better.item, w = begin(now({ flask: { more: 0, better: 0 }, bag: { ...T.start.bag, [more]: 12, [better]: 2 } }), areas[0].id), h = w.hero, her = [h.x + 1, h.y, h.z];
  ok(!w.fillFlask('more') && w.deeds.bag[more] === 12, 'she is away: nothing goes'); w.guest = [h.x + 9, h.y, h.z]; ok(!w.fillFlask('more'), 'too far from her'); w.guest = her; h.drinks = 1; const hp = h.hp = 33;
  ok(w.fillFlask('more') && h.drinks === 5 && h.hp === hp, 'one more and full again, his life as it was: ' + h.drinks); let n = 1; while (w.fillFlask('more') && n < 99) n++; ok(n === 10 && h.drinks === 14 && w.deeds.bag[more] === 2, 'ten steps, no more: ' + n);
  ok(w.fillFlask('better') && w.fillFlask('better') && !w.fillFlask('better') && gear.build(w.deeds).heal === T.hero.heal + 2 * T.flask.better.heal, 'two for the healing, then the bag is empty'); news.push(...w.take()); ok(had('flask-raised').map((q) => q.what[0] + q.level).join() === 'm1,m2,m3,m4,m5,m6,m7,m8,m9,m10,b1,b2', 'each is told with its level');
  const v = begin(copy(w.keep()), areas[0].id); ok(v.hero.drinks === 14 && v.deeds.flask.better === 2, 'all of it is in the save');
}
{ // Games begun before
  const old = now({ done: ['bowls-fish', 'bowls-leek', 'bowls-jam'], drinks: 3, at: null }); delete old.flask; const w = begin(old, areas[0].id); ok(w.deeds.flask?.more === 2 && w.deeds.flask.better === 1 && w.hero.drinks === 6, 'what the bowls did is counted as steps');
  w.deeds.done.push('bowls-tomato'); const v = begin(copy(w.keep()), areas[0].id); ok(v.deeds.flask.better === 1, 'and only once'); ok(!v.handFlask(), 'he has it already');
}
{ // From every lamp to every other
  const lit = areas.flatMap((a) => a.rests.map((r) => r.id)), sit = (w, id) => { const a = w.areas.find((q) => q.rests.some((r) => r.id === id)), r = a.rests.find((q) => q.id === id), s = (r.yaw ?? 0) / 57.29578; w.walk.put(w.hero, r.at[0] + Math.sin(s) * 1.4, r.at[1], r.at[2] + Math.cos(s) * 1.4, 0); run(w, 0.3); run(w, 1 / 60, { use: true }); };
  const bring = (w) => { let most = w.areas.length; for (let i = 0; i < 9; i++) { for (const id of w.stale(true)) w.remove(id); const id = w.wanted()[0]; if (!id) break; w.add([by(id)]); most = Math.max(most, w.areas.length); } return most; };
  const w = begin(now({ flask: { more: 0, better: 0 }, lit: lit.slice(1), rest: lit[1], restArea: of(lit[1]), area: of(lit[1]) }), of(lit[1])), h = w.hero;
  ok(w.lamps().map((l) => l.id).join() === lit.slice(1).join(), 'only lamps that burn are named, in the order of the areas'); ok(!w.travel(lit[2]), 'not while he stands about'); sit(w, lit[1]); ok(had('rested').length === 1 && w.lamps().find((l) => l.here)?.id === lit[1], 'he sits'); ok(!w.travel(lit[0]) && !w.travel(lit[1]) && !w.travel('nowhere'), 'not to one that is dark, nor to the same');
  w.room = areas[0].rooms[0]; ok(!w.travel(lit[2]), 'not in a fight with a boss'); w.room = null; w.free(); ok(!w.travel(lit[2]), 'not after he has stood up');
  w.deeds.lit.unshift(lit[0]); let trips = 0; const go = (to) => {
    const from = w.lamps().find((l) => l.here)?.id; h.hp = 20; h.drinks = 0; news.length = 0; const yes = w.travel(to); news.push(...w.take()); ok(yes && had('travelled')[0]?.from === from && had('travelled')[0].to === to, `${from} to ${to}: he goes`); if (!yes) return;
    ok(!w.travel(from), 'not twice'); w.free(); const half = copy(w.keep()); ok(half.rest === to && half.restArea === of(to), 'closed on the way he wakes there or where he was'); const most = bring(w); ok(most <= 3, `${from} to ${to}: ${most} areas at once`); ok(w.arrive(), `${to}: the area is there`); run(w, 0.5);
    const r = w.areas.flatMap((a) => a.rests).find((q) => q.id === to), d = Math.hypot(r.at[0] - h.x, r.at[2] - h.z); ok(d < 1.8 && Math.abs(h.y - r.at[1]) < 0.6 && h.way === 'ground', `${from} to ${to}: he stands at the lamp, ${d.toFixed(1)} m, ${h.way}`); ok(h.hp === h.hpMax && h.drinks === 4 && w.here === of(to) && had('arrived').length === 1 && !had('rested').length && !had('woke').length, `${from} to ${to}: rested`);
    const v = begin(copy(w.keep()), ...new Set([w.deeds.area, w.deeds.restArea])); ok(Math.hypot(v.hero.x - h.x, v.hero.z - h.z) < 0.5 && v.here === of(to), 'opened again he stands there'); trips++; };
  sit(w, lit[1]); for (const a of lit) for (const b of lit) if (a !== b) { if (w.lamps().find((l) => l.here)?.id !== a) { if (w.deeds.rest !== a) go(a); bring(w); sit(w, a); } go(b); bring(w); sit(w, b); }
  console.log(`${lit.length} lamps, ${trips} ways`);
}
console.log(`${checks} checks, ${faults} faults`); process.exit(faults ? 1 : 0);
