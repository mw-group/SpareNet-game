// An empty yard to try the fight in, with walls where one wants them: for the checks and for the grey room. Not part of the game.

import type { Body, Cord, Dust, Field, Ground, HeroBody, News, Order, Spot, Wish } from '../types';
import { STEP } from '../types';
import { dusty } from '../iron';
import { Walk } from '../walk';
import { blowsOf, fallen, foeBody, foeStep, heroBody, heroFalls, heroStep, isHero, land, lumps, pools, post, rope } from './index';
import type { Build, Sort } from './types';

export interface Box { x: number; z: number; w: number; d: number }
export const still = (): Wish => ({ x: 0, z: 0, run: false, light: false, heavy: false, heavyHold: false, guardPress: false, guard: false, roll: false, drink: false, use: false, target: null });

export class Yard implements Field {
  now = 0; hero: HeroBody; foes: Body[] = []; ground: Ground; weight = 0; news: News[] = []; walk: Walk;
  private seed: number; private ids = 1; private sorts: Record<string, Sort>;
  constructor(build: Build, sorts: Record<string, Sort>, boxes: Box[] = [], seed = 7, half = 14) {
    this.seed = seed; this.sorts = sorts;
    const inside = (b: Box, x: number, z: number, r: number): boolean => Math.abs(x - b.x) < b.w / 2 + r && Math.abs(z - b.z) < b.d / 2 + r;
    const blocked = (x: number, z: number, _y: number, r: number): boolean => Math.abs(x) > half - r || Math.abs(z) > half - r || boxes.some((b) => inside(b, x, z, r));
    this.ground = {
      floorAt: () => 0, blocked, open: () => { /* no doors */ }, mist: () => { /* no rooms */ },
      move: (x, z, y, dx, dz, r) => ({ x: blocked(x + dx, z, y, r) ? x : x + dx, z: blocked(blocked(x + dx, z, y, r) ? x : x + dx, z + dz, y, r) ? z : z + dz }),
      ray: (a, b) => { for (let i = 1; i <= 24; i++) { const k = i / 24; if (blocked(a.x + (b.x - a.x) * k, a.z + (b.z - a.z) * k, 0, 0)) return k - 1 / 24; } return 1; },
    };
    this.hero = heroBody(build); this.walk = new Walk(this);
  }
  rnd(): number { this.seed = (this.seed * 48271) % 2147483647; return this.seed / 2147483647; }
  tell(n: News): void { this.news.push(n); if (n.t === 'landed') fallen(this, n.who, n.deep); }
  take(): News[] { const n = this.news; this.news = []; return n; }
  call(sort: string, at: Spot, face: number): Body { const b = foeBody(sort, this.sorts[sort]); b.id = this.ids++; b.x = at.x; b.y = at.y; b.z = at.z; b.face = face; this.foes.push(b); return b; }
  get pools(): ReturnType<typeof pools> { return pools(this.hero); }
  get lumps(): ReturnType<typeof lumps> { return lumps(this.hero); }
  get rope(): ReturnType<typeof rope> { return rope(this.hero); }
  rings: Spot[] = []; cords: Cord[] = []; dusts: Dust[] = [];
  /** Which sheet of iron is where; without it there is none. */
  sheet: ((x: number, z: number) => number | null) | null = null;
  plate(at: Spot): number | null { return this.sheet?.(at.x, at.z) ?? null; }
  get blows(): ReturnType<typeof blowsOf> { return blowsOf(this.hero); }
  get post(): ReturnType<typeof post> { return post(this.hero); }
  place(): null { return null; }

  step(wish: Wish, orders: Map<number, Order>, dt = STEP): void {
    this.now += dt; const h = this.hero;
    if (h.way === 'ground') { h.vx = h.vz = 0; heroStep(this, wish, dt); } else if (h.way === 'fall') heroFalls(this, wish);
    if (this.dusts.length) this.dusts = dusty(this.dusts, dt); for (const f of this.foes) { const o = orders.get(f.id)?.dust; if (o) this.dusts = dusty(this.dusts, 0, [{ y: f.y, ...o }]); }
    for (const f of this.foes) { f.vx = f.vz = 0; foeStep(this, f, orders.get(f.id) ?? { vx: 0, vz: 0, face: f.face, turn: 0 }, dt); }
    for (const b of [h, ...this.foes]) if (b.stop <= 0) this.walk.step(b, dt);
    land(this, dt);
  }
}
export { isHero };
