// The Tailor Above the Clouds, the dressed person on the screen: loads what is worn, weaves it, shows it; and swatches.
import type { Actor, Ctx } from '../../../engine/api/core';
import { paint, type Paint } from '../../../engine/api/paint';
import { shapeOf, weave, HEIGHT, WIDTH, type Cut, type Pixels, type Shape, type Tile } from './cloth';
import { Fitting, PLACES, type Outfit, type Place, type Rack } from './figure';
import type { Stage } from './kit';
import { MOTIFS } from './look';
import { partsOf } from './pose';
import { clothOf, garment, trimOf, worn, type Choice, type Look } from './wardrobe';

const tiles: Record<string, Tile> = {};
let flat: Shape | null = null, hemmed: Shape | null = null;
const SWATCH = 108;
/** Clothes that hang from the arms: in them the arms stay down. */
const HANGING = ['o-cape', 'd-robe'];

function loadTiles(tool: Paint): void {
  for (const m of MOTIFS) if (!tiles[m]) {
    const p = tool.read('k-' + m, 250, 250), n = 250 * 250, b = new Uint8Array(n), c = new Uint8Array(n);
    for (let i = 0; i < n; i++) { b[i] = p.data[i * 4]; c[i] = p.data[i * 4 + 2]; }
    tiles[m] = { name: m, size: 250, b, c };
  }
}

/** One person with one outfit, as the picture `picture`. */
export class Doll {
  private ctx: Ctx;
  private tool: Paint;
  private rack: Rack;
  private fitting: Fitting | null = null;
  private turn = 0;
  readonly picture: string;
  /** Where the elbows are, when the arms can go up. */
  elbows: [[number, number], [number, number]] | null = null;
  /** Where the head turns. */
  neck = 0;

  constructor(ctx: Ctx, picture: string) {
    this.ctx = ctx;
    this.picture = picture;
    this.tool = paint(ctx);
    this.rack = {
      mask: (id) => this.tool.read(id, WIDTH, HEIGHT),
      person: (who) => this.tool.read('who-' + who, WIDTH, HEIGHT),
      piece: garment,
    };
  }

  /** Resolves to false when something newer was asked for in the meantime. */
  async show(who: string, look: Look, arms = false): Promise<boolean> {
    const mine = ++this.turn;
    const need = ['who-' + who, ...MOTIFS.map((m) => 'k-' + m)];
    for (const c of worn(look)) { need.push(c.id); if (garment(c.id).back) need.push(c.id + '-back'); }
    await this.ctx.load(need);
    if (mine !== this.turn) return false;
    loadTiles(this.tool);
    if (this.fitting?.who !== who) this.fitting = new Fitting(this.rack, who);
    const outfit: Outfit = { untucked: look.untucked };
    for (const p of PLACES) { const c = look[p]; if (c) outfit[p] = { id: c.id, cloth: clothOf(c, tiles), trim: trimOf(c) }; }
    this.fitting.dress(outfit);
    const p = partsOf(this.fitting, arms && !worn(look).some((c) => HANGING.includes(c.id)));
    const put = (part: string, x: Pixels): void => { this.tool.write(this.picture + part, x, { width: x.width / 2, height: x.height / 2 }); };
    put('', p.body); put('-head', p.head.picture); put('-shut', p.shut.picture);
    this.neck = p.head.y;
    this.elbows = p.arms && [[p.arms[0].x, p.arms[0].y], [p.arms[1].x, p.arms[1].y]];
    p.arms?.forEach((a, i) => put('-arm' + i, a.picture));
    return true;
  }

  /** What lies at a place of the picture, 0..1 from the left and from the top. */
  at(x: number, y: number): Place | null {
    const i = Math.floor(y * HEIGHT) * WIDTH + Math.floor(x * WIDTH), n = this.fitting?.owner[i] ?? 0;
    return n ? PLACES[n - 1] : null;
  }

  /** A little square of cloth with soft folds, as the picture `name`. */
  swatch(name: string, c: Choice): void {
    loadTiles(this.tool);
    if (!flat) flat = sample(SWATCH, 'small');
    this.tool.write(name, weave(flat, clothOf(c, tiles), null, { width: SWATCH, height: SWATCH, data: new Uint8ClampedArray(SWATCH * SWATCH * 4) }), { width: 80, height: 80 });
  }
  /** The same with a hem, to show a trimming. */
  trimSwatch(name: string, c: Choice): void {
    loadTiles(this.tool);
    if (!hemmed) hemmed = sample(78, 'coat');
    this.tool.write(name, weave(hemmed, clothOf(c, tiles), trimOf(c), { width: SWATCH, height: SWATCH, data: new Uint8ClampedArray(SWATCH * SWATCH * 4) }), { width: 80, height: 80 });
  }
}

export type Pose = 'left' | 'right' | 'both';
/** The row of the picture where the soles are. */
const SOLES = 1206, UP = 126;

