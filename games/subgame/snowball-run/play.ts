// One slope on the screen: the rules run in rules.ts, this file shows them and passes on the finger.
import type { Actor, Color, Ctx } from '../../../engine/api/core';
import type { Effect, Fx, Tune } from '../../../engine/api/fx';
import { stage3d, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { CHEER, CURVE, ICE, PLOUGH, SHED, SIZE, SLEDGE, STAR, STEAM, WOOD, powder, ring } from './effects';
import { build, starsFor, type Plan } from './levels';
import { DROP, H, LEAN, MOODS, PAL, TILE, W, groundY, makeModels, WOOD_LONG, WOODS, type Tree } from './look';
import { Panel, dress } from './panel';
import { BIGGEST, NEED, Roll, SLIM, SMALLEST, type Bell, type Block, type Sign, type Slope } from './rules';
import { TEXT, langOf, type Words } from './text';
import { hear } from './sounds';

const STEP = 1 / 60; // longest step of the rules, seconds
const FAR = 92;

/** Points for the second and the third star. */
const marksOf = (ctx: Ctx, level: number): number[] => ctx.content.info<{ marks: number[] }>('slopes', level)?.marks ?? [];
/** The stars of a slope, by the best result the platform has. */
export const starsOf = (ctx: Ctx, level: number): number => (ctx.content.won('slopes', level) ? starsFor(marksOf(ctx, level), ctx.content.best('slopes', level)) : 0);
let opening = false;
/** Fetches a slope, counted from 0, and begins it. */
export async function openSlope(ctx: Ctx, level: number): Promise<void> {
  if (opening) return;
  opening = true;
  try { ctx.goto('play', { level, plan: await ctx.content.get<Plan>('slopes', level) } satisfies Chosen); } finally { opening = false; }
}
export interface Chosen { level: number; plan: Plan }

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

interface Held { model: string; thing: Thing; z: number; block?: Block; bell?: Bell; lamp?: boolean; /** A tree: seconds left of swaying. */ sway?: number; wood?: Tree[]; side?: number }
interface Puff { thing: Thing; y: number; life: number; long: number }

/** Slope, ball and everything beside them. Also used behind the title. */
export class Hill {
  readonly stage: Stage3D;
  private shelf: Shelf;
  private held: Held[] = [];
  private puffs: Puff[] = [];
  private ball: Thing;
  private shade: Thing;
  private shadow: Thing;
  private queue: { z: number; make: () => Held[] }[] = [];
  private nextTile = -2;
  private nextTree = -6;
  private nextTrack = 0;
  private trackEnd: { x: number; z: number } | null = null;
  private turned = 0;
  private camX = 0;
  private size = 0;
  private steam = 0;
  private time = 0;
  private snowman: Thing[] = [];
  private ended = 0;
  /** The snowman's head on his sledge. He goes where the ball has gone, so the way is always free for him. */
  private rider: Thing;
  /** On the title he rides next to the ball. */
  beside = false;
  private path: { x: number; z: number }[] = [];
  private riderAt = { x: 0, z: -4, tilt: 0 };
  private feels: { clip: 'cheer' | 'shock'; left: number } | null = null;
  private curve = 0;
  private pulse = 0;
  private can = -1;

  constructor(private ctx: Ctx, mood: number, private slope: Slope, private fire: Fx) {
    this.stage = stage3d(ctx, { ...MOODS[mood], light: { dir: [0.5, -1, 0.55], sun: 0.42, ambient: 0.68 } });
    makeModels(this.stage);
    this.shelf = new Shelf(this.stage);
    this.shadow = this.stage.add('shadow');
    this.ball = this.stage.add('ball');
    this.shade = this.stage.add('ballShade');
    this.rider = this.stage.add('rider');
    this.rider.play('ride');
    const put = (model: string, x: number, z: number, up = 0, lean = false): Held => { const thing = this.shelf.take(model); thing.x = x; thing.z = z; thing.y = groundY(z) + up; if (lean) thing.rx = LEAN; return { model, thing, z }; };
    for (const p of slope.patches) this.queue.push({ z: p.z0, make: () => [{ ...put(p.warm ? 'warm' : 'powder', p.x, (p.z0 + p.z1) / 2, 0, true), z: p.z1 }] });
    for (const b of slope.blocks) this.queue.push({ z: b.z - b.hl, make: () => {
      const main = { ...put(b.kind === 'rock' || b.kind === 'wall' ? b.kind : '+' + b.kind, b.x, b.z, 0, b.kind === 'wall'), block: b, z: b.z + b.hl };
      if (b.kind === 'rock') { main.thing.scale(b.hw / 0.9); main.thing.ry = b.x * 80; }
      if (b.kind !== 'wall') return [main];
      return [main, { ...put('+lampNo', b.x, b.z - 3.1, 2.95), lamp: true, z: b.z }];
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
    this.pulse = Math.max(0, this.pulse - dt);
    const full = r * wobble * (1 + 0.09 * Math.sin((this.pulse / 0.35) * Math.PI));
    this.ball.scale(full); this.shade.scale(full);
    this.follow(dt, g, moving);
    if (!hidden && moving > 0.5) this.snow(dt, g, y, r);
    this.ball.visible = this.shade.visible = this.shadow.visible = !hidden;
    this.shadow.x = g.x + r * 0.25; this.shadow.z = z + r * 0.2; this.shadow.y = groundY(this.shadow.z) + 0.06; this.shadow.rx = LEAN; this.shadow.scale(r * 1.1);

    while (this.nextTile * TILE < z + FAR + TILE) {
      const at = this.nextTile++ * TILE, model = 'ground' + (((this.nextTile % 3) + 3) % 3), thing = this.shelf.take(model);
      thing.z = at; thing.y = groundY(at); thing.x = 0; thing.rx = LEAN; thing.scale(1, 1, Math.hypot(1, DROP));
      this.held.push({ model, thing, z: at + TILE / 2 });
    }
    while (this.nextTree < z + FAR) {
      for (const s of [-1, 1]) {
        const w = random.int(0, WOODS.length - 1), at = this.nextTree, model = `wood${w}${s}`, wood: Held = { model, thing: this.shelf.take(model), z: at + WOOD_LONG - 4.5, wood: WOODS[w], side: s };
        wood.thing.x = 0; wood.thing.z = at; wood.thing.y = groundY(at);
        this.held.push(wood);
        // The end of the slope is kept free for the village.
        if (Math.abs(at + WOOD_LONG / 2 - this.slope.length - 28) < 17 + WOOD_LONG / 2) this.fell(wood);
      }
      this.nextTree += WOOD_LONG;
    }
    while (this.queue.length && this.queue[0].z < z + FAR) this.held.push(...this.queue.shift()!.make());
    if (z - this.nextTrack > 4) this.nextTrack = z;
    while (moving > 0.5 && !hidden && z > this.nextTrack) {
      // From the end of the last piece to where the ball has been now, so that the two lines never break.
      const end = this.nextTrack + 0.19, x = g.x - (g.vx / Math.max(8, moving)) * (z - end), last = this.trackEnd && end - this.trackEnd.z < 2.5 ? this.trackEnd : { x, z: end - 1.5 };
      const at = (end + last.z) / 2, thing = this.shelf.take('track');
      this.trackEnd = { x, z: end };
      this.nextTrack += 1.5;
      thing.x = (x + last.x) / 2; thing.z = at; thing.y = groundY(at); thing.rx = LEAN; thing.ry = Math.atan2(x - last.x, end - last.z) * 57.3; thing.scale(r * 1.05, 1, (Math.hypot(x - last.x, end - last.z) + 0.04) / 1.5);
      this.held.push({ model: 'track', thing, z: at });
      if (g.on === 'powder') this.show(PLOUGH, g.x, y - r * 0.7, z, { scale: 0.7 + r * 0.4 });
    }
    const slim = g.r <= g.slim;
    this.held = this.held.filter((h) => {
      const near = h.z - z;
      if (near < -13 || h.block?.gone || h.bell?.got) { this.shelf.put(h.model, h.thing); return false; }
      // Flags and lamps tell what this ball can do.
      let look = h.model;
      const kind = h.block?.kind;
      if (kind === 'crate' || kind === 'fence' || kind === 'ice') look = '+' + kind + (g.r >= NEED[kind] ? 'Go' : '');
      else if (h.lamp) look = slim ? '+lampGo' : '+lampNo';
      if (look !== h.model) { h.model = look; h.thing.model(look); }
      if (h.sway) { h.sway = Math.max(0, h.sway - dt); h.thing.rz = Math.sin(h.sway * 9) * 5 * h.sway; }
      if (h.bell) { h.thing.ry = this.time * 130 + h.z * 30; h.thing.y = groundY(h.z) + 0.75 + Math.sin(this.time * 4 + h.z) * 0.08; }
      return true;
    });
    this.steam -= dt;
    if (this.steam < 0) {
      this.steam = 0.09;
      const p = this.slope.patches.find((q) => q.warm && q.z1 > z + 2 && q.z0 < z + 40);
      if (p) { const at = Math.max(p.z0, z) + random.next() * Math.min(25, p.z1 - Math.max(p.z0, z)); this.puff(p.x + random.range(-2.3, 2.3), at); }
      if (g.on === 'warm' && !hidden) this.show(STEAM, g.x, y, z);
    }
    this.puffs = this.puffs.filter((b) => {
      b.life -= dt; b.y += 1.7 * dt; b.thing.y = b.y;
      b.thing.scale(Math.sin(Math.min(1, b.life / b.long) * Math.PI) * 1.1 + 0.02);
      if (b.life > 0) return true;
      this.shelf.put('puff', b.thing);
      return false;
    });
    this.camX += (g.x * 0.72 - this.camX) * Math.min(1, dt * 6);
    const up = 6.4 + r * 0.7, back = 10.2 + r * 0.8;
    this.stage.view.fov = 60;
    // The finished snowman moves up on the screen, out of the way of the result.
    const low = Math.min(1, this.ended / 1.6) ** 2 * (6.8 - r * 1.3);
    this.stage.view.look({ x: this.camX, y: groundY(z) + up, z: z - back }, { x: this.camX * 0.92, y: groundY(z + 8) + 0.6 - low, z: z + 8 });
  }

  /** What the snowman feels about it. */
  feel(clip: 'cheer' | 'shock', seconds: number): void { this.feels = { clip, left: seconds }; }

  private follow(dt: number, g: { x: number; z: number; r: number; vx: number }, moving: number): void {
    const { rider, path, riderAt: at } = this, last = path[path.length - 1];
    if (!last || g.z - last.z > 0.25) path.push({ x: g.x, z: g.z });
    // While the ball rolls he keeps his distance; when it stops he comes to rest behind it.
    const z = Math.max(at.z, g.z - (this.beside ? 0.6 : 3.3 + this.size * 0.9));
    while (path.length > 2 && path[1].z < z) path.shift();
    const [a, b] = path, k = b ? Math.max(0, Math.min(1, (z - a.z) / (b.z - a.z))) : 0, want = this.beside ? g.x - 3 : b ? a.x + (b.x - a.x) * k : g.x;
    const x = at.x + (want - at.x) * Math.min(1, dt * 14), side = dt > 0 ? (x - at.x) / dt : 0;
    at.tilt += (Math.max(-1, Math.min(1, side / 9)) - at.tilt) * Math.min(1, dt * 7);
    at.x = x; at.z = z;
    rider.x = x; rider.z = z; rider.y = groundY(z) + 0.03; rider.scale(this.beside ? 1 : 0.8);
    rider.rx = LEAN; rider.ry = at.tilt * 24; rider.rz = -at.tilt * 13;
    if (this.feels && (this.feels.left -= dt) <= 0) this.feels = null;
    const clip = this.feels?.clip ?? 'ride';
    rider.play(clip, { loop: clip !== 'shock', fade: 0.18 });
    if (moving > 4 && this.ctx.random.chance(dt * 9)) this.show(SLEDGE, x, rider.y, z - 0.8);
  }

  /** Snow thrown up in turns and along the edge, and a sign when the ball has a new size. */
  private snow(dt: number, g: { x: number; z: number; r: number; vx: number; safe: number; slim: number }, y: number, r: number): void {
    const edge = this.slope.half - g.r - 0.03, scrape = Math.abs(g.x) > edge, hard = Math.abs(g.vx) > 4.5;
    this.curve -= dt;
    if ((hard || scrape) && this.curve <= 0) {
      this.curve = 0.07;
      const d = scrape ? Math.sign(g.x) : Math.sign(g.vx);
      // A turn throws snow to the outer side, the drift at the edge throws it back.
      this.show(CURVE(d > 0 ? 150 : 30), g.x + (scrape ? d : -d) * r * 0.7, y - r * 0.75, g.z, { scale: 0.7 + r * 0.35 });
    }
    if (!g.slim) return;
    const can = (g.r > g.slim ? 1 : 0) + (g.r >= NEED.fence ? 1 : 0) + (g.r >= NEED.ice ? 1 : 0);
    if (this.can >= 0 && can !== this.can) { this.pulse = 0.35; this.show(SIZE(can > this.can), g.x, y, g.z); if (can > this.can) hear(this.ctx, 'grow', { volume: 0.8 }); if (g.safe <= 0) this.feel('cheer', 0.7); }
    this.can = can;
  }

  private puff(x: number, z: number): void {
    const thing = this.shelf.take('puff'), y = groundY(z) + 0.3;
    thing.scale(0.02); thing.x = x; thing.y = y; thing.z = z;
    this.puffs.push({ thing, y, life: 1.1, long: 1.1 });
  }
  /** Play an effect where a point of the slope is seen. */
  show(effect: Effect, x: number, y: number, z: number, tune?: Tune): void {
    const p = this.stage.toScreen(x, y, z);
    if (p) this.fire.burst(effect, p.x, p.y, tune);
  }
  /** A wood becomes single trees, which can sway; the end of the slope takes none. */
  private fell(h: Held): void {
    const from = h.thing.z;
    this.shelf.put(h.model, h.thing);
    this.held = this.held.filter((q) => q !== h);
    for (const t of h.wood!) {
      const at = from + t.z;
      if (Math.abs(at - this.slope.length - 28) <= 17) continue;
      const thing = this.shelf.take('pine');
      thing.x = h.side! * t.x; thing.z = at; thing.y = groundY(at) + 0.2; thing.ry = t.ry; thing.scale(t.k);
      this.held.push({ model: 'pine', thing, z: at, sway: 0 });
    }
  }
  break(b: Block): void {
    const effect = b.kind === 'ice' ? ICE : b.kind === 'rock' ? powder(0.7) : WOOD, wide = b.kind === 'fence' || b.kind === 'ice';
    for (const d of wide ? [-0.6, 0, 0.6] : [0]) this.show(effect, b.x + d * b.hw, groundY(b.z) + 0.8, b.z, { scale: wide ? 0.8 : 1 });
    // A wall that comes down shakes the snow off the trees beside it.
    if (wide) for (const h of this.held.filter((q) => q.wood && Math.abs(q.thing.z + WOOD_LONG / 2 - b.z) < 13 + WOOD_LONG / 2)) this.fell(h);
    if (wide) for (const h of this.held) if (h.sway !== undefined && Math.abs(h.thing.z - b.z) < 13 && Math.abs(h.thing.x) < 17) { h.sway = 1.4; this.show(SHED, h.thing.x, h.thing.y + 3, h.thing.z); }
  }

  /** The ball has come to rest and becomes the body: head and arms arrive. Returns true once, when the head lands. */
  dress(dt: number, x: number, z: number, r: number, fits: boolean): boolean {
    if (!this.snowman.length) { this.snowman = [this.stage.add('head'), this.stage.add('twig'), this.stage.add('twig')]; this.rider.show('man', false); }
    const before = this.ended;
    this.ended += dt;
    // The head leaves the sledge and leaps onto the body, turning round to the player on the way.
    const t = Math.min(1, this.ended / 0.5), from = this.riderAt, k = t * t * (3 - 2 * t), small = 0.63 + 0.37 * k, start = groundY(from.z) + 0.45, top = groundY(z) + r * 1.85, [head, ...arms] = this.snowman;
    const hop = this.ended > 0.5 ? Math.abs(Math.sin((this.ended - 0.5) * 7)) * 0.5 * Math.max(0, 1 - (this.ended - 0.5) * 1.2) : 0;
    head.x = from.x + (x - from.x) * k; head.z = from.z + (z - from.z) * k; head.y = start + (top - start) * k + Math.sin(t * Math.PI) * 2.6 + hop;
    head.scale(small); head.ry = 180 * (1 - k);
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
  private panel: Panel;
  private all: Actor[];
  private score: Actor;
  private dot: Actor;
  private stars: Actor[] = [];
  private shown = '';
  private note: Actor;
  private plate: Actor;
  private left = 0;
  private lit = 0;
  constructor(ctx: Ctx, private marks: number[], body: [number, number], private fire: Fx) {
    const b = (this.panel = new Panel(ctx, 40, 0)), top = H / 2 - 52;
    this.all = b.all;
    b.board(-46, top, 414, 76, 'plaque');
    this.score = b.title(-170, top, '0', 42, { font: 'number' });
    marks.forEach((m, i) => { this.stars.push(b.star(-24 + i * 88, top + 10, 16, false)); b.text(-24 + i * 88, top - 21, String(m), 18, PAL.dim); });
    // The gauge: up to here a gate lets the ball through, from there on fences and ice break.
    b.board(0, BAR.y - 5, 500, 70, 'plaque');
    b.board(0, BAR.y, BAR.w + 30, BAR.h + 12, 'frame', 1);
    const zone = (from: number, to: number, color: Color): void => { b.plate((along(from) + along(to)) / 2, BAR.y, along(to) - along(from) - 3, BAR.h - 6, color, 4, 2); };
    zone(SMALLEST, SLIM, PAL.small); zone(SLIM, NEED.fence, '#8b98bb'); zone(NEED.fence, NEED.ice, PAL.wood); zone(NEED.ice, BIGGEST, PAL.ice);
    // What a ball of this size can do.
    ([['ic-gate', SMALLEST, SLIM], ['ic-fence', NEED.fence, NEED.ice], ['ic-ice', NEED.ice, BIGGEST]] as [string, number, number][]).forEach(([name, from, to]) => b.picture((along(from) + along(to)) / 2, BAR.y - 24, name, 30, 4));
    // What the snowman asks for: a gold bracket with his head on it.
    const from = along(body[0]), to = along(body[1]), mid = (from + to) / 2;
    b.plate(mid, BAR.y + 14, to - from, 5, PAL.gold, 2, 3); for (const x of [from + 2, to - 2]) b.plate(x, BAR.y + 7, 5, 15, PAL.gold, 2, 3);
    b.picture(mid, BAR.y + 30, 'ic-snowman', 42, 6);
    this.dot = b.dot(0, BAR.y, 13, '#ffffff', 5);
    this.plate = b.board(0, H / 2 - 212, 510, 56, 'plaque');
    this.note = b.text(0, H / 2 - 211, ' ', 25, PAL.gold);
    this.say('', 0);
  }
  say(text: string, seconds = 2.3): void {
    this.left = seconds;
    this.plate.visible = seconds > 0;
    this.note = this.panel.swap(this.note, 0, H / 2 - 211, text || ' ', 25, PAL.gold, 464);
    this.note.visible = seconds > 0;
  }
  /** True when a star has just been reached. */
  update(dt: number, g: Roll): boolean {
    this.dot.x = along(g.r);
    if (this.left > 0 && (this.left -= dt) <= 0) this.say('', 0);
    const text = String(g.points);
    if (text === this.shown) return false;
    this.shown = text;
    this.score.setText(text);
    const n = this.marks.filter((m) => g.points >= m).length;
    if (n <= this.lit) return false;
    this.lit = n;
    this.stars.forEach((a, i) => { if (i >= n || a.alpha === 1) return; a.alpha = 1; a.scaleX = a.scaleY = 1.6; void a.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'out'); this.fire.burst(STAR, a.x, a.y, { layer: 48, scale: 0.8 }); });
    return true;
  }
  show(on: boolean): void { for (const a of this.all) a.visible = on; if (!on) this.say('', 0); }
}

// ───────── one try ─────────

export class Play {
  private roll: Roll;
  private fire: Fx;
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

  private level: number;

  constructor(private ctx: Ctx, { level, plan }: Chosen) {
    this.level = level;
    this.words = TEXT[langOf(ctx)];
    const slope = build(level, plan);
    this.roll = new Roll(slope);
    const fire = (this.fire = dress(ctx));
    this.hill = new Hill(ctx, Math.floor(level / 3), slope, fire);
    this.hud = new Hud(ctx, marksOf(ctx, level), slope.body, fire);
    this.pauseKey = new Panel(ctx, 38, 0);
    this.pauseKey.button(W / 2 - 50, H / 2 - 52, 76, 76, 'plaque', () => this.pause());
    for (const d of [-9, 9]) this.pauseKey.plate(W / 2 - 50 + d, H / 2 - 52, 8, 28, '#e6f0ff', 3, 5);
    ctx.audio.music('slope', { volume: 0.45 });
    ctx.platform.event('level_start', { level: level + 1 });
    const size = slope.body[1] < 1 ? 0 : slope.body[1] < 1.6 ? 1 : 2, w = this.words;
    const tips = level === 0 ? w.hints : level === 1 ? w.hints2 : level === 2 ? w.hints3 : [];
    [w.want[size], ...tips].forEach((t, i) => ctx.time.after(0.2 + i * 2.6, () => { if (this.roll.state === 'roll') this.hud.say(t.split('|')[ctx.input.device === 'touch' ? 0 : 1] ?? t, 2.5); }));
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
    if (this.hud.update(dt, g)) hear(this.ctx, 'star', { volume: 0.7 });
    // While the platform is asked there is no menu yet, but the end has been told already.
    if (g.state === 'burst' && !this.menu && !this.shownResult && (this.after += dt) > 1.1) this.burst();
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
    const g = this.roll;
    if (s.what === 'bell') {
      this.chain = this.time - this.chainAt < 0.8 ? Math.min(5, this.chain + 1) : 0;
      this.chainAt = this.time;
      hear(this.ctx, s.bell.gold ? 'gold' : 'bell' + (this.chain + 1), { volume: 0.6 });
      if (s.bell.gold) this.hill.feel('cheer', 0.7);
      this.hill.show(ring(s.bell.gold), s.bell.x, groundY(s.bell.z) + 0.8, s.bell.z);
      this.float(s.points, s.bell.x, s.bell.z, s.bell.gold);
    } else if (s.what === 'break') {
      hear(this.ctx, s.block.kind === 'ice' ? 'ice' : 'wood', { volume: s.block.kind === 'crate' ? 0.6 : 0.9 });
      this.hill.break(s.block);
      if (s.block.kind !== 'crate') this.hill.feel('cheer', 1.4);
      this.float(s.points, g.x, s.block.z, s.points >= 50);
    } else if (s.what === 'dent' || s.what === 'burst') {
      hear(this.ctx, s.what === 'dent' ? 'dent' : 'burst', { volume: 0.9 });
      this.hill.show(powder(s.what === 'dent' ? 1 : 1.6), g.x, groundY(g.z) + g.r, g.z);
      if (s.block.kind !== 'wall') this.hill.break(s.block);
      this.hill.feel('shock', 0.9);
      this.after = 0;
    } else hear(this.ctx, 'arrive', { volume: 0.8 });
  }

  private float(points: number, x: number, z: number, big: boolean): void {
    const at = this.hill.stage.toScreen(x, groundY(z) + 1.6, Math.max(z, this.roll.z - 2));
    if (!at) return;
    const a = this.ctx.world.spawn({ x: at.x, y: at.y + 20, text: { text: '+' + points, size: big ? 44 : 29, font: 'number', color: big ? PAL.gold : PAL.paper, outline: { color: PAL.ink, width: 4 } }, layer: 35 });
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
      hear(this.ctx, g.fits ? 'win' : 'odd', { volume: 0.9 });
      this.hill.show(g.fits ? CHEER : powder(0.8), g.x, groundY(g.z) + g.r * 2, g.z);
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
    m.plate(0, 0, W * 3, H * 2, '#101a38b0', 0);
    m.board(0, 52, 470, 440);
    this.ctx.platform.mayLeave(true);
    m.title(0, 196, w.pause, 50);
    m.button(0, 100, 350, 80, 'main', () => { this.tap(); m.close(); this.menu = null; this.from = null; this.ctx.platform.mayLeave(false); }, w.resume, 30);
    m.button(0, 10, 350, 74, 'side', () => { this.tap(); void openSlope(this.ctx, this.level); }, w.retry);
    m.button(0, -76, 350, 74, 'side', () => { this.tap(); this.ctx.goto('map'); }, w.home);
  }
  private tap(): void { hear(this.ctx, 'tap', { volume: 0.7 }); }

  private burst(): void {
    const { ctx, words: w } = this;
    if (this.revived || !ctx.platform.ads.rewardReady) { this.shownResult = true; void this.result(false); return; }
    this.revived = true;
    const m = (this.menu = new Panel(ctx));
    m.plate(0, 0, W * 3, H * 2, '#101a38b0', 0);
    m.board(0, 30, 490, 380);
    m.title(0, 142, w.reviveTitle, 42);
    m.button(0, 40, 380, 80, 'main', async () => {
      m.open = false;
      const seen = await ctx.platform.ads.reward();
      m.close(); this.menu = null; this.after = 0;
      if (seen) { this.roll.revive(); this.want = this.roll.x; } else { this.shownResult = true; void this.result(false); }
    }, w.revive);
    m.button(0, -54, 380, 74, 'side', () => { this.tap(); m.close(); this.menu = null; this.shownResult = true; void this.result(false); }, w.giveUp);
  }

  private async result(done: boolean): Promise<void> {
    const { ctx, words: w, level } = this, g = this.roll, before = ctx.content.best('slopes', level), stars = done ? starsFor(marksOf(ctx, level), g.points) : 0;
    if (!done) hear(ctx, 'lose', { volume: 0.8 });
    ctx.platform.event(done ? 'level_complete' : 'level_fail', { level: level + 1, score: g.points });
    this.hud.show(false);
    for (const a of this.pauseKey.all) a.visible = false;
    this.pauseKey.open = false;
    // Only who arrives has points to keep; the ranking adds up the best of all slopes.
    const verdict = await ctx.content.result('slopes', level, { won: done, score: done ? g.points : 0 }), record = done && verdict.ok && g.points > before;
    await ctx.platform.ads.break();
    const m = (this.menu = new Panel(ctx, 50, 0.35)), last = level + 1 >= ctx.content.count('slopes'), y = -165;
    m.board(0, y - 32, 500, 548);
    const title = !done ? w.burst : last && stars ? w.end : g.fits ? w.fits : g.r < g.slope.body[0] ? w.tooSmall : w.tooBig;
    m.title(0, y + 160, title, 36);
    if (done) for (let i = 0; i < 3; i++) {
      const x = -90 + i * 90, a = m.star(x, y + 92, i === 1 ? 32 : 26, false);
      if (i < stars) ctx.time.after(0.3 + i * 0.28, () => { if (!a.alive) return; a.alpha = 1; a.scaleX = a.scaleY = 1.7; void a.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'out'); this.fire.burst(STAR, x, y + 92, { layer: 58 }); });
    }
    m.title(0, y + (done ? 25 : 80), String(g.points), 62, { font: 'number', gradient: ['#ffffff', '#ffe08a'] });
    m.text(0, y + (done ? -23 : 32), record ? w.newBest : `${w.best} ${before}`, 21, record ? PAL.gold : PAL.dim);
    m.picture(-92, y - 58, 'ic-bell', 34); m.text(-66, y - 58, `${w.bells} ${g.bells}`, 22, PAL.paper, 'left'); m.picture(28, y - 58, 'ic-fence', 34); m.text(54, y - 58, `${w.broken} ${g.broken}`, 22, PAL.paper, 'left');
    // A result the platform did not take opens nothing.
    const next = done && !last && ctx.content.open('slopes', level + 1);
    if (next) m.button(0, y - 122, 350, 78, 'main', () => { this.tap(); void openSlope(ctx, level + 1); }, w.next, 30);
    m.button(next ? -90 : 0, next ? y - 212 : y - 130, next ? 172 : 350, next ? 72 : 78, next ? 'side' : 'main', () => { this.tap(); void openSlope(ctx, level); }, w.retry, next ? 23 : 30);
    m.button(next ? 90 : 0, next ? y - 212 : y - 218, next ? 172 : 350, 72, 'side', () => { this.tap(); ctx.goto('map'); }, w.home, next ? 23 : 28);
  }
}
