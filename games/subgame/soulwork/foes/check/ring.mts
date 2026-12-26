// An empty round yard in which the real fight (fight/) and the heads of the foes (foes/) play without a picture.
import { angle, bearing, foeBody, foeStep, fly, heroBody, heroStep, land, lumps, prepare, refit } from '../../fight/index';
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
  felt: (x: number, z: number) => boolean = () => true; clouds: { id: number; x: number; y: number; z: number; r: number; secs: number; left: number }[] = [];
  private heard = 0; private trod = 0; open = 99; size: number; field: Field; deeds: Deeds; news: Told[] = []; sorts: Record<string, Sort>;
  constructor(sorts: Record<string, Sort>, place: { sort: string; x: number; z: number }[], rnd: () => number, weapon = 'sword', size = 13) {
    this.sorts = sorts; this.size = size;
    let d = { weight: +(ENV.W ?? 0), drop: null, ...freshGear() } as unknown as Deeds;
    // LV=12 UP=2: as one who comes out of the first three areas (docs/NUMBERS.md, section 12).
    const lv = +(ENV.LV ?? 0), likes = ['bone', 'arm', 'breath']; for (let i = 0; i < lv; i++) d.stats[likes[i % 3]]++;
    if (ENV.UP) d.up = { [weapon]: +ENV.UP };
    d = wear(wear(d, 'right', weapon), 'left', 'lid');
    const cut = (x: number, z: number): { x: number; z: number } => { const n = Math.hypot(x, z - 5), size = this.size; return n > size ? { x: x / n * size, z: 5 + (z - 5) / n * size } : { x, z }; };
    this.deeds = d; const hero = heroBody(build(d));
    this.field = {
      now: 0, hero, foes: place.map((p, i) => Object.assign(foeBody(p.sort, sorts[p.sort]), { id: i + 1, key: `${p.sort}-${i}`, x: p.x, z: p.z, face: 180 })),
      ground: { floorAt: () => 0, blocked: () => false, move: (x, z, _y, dx, dz) => cut(x + dx, z + dz), 
        // A ceiling at 3.7 metres, up to 11 metres behind the place he comes from (`open`: from there on there is none).
        ray: (a, b) => (b.y > a.y + 3 && a.z < this.open ? (3.7 - a.y) / (b.y - a.y) : 1), open: () => {}, mist: () => {} },
      rnd, tell: (n) => { this.news.push({ ...n, at2: this.field.now }); }, weight: d.weight, call: (sort, at, face) => { const b = Object.assign(foeBody(sort, sorts[sort]), { id: this.field.foes.length + 1, key: `${sort}+`, x: at.x, y: at.y, z: at.z, face }); this.field.foes.push(b); return b; },
      // All of it iron, but for what `felt` says.
      plate: (at) => (this.felt(at.x, at.z) ? null : 1), rung: null, dusts: [],
      // The washing hangs on a line that runs across the yard.
      place: (f: Body) => (sorts[f.sort]?.line ? { patrol: [[-6, 0, 6], [6, 0, 6]] } : null),
    } as Field;
  }
  get now(): number { return this.field.now; }
  get hero(): HeroBody { return this.field.hero; }
  get foes(): Body[] { return this.field.foes; }
  move(f: Body): Move | null { const m = f.stance === 'act' ? this.sorts[f.sort].moves[f.move] ?? null : null, k = f.grown ?? 1; return m && k !== 1 ? { ...m, reach: m.reach * k, step: (m.step ?? 0) * k, at: m.at && [m.at[0] * k, m.at[1] * k] } : m; }

  step(w: Wish, orders: Map<number, Order>): void {
    const f = this.field, all: Body[] = [f.hero, ...f.foes];
    // What a foe has taken off him he does not carry.
    if (f.weight !== this.deeds.weight) { this.deeds.weight = f.weight; refit(f.hero, build(this.deeds)); }
    f.lumps = lumps(f.hero); this.clouds = this.clouds.filter((d) => (d.left -= STEP) > 0); f.dusts = this.clouds;
    for (const b of all) { b.vx = 0; b.vz = 0; }
    heroStep(f, w, STEP);
    // The room of the one who breaks through gets smaller: 14, 11 and 9 metres.
    f.blows = (this.hero as unknown as { fight: { moves: Record<string, Move> } }).fight.moves as never;
    for (const b of f.foes) { const o = orders.get(b.id) as Order; if (o.settles) { f.heap = null; b.stance = 'dead'; b.hp = 0; } if (o.again) { b.stance = 'idle'; b.hp = b.hpMax; } if (o.sinks) this.size = o.sinks === 1 ? 11 : 9; if (o.dust) this.clouds.push({ id: this.clouds.length, y: 0, left: o.dust.secs, ...o.dust }); foeStep(f, b, o, STEP); }
    for (const b of all) { const p = f.ground.move(b.x, b.z, b.y, b.vx * STEP, b.vz * STEP, b.r); b.x = p.x; b.z = p.z; }
    land(f, STEP); fly(f, STEP); f.now += STEP;
    // Running, rolling and landing ring on iron.
    const h = f.hero, rolls = this.news.slice(this.heard).some((n) => n.t === 'roll' && n.who === h); this.trod = h.running && Math.hypot(h.vx, h.vz) > 1 ? this.trod + STEP : 0;
    if (rolls || this.trod > 0.33) { this.trod = 0; const plate = f.plate?.(h) ?? null; if (plate !== null) f.rung = { x: h.x, y: h.y, z: h.z, plate, now: f.now, loud: rolls ? 2 : 1 }; }
    this.heard = this.news.length;
  }
}
export { angle, bearing };
