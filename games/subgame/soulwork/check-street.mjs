// Buying through a window, and the voices behind others: node games/subgame/soulwork/check-street.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve(spec, ctx, next) { return next(spec.startsWith('.') && !/\.(ts|mjs|json)$/.test(spec) ? spec + '.ts' : spec, ctx); } });
const { sill, held, pay, Voices, ENOUGH } = await import('./street.ts'), tables = (await import('./content/gear.ts')).default, areas = (await import('./content/areas.ts')).default, items = (await import('./content/items.ts')).default;
let faults = 0, checks = 0; const ok = (v, what) => { checks++; if (!v) { faults++; console.log('FAULT', what); } };
const deeds = (weight) => ({ weight, bag: {}, people: {}, done: [] }), land = [{ shops: [{ id: 's', at: [0, 1.2, 0] }], windows: [{ id: 'a', at: [0, 3, 0] }, { id: 'b', at: [4, 3, 0] }] }];
ok(sill(land, { x: 0, y: 0, z: 1.2, face: 180 }) === 's' && !sill(land, { x: 0, y: 0, z: 1.2, face: 0 }) && !sill(land, { x: 0, y: 0, z: 2, face: 180 }) && sill(land, { x: 0, y: 0, z: 2, face: 180 }, 's') === 's' && !sill(land, { x: 0, y: 6, z: 1, face: 180 }), 'standing before the window');
{ const shops = { s: { step: 15, goods: [{ item: 'x', price: 12 }, { item: 'y', price: 18 }, { item: 'z', price: 16, count: 5 }] } }, d = deeds(40);
  ok(held(shops, 's', d, 0).item === 'x' && held(shops, 's', d, 1).item === 'y' && held(shops, 's', d, 3).item === 'x', 'one thing after the other');
  ok(pay(shops, 's', held(shops, 's', d, 0), d) && d.weight === 28 && d.bag.x === 1 && !d.done.includes('s-1'), 'the first thing'); ok(pay(shops, 's', held(shops, 's', d, 0), d) && d.done.includes('s-1') && d.done.includes('s-2'), 'the house sinks');
  ok(!pay(shops, 's', held(shops, 's', d, 0), d) && d.weight === 10 && !d.bag.z, 'not enough'); d.weight = 16; ok(pay(shops, 's', held(shops, 's', d, 0), d) && d.bag.z === 5 && d.done.includes('s-3') && held(shops, 's', d, 0) === null && d.people.s === '46', 'they have enough'); }
{ const v = new Voices({ a: [['1', '1', '1'], ['2', '2', '2']], b: [['3', '3', '3']] }, { b: 'later' }), d = deeds(0), said = []; let two = false;
  const listen = (s, at) => { for (let i = 0; i < s * 10; i++) { const q = v.update(0.1, land, at, d); const l = q ? q.id + q.words[0] : ''; if (l && said.at(-1) !== l) said.push(l); two ||= !!q && q.id === 'b' && !d.done.includes('later'); } };
  listen(20, { x: 0, y: 0, z: 8 }); ok(said.join() === 'a1,a2,a1', 'one line after the other: ' + said); ok(!two, 'dark until later'); d.done.push('later'); said.length = 0; listen(30, { x: 0, y: 0, z: 8 }); ok(said.includes('b3'), 'the other window as well: ' + said); said.length = 0; listen(20, { x: 1, y: 0, z: 2 }); ok(!said.length, 'silent close by'); }
// The real ones.
for (const [id, s] of Object.entries(tables.shops ?? {})) { ok(s.goods.reduce((n, g) => n + g.price, 0) >= s.step * ENOUGH, `${id}: can never have enough`); for (const g of s.goods) ok(items[g.item] ?? items[0]?.[g.item], `${id}: no words for ${g.item}`); ok(areas.some((a) => a.shops?.some((q) => q.id === id)) || !areas.some((a) => a.id === 'street'), `${id}: has no window`); }
for (const a of areas) for (const q of a.shops ?? []) ok(tables.shops?.[q.id], `${q.id}: sells nothing`);
console.log(`${checks} checks, ${faults} faults`); process.exit(faults ? 1 : 0);
