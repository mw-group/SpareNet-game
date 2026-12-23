// The end of an aeroplane: one flash, balls of fire, smoke that drifts away and pieces that fly, bounce and lie still.
// Everything grows and fades softly; nothing blinks and the picture is never shaken.

import type { Random } from '../../../engine/api/core';
import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import type { PlaneId, V3 } from './flight';
import { CLOUDS } from './look';
import { ground } from './world';

const S = 0.1;
/** Steps from full to gone; many, so that nobody sees them. */
const FADES = 14;
const SETS = ['fire1', 'fire2', 'smoke1', 'smoke2'];
const BITS = ['wing', 'wing', 'tail', 'nose'];
export const BIT_FILES: Record<string, string> = Object.fromEntries(['clover', 'walnut', 'pepper'].flatMap((p) => ['wing', 'tail', 'nose'].map((b) => `bit-${p}-${b}`)).concat('bit-wheel').map((n) => [n, `${n}.glb`]));

interface Puff { t: Thing; set: string; p: V3; v: V3; wait: number; age: number; life: number; from: number; to: number; thick: number; drag: number }
interface Bit { t: Thing; p: V3; v: V3; turn: V3; low: number; trail: number; still: boolean; wet: boolean }

export class Boom {
  private puffs: Puff[] = [];
  private bits: Bit[] = [];
  private time = 0; private next = 1.6;

  constructor(private s: Stage3D, private r: Random, plane: PlaneId, private at: V3, speed: V3, private wind: V3, private sea: boolean) {
    for (const n of SETS) for (let i = 1; i <= FADES; i++) s.card(`${n}-${i}`, { image: n, height: 1, origin: 'middle', paint: 'clear', color: fade('#ffffff', i) });
    for (let i = 1; i <= FADES; i++) {
      s.card(`shine-${i}`, { image: 'shine', height: 1, origin: 'middle', paint: 'clear', color: fade('#ffffff', i) });
      s.card(`spray-${i}`, { image: CLOUDS[2], height: 1, origin: 'middle', paint: 'clear', color: fade('#ffffff', i) });
    }
    const big = plane === 'walnut' ? 1.4 : 1, any = (a: number): number => r.range(-a, a), up = Math.max(at[1], ground(at[0], at[2]).y + 1.5);
    const from = (a: number, h = 0): V3 => [at[0] + any(a), up + h + any(a) * 0.5, at[2] + any(a)];
    this.puff('shine', [at[0], up + 2, at[2]], [0, 0, 0], 0, 0.8, 12 * big, 24 * big, 0.9);
    this.puff('shine', [at[0], up + 2, at[2]], [0, 3, 0], 0.1, 2.2, 22 * big, 18 * big, 0.5);
    for (let i = 0; i < 12; i++) this.puff(i % 2 ? 'fire1' : 'fire2', from(2.4), [any(7), r.range(2, 9), any(7)], i * 0.035, r.range(0.9, 1.5), 3 * big, r.range(8, 13) * big, 1);
    for (let i = 0; i < 6; i++) this.puff('fire1', from(3, 2), [any(3), r.range(3, 6), any(3)], 0.5 + i * 0.12, r.range(0.8, 1.2), 3 * big, r.range(5, 8) * big, 0.9);
    for (let i = 0; i < 16; i++) this.puff(i % 2 ? 'smoke1' : 'smoke2', from(3, 3), [any(4), r.range(4, 9), any(4)], 0.25 + i * 0.09, r.range(3.5, 5.5), 4 * big, r.range(13, 20) * big, 0.9);
    if (sea) for (let i = 0; i < 12; i++) this.puff('spray', [at[0] + any(5), 1, at[2] + any(5)], [any(8), r.range(10, 20), any(8)], i * 0.03, r.range(1.2, 1.9), 3, r.range(9, 15), 0.95, 1.6);
    // Pieces keep a part of the speed and fly up and outwards.
    const names = [...BITS.map((b) => `bit-${plane}-${b}`), 'bit-wheel', 'bit-wheel', 'bit-wheel'];
    names.forEach((n, i) => {
      const a = (i / names.length) * Math.PI * 2 + any(0.4), out = r.range(7, 15);
      const v: V3 = [speed[0] * 0.16 + Math.sin(a) * out, r.range(13, 23), speed[2] * 0.16 + Math.cos(a) * out];
      this.bits.push({ t: s.add(n, { scale: S }), p: [at[0], up + 1, at[2]], v, turn: [any(260), any(200), any(260)], low: i > 3 ? 0.35 : 0.6 * big, trail: i < 4 ? 0.15 : 99, still: false, wet: false });
    });
    this.step(0);
  }

