// The small chain of the two over the gap: cut, or slipped off its edge, never both: node foes/check/chain.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve(spec, ctx, next) { return next(spec.startsWith('.') && !/\.(ts|mjs|json)$/.test(spec) ? spec + '.ts' : spec, ctx); } });
const { parts } = await import('../../parts.ts'), { World, fresh, still } = await import('../../world.ts'), gear = await import('../../gear/gear.ts');
const get = async (n) => (await import(`../../content/${n}.ts`)).default, data = { gear: await get('gear'), blows: await get('blows'), foes: await get('foes') }; parts(data); const own = gear.freshGear();
const pad = (x0, z0, x1, z1) => ({ p: [[x0, z0, 0], [x1, z0, 0], [x1, z1, 0], [x0, z1, 0]], look: 'iron' });
// A hole 3.2 across round 0, 0; the chain runs through its middle.
const land = () => ({ id: 'low', next: [], floors: [pad(-20, -20, -1.6, 20), pad(1.6, -20, 20, 20), pad(-1.6, -20, 1.6, -1.6), pad(-1.6, 1.6, 1.6, 20)], walls: [], items: [], people: [], doors: [], links: [], props: [], lamps: [], sights: [], foes: [], rooms: [], rests: [{ id: 'r', at: [0, 0, -16], yaw: 0 }],
  ropes: [{ id: 'chain-cut', at: [0, 0, 0], high: 3.5, iron: { ground: 'grinder-chain', blows: 3, slips: 'chain-pulled', at: [0, 0, -2], r: 1, needs: 3, secs: 4 } }] });
const open = (right, done = [], weight = 0) => new World(parts(data), [land()], { ...fresh(''), ...own, rest: 'r', lit: ['r'], area: 'low', restArea: 'low', at: [0, 0, -1.9, 0], weight, done, worn: { ...own.worn, right }, bag: { ...own.bag, [right]: 1 } });
let bad = 0; const say = (what, ok, more = '') => { if (!ok) bad++; console.log(ok ? 'yes' : 'no ', what, more); };
const run = (w, secs, wish = {}) => { const news = []; for (let i = 0; i < secs * 60; i++) { w.step({ ...still(), ...(i === 0 ? wish : {}) }); news.push(...w.take()); } return news; };
const n = (l, t) => l.filter((q) => q.t === t).length, back = (w) => { w.walk.put(w.hero, 0, 0, -1.9, 0); w.hero.stamina = 99; w.hero.stance = 'idle'; }, all = Object.keys(data.blows.arms).filter((k) => data.gear.weapons[k]);

const row = {}; for (const right of all) { const w = open(right); run(w, 0.3); let cut = 0; for (let k = 1; k <= 5 && !cut; k++) { back(w); if (n(run(w, 2.6, { heavy: true }), 'chain-cut')) cut = k; } row[right] = cut; }
say('unasked: only the strongest blows part it, the third of them', row.sword === 0 && row.maul === 3 && Object.values(row).every((k) => k === 0 || k === 3), JSON.stringify(row));
const after = {}; for (const right of all) { const w = open(right, ['grinder-chain']); run(w, 0.3); back(w); let l = run(w, 2, { light: true }); if (!n(l, 'chain-cut')) { back(w); l = run(w, 2.6, { heavy: true }); after[right] = n(l, 'chain-cut') ? 'heavy' : 'none'; } else after[right] = 'light'; }
say('ground by her: any blade, one blow', Object.values(after).every((k) => k !== 'none'), JSON.stringify(after));
const a = open('maul'); run(a, 0.3); for (let k = 0; k < 4; k++) { back(a); run(a, 2.6, { heavy: true }); } say('cut is kept, once', a.deeds.done.filter((d) => d === 'chain-cut').length === 1 && !a.did('chain-pulled'));
a.hero.load = 3; for (let i = 0; i < 400; i++) { a.hero.load = 3; a.step(still()); } say('and then nothing can be pulled up any more', !a.did('chain-pulled') && !n(a.take(), 'chain-tips'));
const heavy = (w, secs, load) => { const l = []; for (let i = 0; i < secs * 60; i++) { w.hero.load = load; w.step(still()); l.push(...w.take()); } return l; };
const b = open('sword'); run(b, 0.3); back(b); let l = heavy(b, 8, 2); say('not heavy enough: nothing', !n(l, 'chain-tips') && !b.did('chain-pulled'));
l = heavy(b, 2, 3); const half = b.tips.get('chain-cut'); say('heavy: it begins to give', n(l, 'chain-tips') === 1 && half > 0.4 && half < 0.6 && !b.did('chain-pulled'), half?.toFixed(2));
b.walk.put(b.hero, 0, 0, -8, 0); heavy(b, 3, 3); say('stepped off: it comes up again', b.tips.get('chain-cut') === 0); back(b); l = heavy(b, 4.5, 3); say('four seconds: it slips off, once', n(l, 'chain-freed') === 1 && b.did('chain-pulled') && !b.did('chain-cut'));
const c = open('maul', b.deeds.done); run(c, 0.3); l = []; for (let k = 0; k < 4; k++) { back(c); l.push(...run(c, 2.6, { heavy: true })); } say('opened again: nothing left to cut', !c.did('chain-cut') && !n(l, 'chain-hit'));
console.log(bad ? `${bad} wrong` : 'all right'); process.exitCode = bad ? 1 : 0;
