// How near one gets from behind before it notices: node foes/check/sneak.mjs
import { Pack } from '../pack.ts';
import foes from '../../content/foes.ts';
for (const sort of ['tethered', 'leadback', 'hookarm']) for (const [how, v, more] of [['slow', 1.5, {}], ['guard', 2.2, {}], ['walk', 4.4, {}], ['run', 6.6, { running: true }], ['roll', 6, { busy: 'roll' }]]) {
  const s = foes[sort], pack = new Pack(foes, () => 0.5), f = { id: 1, sort, x: 0, z: 0, y: 0, face: 0, hp: s.hp, hpMax: s.hp, r: s.radius, tall: s.tall, stance: 'idle', move: '', t: 0, stop: 0, lift: 0, vx: 0, vz: 0 };
  const h = { id: 0, sort: 'hero', x: 0, z: -9, y: 0, face: 0, hp: 100, hpMax: 100, r: 0.35, tall: 1.8, stance: 'idle', move: '', busy: '', running: false, t: 0, stop: 0, lift: 0, vx: 0, vz: v, ...more };
  while (h.z < -s.radius - 0.35 && !pack.awake(1)) { h.z += v / 60; pack.step(1 / 60, h, [f]); }
  console.log(sort.padEnd(9), how.padEnd(6), pack.awake(1) ? `heard ${(-h.z - s.radius - 0.35).toFixed(2)} m from its skin` : 'not heard');
}
