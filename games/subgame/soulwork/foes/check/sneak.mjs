// How near one gets from behind before it notices: node foes/check/sneak.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve(s, c, n) { return n(s.startsWith('.') && !/\.(ts|mjs|json)$/.test(s) ? (/fight$/.test(s) ? s + '/index.ts' : s + '.ts') : s, c); } });
const { Pack } = await import('../pack.ts'), foes = (await import('../../content/foes.ts')).default;
for (const sort of ['tethered', 'leadback', 'hookarm']) for (const [how, v, more] of [['slow', 1.5, {}], ['guard', 2.2, {}], ['walk', 4.4, {}], ['run', 6.6, { running: true }], ['roll', 6, { busy: 'roll' }]]) {
  const s = foes[sort], pack = new Pack(foes, () => 0.5), f = { id: 1, sort, x: 0, z: 0, y: 0, face: 0, hp: s.hp, hpMax: s.hp, r: s.radius, tall: s.tall, stance: 'idle', move: '', t: 0, stop: 0, lift: 0, vx: 0, vz: 0 };
  const h = { id: 0, sort: 'hero', x: 0, z: -9, y: 0, face: 0, hp: 100, hpMax: 100, r: 0.35, tall: 1.8, stance: 'idle', move: '', busy: '', running: false, t: 0, stop: 0, lift: 0, vx: 0, vz: v, ...more };
  while (h.z < -s.radius - 0.35 && !pack.awake(1)) { h.z += v / 60; pack.step(1 / 60, h, [f]); }
  console.log(sort.padEnd(9), how.padEnd(6), pack.awake(1) ? `heard ${(-h.z - s.radius - 0.35).toFixed(2)} m from its skin` : 'not heard');
}

// A piece of lead falls 6 m to the side: they go there, and he comes up behind them, slowly.
for (const sort of ['tethered', 'leadback', 'hookarm']) {
  const s = foes[sort], pack = new Pack(foes, () => 0.5), f = { id: 1, sort, x: 0, z: 0, y: 0, face: 90, hp: s.hp, hpMax: s.hp, r: s.radius, tall: s.tall, stance: 'idle', move: '', t: 0, stop: 0, lift: 0, vx: 0, vz: 0 };
  const h = { id: 0, sort: 'hero', x: -9, z: 0, y: 0, face: 90, hp: 100, hpMax: 100, r: 0.35, tall: 1.8, stance: 'idle', move: '', busy: '', running: false, t: 0, stop: 0, lift: 0, vx: 0, vz: 0 };
  let far = 0, back = 0, seen = false; pack.step(1 / 60, h, [f]); pack.hear({ x: 6, y: 0, z: 0 });
  for (let t = 0; t < 40 && !back; t += 1 / 60) { const o = pack.step(1 / 60, h, [f]).get(1), d = ((o.face - f.face + 540) % 360) - 180; f.face += Math.sign(d) * Math.min(Math.abs(d), o.turn / 60); f.x += o.vx / 60; f.z += o.vz / 60; if (f.x >= far - 0.01) seen = pack.awake(1); far = Math.max(far, f.x); if (far > 3 && f.x < 0.5) back = t; }
  const hit = { ...f, id: 2 }; pack.step(1 / 60, h, [f, hit]); pack.hear({ x: 0, y: 0, z: 0 }, hit); pack.step(1 / 60, h, [f, hit]);
  console.log(sort.padEnd(9), `goes to ${far.toFixed(1)} m of 6, back after ${back.toFixed(1)} s, noticed him while it stood there: ${seen}; struck by it wakes ${pack.awake(2)}`);
}