/** The person on the screen: breathes, blinks, turns the head to what is new, and raises an arm for the picture. */
export class Figure {
  /** Middle and height on the screen; may be changed at any time. */
  x: number; y: number; high: number;
  alpha = 1;
  /** Nothing moves any more: a photograph. */
  still = false;
  private parts: { actor: Actor; px: number; py: number; arm: number }[] = [];
  private shut: Actor;
  private time = 0;
  /** Seconds to the next blink; how long the eyes stay closed, and for how much longer. */
  private blink = 2.5; private closed = 0.26; private eyes = 0;
  private lean = 0; private want = 0; private hold = 0;
  private lift = 0; private lifting = false; private pose: Pose = 'right';
  private ctx: Ctx;

  constructor(s: Stage, doll: Doll, x: number, y: number, high: number, layer: number) {
    this.ctx = s.ctx; this.x = x; this.y = y; this.high = high;
    const add = (part: string, px: number, py: number, w: number, h: number, over: number, arm = 0): Actor => {
      const actor = s.sheet.add(s.ctx.world.spawn({ x, y, image: doll.picture + part, size: { width: w, height: h }, layer: layer + over }));
      this.parts.push({ actor, px, py, arm });
      return actor;
    };
    add('', WIDTH / 2, HEIGHT / 2, WIDTH, HEIGHT, 0);
    add('-head', WIDTH / 2, doll.neck, WIDTH, doll.neck * 2, 0.1);
    this.shut = add('-shut', WIDTH / 2, doll.neck, WIDTH, doll.neck * 2, 0.2);
    doll.elbows?.forEach(([ex, ey], i) => add('-arm' + i, ex, ey, 600, 600, 0.3 + i * 0.1, i ? 1 : -1));
    s.sheet.add(s.ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => this.move(dt) }));
    this.move(0);
  }

  /** Turns the head a little for a moment. */
  glance(): void { this.want = this.want > 0 ? -2.6 : 2.6; this.hold = 1.1; }
  /** A smile with closed eyes. */
  smile(): void { this.want = 2; this.hold = 1.3; this.closed = this.eyes = 1; }
  /** Raises an arm, or both; at once for a finished photograph. */
  greet(pose: Pose, now = false): void { this.pose = pose; this.lifting = true; if (now) { this.lift = 1; this.lean = this.want = pose === 'left' ? 2.2 : pose === 'right' ? -2.2 : 0; this.still = true; this.move(0); } }

  /** The place on the screen as a place of the picture, 0..1. */
  spot(x: number, y: number): [number, number] { return [(x - this.x) / (this.high * WIDTH / HEIGHT) + 0.5, 0.5 - (y - this.y) / this.high]; }

  private move(dt: number): void {
    if (this.still && dt) dt = 0;
    this.time += dt;
    if (this.eyes > 0) this.eyes -= dt;
    else if ((this.blink -= dt) < 0) { this.closed = this.eyes = 0.26; this.blink = this.ctx.random.range(3.5, 7); }
    if (this.hold > 0) { this.hold -= dt; if (this.hold <= 0) this.want = 0; }
    if (this.lifting) { this.lift = Math.min(1, this.lift + dt / 0.9); if (dt) this.want = this.pose === 'left' ? 2.2 : this.pose === 'right' ? -2.2 : 0; }
    this.lean += (this.want - this.lean) * (1 - Math.exp(-dt * 5));
    const k = this.high / HEIGHT, breath = Math.sin(this.time * 1.35), sole = this.y + (HEIGHT / 2 - SOLES) * k, ky = k * (1 + 0.0016 * breath);
    const rise = this.lift * this.lift * (3 - 2 * this.lift), wave = this.lift >= 1 && !this.still ? Math.sin(this.time * 2.6) * 3 : 0;
    for (const { actor, px, py, arm } of this.parts) {
      actor.x = this.x + (px - WIDTH / 2) * k;
      actor.y = sole + (SOLES - py) * ky;
      actor.scaleX = k; actor.scaleY = arm ? k : ky;
      actor.alpha = this.alpha;
      if (arm) actor.angle = (this.pose === 'both' || (this.pose === 'left') === (arm < 0) ? rise * (UP + wave) : 0) * arm;
      else if (py !== HEIGHT / 2) actor.angle = this.lean + 0.35 * Math.sin(this.time * 0.8);
    }
    this.shut.alpha = this.alpha * Math.max(0, Math.min(1, Math.min(this.eyes, this.closed - this.eyes) / 0.09));
  }
}

/** A square of cloth with round corners; `high` is where it ends. */
function sample(high: number, cut: Cut): Shape {
  const data = new Uint8ClampedArray(SWATCH * SWATCH * 4), r = 14;
  for (let y = 0; y < high; y++) for (let x = 0; x < SWATCH; x++) {
    const i = (y * SWATCH + x) * 4, dx = Math.max(r - x, x - (SWATCH - 1 - r), 0), dy = high < SWATCH ? Math.max(r - y, 0) : Math.max(r - y, y - (SWATCH - 1 - r), 0);
    data[i] = data[i + 1] = data[i + 2] = 197 + 17 * Math.sin((x + y * 0.45) * 0.085 + 0.6);
    data[i + 3] = 255 * Math.max(0, Math.min(1, r + 0.5 - Math.hypot(dx, dy)));
  }
  return shapeOf({ width: SWATCH, height: SWATCH, data }, cut, false);
}
