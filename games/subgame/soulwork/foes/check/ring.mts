// An empty round yard in which the real fight (fight/) and the heads of the foes (foes/) play without a picture.
import { angle, bearing, foeBody, foeStep, heroBody, heroStep, land, prepare } from '../../fight/index';
import { build, freshGear, learn, wear } from '../../gear/gear';
import gear from '../../content/gear';
import blows from '../../content/blows';
import type { Body, Deeds, Field, HeroBody, News, Order, Wish } from '../../types';
import { STEP } from '../../types';
import type { Move, Sort } from '../types';

prepare(blows.common); learn(gear as never, blows as never);
export const NO: Wish = { x: 0, z: 0, run: false, light: false, heavy: false, heavyHold: false, guardPress: false, guard: false, roll: false, drink: false, use: false, target: null };
/** LV, UP and W: his level, how often his weapon was made better, and the weight he carries. */
const ENV = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
export type Told = News & { at2: number };

export class Ring {
  field: Field; news: Told[] = []; sorts: Record<string, Sort>;
  constructor(sorts: Record<string, Sort>, place: { sort: string; x: number; z: number }[], rnd: () => number, weapon = 'sword', size = 13) {
    this.sorts = sorts;
    let d = { weight: +(ENV.W ?? 0), drop: null, ...freshGear() } as unknown as Deeds;
    // LV=12 UP=2: as one who comes out of the first three areas (docs/NUMBERS.md, section 12).
    const lv = +(ENV.LV ?? 0), likes = ['bone', 'arm', 'breath']; for (let i = 0; i < lv; i++) d.stats[likes[i % 3]]++;
    if (ENV.UP) d.up = { [weapon]: +ENV.UP };
    d = wear(wear(d, 'right', weapon), 'left', 'lid');
    const cut = (x: number, z: number): { x: number; z: number } => { const n = Math.hypot(x, z - 5); return n > size ? { x: x / n * size, z: 5 + (z - 5) / n * size } : { x, z }; };
    const hero = heroBody(build(d));
    this.field = {
      now: 0, hero, foes: place.map((p, i) => Object.assign(foeBody(p.sort, sorts[p.sort]), { id: i + 1, key: `${p.sort}-${i}`, x: p.x, z: p.z, face: 180 })),
      ground: { floorAt: () => 0, blocked: () => false, move: (x, z, _y, dx, dz) => cut(x + dx, z + dz), ray: () => 1, open: () => {}, mist: () => {} },
      rnd, tell: (n) => { this.news.push({ ...n, at2: this.field.now }); }, weight: 0, call: () => { throw new Error('nobody to call'); }, place: () => null,
    } as Field;
  }
  get now(): number { return this.field.now; }
  get hero(): HeroBody { return this.field.hero; }
  get foes(): Body[] { return this.field.foes; }
  move(f: Body): Move | null { return f.stance === 'act' ? this.sorts[f.sort].moves[f.move] ?? null : null; }

  step(w: Wish, orders: Map<number, Order>): void {
    const f = this.field, all: Body[] = [f.hero, ...f.foes];
    for (const b of all) { b.vx = 0; b.vz = 0; }
    heroStep(f, w, STEP);
    for (const b of f.foes) foeStep(f, b, orders.get(b.id) as Order, STEP);
    for (const b of all) { const p = f.ground.move(b.x, b.z, b.y, b.vx * STEP, b.vz * STEP, b.r); b.x = p.x; b.z = p.z; }
    land(f, STEP); f.now += STEP;
  }
}
export { angle, bearing };
