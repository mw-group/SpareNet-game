// The last one, once it has sat down, stays seated over a closed game, a death and a rest: node foes/check/sat.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve(spec, ctx, next) { return next(spec.startsWith('.') && !/\.(ts|mjs|json)$/.test(spec) ? spec + '.ts' : spec, ctx); } });
const { parts } = await import('../../parts.ts'), { World, fresh, still } = await import('../../world.ts'), gear = await import('../../gear/gear.ts');
const get = async (n) => (await import(`../../content/${n}.ts`)).default, data = { gear: await get('gear'), blows: await get('blows'), foes: await get('foes') };
const R = 12, P = [[-R, -R], [R, -R], [R, R], [-R, R]], Z = -20;
const land = () => ({ id: 'low', next: [], floors: [{ p: [[-30, -30, 0], [30, -30, 0], [30, 30, 0], [-30, 30, 0]], look: 'stone' }], walls: [], items: [], people: [], doors: [], links: [], props: [], lamps: [], sights: [],
  rests: [{ id: 'r', at: [0, 0, Z], yaw: 0 }], foes: [{ id: 'last', kind: 'shadow', at: [0, 0, 4], yaw: 180, room: 'pan' }], rooms: [{ id: 'pan', boss: 'shadow', p: P, y0: -1, y1: 7, mist: [{ a: [-2, -R], b: [2, -R], y0: 0, y1: 4 }] }] });
const open = (deeds) => new World(parts(data), [land()], { ...fresh(''), ...gear.freshGear(), rest: 'r', lit: ['r'], area: 'low', restArea: 'low', at: [0, 0, -16, 0], weight: 0, ...deeds });
let bad = 0; const say = (what, ok, more = '') => { if (!ok) bad++; console.log(ok ? 'yes' : 'no ', what, more); };
const run = (w, secs, wish = {}) => { const news = []; for (let i = 0; i < secs * 60; i++) { w.hero.hp = w.hero.hpMax; w.step({ ...still(), ...wish }); news.push(...w.take()); } return news; };
const has = (l, t) => l.some((n) => n.t === t), put = (w, z) => w.walk.put(w.hero, 0, 0, z, 0);

const a = open({}); put(a, -4); let l = run(a, 2); say('fresh: the mist shuts, it fights', has(l, 'room') && a.foes[0].hp > 1 && !a.did('last-sat'));
a.foes[0].hp = 1; l = run(a, 14); say('at the last point it sits, and that is kept, once', l.filter((n) => n.t === 'sat').length === 1 && a.did('last-sat') && !a.did('last'));
// It falls to the last point in the middle of a blow of its own: that blow hurts nobody, and it cannot be lifted before it sits.
const own = gear.freshGear(), e = open({ worn: { ...own.worn, right: 'sword' }, bag: { ...own.bag, sword: 1 } }); put(e, -4); run(e, 0.5); let q = e.foes.find((f) => f.sort === 'shadow'), mid = 0, hits = 0, early = 0, seated = 0;
for (let i = 0; i < 40 * 60; i++) { e.hero.hp = e.hero.hpMax = 9999; if (!mid && q.stance === 'act' && q.t > 0.2 && Math.hypot(q.x - e.hero.x, q.z - e.hero.z) < 2.6) { q.hp = 1; mid = i; } e.step(still()); const n = e.take(); if (mid) { hits += n.filter((w) => w.t === 'hit' && w.who === e.hero).length; if (q.move !== 'waits' && e.near?.what === 'raise') early++; if (q.move === 'waits') seated ||= i - mid; } }
say('at the last point its blow comes to nothing, and it sits before he can lift it', mid > 0 && !hits && !early && seated > 60, `${hits} ${early} ${(seated / 60).toFixed(1)}s`);
const kept = a.keep(), b = open({ ...JSON.parse(JSON.stringify(kept)), at: [0, 0, -16, 0] }); l = run(b, 1); put(b, -4); l = run(b, 3);
say('opened again: no mist, it sits', !has(l, 'room') && !b.room && b.foes[0]?.hp === 1 && b.parts.lain(b.foes[0]) && !has(l, 'windup-hit') && b.foes[0].move === 'waits');
b.wake(); run(b, 1); put(b, -4); l = run(b, 3); say('after a death as well', !b.room && b.foes[0].move === 'waits');
put(b, 2.8); run(b, 0.5); say('he can lift it', b.near?.what === 'raise', b.near?.what); const who = b.foes[0]; l = run(b, 1 / 60, { use: true }); say('lifted is told', has(l, 'lifted') && b.hero.way === 'still');
run(b, 1); b.released(who); l = run(b, 1); say('let go: it is gone for good and he walks', b.did('last') && who.stance === 'dead' && b.hero.way === 'ground' && l.filter((n) => n.t === 'won').length === 1);
const c = open({ ...JSON.parse(JSON.stringify(b.keep())), at: [0, 0, -4, 0] }); run(c, 2); say('and does not come back', !c.foes.some((f) => f.sort === 'shadow' && f.stance !== 'dead') && !c.room);
console.log(bad ? `${bad} wrong` : 'all right'); process.exitCode = bad ? 1 : 0;