  private puff(set: string, p: V3, v: V3, wait: number, life: number, from: number, to: number, thick: number, drag = 1.3): void {
    this.puffs.push({ t: this.s.add(`${set}-${FADES}`, { face: 'viewer', visible: false }), set, p, v, wait, age: 0, life, from, to, thick, drag });
  }

  step(dt: number): void {
    this.time += dt; this.next -= dt;
    const { r } = this;
    // The wreck goes on smoking quietly.
    if (this.next <= 0 && this.time < 40) { this.next = 0.42; this.puff(r.chance(0.5) ? 'smoke1' : 'smoke2', [this.at[0] + r.range(-1.5, 1.5), Math.max(this.at[1], ground(this.at[0], this.at[2]).y) + 1.5, this.at[2] + r.range(-1.5, 1.5)], [0, r.range(4, 6), 0], 0, 5, 2.5, 13, this.sea ? 0.4 : 0.65, 0.3); }
    for (const b of this.bits) this.fall(b, dt);
    this.puffs = this.puffs.filter((q) => {
      if (q.wait > 0) { q.wait -= dt; return true; }
      q.age += dt;
      const k = q.age / q.life;
      if (k >= 1) { q.t.remove(); return false; }
      const slow = Math.exp(-dt * q.drag), smoke = q.set.startsWith('smoke');
      for (let i = 0; i < 3; i++) { q.v[i] = q.v[i] * slow + (smoke ? this.wind[i] * (1 - slow) * 0.7 : 0); q.p[i] += q.v[i] * dt; }
      if (smoke) q.v[1] += 2.4 * dt;
      if (q.set === 'spray') q.v[1] -= 14 * dt;
      // Quickly there, then slowly larger; it comes in a moment and goes over its second half.
      const size = q.from + (q.to - q.from) * (1 - (1 - k) ** 2.4), seen = Math.min(1, q.age / 0.09) * (k < 0.35 ? 1 : 1 - (k - 0.35) / 0.65) ** 1.2 * q.thick;
      const n = Math.round(seen * FADES);
      q.t.visible = n > 0;
      if (n > 0) q.t.model(`${q.set}-${n}`);
      q.t.x = q.p[0] * S; q.t.y = q.p[1] * S; q.t.z = q.p[2] * S;
      q.t.scale(size * S);
      return true;
    });
  }

  private fall(b: Bit, dt: number): void {
    if (!b.still) {
      b.v[1] -= 13 * dt;
      for (let i = 0; i < 3; i++) b.p[i] += b.v[i] * dt;
      b.t.rx += b.turn[0] * dt; b.t.ry += b.turn[1] * dt; b.t.rz += b.turn[2] * dt;
      const g = ground(b.p[0], b.p[2]);
      if (b.p[1] < g.y + b.low) {
        if (g.on === 'sea') {
          if (!b.wet) { b.wet = true; for (let i = 0; i < 2; i++) this.puff('spray', [b.p[0], 0.6, b.p[2]], [this.r.range(-2, 2), 6, this.r.range(-2, 2)], 0, 0.9, 1, 5, 0.9, 1.6); }
          // It sinks slowly out of sight.
          b.v = [b.v[0] * 0.9, -1.2, b.v[2] * 0.9]; b.turn = [b.turn[0] * 0.95, 0, b.turn[2] * 0.95];
          if (b.p[1] < -5) { b.still = true; b.t.visible = false; }
        } else {
          b.p[1] = g.y + b.low;
          if (Math.abs(b.v[1]) < 3) { b.still = true; }
          b.v = [b.v[0] * 0.55, -b.v[1] * 0.34, b.v[2] * 0.55]; b.turn = [b.turn[0] * 0.5, b.turn[1] * 0.5, b.turn[2] * 0.5];
        }
      }
      b.trail -= dt;
      if (b.trail <= 0 && !b.wet && this.time < 2.4) { b.trail = 0.07; this.puff(this.time < 0.7 ? 'fire2' : 'smoke2', [...b.p], [0, 1, 0], 0, this.time < 0.7 ? 0.5 : 1.3, 0.8, this.time < 0.7 ? 1.6 : 3.2, 0.7); }
    }
    b.t.x = b.p[0] * S; b.t.y = b.p[1] * S; b.t.z = b.p[2] * S;
  }
}
const fade = (color: string, n: number): string => color + Math.round((n / FADES) * 255).toString(16).padStart(2, '0');
