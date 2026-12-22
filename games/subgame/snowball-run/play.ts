// One slope on the screen: the rules run in rules.ts, this file shows them and passes on the finger.
import type { Actor, Color, Ctx } from '../../../engine/api/core';
import { stage3d, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { PLANS, build, marks, starsFor } from './levels';
import { DROP, H, LEAN, LIGHT, MOODS, PAL, TILE, W, groundY, makeModels } from './look';
import { Panel } from './panel';
import { BIGGEST, NEED, Roll, SLIM, SMALLEST, type Bell, type Block, type Sign, type Slope } from './rules';
import { TEXT, langOf, type Words } from './text';

const STEP = 1 / 60; // longest step of the rules, seconds
const FAR = 92;

export interface Saved { stars: number[]; best: number[] }
export const loadSaved = (ctx: Ctx): Saved => ctx.save.get<Saved>('slopes', { stars: [], best: [] });

/** Things of one model that are used again and again. */
class Shelf {
  private free: Record<string, Thing[]> = {};
  constructor(private stage: Stage3D) {}
  take(model: string): Thing {
    const t = this.free[model]?.pop() ?? this.stage.add(model);
    t.visible = true; t.rx = t.ry = t.rz = 0; t.scale(1);
    return t;
  }
  put(model: string, t: Thing): void { t.visible = false; (this.free[model] ??= []).push(t); }
}

interface Held { model: string; thing: Thing; z: number; block?: Block; bell?: Bell; lamp?: boolean }
interface Bit { model: string; thing: Thing; x: number; y: number; z: number; vx: number; vy: number; vz: number; life: number; grow: number }

/** Slope, ball and everything beside them. Also used behind the title. */
export class Hill {
  readonly stage: Stage3D;
  private shelf: Shelf;
  private held: Held[] = [];
  private bits: Bit[] = [];
  private ball: Thing;
  private shade: Thing;
  private shadow: Thing;
  private queue: { z: number; make: () => Held[] }[] = [];
  private nextTile = -2;
  private nextTree = -6;
  private nextTrack = 0;
  private turned = 0;
  private camX = 0;
  private size = 0;
  private steam = 0;
  private time = 0;
  private snowman: Thing[] = [];
  private ended = 0;

  constructor(private ctx: Ctx, mood: number, private slope: Slope) {
    this.stage = stage3d(ctx, { ...MOODS[mood], light: LIGHT });
    makeModels(this.stage);
    this.shelf = new Shelf(this.stage);
    this.shadow = this.stage.add('shadow');
    this.ball = this.stage.add('ball');
    this.shade = this.stage.add('ballShade');
    const put = (model: string, x: number, z: number, up = 0, lean = false): Held => { const thing = this.shelf.take(model); thing.x = x; thing.z = z; thing.y = groundY(z) + up; if (lean) thing.rx = LEAN; return { model, thing, z }; };
    for (const p of slope.patches) this.queue.push({ z: p.z0, make: () => [{ ...put(p.warm ? 'warm' : 'powder', p.x, (p.z0 + p.z1) / 2, 0, true), z: p.z1 }] });
    for (const b of slope.blocks) this.queue.push({ z: b.z - b.hl, make: () => {
      const main = { ...put(b.kind, b.x, b.z, 0, b.kind === 'wall'), block: b, z: b.z + b.hl };
      if (b.kind === 'rock') { main.thing.scale(b.hw / 0.9); main.thing.ry = b.x * 80; }
      if (b.kind !== 'wall') return [main];
      return [main, { ...put('lampNo', b.x, b.z - 3.1, 2.95), lamp: true, z: b.z }];
    } });
    for (const b of slope.bells) this.queue.push({ z: b.z, make: () => [{ ...put(b.gold ? 'goldBell' : 'bell', b.x, b.z, 0.75), bell: b }] });
    const end = slope.length;
    if (end < 5000) this.queue.push({ z: end, make: () => [put('arch', 0, end), ...[[-9.5, 21, 0], [9.5, 23, 1], [-12, 31, 1], [12, 33, 0], [-4.6, 37, 0], [5, 39, 1]].map(([x, dz, k]) => { const h = put('house' + k, x, end + dz); h.thing.ry = x * -2.2; return h; }), put('post', -4.4, end + 22), put('post', 4.4, end + 22)] });
    this.queue.sort((a, b) => a.z - b.z);
  }

  /** `r` is what the rules say; the picture follows a little softer. */
  update(dt: number, g: { x: number; z: number; r: number; vx: number; safe: number; on: string; slim: number }, moving: number, hidden = false): void {
    this.time += dt;
    const { random } = this.ctx, z = g.z;
    this.size += (g.r - this.size) * (this.size ? Math.min(1, dt * 14) : 1);
    const r = this.size, y = groundY(z) + r * Math.cos((LEAN * Math.PI) / 180) - 0.04;
    this.turned += ((moving * dt) / r) * 57.3;
    this.ball.x = this.shade.x = g.x; this.ball.y = this.shade.y = y; this.ball.z = this.shade.z = z;
    this.ball.rx = this.turned % 360; this.ball.ry = Math.atan2(g.vx, Math.max(8, moving)) * 57.3;
    const wobble = g.safe > 0 ? 1 + Math.sin(this.time * 14) * 0.03 * g.safe : 1;
    this.ball.scale(r * wobble); this.shade.scale(r * wobble);
    this.ball.visible = this.shade.visible = this.shadow.visible = !hidden;
    this.shadow.x = g.x + r * 0.25; this.shadow.z = z + r * 0.2; this.shadow.y = groundY(this.shadow.z) + 0.06; this.shadow.rx = LEAN; this.shadow.scale(r * 1.1);

    while (this.nextTile * TILE < z + FAR + TILE) {
      const at = this.nextTile++ * TILE, model = 'ground' + (((this.nextTile % 3) + 3) % 3), thing = this.shelf.take(model);
      thing.z = at; thing.y = groundY(at); thing.x = 0; thing.rx = LEAN; thing.scale(1, 1, Math.hypot(1, DROP));
      this.held.push({ model, thing, z: at + TILE / 2 });
    }
    while (this.nextTree < z + FAR) {
      for (const s of [-1, 1]) if (random.chance(0.75) && Math.abs(this.nextTree - this.slope.length - 28) > 17) {
        const thing = this.shelf.take('pine'), at = this.nextTree + random.range(-1.5, 1.5);
        thing.x = s * (9.6 + random.next() * random.next() * 20); thing.z = at; thing.y = groundY(at) + 0.2; thing.ry = random.range(0, 360); thing.scale(random.range(0.8, 1.5));
        this.held.push({ model: 'pine', thing, z: at });
      }
      this.nextTree += 4.5;
    }
    while (this.queue.length && this.queue[0].z < z + FAR) this.held.push(...this.queue.shift()!.make());
    if (z - this.nextTrack > 4) this.nextTrack = z;
    while (moving > 0.5 && !hidden && z > this.nextTrack) {
      const at = this.nextTrack - 0.2, thing = this.shelf.take('track');
      this.nextTrack += 0.75;
      thing.x = g.x - (g.vx / Math.max(8, moving)) * (z - at); thing.z = at; thing.y = groundY(at); thing.rx = LEAN; thing.scale(r * 1.05, 1, 1);
      this.held.push({ model: 'track', thing, z: at });
      if (g.on === 'powder') this.burst('bit', 2, g.x, y - r * 0.7, z, moving * 0.6, 0.6);
    }
    const slim = g.r <= g.slim;
    this.held = this.held.filter((h) => {
      const near = h.z - z;
      if (near < -13 || h.block?.gone || h.bell?.got) { this.shelf.put(h.model, h.thing); return false; }
      // Flags and lamps tell what this ball can do.
      let look = h.model;
      const kind = h.block?.kind;
      if (kind === 'crate' || kind === 'fence' || kind === 'ice') look = g.r >= NEED[kind] ? kind + 'Go' : kind;
      else if (h.lamp) look = slim ? 'lampGo' : 'lampNo';
      if (look !== h.model) { h.model = look; h.thing.model(look); }
      if (h.bell) { h.thing.ry = this.time * 130 + h.z * 30; h.thing.y = groundY(h.z) + 0.75 + Math.sin(this.time * 4 + h.z) * 0.08; }
      return true;
    });
    this.steam -= dt;
    if (this.steam < 0) {
      this.steam = 0.09;
      const p = this.slope.patches.find((q) => q.warm && q.z1 > z + 2 && q.z0 < z + 40);
      if (p) { const at = Math.max(p.z0, z) + random.next() * Math.min(25, p.z1 - Math.max(p.z0, z)); this.puff(p.x + random.range(-2.3, 2.3), at); }
      if (g.on === 'warm' && !hidden) this.puff(g.x + random.range(-r, r), z);
    }
    this.bits = this.bits.filter((b) => {
      b.life -= dt;
      if (!b.grow) { b.vy -= 17 * dt; b.thing.rx += 380 * dt; b.thing.rz += 200 * dt; }
      b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt;
      b.thing.x = b.x; b.thing.y = b.y; b.thing.z = b.z;
      if (b.grow) b.thing.scale(Math.sin(Math.min(1, b.life / b.grow) * Math.PI) * 1.1 + 0.02);
      if (b.life > 0) return true;
      this.shelf.put(b.model, b.thing);
      return false;
    });
    this.camX += (g.x * 0.72 - this.camX) * Math.min(1, dt * 6);
    const up = 6.4 + r * 0.7, back = 10.2 + r * 0.8;
    this.stage.view.fov = 60;
    // The finished snowman moves up on the screen, out of the way of the result.
    const low = Math.min(1, this.ended / 1.6) ** 2 * (6.8 - r * 1.3);
    this.stage.view.look({ x: this.camX, y: groundY(z) + up, z: z - back }, { x: this.camX * 0.92, y: groundY(z + 8) + 0.6 - low, z: z + 8 });
  }

  private puff(x: number, z: number): void {
    const thing = this.shelf.take('puff'), life = 1.1;
    thing.scale(0.02);
    this.bits.push({ model: 'puff', thing, x, y: groundY(z) + 0.3, z, vx: 0, vy: 1.7, vz: 0, life, grow: life });
  }
  burst(model: string, n: number, x: number, y: number, z: number, vz: number, wide = 1): void {
    const { random: q } = this.ctx;
    for (let i = 0; i < n; i++) {
      const b: Bit = { model, thing: this.shelf.take(model), x: x + q.range(-0.6, 0.6) * wide, y, z, vx: q.range(-6, 6) * wide, vy: q.range(2, 8) * Math.max(0.5, wide), vz: vz + q.range(-4, 5) * wide, life: q.range(0.4, 0.9), grow: 0 };
      b.thing.scale(q.range(0.5, 1.4));
      this.bits.push(b);
    }
  }
  break(b: Block, vz: number): void {
    const model = b.kind === 'ice' ? 'shard' : b.kind === 'rock' ? 'bit' : 'chip', n = b.kind === 'crate' || b.kind === 'rock' ? 8 : 20;
    for (let i = 0; i < n; i++) this.burst(model, 1, b.x + (n > 8 ? (i / n - 0.5) * 2 * b.hw : 0), groundY(b.z) + 0.8, b.z, vz * 0.8);
  }

  /** The ball has come to rest and becomes the body: head and arms arrive. Returns true once, when the head lands. */
  dress(dt: number, x: number, z: number, r: number, fits: boolean): boolean {
    if (!this.snowman.length) this.snowman = [this.stage.add('head'), this.stage.add('twig'), this.stage.add('twig')];
    const before = this.ended;
    this.ended += dt;
    const t = Math.min(1, this.ended / 0.5), top = groundY(z) + r * 1.85, [head, ...arms] = this.snowman;
    const hop = this.ended > 0.5 ? Math.abs(Math.sin((this.ended - 0.5) * 7)) * 0.5 * Math.max(0, 1 - (this.ended - 0.5) * 1.2) : 0;
    head.x = x; head.z = z; head.y = top + (1 - t * t) * 6 + hop;
    head.rz = fits ? Math.sin(this.time * 3) * 4 : 13;
    arms.forEach((a, i) => { const d = i ? 1 : -1; a.x = x + d * r * 0.82; a.z = z; a.y = groundY(z) + r * 1.25; a.rz = -d * (fits ? 48 + Math.sin(this.time * 9) * 16 : 105); a.visible = this.ended > 0.45; });
    return before < 0.5 && this.ended >= 0.5;
  }
}

// ───────── the display ─────────

const BAR = { x: 0, y: H / 2 - 128, w: 420, h: 20 };
const along = (r: number): number => BAR.x - BAR.w / 2 + ((r - SMALLEST) / (BIGGEST - SMALLEST)) * BAR.w;

/** Points, the size of the ball between small and big, and what the snowman asks for. */
class Hud {
  private all: Actor[] = [];
  private score: Actor;
  private dot: Actor;
  private stars: Actor[][] = [];
  private shown = '';
  private note: Actor;
  private plate: Actor;
  private left = 0;
  private lit = 0;
  constructor(private ctx: Ctx, private level: number, body: [number, number]) {
    const rect = (x: number, y: number, width: number, height: number, color: Color, layer = 40, radius = 8): Actor => { const a = ctx.world.spawn({ x, y, shape: { kind: 'rect', width, height, color, radius }, layer }); this.all.push(a); return a; };
    const disc = (x: number, y: number, radius: number, color: Color, layer = 43): Actor => { const a = ctx.world.spawn({ x, y, shape: { kind: 'circle', radius, color }, layer }); this.all.push(a); return a; };
    rect(-52, H / 2 - 52, 392, 72, PAL.bar, 40, 20);
    this.score = ctx.world.spawn({ x: -160, y: H / 2 - 52, text: { text: '0', size: 40, color: PAL.paper }, layer: 44 });
    this.all.push(this.score);
    marks(level).forEach((m, i) => {
      const x = 0 + i * 100, y = H / 2 - 40;
      for (const angle of [0, 45]) rect(x, y, 20, 20, '#5a6a92', 41, 3).angle = angle;
      this.stars.push([0, 45].map((angle) => { const a = rect(x, y, 20, 20, PAL.gold, 42, 3); a.angle = angle; a.visible = false; return a; }));
      const t = ctx.world.spawn({ x, y: H / 2 - 70, text: { text: String(m), size: 18, color: PAL.dim }, layer: 44 });
      this.all.push(t);
    });
    // The gauge: up to here a gate lets the ball through, from there on fences and ice break.
    rect(0, BAR.y - 4, 480, 62, PAL.bar, 40, 20);
    const zone = (a: number, b: number, color: Color): void => { rect((along(a) + along(b)) / 2, BAR.y, along(b) - along(a) - 3, BAR.h, color, 41, 5); };
    zone(SMALLEST, SLIM, PAL.small); zone(SLIM, NEED.fence, '#8b98bb'); zone(NEED.fence, NEED.ice, PAL.wood); zone(NEED.ice, BIGGEST, PAL.ice);
    // Small pictures under the zones: gate, fence, ice.
    const g = along((SMALLEST + SLIM) / 2), f = along((NEED.fence + NEED.ice) / 2), c = along((NEED.ice + BIGGEST) / 2), y = BAR.y - 22;
    for (const d of [-9, 9]) rect(g + d, y, 7, 14, PAL.dim, 42, 2);
    for (const d of [-10, 0, 10]) rect(f + d, y, 4, 14, PAL.wood, 42, 1);
    rect(f, y, 28, 4, PAL.wood, 42, 1); rect(c - 6, y, 10, 14, PAL.ice, 42, 2); rect(c + 6, y, 10, 14, '#a8dcfd', 42, 2);
    // What the snowman asks for: a gold bracket with a small head on it.
    const from = along(body[0]), to = along(body[1]), mid = (from + to) / 2;
    rect(mid, BAR.y + 15, to - from, 5, PAL.gold, 43, 2); for (const x of [from + 2, to - 2]) rect(x, BAR.y + 9, 5, 14, PAL.gold, 43, 2);
    disc(mid, BAR.y + 24, 11, '#ffffff', 45); rect(mid, BAR.y + 35, 16, 7, '#2c3048', 46, 1); disc(mid - 4, BAR.y + 26, 2, '#2c3048', 47); disc(mid + 4, BAR.y + 26, 2, '#2c3048', 47); disc(mid, BAR.y + 22, 2.5, '#ff8a3c', 47);
    this.dot = disc(0, BAR.y, 13, '#ffffff', 45);
    this.plate = rect(0, H / 2 - 212, 500, 54, PAL.bar, 40, 18);
    this.note = ctx.world.spawn({ x: 0, y: H / 2 - 212, text: { text: ' ', size: 25, color: PAL.gold }, layer: 44 });
    this.say('', 0);
  }
  say(text: string, seconds = 2.3): void {
    this.left = seconds;
    this.plate.visible = this.note.visible = seconds > 0;
    if (seconds > 0) this.note.setText(text);
  }
  /** True when a star has just been reached. */
  update(dt: number, g: Roll): boolean {
    this.dot.x = along(g.r);
    if (this.left > 0 && (this.left -= dt) <= 0) this.say('', 0);
    const text = String(g.points);
    if (text === this.shown) return false;
    this.shown = text;
    this.score.setText(text);
    const n = marks(this.level).filter((m) => g.points >= m).length;
    if (n <= this.lit) return false;
    this.lit = n;
    this.stars.forEach((pair, i) => { if (i < n) for (const a of pair) a.visible = true; });
    return true;
  }
  show(on: boolean): void { for (const a of this.all) a.visible = on; if (!on) this.say('', 0); }
}

// ───────── one try ─────────

export class Play {
  private roll: Roll;
  private hill: Hill;
  private hud: Hud;
  private words: Words;
  private want = 0;
  private from: number | null = null;
  private keyed = false;
  private menu: Panel | null = null;
  private pauseKey: Panel;
  private after = 0;
  private revived = false;
  private shownResult = false;
  private chain = 0;
  private chainAt = -9;
  private time = 0;

  constructor(private ctx: Ctx, private level: number) {
    this.words = TEXT[langOf(ctx)];
    const slope = build(level);
    this.roll = new Roll(slope);
    this.hill = new Hill(ctx, Math.floor(level / 3), slope);
    this.hud = new Hud(ctx, level, slope.body);
    this.pauseKey = new Panel(ctx, 38, 0);
    this.pauseKey.button(W / 2 - 46, H / 2 - 52, 76, 72, PAL.bar, () => this.pause());
    for (const d of [-9, 9]) this.pauseKey.plate(W / 2 - 46 + d, H / 2 - 52, 8, 28, PAL.paper, 3, 5);
    ctx.audio.music('slope', { volume: 0.45 });
    ctx.platform.event('level_start', { level: level + 1 });
    const size = slope.body[1] < 1 ? 0 : slope.body[1] < 1.6 ? 1 : 2, w = this.words;
    const tips = level === 0 ? w.hints : level === 1 ? w.hints2 : level === 2 ? w.hints3 : [];
    [w.want[size], ...tips].forEach((t, i) => ctx.time.after(0.2 + i * 2.6, () => { if (this.roll.state === 'roll') this.hud.say(t, 2.5); }));
  }

  update(dt: number): void {
    const { input } = this.ctx, p = input.pointer, g = this.roll;
    this.pauseKey.update(dt);
    if (this.menu) {
      this.menu.update(dt);
      if (p.pressed) this.menu.press(p.x, p.y); else this.menu.keys();
      if (!this.shownResult) return;
    } else if (input.pressed('pause') || (p.pressed && this.pauseKey.press(p.x, p.y))) { if (!this.menu) this.pause(); return; }
    this.time += dt;
    if (g.state === 'roll' && !this.menu) this.steer();

    const z = g.z;
    // As many steps as the frame needs, all alike and none left over: a rest carried to the next frame shows as a jerk.
    const time = Math.min(dt, 0.12), steps = Math.max(1, Math.ceil(time / STEP - 0.1));
    for (let k = 0; k < steps; k++) for (const s of g.step(time / steps, this.want)) this.show(s);
    let moving = (g.z - z) / Math.max(dt, 0.001);
    if (g.state === 'done') moving = this.arrive(dt);
    this.hill.update(dt, { x: g.x, z: g.z, r: g.r, vx: g.vx, safe: g.safe, on: g.on, slim: SLIM }, moving, g.state === 'burst');
    if (this.hud.update(dt, g)) this.ctx.audio.play('star', { volume: 0.7 });
    if (g.state === 'burst' && !this.menu && (this.after += dt) > 1.1) this.burst();
  }

  /** A drag moves the place the ball rolls to; the finger may be anywhere. */
  private steer(): void {
    const { input } = this.ctx, p = input.pointer, g = this.roll, edge = g.slope.half - g.r;
    const dir = (input.down('right') ? 1 : 0) - (input.down('left') ? 1 : 0);
    if (dir) { this.want = g.x + dir * 4; this.keyed = true; this.from = null; }
    else if (this.keyed) { this.keyed = false; this.want = g.x + g.vx * 0.16; }
    if (p.pressed) this.from = p.x;
    if (!p.down) this.from = null;
    if (this.from !== null) { this.want += ((p.x - this.from) / W) * g.slope.half * 2 * 1.35; this.from = p.x; }
    this.want = Math.max(-edge, Math.min(edge, this.want));
  }

  private show(s: Sign): void {
    const { audio } = this.ctx, g = this.roll;
    if (s.what === 'bell') {
      this.chain = this.time - this.chainAt < 0.8 ? Math.min(5, this.chain + 1) : 0;
      this.chainAt = this.time;
      audio.play(s.bell.gold ? 'gold' : 'bell' + (this.chain + 1), { volume: 0.6 });
      this.float(s.points, s.bell.x, s.bell.z, s.bell.gold);
    } else if (s.what === 'break') {
      audio.play(s.block.kind === 'ice' ? 'ice' : 'wood', { volume: s.block.kind === 'crate' ? 0.6 : 0.9 });
      this.hill.break(s.block, g.speed);
      this.hill.stage.view.shake(s.block.kind === 'crate' ? 0.03 : 0.09, 0.2);
      this.float(s.points, g.x, s.block.z, s.points >= 50);
    } else if (s.what === 'dent' || s.what === 'burst') {
      audio.play(s.what === 'dent' ? 'dent' : 'burst', { volume: 0.9 });
      this.hill.stage.view.shake(0.1, 0.25);
      this.hill.burst('bit', s.what === 'dent' ? 14 : 34, g.x, groundY(g.z) + g.r, g.z, 6);
      if (s.block.kind !== 'wall') this.hill.break(s.block, 5);
      this.after = 0;
    } else audio.play('arrive', { volume: 0.8 });
  }

  private float(points: number, x: number, z: number, big: boolean): void {
    const at = this.hill.stage.toScreen(x, groundY(z) + 1.6, Math.max(z, this.roll.z - 2));
    if (!at) return;
    const a = this.ctx.world.spawn({ x: at.x, y: at.y + 20, text: { text: '+' + points, size: big ? 40 : 26, color: big ? PAL.gold : PAL.paper }, layer: 35 });
    void a.tween({ y: a.y + 90, alpha: 0 }, big ? 1 : 0.7).then(() => a.kill());
  }

  /** Past the finish: roll out to the middle, then become a snowman. Returns the speed. */
  private arrive(dt: number): number {
    const g = this.roll, goal = g.slope.length + 19, gap = goal - g.z;
    if (gap > 0.05) {
      const v = Math.min(g.slope.speed, 1.2 + gap * 2.4);
      g.z = Math.min(goal, g.z + v * dt);
      g.x += (0 - g.x) * Math.min(1, dt * 3);
      return v;
    }
    if (this.hill.dress(dt, g.x, g.z, g.r, g.fits)) {
      this.ctx.audio.play(g.fits ? 'win' : 'odd', { volume: 0.9 });
      this.hill.burst(g.fits ? 'chip' : 'bit', 18, g.x, groundY(g.z) + g.r * 2, g.z, 0);
      this.hud.say(g.fits ? this.words.fits : g.r < g.slope.body[0] ? this.words.tooSmall : this.words.tooBig, 9);
    }
    this.after += dt;
    if (this.after > 2.2 && !this.shownResult) { this.shownResult = true; void this.result(true); }
    return 0;
  }

  pause(): void {
    if (this.menu || this.roll.state !== 'roll') return;
    const w = this.words, m = (this.menu = new Panel(this.ctx));
    this.tap();
    m.plate(0, 0, W * 3, H * 2, '#1d2b4fb0', 0);
    m.text(0, 170, w.pause, 48);
    m.button(0, 60, 320, 74, PAL.main, () => { this.tap(); m.close(); this.menu = null; this.from = null; }, w.resume, 30);
    m.button(0, -34, 320, 68, PAL.side, () => { this.tap(); this.ctx.goto('play', this.level); }, w.retry);
    m.button(0, -122, 320, 68, PAL.side, () => { this.tap(); this.ctx.goto('map'); }, w.home);
  }
  private tap(): void { this.ctx.audio.play('tap', { volume: 0.7 }); }

  private burst(): void {
    const { ctx, words: w } = this;
    if (this.revived || !ctx.platform.ads.rewardReady) { this.shownResult = true; void this.result(false); return; }
    this.revived = true;
    const m = (this.menu = new Panel(ctx));
    m.plate(0, 0, W * 3, H * 2, '#1d2b4fb0', 0);
    m.text(0, 120, w.reviveTitle, 42);
    m.button(0, 10, 360, 74, PAL.main, async () => {
      m.open = false;
      const seen = await ctx.platform.ads.reward();
      m.close(); this.menu = null; this.after = 0;
      if (seen) { this.roll.revive(); this.want = this.roll.x; } else { this.shownResult = true; void this.result(false); }
    }, w.revive);
    m.button(0, -84, 360, 68, PAL.side, () => { this.tap(); m.close(); this.menu = null; this.shownResult = true; void this.result(false); }, w.giveUp);
  }

  private async result(done: boolean): Promise<void> {
    const { ctx, words: w, level } = this, g = this.roll, saved = loadSaved(ctx), before = saved.best[level] ?? 0, stars = done ? starsFor(level, g.points) : 0;
    if (done) {
      saved.best[level] = Math.max(before, g.points);
      saved.stars[level] = Math.max(saved.stars[level] ?? 0, stars);
      ctx.save.set('slopes', saved);
      ctx.platform.rank.submit(saved.best.reduce((a, b) => a + (b ?? 0), 0));
    } else ctx.audio.play('lose', { volume: 0.8 });
    ctx.platform.event(done ? 'level_complete' : 'level_fail', { level: level + 1, score: g.points });
    this.hud.show(false);
    for (const a of this.pauseKey.all) a.visible = false;
    this.pauseKey.open = false;
    await ctx.platform.ads.break();
    const m = (this.menu = new Panel(ctx, 50, 0.35)), last = level + 1 >= PLANS.length, y = -165;
    m.plate(0, y - 47, 470, 516, PAL.bar, 30);
    const title = !done ? w.burst : last && stars ? w.end : g.fits ? w.fits : g.r < g.slope.body[0] ? w.tooSmall : w.tooBig;
    m.text(0, y + 165, title, 31, done ? PAL.gold : PAL.dim);
    if (done) for (let i = 0; i < 3; i++) m.star(-90 + i * 90, y + 98, i === 1 ? 32 : 26, i < stars);
    m.text(0, y + (done ? 25 : 80), String(g.points), 62);
    m.text(0, y + (done ? -23 : 32), done && g.points > before ? w.newBest : `${w.best} ${before}`, 21, done && g.points > before ? PAL.gold : PAL.dim);
    m.text(0, y - 56, `${w.bells} ${g.bells}    ${w.broken} ${g.broken}`, 22, PAL.paper);
    const next = done && !last;
    if (next) m.button(0, y - 118, 340, 70, PAL.main, () => { this.tap(); ctx.goto('play', level + 1); }, w.next, 30);
    m.button(0, next ? y - 196 : y - 130, 340, next ? 64 : 74, next ? PAL.side : PAL.main, () => { this.tap(); ctx.goto('play', level); }, w.retry, next ? 26 : 30);
    m.button(0, next ? y - 270 : y - 220, 340, 66, PAL.side, () => { this.tap(); ctx.goto('map'); }, w.home);
  }
}
