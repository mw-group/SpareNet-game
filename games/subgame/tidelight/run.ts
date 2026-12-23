// One run: the sea, the road, the rules. The 2D parts around it (score, menus) are in main.ts.
import type { Ctx } from '../../../engine/api/core';
import { stage3d, type Mood, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import type { Effect, Emitter, Fx, Tune } from '../../../engine/api/fx';
import { Course, GRAVITY, JUMP, type Gift, type Obstacle } from './course';
import { CLEAR, DROWN, HIT, LAMP, LAND, POP, PUSH, SLIDE, SPRAY, STEP, TAKE, WIND, gift, splash } from './effects';
import { GIFT } from './look';
import { LANE, MODELS, TILE, makeModels } from './models';
import { Runner, type Pose } from './runner';

/** Times of day. Each lighthouse brings the next one. */
export const MOODS: Mood[] = [
  { sky: { top: '#3f6fc4', horizon: '#ffc79a', bottom: '#e79a8c' }, fog: { color: '#f5b69a', near: 52, far: 108 }, tint: '#fff1e2' },
  { sky: { top: '#2b2a6b', horizon: '#f0789a', bottom: '#8a4a8c' }, fog: { color: '#c9668f', near: 48, far: 106 }, tint: '#f3c6d6' },
  { sky: { top: '#0b1236', horizon: '#3f5fae', bottom: '#1f2f6e' }, fog: { color: '#2c4488', near: 40, far: 100 }, tint: '#98a6e6' },
  { sky: { top: '#5a78c8', horizon: '#ffe0b8', bottom: '#b9a4c4' }, fog: { color: '#e8c9c0', near: 50, far: 108 }, tint: '#f1e2ea' },
  { sky: { top: '#3b9be8', horizon: '#d6f4ff', bottom: '#9fdcec' }, fog: { color: '#c4ecf6', near: 55, far: 112 }, tint: '#ffffff' },
];
const LIGHT = { dir: [0.45, -1, 0.75] as [number, number, number], sun: 0.62, ambient: 0.56 };
const FLY_Y = 4.4;
/** Size of the lighthouse: its lamp has to be in the picture when it is lit. */
const HOUSE = 0.72;
/** How far behind the runner the viewer stands. */
const CAMERA = 7.4;
const START_SPEED = 11.5;
const TOP_SPEED = 25;

export type Count = 'light' | 'meters' | 'jump' | 'slide' | 'lamp' | 'gift' | 'boat' | 'dark';
export interface Tally extends Record<Count, number> { score: number }

/** What the run tells the scene around it. */
export interface Listener {
  sound(name: string, volume?: number, rate?: number): void;
  say(what: 'lamp' | 'near' | 'hit' | Gift): void;
  over(): void;
}

interface Placed extends Obstacle { thing: Thing | null; gone: number; vx: number; vy: number; ridden: boolean; /** Seconds since the runner landed on it, slid under it or came near. */ met: number }
interface Shown { x: number; y: number; z: number; thing: Thing; pulled: boolean }

/** Things of one model that are used again and again. */
class Shelf {
  private free: Record<string, Thing[]> = {};
  constructor(private stage: Stage3D) {}
  take(model: string): Thing {
    const t = this.free[model]?.pop() ?? this.stage.add(model);
    if (model === 'crab') t.play('walk');
    t.visible = true; t.rx = t.ry = t.rz = 0; t.scale(1);
    return t;
  }
  put(model: string, t: Thing): void { t.visible = false; (this.free[model] ??= []).push(t); }
}

/** Sea, sky, road and scenery. Also used behind the title. */
export class Shore {
  readonly stage: Stage3D;
  readonly shelf: Shelf;
  private sea: Thing;
  private tiles: { thing: Thing; at: number; foam: Thing[]; extras: [string, Thing][] }[] = [];
  private scenery: { thing: Thing; model: string; x: number; z: number; bob: number }[] = [];
  private glints: { thing: Thing; x: number; z: number; t: number }[] = [];
  private nextTile = -1;
  private nextScene = 12;
  private time = 0;
  readonly holes = new Set<number>();
  mood = 0;

  constructor(private ctx: Ctx, mood = 0) {
    this.mood = mood;
    this.stage = stage3d(ctx, { ...MOODS[mood], light: LIGHT });
    makeModels(this.stage);
    this.shelf = new Shelf(this.stage);
    // One of each is made ready now, so that nothing has to be built while the kid is running.
    for (const m of Object.keys(MODELS)) if (!['kid', 'tide', 'lighthouse'].includes(m)) this.shelf.put(m, this.shelf.take(m));
    this.sea = this.stage.add('sea', { y: -1.15 });
    for (let i = 0; i < 11; i++) this.glints.push({ thing: this.stage.add(i % 3 ? 'glint' : 'gleam', { y: -1 }), x: 0, z: -99, t: 0 });
  }

  nextMood(seconds: number): void { this.mood = (this.mood + 1) % MOODS.length; this.stage.mood(MOODS[this.mood], seconds); }

  /** Keep everything around distance `z` in place. */
  update(dt: number, z: number): void {
    const r = this.ctx.random;
    this.time += dt;
    this.sea.z = z;
    this.sea.y = -1.15 + Math.sin(this.time * 0.9) * 0.06;
    while (this.nextTile * TILE < z + 112) {
      const at = this.nextTile++, hole = this.holes.has(at);
      const model = hole ? 'roadHole' : 'road' + (((at % 3) + 3) % 3);
      const t = { thing: this.shelf.take(model), at, foam: [] as Thing[], extras: [[model, null as unknown as Thing]] as [string, Thing][] };
      t.extras[0][1] = t.thing;
      t.thing.z = at * TILE;
      // One strip of foam runs along four tiles.
      if (at % 4 === 0) for (const d of [-1, 1]) { const f = this.shelf.take('foam'); f.x = d * (LANE * 1.5 + 0.7); f.z = (at + 1.5) * TILE; f.y = -1; t.foam.push(f); t.extras.push(['foam', f]); }
      if (at % 3 === 0) for (const d of [-1, 1]) {
        const p = this.shelf.take('post'); p.x = d * (LANE * 1.5 + 0.35); p.z = at * TILE; t.extras.push(['post', p]);
      }
      this.tiles.push(t);
    }
    while (this.tiles.length && this.tiles[0].at * TILE < z - 14) for (const [m, thing] of this.tiles.shift()!.extras) this.shelf.put(m, thing);
    for (const t of this.tiles) t.foam.forEach((f, i) => { f.scale(1 + 0.45 * Math.sin(this.time * 1.7 + t.at * 1.3 + i * 2), 1, 1); });

    while (this.nextScene < z + 118) {
      const model = r.pick(['stack', 'stack', 'isle', 'isle', 'hut', 'sail', 'sail', 'buoy', 'buoy', 'coral', 'coral']);
      const near = model === 'buoy' || model === 'coral', thing = this.shelf.take(model);
      const side = r.chance(0.5) ? 1 : -1, x = side * (near ? r.range(6, 11) : r.range(12, 34));
      thing.x = x; thing.z = this.nextScene; thing.y = -1.1; thing.ry = model === 'sail' ? r.range(-40, 40) : model === 'hut' ? -side * 35 : r.range(0, 360);
      if (!near && model !== 'sail') thing.scale(r.range(0.8, 1.5));
      this.scenery.push({ thing, model, x, z: this.nextScene, bob: model === 'sail' || model === 'buoy' ? r.range(0.5, 6) : 0 });
      this.nextScene += r.range(3.5, 8);
    }
    while (this.scenery.length && this.scenery[0].z < z - 16) { const q = this.scenery.shift()!; this.shelf.put(q.model, q.thing); }
    for (const q of this.scenery) if (q.bob) { q.thing.y = -1.1 + Math.sin(this.time * 1.4 + q.bob) * 0.13; q.thing.rz = Math.sin(this.time * 1.1 + q.bob) * 5; }
    for (const g of this.glints) {
      g.t -= dt;
      if (g.z < z - 6 || g.t < 0) { g.t = r.range(0.8, 2.6); g.x = r.range(10, 27) * (r.chance(0.5) ? 1 : -1); g.z = z + r.range(2, 70); g.thing.x = g.x; g.thing.z = g.z; }
      g.thing.scale(Math.sin(Math.min(1, g.t) * Math.PI) * 1.2 + 0.02, 1, 1);
    }
  }
}

export class Run {
  readonly shore: Shore;
  readonly tally: Tally = { score: 0, light: 0, meters: 0, jump: 0, slide: 0, lamp: 0, gift: 0, boat: 0, dark: 0 };
  /** 0 to 1: how near the tide is. At 1 it has caught the runner. */
  tide = 0;
  lamp = 0;
  /** Seconds left of each gift; the bubble counts pieces instead. */
  gifts: Record<Gift, number> = { shell: 0, bubble: 0, kite: 0 };
  readonly giftTime: Record<Gift, number> = { shell: 9, bubble: 1, kite: 5.5 };
  /** Points per metre, light and lighthouse are multiplied by this. */
  factor = 1;
  over = false;
  z = 0;

  private stage: Stage3D;
  private kid: Runner;
  private course: Course;
  private things: Placed[] = [];
  private lights: Shown[] = [];
  private presents: { kind: Gift; thing: Thing; halo: Thing; x: number; z: number }[] = [];
  private spray: Emitter;
  private wind: Emitter;
  private grit: Emitter;
  private wave: Thing;
  private beam: Thing;
  private bulb: Thing;
  private house: Thing;
  private houseZ = -1;
  private houseLit = 0;
  private houseSide = 1;
  private lane = 0;
  private x = 0;
  private y = 0;
  private vy = 0;
  private lean = 0;
  private ground: number | null = 0;
  private sliding = 0;
  private wantJump = 0;
  private wantSlide = 0;
  /** Seconds left of a fist in the air. */
  private joy = 0;
  private hurt = 0;
  private slow = 0;
  private time = 0;
  private chain = 0;
  private chainAt = 0;
  private warned = false;
  private ending = 0;
  private camX = 0;
  private camY = 0;
  private fov = 60;
  private waveBack = 0;
  private darkFrom = 0;

  constructor(private ctx: Ctx, private on: Listener, private fire: Fx) {
    this.shore = new Shore(ctx);
    this.stage = this.shore.stage;
    this.kid = new Runner(this.stage);
    this.course = new Course(ctx.random, 30);
    this.wave = this.stage.add('tide', { y: -1.4, z: -30 });
    this.house = this.stage.add('lighthouse', { visible: false });
    this.bulb = this.stage.add('lamp', { visible: false });
    this.beam = this.stage.add('beam', { visible: false });
    this.spray = fire.emitter(SPRAY, { x: 0, y: -500, rate: 0 });
    this.wind = fire.emitter(WIND, { x: 0, y: 420, rate: 16 });
    this.grit = fire.emitter(SLIDE, { rate: 34 });
    this.wind.on = this.grit.on = this.spray.on = false;
    this.view(1);
  }

  /** Play an effect where a point of the stage is seen. */
  private show(effect: Effect, x: number, y: number, z: number, tune?: Tune): void {
    const p = this.stage.toScreen(x, y, z);
    if (p) this.fire.burst(effect, p.x, p.y, tune);
  }

  /** Seconds of run needed for full difficulty. */
  private get level(): number { return Math.min(1, this.time / 150); }
  /** Quick to grow in the first two minutes, then a little more for as long as the run lasts. */
  get speed(): number { return (START_SPEED + (TOP_SPEED - START_SPEED) * (1 - Math.exp(-this.time / 75)) + this.time / 90) * (this.slow > 0 ? 0.6 : 1); }
  /** Lights needed to fill the lamp: a little more for every lighthouse. */
  get need(): number { return 45 + this.tally.lamp * 12; }
  private get flying(): boolean { return this.gifts.kite > 0; }

  steer(d: -1 | 1): void {
    if (this.over) return;
    const to = Math.max(-1, Math.min(1, this.lane + d));
    if (to === this.lane) return;
    this.lane = to; this.on.sound('step', 1);
    if (this.flying || this.y > (this.ground ?? 0) + 0.1) return;
    this.kid.sidestep();
    this.show(PUSH(d > 0 ? 160 : 20), this.x - d * 0.2, this.y + 0.05, this.z);
  }
  jump(): void { if (!this.over) { this.wantJump = 0.16; this.wantSlide = 0; } }
  slide(): void { if (!this.over) { this.wantSlide = 0.3; this.wantJump = 0; } }

  update(dt: number): void {
    this.time += this.over ? 0 : dt;
    if (this.over) this.end(dt); else this.go(dt);
    this.layOut();
    this.moveThings(dt);
    this.shore.update(dt, this.z);
    this.view(dt);
    this.weather();
  }

  // ───── the runner ─────

  private go(dt: number): void {
    const v = this.speed, before = this.z;
    this.z += v * dt;
    this.joy -= dt;
    this.hurt -= dt; this.slow -= dt; this.wantJump -= dt; this.wantSlide -= dt; this.sliding -= dt;
    const gap = this.lane * LANE - this.x, move = Math.min(Math.abs(gap), dt * (13 + v * 0.35)) * Math.sign(gap);
    this.x += move;
    this.lean += ((Math.abs(gap) > 0.05 ? Math.sign(gap) : 0) - this.lean) * Math.min(1, dt * 14);

    if (this.flying) {
      this.gifts.kite -= dt;
      this.y += (FLY_Y - this.y) * Math.min(1, dt * 5);
      this.vy = 0; this.sliding = 0;
      if (!this.flying) { this.sweep(this.z + 1, this.z + v * 1.5); this.hurt = Math.max(this.hurt, 0.7); }
    } else {
      this.ground = this.floor();
      const on = this.ground !== null && this.y <= this.ground + 0.02 && this.vy <= 0;
      if (on) {
        this.y = this.ground!; this.vy = 0;
        if (this.wantJump > 0) { this.vy = JUMP; this.wantJump = 0; this.sliding = 0; this.tally.jump++; this.on.sound('jump', 0.7); this.show(PUSH(270), this.x, this.y + 0.1, this.z); }
        else if (this.wantSlide > 0) { this.sliding = 0.62; this.wantSlide = 0; this.tally.slide++; this.on.sound('slide', 0.6); }
      } else {
        // Asking to duck in the air brings the runner down at once.
        if (this.wantSlide > 0 && this.vy > -14) this.vy = -14;
        this.vy -= GRAVITY * dt;
      }
      this.y += this.vy * dt;
      const floor = this.floor();
      if (floor !== null && this.y < floor && this.vy <= 0) { if (this.vy < -6) this.dust(this.vy); this.y = floor; this.vy = 0; }
      // Under the edge of the road there is only water.
      if (this.y < -0.7) { this.show(splash(2), this.x, -0.6, this.z + 0.2); this.strike(null); this.sweep(this.z, this.z + v * 0.8); this.y = 0.1; this.vy = JUMP; }
    }

    this.contacts();
    if (this.over) return;
    this.gifts.shell = Math.max(0, this.gifts.shell - dt);
    this.take(dt);

    const meters = this.z - before;
    this.tally.meters += meters;
    this.tally.score += meters * this.factor;
    this.tally.dark = Math.max(this.tally.dark, this.z - this.darkFrom);
    this.tide = Math.max(0, this.tide - (dt * 0.028) / (1 + this.time / 240));
    if (this.tide < 0.35) this.warned = false;
    if (this.houseZ > 0 && !this.houseLit && this.z > this.houseZ - 46) this.lightUp();
  }

  /** Height of what the runner stands on or would land on; null over a hole. */
  private floor(): number | null {
    let top: number | null = 0;
    for (const o of this.things) {
      if (o.gone || Math.abs(o.z - this.z) > o.hl) continue;
      if (o.kind === 'hole') top = null;
      else if (o.deck && Math.abs(o.x - this.x) < o.hw + 0.25 && this.y > o.deck - 0.4) return o.deck + (o.thing?.y ?? 0);
    }
    return top;
  }

  private contacts(): void {
    const low = this.y, high = this.y + (this.sliding > 0 ? 0.75 : 1.45);
    for (const o of this.things) {
      if (o.gone || o.kind === 'hole' || Math.abs(o.z - this.z) > o.hl + 0.25 || Math.abs(o.x - this.x) > o.hw + 0.24) continue;
      if (o.deck && low > o.deck - 0.4) { if (!o.ridden && this.y < o.deck + 0.05) { o.ridden = true; o.met = 0; this.tally.boat++; for (const d of [-1, 1]) this.show(splash(0.55), o.x + d * 1.15, 0.15, this.z + 0.8); } continue; }
      if (high < o.y0 || low > o.y1) { if (o.met < 0) { o.met = 0; this.show(CLEAR, this.x, high < o.y0 ? 1.2 : 0.5, this.z + 0.3); } continue; }
      if (this.hurt > 0 || this.flying) {
        if (o.deck === undefined) this.knock(o);
        // A boat stays solid even just after a hit: the child scrambles up onto it.
        else if (!this.flying && this.vy < JUMP * 0.6) { this.vy = JUMP; this.sliding = 0; }
        continue;
      }
      this.knock(o);
      this.strike(o);
      if (this.over) return;
    }
  }

  private knock(o: Placed): void { o.gone = 0.01; o.vx = (o.x >= this.x ? 1 : -1) * 5; o.vy = 7; }

  /** The runner was hit: slower for a moment, and the tide gains. A bubble takes it instead. */
  private strike(o: Obstacle | null): void {
    this.hurt = 1.4;
    if (this.gifts.bubble > 0) { this.gifts.bubble = 0; this.on.sound('pop', 0.9); this.show(POP, this.x, this.y + 0.8, this.z); return; }
    this.slow = 0.9; this.joy = 0;
    this.tide += 0.36;
    this.chain = 0;
    this.on.sound(o ? 'hit' : 'splash', 0.9);
    this.on.say('hit');
    if (o) this.show(HIT, this.x, this.y + 0.8, this.z + 0.4);
    if (this.tide >= 1) { this.tide = 1; this.over = true; this.ending = 0; this.on.sound('wave', 1); }
    else if (!this.warned && this.tide > 0.5) { this.warned = true; this.on.say('near'); }
  }

  private end(dt: number): void {
    const before = this.ending;
    this.ending += dt;
    this.z += dt * 3 * Math.max(0, 1 - this.ending);
    const floor = this.floor() ?? 0;
    this.vy -= GRAVITY * dt; this.y = Math.max(floor, this.y + this.vy * dt);
    if (before < 0.9 && this.ending >= 0.9) this.show(DROWN, this.x, this.y + 0.4, this.z);
    if (before < 1.9 && this.ending >= 1.9) this.on.over();
  }

  /** Go on after being caught: the sea draws back and the road ahead is free. */
  revive(): void {
    this.over = false; this.tide = 0; this.hurt = 2.5; this.vy = 0; this.y = 0; this.slow = 0;
    this.sweep(this.z - 8, this.z + 32);
  }

  // ───── lights, gifts, lighthouse ─────

  private take(dt: number): void {
    const chest = this.y + 0.75, pull = this.gifts.shell > 0;
    for (let i = this.lights.length - 1; i >= 0; i--) {
      const l = this.lights[i], dz = l.z - this.z;
      if (dz < -4) { this.drop(i); continue; }
      if (dz > 14) continue;
      if (pull && dz < 11) l.pulled = true;
      if (l.pulled) {
        const k = Math.min(1, dt * 9);
        l.x += (this.x - l.x) * k; l.y += (chest - l.y) * k; l.z += (this.z + 0.6 - l.z) * k + this.speed * dt * 0.6;
      }
      if (Math.abs(l.z - this.z) < 0.75 && Math.abs(l.x - this.x) < 0.95 && Math.abs(l.y - chest) < 1.05) { this.got(); this.show(TAKE, l.x, l.y, l.z, { scale: 1 + this.chain * 0.04 }); this.drop(i); }
    }
    for (let i = this.presents.length - 1; i >= 0; i--) {
      const p = this.presents[i], dz = p.z - this.z;
      const hit = Math.abs(dz) < 0.9 && Math.abs(p.x - this.x) < 1.1 && this.y < 1.9;
      if (hit) {
        this.gifts[p.kind] = this.giftTime[p.kind];
        this.tally.gift++; this.joy = 0.75;
        this.on.sound('gift', 0.9); this.on.say(p.kind); this.show(gift(GIFT[p.kind]), p.x, 1.05, p.z);
        if (p.kind === 'kite') this.airLights();
      }
      if (hit || dz < -4) { this.shelf.put(p.kind, p.thing); this.shelf.put('halo', p.halo); this.presents.splice(i, 1); }
    }
  }

  private got(): void {
    const now = this.time;
    this.chain = now - this.chainAt < 0.7 ? Math.min(this.chain + 1, 11) : 0;
    this.chainAt = now;
    this.on.sound('light', 0.55, 1 + this.chain * 0.06);
    this.tally.light++;
    this.tally.score += 5 * this.factor;
    this.darkFrom = this.z;
    if (this.houseZ < 0) {
      this.lamp = Math.min(1, this.lamp + 1 / this.need);
      if (this.lamp >= 0.999) this.raise();
    }
  }

  /** The lamp is full: the next lighthouse comes into view. */
  private raise(): void {
    this.lamp = 1;
    this.houseZ = this.z + 108; this.houseLit = 0;
    this.houseSide = this.ctx.random.chance(0.5) ? 1 : -1;
    const x = this.houseSide * 10.5;
    this.house.visible = this.bulb.visible = true;
    this.house.x = this.bulb.x = this.beam.x = x;
    this.house.z = this.bulb.z = this.beam.z = this.houseZ;
    this.house.y = -1; this.house.scale(HOUSE); this.beam.scale(HOUSE);
    this.bulb.y = this.beam.y = 13.4 * HOUSE - 1;
    this.bulb.scale(0.01);
    this.on.sound('ready', 0.8);
  }

  private lightUp(): void {
    this.houseLit = 0.01;
    this.beam.visible = true;
    this.tally.lamp++; this.joy = 1.8;
    this.tally.score += 300 * this.factor;
    this.tide = Math.max(0, this.tide - 0.7);
    this.lamp = 0;
    this.show(LAMP, this.bulb.x, this.bulb.y, this.houseZ);
    this.shore.nextMood(3.5);
    this.on.sound('lamp', 1);
    this.on.say('lamp');
  }

  private airLights(): void {
    const v = this.speed, from = this.z + v * 0.9, to = this.z + v * (this.giftTime.kite - 0.4);
    let lane = this.lane, n = 0;
    for (let z = from; z < to; z += 2.1) {
      if (++n % 9 === 0) lane = Math.max(-1, Math.min(1, lane + (this.ctx.random.chance(0.5) ? 1 : -1)));
      this.addLight(lane * LANE, FLY_Y + 0.75, z);
    }
  }

  // ───── things on the road ─────

  private get shelf(): Shelf { return this.shore.shelf; }

  private layOut(): void {
    while (this.course.front < this.z + 100) {
      const row = this.course.next(this.speed, this.level);
      for (const o of row.obstacles) {
        if (o.kind === 'hole') this.shore.holes.add(Math.round(o.z / TILE));
        const thing = o.model ? this.shelf.take(o.model) : null;
        if (thing) { thing.x = o.x; thing.y = 0; thing.z = o.z; }
        this.things.push({ ...o, thing, gone: 0, vx: 0, vy: 0, ridden: false, met: -1 });
      }
      for (const l of row.lights) if (l.z > this.z + 12) this.addLight(l.x, l.y, l.z);
      if (row.gift) {
        const thing = this.shelf.take(row.gift.kind), halo = this.shelf.take('halo');
        thing.x = halo.x = row.gift.x; thing.z = halo.z = row.gift.z; thing.y = halo.y = 1.05;
        this.presents.push({ ...row.gift, thing, halo });
      }
    }
  }

  private addLight(x: number, y: number, z: number): void {
    this.lights.push({ x, y, z, thing: this.shelf.take('light'), pulled: false });
  }
  private drop(i: number): void { const l = this.lights[i]; this.shelf.put('light', l.thing); this.lights.splice(i, 1); }

  /** Make a stretch of road safe: things fly off it, holes no longer count. */
  private sweep(from: number, to: number): void {
    for (const o of this.things) {
      if (o.gone || o.z + o.hl < from || o.z - o.hl > to) continue;
      if (o.kind === 'hole') o.gone = 0.01;
      // The boat the runner stands on stays.
      else if (!(o.deck && this.y > 0.8 && Math.abs(o.z - this.z) < o.hl)) this.knock(o);
    }
    this.course.clear(to);
  }

  private moveThings(dt: number): void {
    const t = this.time;
    this.things = this.things.filter((o) => {
      if (o.met >= 0) o.met += dt;
      if (o.gone) {
        o.gone += dt;
        if (o.thing) { o.x += o.vx * dt; o.vy -= 20 * dt; o.thing.x = o.x; o.thing.y += o.vy * dt; o.thing.z += this.speed * 0.5 * dt; o.thing.rx += 300 * dt; o.thing.rz += o.vx * 40 * dt; }
      } else if (o.move && o.thing) {
        // Back and forth between its own lane and the middle one.
        const k = (Math.sin(t * 2.4 + o.z) + 1) / 2;
        o.x = -o.move * LANE * k; o.thing.x = o.x; o.thing.y = Math.sin(t * 6) ** 2 * 0.07; o.thing.rz = Math.sin(t * 6) * 4;
        // It lifts its claws when the child comes near.
        o.thing.play(o.z - this.z < 15 ? 'snap' : 'walk', { fade: 0.25 });
      } else if (o.deck && o.thing) {
        // A boat rocks a little, and dips when somebody lands on it.
        const dip = o.met >= 0 ? Math.exp(-o.met * 3) * Math.sin(o.met * 8) : 0;
        o.thing.y = -0.16 * dip + 0.03 * Math.sin(t * 1.7 + o.z); o.thing.rz = 1.4 * Math.sin(t * 1.3 + o.z); o.thing.rx = 3 * dip;
      } else if (o.kind === 'net' && o.thing) o.thing.rx = 2 * Math.sin(t * 1.6 + o.z) + (o.met >= 0 ? -16 * Math.exp(-o.met * 2.5) * Math.sin(o.met * 7) : 0);
      if (o.z + o.hl > this.z - 9 && o.gone < 1.2) return true;
      if (o.thing) this.shelf.put(o.model, o.thing);
      return false;
    });
    for (const l of this.lights) {
      l.thing.x = l.x; l.thing.z = l.z; l.thing.y = l.y + Math.sin(t * 4 + l.z) * 0.06; l.thing.ry = t * 150 + l.z * 20;
    }
    for (const p of this.presents) { p.thing.y = 1.05 + Math.sin(t * 3) * 0.14; p.thing.ry = p.kind === 'bubble' ? 0 : Math.sin(t * 2.4) * 40; p.halo.scale(1.25 + Math.sin(t * 6) * 0.12); }

    if (this.houseZ > 0) {
      if (this.houseLit) { this.houseLit += dt; const k = Math.min(1, this.houseLit * 2.5); this.bulb.scale(HOUSE * k * (1 + Math.sin(t * 9) * 0.05)); this.beam.ry = this.houseLit * 70 * -this.houseSide + 40; }
      if (this.z > this.houseZ + 16) { this.houseZ = -1; this.house.visible = this.bulb.visible = this.beam.visible = false; }
    }
  }

  private dust(speed: number): void { this.kid.landed(); this.show(LAND, this.x, this.ground ?? 0, this.z, { scale: speed < -12 ? 1.5 : 1 }); }

  // ───── the picture ─────

  /** Water, wind and sand that last as long as what causes them. */
  private weather(): void {
    const near = this.over ? 0 : (this.tide - 0.45) / 0.55, feet = this.stage.toScreen(this.x, this.y, this.z);
    this.spray.on = near > 0;
    this.spray.rate = 3 + near * 9;
    this.wind.on = this.flying && !this.over;
    this.grit.on = this.sliding > 0 && !this.over && !!feet;
    if (feet) { this.grit.x = feet.x; this.grit.y = feet.y; }
  }

  private view(dt: number): void {
    const pose: Pose = this.over ? 'caught' : this.flying ? 'fly' : this.y > (this.ground ?? -9) + 0.08 ? 'jump' : this.sliding > 0 ? 'slide' : this.slow > 0.2 ? 'stumble' : this.joy > 0 ? 'cheer' : 'run';
    this.kid.pose(dt, {
      x: this.x, y: this.y, z: this.z, pose, speed: this.speed, lean: this.lean, lamp: this.lamp, ground: this.flying ? 0 : this.ground,
      bubble: this.gifts.bubble > 0, blink: false,
    });
    if (this.kid.stepped && this.ground !== null) { this.show(STEP, this.x, this.y + 0.05, this.z - 0.1); if (!this.over) this.on.sound('step', 0.75); }
    const k = Math.min(1, dt * 7);
    this.camX += (this.x * 0.72 - this.camX) * k;
    this.camY += (this.y * 0.55 - this.camY) * Math.min(1, dt * 5);
    // Eased, because the speed jumps when something slows the runner down.
    this.fov += (60 + (this.speed - START_SPEED) * 0.5 - this.fov) * Math.min(1, dt * 1.5);
    this.stage.view.fov = this.fov;
    this.stage.view.look({ x: this.camX, y: 4.9 + this.camY, z: this.z - CAMERA }, { x: this.camX * 0.9, y: 1.1 + this.camY * 0.9, z: this.z + 6.5 });
    // The tide shows behind the runner's heels once it has gained half of the way.
    const behind = this.over ? 4 - Math.min(1, this.ending / 0.9) * 5.5 : CAMERA + 3.5 - this.tide * 7.4;
    this.waveBack += (behind - this.waveBack) * (dt >= 1 ? 1 : Math.min(1, dt * 3));
    this.wave.z = this.z - this.waveBack;
    this.wave.y = -1.5 + this.tide * 0.75 + Math.sin(this.time * 2.2) * 0.12 + (this.over ? this.ending * 0.9 : 0);
  }
}
