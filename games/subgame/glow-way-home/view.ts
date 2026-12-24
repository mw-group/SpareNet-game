// The cave on screen, the girl put together from parts, and what is saved.
// In the light everything is drawn; in the dark only the powder, the girl, half a step around her, a few glints.
import type { Actor, Ctx } from '../../../engine/api/core';
import { LANE, STEP } from './art';
import { look, type Stage } from './kit';
import { CAVES, hash, type Lump, type Run } from './rules';

export interface Saved {
  best: number[]; clean: boolean[]; saved: boolean[]; coins: number; own: string[]; marks: number[][]; at: number; seen: string[];
  ended: boolean; bright: boolean; tint: number; shards: number; wellBest: number; wellOre: number;
  /** A trip down the well that has not come up yet, kept between two floors. */
  trip: Trip | null;
}
export interface Trip { day: number; floor: number; ore: number; powder: number; hits: number }
const NEW: Saved = { best: [], clean: [], saved: [], coins: 0, own: [], marks: [], at: 0, seen: [], ended: false, bright: false, tint: 0, shards: 0, wellBest: 0, wellOre: 0, trip: null };
export const load = (ctx: Ctx): Saved => ({ ...JSON.parse(JSON.stringify(NEW)) as Saved, ...ctx.save.get<Partial<Saved>>('village', {}) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('village', s);
export const isDone = (s: Saved, i: number): boolean => (s.best[i] ?? -1) >= CAVES[i].need;
export const isOpen = (s: Saved, i: number): boolean => i === 0 || isDone(s, i - 1);
export const lamps = (s: Saved): number => CAVES.filter((_, i) => isDone(s, i)).length;
export const laneX = (l: number): number => (l - 1) * LANE;
const soft = (t: number): number => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };

/** The girl. `way`: how far she has run, for her feet; back = seen from behind. */
export class Girl {
  private body: Actor; private boots: Actor[]; private arms: Actor[]; private lamp: Actor; private bag: Actor; private basket: Actor; private face = ''; private bagName = ''; private lampOn = true;
  constructor(readonly s: Stage, layer: number) {
    this.boots = [s.pic('boot', 0, 0, layer - 0.4), s.pic('boot', 0, 0, layer - 0.4)];
    this.arms = [s.pic('sleeve', 0, 0, layer - 0.1), s.pic('sleeve', 0, 0, layer - 0.1)];
    this.body = s.pic('back', 0, 0, layer); this.bag = s.pic('bag-3', 0, 0, layer + 0.1); this.lamp = s.pic('lantern', 0, 0, layer + 0.2); this.basket = s.pic('basket', 0, 0, layer + 0.3);
  }
  all(): Actor[] { return [...this.boots, ...this.arms, this.body, this.bag, this.lamp, this.basket]; }
  show(on: boolean): void { for (const a of this.all()) a.visible = on; }
  pose(x: number, y: number, z: number, way: number, o: { front: boolean; mood?: '' | '-oops' | '-glad'; lamp: boolean; fill: number; lean?: number; still?: boolean; basket?: boolean; pour?: boolean }): void {
    const face = o.front ? 'front' + (o.mood ?? '') : 'back';
    if (face !== this.face) { this.face = face; this.body.setImage(look(this.s.ctx, face)); }
    if (o.lamp !== this.lampOn) { this.lampOn = o.lamp; this.lamp.setImage(look(this.s.ctx, o.lamp ? 'lantern' : 'lantern-off')); }
    const bn = 'bag-' + Math.max(0, Math.min(3, Math.ceil(o.fill * 3))); if (bn !== this.bagName) { this.bagName = bn; this.bag.setImage(look(this.s.ctx, bn)); }
    const f = way * Math.PI * 2, s1 = o.still ? 0 : Math.sin(f), bob = o.still ? 0 : Math.abs(Math.cos(f)) * 5, lean = (o.lean ?? 0) * -9, sit = o.mood === '-oops' ? 14 : 0;
    const put = (a: Actor, dx: number, dy: number, g = 0): void => { const r = lean / 57.3; a.x = x + (dx * Math.cos(r) - dy * Math.sin(r)) * z; a.y = y + (dx * Math.sin(r) + dy * Math.cos(r)) * z; a.angle = lean + g; a.scaleX = a.scaleY = z; };
    put(this.body, 0, 12 + bob - sit);
    this.boots.forEach((a, i) => put(a, (i ? 14 : -14) * (sit ? 1.8 : 1), -40 + (i ? s1 : -s1) * 9 + sit * 0.4));
    const carry = !!o.basket, dir = o.front ? -1 : 1;
    this.arms.forEach((a, i) => { const w = i ? 1 : -1; if (carry) put(a, w * 25, -8 + bob - sit, w * -34); else if (!i === o.front) put(a, w * 33, o.lamp ? 4 + bob : -2 + bob, w * 50); else put(a, w * 31, (o.pour ? 2 : -6) + bob + (i ? -s1 : s1) * (o.pour ? 1 : 8), o.pour ? w * 40 : 0); });
    this.bag.visible = !o.front; put(this.bag, -3, -8 + bob, 0);
    this.lamp.visible = !carry; put(this.lamp, dir * 47, -10 + bob);
    this.basket.visible = carry; put(this.basket, 0, -14 + bob - sit);
    this.body.scaleY = z * (sit ? 0.94 : 1);
  }
}

interface Spot { base: number; acts: { a: Actor; dy: number; when: 'in' | 'back' | 'both'; glint?: boolean }[] }
export class Cave {
  readonly girl: Girl; RY = -330; dark = 0; tintName = 'grain-0'; bright = false; showRun = true;
  private floors: Actor[]; private dashes: { a: Actor; i: number }[] = []; private shade: Actor; private ring: Actor; private warm: Actor;
  private spots: Spot[] = []; private cut: Spot | null = null; private lumps = new Map<Lump, Actor>(); private grains = new Map<number, Actor>(); private cloths: Actor[] = []; private gusts: { a: Actor; p: number; t: number }[] = [];
  private end: Actor; private gate: Actor; private eyes: Actor[] = []; private scope;
  constructor(readonly s: Stage, readonly run: Run) {
    this.scope = s.scope; const cv = run.cave;
    this.floors = [0, 1, 2].map(() => s.pic('floor', 0, 0, -20));
    for (let i = 0; i < 4 * 21; i++) this.dashes.push({ a: s.pic('dash', 0, 0, -10), i });
    this.warm = s.pic('warm', 0, 0, -8); this.ring = s.pic('ring', 0, 0, -8); this.shade = s.pic('shade', 0, 0, 25);
    cv.places.forEach((p, i) => {
      const acts: Spot['acts'] = [], add = (name: string, x: number, dy: number, layer: number, when: 'in' | 'back' | 'both' = 'both', o: { angle?: number; glint?: boolean; flip?: boolean; w?: number } = {}): Actor => { const a = s.pic(name, x, 0, layer, { angle: o.angle, w: o.w }); if (o.flip) a.scaleX = -1; a.visible = false; acts.push({ a, dy, when, glint: o.glint }); return a; };
      const thing = (k: number, when: 'in' | 'back' | 'both' = 'both'): void => { add(['pit', 'beam', 'pillar'][Math.floor(hash(i * 3 + k, cv.n + 5) * 3)], laneX(k), 0, 2, when); };
      if (p.trap === 'bridge') {
        const to = p.back.indexOf(true); add('chasm', 0, 0, 0); add('glint', laneX(p.lane), -8, 1, 'back', { glint: true }); add('bridge', laneX(p.lane), 0, 2, 'in'); add('bridge-broken', laneX(p.lane), 0, 2, 'back'); add('plank', laneX(to), 0, 2, 'back');
        const mid = (laneX(p.lane) + laneX(to)) / 2; add('arrow', to > p.lane ? mid : laneX(1), -118, 3, 'in', { flip: to < p.lane });
      } else if (p.trap === 'loose') { for (let k = 0; k < 3; k++) { add(k === p.short ? 'crack-short' : 'crack-long', laneX(k), 26, 14, 'in'); if (k !== p.short) add('rubble', laneX(k), 0, 2, 'back'); } }
      else { for (let k = 0; k < 3; k++) if (!p.into[k]) thing(k); if (p.trap === 'wind') { this.cloths.push(add('cloth', -272, 66, 4, 'in')); const g = s.pic('gust', 0, 0, 12); g.visible = false; this.gusts.push({ a: g, p: i + 1, t: hash(i, 4) }); } }
      this.spots.push({ base: i + 1, acts });
    });
    if (cv.eyes >= 0) { this.eyes = [s.pic('eye', -300, 0, 3), s.pic('eye', 300, 0, 3)]; const acts: Spot['acts'] = []; run.backAt(-1).forEach((ok, k) => { if (!ok) acts.push({ a: s.pic(['beam', 'pillar', 'pit'][k], laneX(k), 0, 2), dy: 0, when: 'back' }); }); acts.forEach((q) => { q.a.visible = false; }); this.cut = { base: cv.eyes - 1, acts }; }
    for (const l of cv.lumps) this.lumps.set(l, s.pic('ore', laneX(l.lane), 0, 5, { w: 66 + l.worth * 7 }));
    this.end = s.pic(cv.n === 15 ? 'heart' : 'ore-big', 0, 0, 4, { w: cv.n === 15 ? 260 : 220 }); this.gate = s.pic('mouth', 0, 0, 1);
    this.girl = new Girl(s, 20);
  }
  /** Where a point of the way is on the screen. */
  Y(p: number): number { return this.RY + (p - this.run.pos) * STEP; }
  get X(): number { return laneX(this.run.x); }
  /** The powder that lies on the way: x of lit steps, blown over where the wind blows. */
  private glow(): void {
    const { run } = this, seen = new Set<number>();
    const cutLow = run.short ? run.cave.eyes - 1.5 : 99, cutHigh = run.short ? run.cave.eyes + 1.5 : -1;
    run.lit.forEach((on, i) => {
      const p = i + 1; if (!on || Math.abs(p - run.pos) > 4 || (p > cutLow && p < cutHigh)) return;
      const wind = run.cave.places[i].trap === 'wind' && run.phase !== 'in';
      for (let q = p * 16 - 8; q <= p * 16 + 8; q++) {
        if (run.trail[q] === undefined || seen.has(q)) continue; seen.add(q);
        let a = this.grains.get(q); if (!a) { a = this.s.pic(this.tintName, 0, 0, 6); a.angle = (hash(q, 5) - 0.5) * 60; this.grains.set(q, a); }
        const k = Math.abs(q - p * 16) / 8, shift = wind ? Math.min(1, (1 - k) * 2.4) : 0, t = run.trail, x = Math.min(2.45, ((t[q - 2] ?? t[q]) + (t[q - 1] ?? t[q]) + t[q] + (t[q + 1] ?? t[q]) + (t[q + 2] ?? t[q])) / 5 + shift);
        a.x = laneX(x) + (hash(q, 8) - 0.5) * 16; a.y = this.Y(q / 16); a.visible = Math.abs(a.y) < 700;
        a.alpha = (0.5 + 0.5 * this.dark) * (1 - k * k * 0.45) * (0.88 + 0.12 * Math.sin(this.s.now * 1.7 + q * 0.7));
      }
    });
    for (const [q, a] of this.grains) if (!seen.has(q)) a.visible = false;
  }
  draw(dt: number): void {
    const { run, s } = this, was = s.scope; s.scope = this.scope;
    const k = run.phase === 'in' ? 0 : run.phase === 'turn' ? soft(run.turn / 1.5) : 1; this.dark = k; this.RY = -330 + 620 * soft(run.phase === 'in' ? 0 : run.phase === 'turn' ? run.turn / 1.5 : 1);
    const light = 1 - k, y0 = this.Y(0), out = soft((1.6 - run.pos) / 1.6) * k;
    this.floors.forEach((a, i) => { a.y = ((((y0 + i * 660) % 1980) + 1980 + 990) % 1980) - 990; a.alpha = 0.13 + 0.87 * light + 0.35 * out; });
    for (const d of this.dashes) { const c = d.i % 4, r = Math.floor(d.i / 4); d.a.x = [-1.5, -0.5, 0.5, 1.5][c] * LANE; d.a.y = ((((y0 + r * 66) % 1386) + 1386 + 693) % 1386) - 693; d.a.alpha = (c === 0 || c === 3 ? 0.5 : 0.36) * (this.bright ? 1.9 : 1) * (0.55 + 0.45 * k); }
    const gx = this.X, near = (y: number): number => soft((0.62 - Math.abs(y - this.RY) / STEP) / 0.22), echo = run.echoT > 0 ? Math.min(1, run.echoT * 2) : 0;
    const paint = (sp: Spot, gone: boolean): void => {
      const y = this.Y(sp.base), on = !gone && Math.abs(y) < 780, passed = k > 0 || run.pos > sp.base + 0.16, echoed = echo && Math.abs(sp.base - run.backPos(run.next)) < 0.1 ? echo : 0;
      for (const q of sp.acts) {
        const here = on && (q.when === 'both' || (q.when === 'in') !== passed); q.a.visible = here; if (!here) continue;
        q.a.y = y + q.dy; q.a.alpha = Math.max(light, near(y + q.dy) * 0.92, echoed * 0.9, q.glint ? 0.75 : 0);
      }
    };
    const eye = run.cave.eyes;
    this.spots.forEach((sp, i) => paint(sp, run.short && i <= eye && i >= eye - 2)); if (this.cut) paint(this.cut, !run.short);
    this.eyes.forEach((a, i) => { const p = eye + 1.62; a.y = this.Y(run.short ? p - 2 : p); a.visible = Math.abs(a.y) < 720; a.alpha = Math.max(light * 0.8, run.forked ? 0.3 : 0.95); a.scaleX = a.scaleY = 1 + (i ? 1 : -1) * 0.04 * Math.sin(s.now * 2) * k; });
    for (const [l, a] of this.lumps) { a.y = this.Y(l.at) + Math.sin(s.now * 3 + l.at) * 3; a.visible = !run.picked.has(l) && Math.abs(a.y) < 720 && !(run.short && l.at > eye - 1.5 && l.at < eye + 1.5); a.alpha = Math.max(light, near(a.y) * 0.5); }
    for (const c of this.cloths) c.angle = Math.sin(s.now * 5 + c.y / 90) * 5;
    for (const g of this.gusts) { g.t = (g.t + dt * 0.55) % 1; g.a.x = -330 + g.t * 700; g.a.y = this.Y(g.p) + 20 + Math.sin(g.t * 9) * 14; g.a.visible = Math.abs(g.a.y) < 700; g.a.alpha = Math.sin(g.t * Math.PI) * (0.9 * light + 0.35 * near(g.a.y) * k); }
    this.end.y = this.Y(run.deep + 0.3); this.end.visible = this.end.y < 900 && run.phase === 'in'; const beat = 1 + 0.03 * Math.sin(s.now * 2.4); this.end.scaleX = this.end.scaleY = beat;
    this.gate.y = this.Y(-0.62); this.gate.visible = this.gate.y > -1100 && this.gate.y < 800; const z = k ? 0.5 + 0.6 * out : 1; this.gate.scaleX = this.gate.scaleY = z; this.gate.alpha = k ? soft((3 - run.pos) / 2.2) : 0.55; if (k) this.gate.y = Math.max(this.gate.y, -655 + 210 * z);
    this.glow();
    this.warm.x = gx; this.warm.y = this.RY + 20; this.warm.alpha = light; this.ring.x = gx; this.ring.y = this.RY; this.ring.alpha = k * (0.85 + 0.05 * Math.sin(s.now * 2)); if (echo) { this.ring.scaleX = this.ring.scaleY = 1 + (1.6 - run.echoT) * 1.1; } else this.ring.scaleX = this.ring.scaleY = 1;
    this.shade.x = gx * 0.4; this.shade.y = this.RY + 170; this.shade.scaleX = this.shade.scaleY = 1.62 - 0.9 * k; this.shade.alpha = run.phase === 'turn' ? 1 - soft((k - 0.75) * 4) : light;
    const oops = run.sit > 0, d = run.lane - run.x;
    if (this.showRun) this.girl.pose(gx, this.RY + 26, 1.2, run.pos * 2.5 + (run.phase === 'turn' ? 0 : 0.0), { front: k > 0.5 || oops, mood: oops ? '-oops' : run.phase === 'home' ? '-glad' : '', lamp: k < 0.6, fill: run.powder / Math.max(1, run.cave.powder + run.gear.powder), lean: oops ? 0 : Math.max(-1, Math.min(1, d)), still: run.phase === 'turn' || run.phase === 'home' || oops || run.phase === 'carried', basket: k > 0.5 && !oops, pour: run.hold });
    s.scope = was;
  }
}
