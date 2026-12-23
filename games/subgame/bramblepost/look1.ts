// Bramblepost, what is seen only in the first valley: the sails of the mill, the beam of the lighthouse, its windows and flowers.

import type { Part } from '../../../engine/api/stage3d';
import { hash } from './land';
import { dark, show, type Scene } from './scene';
import type { View } from './views';
import type { World } from './world';

const DEG = 180 / Math.PI;
export function view(s: Scene, w: World): View {
  const g = s.stage, mill = w.houses.find((p) => p.model === 'mill')!, a = mill.ry / DEG, out = 3.45 * mill.size;
  const sails = g.add(s.wrap('sails'), { x: mill.x + Math.sin(a) * out, y: mill.y + 8.6 * mill.size, z: mill.z + Math.cos(a) * out, ry: mill.ry });
  const lamp = w.houses.find((p) => p.model === 'light')!, ray = (wide: number, alpha: string): Part => ({ kind: 'plate', points: [[-0.3, 0], [0.3, 0], [wide, 70], [-wide, 70]], depth: 0.02, color: '#fff0b8' + alpha, bright: true, turn: [90, 0, 0] });
  g.model('beam', [ray(4, '58'), ray(8, '30'), { kind: 'sphere', radius: 0.75, color: '#fff3c8e0', bright: true }], 'glow'); const beam = g.add('beam', { x: lamp.x, y: lamp.y + 12 * lamp.size, z: lamp.z, visible: false });
  let far = false;
  return {
    lit(pane) {
      const house = (b: number, c: number, high: boolean, x: number): Part[] => [...pane(x, 1.5, c, 0.8, 0.9), ...pane(0, 1.5, -c, 0.8, 0.9, 180), ...pane(b, 1.5, 0, 0.8, 0.9, 90), ...(high ? [...pane(x, 3.3, c, 0.7, 0.8), ...pane(-x, 3.3, c, 0.7, 0.8)] : [])];
      return { 'house-a': [...pane(1.47, 1.5, 2.75, 0.8, 0.9), ...pane(0, 1.5, -2.75, 0.8, 0.9, 180), ...pane(3.55, 1.5, 0, 0.8, 0.9, 90)], 'house-b': house(2.85, 2.55, true, 1.18), 'house-c': house(4.45, 2.65, false, 1.85), station: house(4.05, 2.85, false, 1.68), mill: [...pane(0, 4.6, 2.62, 0.6, 0.8), ...pane(2.75, 3, 0, 0.6, 0.8, 90)], light: pane(0, 3.6, 2.66, 0.6, 0.7), hut: pane(2.18, 1.1, 0.6, 0.5, 0.5, 75) };
    },
    plant(kind, r, long, bloom, roll, x, z) {
      const wood = kind === 'wood'; if (kind !== 'grass' && kind !== 'dry' && !wood) return null;
      if (bloom > r * 1.15 && !wood) return ['flower-' + 'abc'[Math.floor(hash(Math.floor(x / 31), Math.floor(z / 31), 77) * 3)], 1.15 + roll * 0.55];
      const color = kind === 'dry' ? '#ffe9b0' : wood ? '#b9d8b0' : undefined;
      if (!wood && long * 0.62 > r) return ['mead', 1.05 + roll * 0.55, color];
      return r > (wood ? 0.9 : 0.965) || (long > 0.05 && r > 0.86) ? ['tuft', 0.9 + roll * 0.55, color] : null;
    },
    update() {
      const away = Math.hypot(sails.x - w.hero.x, sails.z - w.hero.z) > (far ? 72 : 80); if (away !== far) { far = away; sails.model(s.wrap(far ? 'far-sails' : 'sails')); }
      sails.rz = w.did('heart-hill') ? (s.now * 24) % 360 : 0;
      show(beam, dark(w.clock) && w.did('heart-shore')); beam.ry = (s.now * 14) % 360;
    },
  };
}
