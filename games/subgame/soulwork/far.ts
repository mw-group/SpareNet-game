// What stands on the horizon: the great scale with its two towns, the pillar that carries it, and hills in the mist.
// The haze of the stage would swallow them where they really are. So all but the pillar are drawn smaller and nearer by the same
// share, seen from the eye: they appear exactly where the map says, and nothing of the land can stand behind them.

import type { Part, Stage3D, Thing } from '../../../engine/api/stage3d';
import { DEG } from './types';

/** docs/MAP.md: heights of the two pans for the four states of the scale; they hang this far under the ends of the beam. */
const PANS: [high: number, low: number][] = [[195, -135], [180, -120], [100, -40], [30, 30]], HANGS = 220, REACH = 300, MIDDLE = 250;
const SHARE = 0.5, HILLS = 205;
const INK = '#2e2b28', STONE = '#4b4742', PALE = '#8f8a80', LIGHT = '#f0a040';

/** A line from one point to another, both in x and y. */
const line = (x0: number, y0: number, x1: number, y1: number, thick: number, color: string, z = 0): Part => ({ kind: 'box', size: [Math.hypot(x1 - x0, y1 - y0), thick, thick], at: [(x0 + x1) / 2, (y0 + y1) / 2, z], turn: [0, 0, Math.atan2(y1 - y0, x1 - x0) * DEG], color });
/** The same numbers every time, so that the town looks the same every day. */
const dice = (seed: number) => (): number => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };

function pan(x: number, y: number, end: number, light: boolean): Part[] {
  const r = dice(light ? 7 : 11), out: Part[] = [{ kind: 'cylinder', radius: 46, top: 74, height: 14, sides: 18, at: [x, y - 7, 0], color: INK }];
  for (const [dx, dz] of [[-72, 0], [72, 0], [0, 70], [0, -70]]) out.push({ ...line(x + dx, y, x, end, 2.4, INK, dz / 2) } as Part);
  for (let i = 0; i < 34; i++) {
    const a = r() * 6.283, d = Math.sqrt(r()) * 58, tall = (light ? 10 : 7) + (1 - d / 60) * 26 * r() + 4, w = 9 + r() * 9;
    out.push({ kind: 'box', size: [w, tall, w], at: [x + Math.cos(a) * d, y + tall / 2, Math.sin(a) * d], color: light ? '#c9c4b8' : '#3d3a37', bottom: light ? PALE : INK });
    // The leaden town below shows itself by its windows.
    if (!light && i % 3 === 0) out.push({ kind: 'box', size: [2.4, 2.4, w + 1], at: [x + Math.cos(a) * d, y + tall * 0.7, Math.sin(a) * d], color: LIGHT, bright: true });
  }
  if (light) out.push({ kind: 'sphere', radius: 13, at: [x, y + 32, 0], color: '#c9c4b8' });
  return out;
}

export class Far {
  private root: Thing; private hills: Thing;
  /** `state`: 0 to 3, how far the scale has come back to level. */
  constructor(stage: Stage3D, state: number) {
    this.root = stage.add(null); this.root.scale(SHARE); this.hills = stage.add(null);
    const [high, low] = PANS[state], west = high + HANGS, east = low + HANGS, at = (k: number): number => MIDDLE + (k < 0 ? (west - MIDDLE) * -k : (east - MIDDLE) * k), beam: Part[] = [];
    // In pieces, because the haze is worked out at the corners; thick in the middle, thin at the ends.
    for (let i = -8; i < 8; i++) { const a = i / 8, b = (i + 1) / 8; beam.push(line(a * REACH, at(a), b * REACH, at(b), 7 + 11 * (1 - Math.abs(a + b) / 2), INK)); }
    stage.model(`far-scale-${state}`, [...beam, ...pan(-REACH, high, west, true), ...pan(REACH, low, east, false)], { cut: 60 }); stage.add(`far-scale-${state}`, { parent: this.root });
    // The pillar is near enough to stand where it stands.
    const rock: Part[] = [], r = dice(5); let wide = 38;
    for (let y = -205; y < 250; y += 35) { const next = Math.max(17, wide * (y > 90 ? 0.86 : 0.985)); rock.push({ kind: 'cylinder', radius: wide, top: next * 0.97, height: 35, sides: 7, at: [0, y + 17.5, 0], turn: [0, r() * 14, 0], color: y > 90 ? '#6a655e' : STONE }); wide = next; }
    stage.model('far-pillar', rock, { cut: 18 }); stage.add('far-pillar');
    const q = dice(23), hills: Part[] = [];
    // The ground breaks off in the east: there the mist is empty.
    for (let i = 0; i < 9; i++) {
      const a = (120 + i * 27) / DEG, near = i % 2, d = HILLS - near * 25, w = 95 + q() * 60, h = (near ? 16 : 34) + q() * 26, points: [number, number][] = [[-w / 2, -90]];
      for (let k = 0; k <= 10; k++) points.push([(k / 10 - 0.5) * w, Math.sin(Math.PI * k / 10) * h * (0.75 + q() * 0.3) - 45 * Math.abs(k / 5 - 1) ** 3 - 8]); points.push([w / 2, -90]);
      hills.push({ kind: 'plate', points, depth: 1, at: [Math.sin(a) * d, 0, Math.cos(a) * d], turn: [0, a * DEG, 0], color: near ? '#6f6a62' : '#8a857c', bright: true });
    }
    stage.model('far-hills', hills); stage.add('far-hills', { parent: this.hills });
  }
  update(eye: { x: number; y: number; z: number }): void {
    const k = 1 - SHARE; this.root.x = eye.x * k; this.root.y = eye.y * k; this.root.z = eye.z * k; this.hills.x = eye.x; this.hills.y = eye.y * 0.8; this.hills.z = eye.z;
  }
}
