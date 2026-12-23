// Bramblepost, what is seen only in Slatemoor: burning lamps and the flame in the hand, sluices, the beam of the pump, the great
// wheel, banks of fog, and what the lamps and sluices sound like. The rules behind it are in moor.ts.

import type { Thing } from '../../../engine/api/stage3d';
import { BOG, FLAME, moor } from './moor';
import { show, soft, type Scene } from './scene';
import type { View } from './views';
import type { World } from './world';

const DEG = 180 / Math.PI;
export function view(s: Scene, w: World): View {
  const g = s.stage, h = w.hero, flames = new Map<string, Thing>(), sluices = new Map<string, { board: Thing; wheel: Thing; y: number; open: number }>(), mists: { it: Thing; x: number; z: number }[] = []; let rock = 0;
  const pump = w.houses.find((p) => p.model === 'm2-pump')!, a = pump.ry / DEG, beam = g.add(s.wrap('m2-beam'), { x: pump.x - Math.sin(a) * 0.1, y: pump.y + 4.3, z: pump.z - Math.cos(a) * 0.1, ry: pump.ry });
  const tower = w.houses.find((p) => p.model === 'm2-winder')!, b = tower.ry / DEG, wheel = g.add(s.wrap('m2-wheel'), { x: tower.x + Math.sin(b) * 3.2, y: tower.y + 14.3, z: tower.z + Math.cos(b) * 3.2, ry: tower.ry });
  g.model('flame', [{ kind: 'sphere', radius: 0.09, color: '#fff3c4', bright: true, at: [0, 0, 0] }, { kind: 'sphere', radius: 0.13, color: '#ffc04a', bright: true, at: [0, -0.01, 0] }, { kind: 'cylinder', radius: 0.1, top: 0, height: 0.26, color: '#ff9d3a', bright: true, at: [0, 0.17, 0] }]);
  const flame = g.add('flame', { visible: false });
  // Fog banks over the bog, seen from outside.
  g.card('mist', { image: 'mist', height: 44, origin: 'middle', paint: 'clear' });
  for (let i = 0; i < 12; i++) { const q = i * 2.4, r = 14 + 11 * Math.sqrt(i), x = BOG.x + Math.sin(q) * r, z = BOG.z + Math.cos(q) * r; mists.push({ it: g.add('mist', { x, y: 5 + (i % 3) * 1.5, z, face: 'viewer', scale: 1 + (i % 4) * 0.16 }), x, z }); }
  return {
    spark: 'm2-spark',
    lit: (pane) => ({
      'm2-house-a': [...pane(1.62, 1.45, 2.71, 0.7, 0.75), ...pane(0, 1.45, -2.71, 0.7, 0.75, 180)], 'm2-house-b': [...pane(1.25, 1.45, 2.81, 0.7, 0.75), ...pane(3.6, 1.45, 2.81, 0.7, 0.75), ...pane(0, 1.45, -2.81, 0.7, 0.75, 180)], 'm2-winder': [...pane(2.6, 2.3, 3.81, 0.8, 1.2), ...pane(-2.6, 2.3, 3.81, 0.8, 1.2)],
      'm2-lamp': [{ kind: 'sphere', radius: 0.17, color: '#ff9a2ad0', bright: true, at: [0, 2.5, 0.4] }, { kind: 'sphere', radius: 0.3, color: '#ff8a2030', bright: true, at: [0, 2.5, 0.4] }],
    }),
    plant(kind, r, long, bloom, roll) {
      if (!['grass', 'dry', 'wood', 'heath', 'peat'].includes(kind)) return null;
      if (bloom * 0.6 > r && kind !== 'wood') return ['m2-cotton', 0.5 + roll * 0.32];
      if (kind === 'heath' && long * 0.62 > r) return [(r * 97) % 1 < 0.6 ? 'm2-heather-a' : 'm2-heather-b', 0.5 + roll * 0.32];
      return r > (kind === 'wood' ? 0.9 : 0.955) && kind !== 'peat' ? ['tuft', 0.9 + roll * 0.55, '#d8d6c0'] : null;
    },
    spot(q, y) {
      const at = { x: q.x, y, z: q.z, ry: q.ry ?? 0 };
      if (q.kind === 'lamp') { flames.set(q.id, g.add(s.wrap('m2-flame'), { ...at, visible: false })); return g.add(s.wrap('m2-lamp'), at); }
      if (q.kind === 'sluice') { const it = g.add(s.wrap('m2-sluice'), at); sluices.set(q.id, { board: g.add(s.wrap('m2-board'), at), wheel: g.add(s.wrap('m2-sluice-wheel'), { parent: it, x: -1.55, y: 1.55, z: 0.6 }), y, open: 0 }); return it; }
      return null;
    },
    update(dt) {
      const o = moor(w), t = s.now, drained = w.did('drained');
      s.fog = soft(s.fog, w.fogAt(h.x, h.z), 1.1, dt);
      for (const [id, it] of flames) show(it, (id === 'lamp-0' || w.did(id)) && s.spotSeen(id));
      for (const [id, q] of sluices) { q.open = soft(q.open, drained || o.sluices.includes(id) ? 1 : 0, 2.2, dt); show(q.board, s.spotSeen(id)); q.board.y = q.y + 1.4 * q.open; q.wheel.rz = q.open * 420; }
      if (drained) rock += dt; beam.rx = Math.sin(rock * 0.9) * 12; wheel.rz = drained ? (t * 24) % 360 : 0;
      show(flame, o.flame > 0);
      if (o.flame > 0) { const y = h.yaw / DEG; flame.x = h.x + Math.sin(y) * 0.28 - Math.cos(y) * 0.42; flame.z = h.z + Math.cos(y) * 0.28 + Math.sin(y) * 0.42; flame.y = h.y + 1.35 + Math.sin(t * 2.4) * 0.05; flame.scale(0.8 + 0.6 * (o.flame / FLAME)); }
      mists.forEach((m, i) => { const d = Math.hypot(m.x - s.cone.x, m.z - s.cone.z), thick = w.fogAt(m.x, m.z); show(m.it, thick > 0.3 && d > 34 && s.fog < 0.55 && s.seen(m.x, m.z, 16)); if (m.it.visible) m.it.x = m.x + Math.sin(t * 0.07 + i) * 5; });
    },
    tell(n, p) {
      const o = n.spot, u = p.hud, say = (k: string, v: number | string = ''): string => p.s.say(k, v), y = o ? w.yOf(o) + 2.4 : 0;
      switch (n.name) {
        case 'lampCold': p.sound('bark', undefined, 0.5); u.tell(say('flameNone'), 3.5); break;
        case 'lampTake': s.burst('spark', o!.x, y, o!.z, 1.3, 0.5); p.sound('full'); u.tell(say('flameHave', FLAME), 3); break;
        case 'lampLight': s.burst('spark', o!.x, y, o!.z, 1.3, 0.5); p.sound('full'); p.sound('bell', undefined, 0.8, 1.35 - n.n! * 0.06); s.ring('wave', o!.x, y, o!.z, 0, 1.8, 0.7); if (n.n) u.tell(say('lampsLeft', n.n), 3); p.save(); break;
        case 'flameOut': p.sound('fold'); if (!w.did('fog')) u.tell(say('flameOut')); break;
        case 'sluice': p.sound('groan', undefined, 0.7, 0.9 + n.n! * 0.1); p.sound('splash'); s.burst('dust', o!.x, w.yOf(o!) + 0.4, o!.z, 1.4, 0.6); if (n.n! < 3) u.tell(say('sluices', n.n)); break;
        case 'sluiceWrong': p.sound('slam'); u.tell(say('sluiceWrong'), 4.5); break;
      }
    },
  };
}
