// Tries the ground out on the small yard: node map/check-ground.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const { Land } = await import('./ground.ts');
const { TRIAL } = await import('./trial.ts');

let bad = 0;
const is = (what, got, want, off = 0.02) => {
  const ok = typeof want === 'number' && typeof got === 'number' ? Math.abs(got - want) <= off : got === want;
  if (!ok) { bad++; console.log('BAD ', what, 'is', got, 'and not', want); }
};
const land = new Land([TRIAL]), R = 0.35;
/** Walks straight on for some seconds at 5 m a second; the height follows the ground, over an edge it falls at once. */
function walk(x, z, y, dx, dz, seconds, drop) {
  for (let t = 0; t < seconds; t += 1 / 60) {
    const p = land.move(x, z, y, dx * 5 / 60, dz * 5 / 60, R, drop);
    x = p.x; z = p.z; y = land.floorAt(x, z, y) ?? -99;
  }
  return { x, z, y };
}

is('flat', land.floorAt(0, 0, 0), 0);
is('middle of the slope', land.floorAt(0, 15.5, 2), 2);
is('the slope from far below', land.floorAt(0, 18, 0), null);
is('under the edge', land.floorAt(11, 0, -5), -6);
is('nothing', land.floorAt(60, 0, 0), null);
let p = walk(0, 5, 0, 0, 1, 4);
is('up the slope', p.y, 4); is('up the slope, how far', p.z > 22, true);
p = walk(-8, 5, 0, 0, 1, 3);
is('stopped by the wall', p.z, 12 - 0.2 - R, 0.09);
p = walk(-8, 9, 0, Math.SQRT1_2, Math.SQRT1_2, 1.2);
is('slides along the wall', p.x > -5, true); is('and stays before it', p.z <= 12 - 0.2 - R + 0.001, true);
p = walk(0, -8, 0, 0, -1, 4);
is('the crooked wall holds', land.blocked(p.x, p.z, p.y, R - 0.01), false); is('and nobody got out', p.y, 0);
p = walk(0, 0, 0, 1, 0, 4, 1);
is('a foe stays on the edge', p.y, 0); is('close to it', p.x > 11.5 && p.x <= 12.01, true);
p = walk(0, 0, 0, 1, 0, 3);
is('the hero falls onto the ledge', p.y, -6);
p = walk(-6, 0, 0, -1, 0, 3);
is('the shut door', p.x > -12, true);
land.open('trial-door');
p = walk(-6, 0, 0, -1, 0, 3);
is('the open door', p.x < -14, true);
p = walk(0, 10, 0, 0, 1, 4);
land.mist('trial-room', true);
p = walk(0, 14, land.floorAt(0, 14, 2), 0, 1, 3);
is('the mist holds', p.z < 19, true);
land.mist('trial-room', false);

const eye = (x, y, z) => ({ x, y, z });
is('a free look', land.ray(eye(0, 1.6, 0), eye(8, 1.6, 8)), 1);
is('a look at the wall', land.ray(eye(-8, 1.6, 2), eye(-8, 1.6, 22)), 9.8 / 20);
is('the same, kept away', land.ray(eye(-8, 1.6, 2), eye(-8, 1.6, 22), 0.2), 9.6 / 20);
is('down through the floor', land.ray(eye(0, 2, 0), eye(0, -2, 0)), 0.5);
is('up at the terrace from below', land.ray(eye(8, 1, 20), eye(8, 9, 20)), 2.6 / 8);
is('a ceiling', land.blocked(8, 20, 2, R), true);
for (const s of TRIAL.sights) is(s.what, land.ray(eye(...s.from), eye(...s.to)) > 0.97, true);

// Nobody gets through anything, wherever he goes.
let seed = 7;
const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
let x = 0, z = 0, y = 0, a = 0, stuck = 0, steps = 0;
const from = performance.now();
for (let i = 0; i < 120000; i++) {
  if (i % 40 === 0) a = rnd() * 6.283;
  const q = land.move(x, z, y, Math.cos(a) * 0.12, Math.sin(a) * 0.12, R, 0.9), g = land.floorAt(q.x, q.z, y);
  if (g === null || land.blocked(q.x, q.z, g, R - 0.005)) { bad++; console.log('BAD  got into something at', q.x, q.z, y); break; }
  if (q.x === x && q.z === z) stuck++;
  x = q.x; z = q.z; y = g; steps++;
}
console.log(`${steps} steps at random, ${Math.round(stuck / steps * 100)} % of them against something, ${((performance.now() - from) / steps * 1000).toFixed(1)} microseconds each`);
console.log(bad ? `BAD  ${bad} faults` : 'ok   the ground holds');
process.exit(bad ? 1 : 0);
