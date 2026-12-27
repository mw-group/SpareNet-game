// The gear without a fight: node check-gear.mjs
// Prints what each weapon makes of the hero at several burdens, and fails when a rule of docs/NUMBERS.md is broken.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const G = await import('./gear/gear.ts');
const T = (await import('./content/gear.ts')).default;
const B = (await import('./content/blows.ts')).default;
G.learn(T, B);

let bad = 0;
const want = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'BAD '} ${what}`); };
const deeds = (more = {}) => ({ weight: 0, drop: null, ...G.freshGear(), ...more });
const dress = (d, ...items) => items.reduce((x, i) => G.wear(x, G.slotOf(i), i), d);
const set = (name) => Object.keys(T.clothes).filter((k) => k.startsWith(name + '-'));

console.log('weapon carried  grade  blow: damage/push/cost, damage a second when the blow is repeated');
for (const w of Object.keys(B.arms).filter((k) => T.weapons[k])) for (const weight of [0, 20, 40]) {
  const b = G.build(dress(deeds({ weight }), w, ...(T.weapons[w].both ? [] : ['lid'])));
  console.log(w.padEnd(6), String(weight).padStart(5), '  ', b.load.padEnd(6), Object.values(b.moves).map((m) => `${m.id} ${m.damage}/${m.push}/${m.cost ?? 0}${m.next ? ' ' + Math.round(m.damage / m.next) : ''}`).join('  '));
}

const tierOf = (d) => G.tier(d).id;
want(tierOf(dress(deeds(), 'sword', 'lid')) === 'light', 'sword, lid and rags without money: light');
want(tierOf(dress(deeds({ weight: 20 }), 'sword', 'lid')) === 'even', 'the same with one level to spend: even');
want(tierOf(dress(deeds({ weight: 42 }), 'sword', 'lid')) === 'heavy', 'the same with two levels to spend: heavy');
want(tierOf(dress(deeds(), 'maul', 'door', ...set('plate'))) === 'heavy', 'the heaviest of everything, no money, no level: still able to roll');
want(tierOf(dress(deeds({ weight: 40 }), 'sword', ...set('coat'))) === 'heavy', "all of the boss's lead picked up in a coat: heavy, not pressed");

for (const [id, w] of Object.entries(T.weapons)) {
  for (const n of Object.keys(B.arms[id] ?? {})) if (n !== 'kill' && n !== 'backstab' && !w.blows[n]) want(false, `${id}: no numbers for ${n}`);
  want(Math.abs(w.arm + w.hand - 1) < 1e-9, `${id}: arm and hand add up to one`);
  want(w.stamina * w.blows.heavy[2] < T.hero.stamina / 2, `${id}: a heavy blow leaves breath for a roll`);
}
// The third batch: what the clothes and charms of the high pan and the chain do, and when they do not.
{
  const light = dress(deeds(), 'sword', ...set('plain'), 'loose-end'), laden = { ...light, weight: 1 };
  want(G.build(light).still > 1 && G.build(laden).still === undefined, 'the white clothes help only one who carries nothing at all');
  want(G.build(laden).wrings < 1 && G.build(dress(deeds(), 'ear-tube')).ears > 0, 'loose end and listening tube work whatever he carries');
}
// Two weapons change their steps with one another: nothing is lost but the price, and nothing is gained by doing it twice.
{
  const d = { ...deeds({ weight: 25 }), up: { sword: 3 }, cuts: { sword: 'lead' } }, once = G.swap(d, 'sword', 'maul'), back = once && G.swap(once, 'maul', 'sword');
  want(once?.up.maul === 3 && !once.up.sword && once.cuts.maul === 'lead' && !once.cuts.sword && once.weight === 25 - T.improve.swap, 'the steps and the cut go over to the other weapon');
  want(back?.up.sword === 3 && !back.up.maul && back.cuts.sword === 'lead', 'and back again');
  want(G.swap({ ...d, weight: T.improve.swap - 1 }, 'sword', 'maul') === null && G.swap(d, 'pole', 'maul') === null && G.swap(d, 'sword', 'sword') === null, 'too poor, nothing to change, or one weapon alone: no');
}
// Prices and purses.
let d = deeds({ weight: 100 });
let n = 0;
for (let x; (x = G.raise(d, 'bone')); d = x) n++;
want(n === 4, `100 carried pays ${n} levels at the start`);
d = dress(deeds({ weight: 200, bag: { 'rags-body': 1, sword: 1, rivet: 4 } }), 'sword');
const up = G.improve(G.improve(d, 'sword'), 'sword');
want(up.bag.rivet === 1 && G.undo(up, 'sword').bag.rivet === 4, 'taking a weapon apart gives every rivet back');
want(G.improve({ ...d, weight: 0 }, 'sword') === null, 'no strengthening without weight');
// Lead-filled or hollow, from the third step on.
const rich = dress(deeds({ weight: 500, bag: { 'rags-body': 1, sword: 1, rivet: 20 }, up: { sword: 2 } }), 'sword'), lead = G.improve(rich, 'sword', 'lead'), hollow = G.improve(rich, 'sword', 'hollow'), plain = G.improve(rich, 'sword');
const [bl, bh, bp] = [lead, hollow, plain].map((x) => G.build({ ...x, weight: 0 }).moves.light1);
want(G.improve({ ...rich, up: {} }, 'sword', 'lead') === null && G.improve(lead, 'sword', 'hollow') === null, 'a weapon is cut once, and not before the third step');
want(G.wornWeight(lead) === 10 && G.wornWeight(hollow) === 4 && G.wornWeight(plain) === 7, 'lead makes it heavier, hollowing lighter');
want(bl.push > bp.push && bh.push < bp.push && bl.hit > bp.hit && bh.next < bp.next && bl.damage === bp.damage && bh.damage === bp.damage, 'it changes push and time, never damage');
want(!G.undo(lead, 'sword').cuts.sword && G.undo(lead, 'sword').bag.rivet === 23, 'taken apart it is what it was');
// The one heap.
const once = G.leave(deeds({ weight: 30 }), 30, [0, 0, 0]).deeds;
const twice = G.leave({ ...once, weight: 10 }, 10, [5, 0, 0]);
want(twice.lost === 30 && twice.deeds.drop.weight === 10, 'a second heap takes the place of the first');
const tagged = G.leave({ ...dress(once, 'luggage-tag'), weight: 10 }, 10, [5, 0, 0]);
want(tagged.lost === 0 && tagged.deeds.drop.weight === 40 && !tagged.deeds.worn.ring1, 'the luggage tag joins both heaps once, then it is gone');
want(G.build(deeds()).drinks === 4 && G.build(deeds({ done: ['bowls-fish', 'bowls-leek'] })).drinks === 5 && G.build(deeds({ done: ['bowls-leek'] })).heal === 50, 'the fish is one more sip, the leek makes every sip better');
want(G.build(deeds({ done: ['bowls-fish', 'bowls-leek', 'bowls-tomato', 'bowls-jam'] })).drinks === 6 && G.build(deeds({ done: ['bowls-tomato'] })).heal === 50, 'in a game begun before, jam and tomato of the second area do the same once more');
// The flask: none until she gives it, then one thing one step, up to ten of each.
{
  const none = deeds({ flask: null }), f = T.flask, bag = { [f.more.item]: 12, [f.better.item]: 1 };
  want(G.build(none).drinks === 0 && G.flask(none) === null && G.better({ ...none, bag }, 'more') === null, 'before she gives it there is no flask, nothing to drink and nothing to better');
  let d = G.givenFlask({ ...none, bag }); want(G.build(d).drinks === 4 && G.build(d).heal === 45 && G.givenFlask(deeds({ flask: { more: 3, better: 2 } })).flask.more === 3, 'she gives it full of four; one he has already stays as it is');
  let n = 0; for (let q; (q = G.better(d, 'more')); n++) d = q; want(n === 10 && G.build(d).drinks === 14 && d.bag[f.more.item] === 2 && G.mayBetter(d, 'more') === 0, 'ten steps make fourteen sips, and the eleventh is not taken');
  d = G.better(d, 'better'); want(G.build(d).heal === 50 && !(f.better.item in d.bag) && G.better(d, 'better') === null, 'one thing, one step, five more life; with none in the bag nothing happens');
  want(G.flaskHolds({ more: 10, better: 10 }).heal === 95, 'at ten a sip gives 95');
  const old = deeds({ done: ['bowls-fish', 'bowls-leek', 'bowls-jam'] }); want(JSON.stringify(G.givenFlask(old).flask) === '{"more":2,"better":1}' && G.build({ ...old, flask: { more: 0, better: 0 } }).drinks === 4, 'an old game keeps its steps; once the flask is counted the marks say nothing more');
}
for (const [id, c] of Object.entries(T.clothes)) if (c.trait && T.traits[c.trait] === undefined && !['sure-drink', 'no-hook'].includes(c.trait)) want(false, `${id}: no number for ${c.trait}`);
// Second batch.
const bearer = (weight) => G.build(dress(deeds({ weight, stats: { ...G.freshGear().stats, shoulder: 4 } }), 'sword', ...set('bearer'))).absorb;
want(Math.abs(bearer(0) - bearer(60)) > 0.07 && bearer(60) > bearer(20) - 1e-9, `the bearer's clothes take more off a blow the heavier he goes: ${[0, 20, 40, 60].map(bearer).map((v) => v.toFixed(2)).join(' ')}`);
want(G.keeps(dress(deeds({ weight: 30 }), ...set('lined'))) === 20 && G.keeps(dress(deeds({ weight: 4 }), ...set('lined'))) === 4 && G.keeps(deeds({ weight: 30 })) === 0, 'the lined coat keeps twenty of the weight, never more than there is');
want(G.build(dress(deeds(), ...set('caster'))).oiled === true && !G.build(deeds()).oiled, 'cold lead does not cling to the caster');
want(G.leave(deeds(), 0, [0, 0, 0]).lost === 0, 'dying with nothing leaves the old heap alone');
console.log(bad ? `BAD  ${bad}` : 'ok   all');
process.exit(bad ? 1 : 0);
