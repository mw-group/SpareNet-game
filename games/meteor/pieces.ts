// Star Catcher, the things several scenes share: the place, the bear, the picture in the sky, panels, saved progress.
import type { Actor, Ctx } from '../../engine/api/core';
import { AIR } from './effects';
import { clamp, CREAM, GOLD, H, INK, L, Stage, W } from './kit';
import { BEAR, PLACES } from './look';
import { places, type Picture } from './pictures';
import { GROUND, HEARTS, type Night } from './rules';

/** What stays on the device: the three stars of every night. How far one is and the best score are the platform's. */
export interface Saved { stars: number[] }
export function progress(ctx: Ctx): Saved {
  const v = ctx.save.get<Partial<Saved>>('book', {});
  return { stars: v.stars ?? [] };
}

/** The best endless score: the platform keeps one for every round in which a run has ended. */
export const endlessBest = (ctx: Ctx): number => Math.max(0, ...Array.from({ length: ctx.content.count('endless') }, (_, i) => ctx.content.best('endless', i)));

let opening = false;
/** Fetches first and changes the scene then; a second tap in between does nothing. */
async function after<T>(work: Promise<T>, go: (v: T) => void): Promise<void> {
  if (opening) return;
  opening = true;
  try { go(await work); } finally { opening = false; }
}
export const openNight = (ctx: Ctx, no: number): void => void after(ctx.content.get<Night>('nights', no - 1), (night) => ctx.goto('play', { no: no, night: night }));
export const openEndless = (ctx: Ctx): void => void after(ctx.content.get<Night>('endless', 0), (night) => ctx.goto('play', { no: 0, night: night }));
/** The star book shows the pictures that are finished, so it needs those nights. */
export const openBook = (ctx: Ctx): void => void after(Promise.all(Array.from({ length: ctx.content.done('nights') }, (_, i) => ctx.content.get<Night>('nights', i))), (nights) => ctx.goto('book', { nights: nights }));

const EDGE: [number, string][] = [[0.35, '#2c1c1b'], [0.226, '#142c31'], [0.296, '#1d2740'], [0.281, '#3a3148']];

/** Sky, ground and air of a place. The returned function takes them away. */
export function scenery(s: Stage, place: number): (gone?: boolean) => void {
  const name = PLACES[place];
  // The strip of ground is drawn larger than its picture; where its upper edge lies differs. A dark field goes on below it.
  const [edge, dark] = EDGE[place], high = 525;
  const ground = s.ctx.world.spawn({ x: 0, y: GROUND + 7 - (0.5 - edge) * high, image: 'ground-' + name, size: { width: 1050, height: high }, layer: L.ground });
  const all: Actor[] = [s.pic('bg-' + name, 0, 0, L.back), s.box(0, GROUND - 210, W + 40, 200, dark, L.ground - 1), ground];
  // Everything below grows darker, so the seam between strip and field is not seen.
  for (let i = 0; i < 9; i++) { const a = s.box(0, GROUND - 330 - i * 14, W + 40, 420, '#0b1218', L.ground + 0.5); a.alpha = 0.11; all.push(a); }
  const air = s.fx.emitter(AIR[place], { x: place === 1 ? -200 : 0, y: place === 2 ? 420 : 60, rate: place === 2 ? 7 : 2.4, layer: L.shadow });
  return () => {
    air.stop();
    // The old place fades over the new one.
    for (const a of all) a.layer += 1;
    const was = all.map((a) => a.alpha);
    void s.run(1.2, (k) => { all.forEach((a, i) => { a.alpha = was[i] * (1 - k); }); }).then(() => { for (const a of all) a.kill(); });
  };
}

/** The bear. `at` is called every frame with where it stands and what it does. */
export class Bear {
  readonly body: Actor;
  private s: Stage;
  private pose = 'stand';
  private stretch = 0;
  private lean = 0;
  private size: number;
  private shade: Actor;
  /** A pose that wins over the ordinary ones for a while. */
  private held = '';
  private hold = 0;
  private breath = 0;

  constructor(s: Stage, x: number, size = 1) {
    this.s = s;
    this.size = size;
    this.shade = s.box(x, GROUND + 3, 116 * size, 16 * size, '#0c1c2444', L.shadow, 8 * size);
    this.body = s.ctx.world.spawn({ x: x, y: GROUND, sheet: { name: 'bear', anim: 'stand' }, size: { width: BEAR.width * size, height: BEAR.height * size }, layer: L.bear, tags: ['bear'] });
  }

  show(pose: string, seconds: number): void { this.held = pose; this.hold = seconds; }
  /** The catch goes through the whole bear: it gives way a little and comes back. */
  dip(power = 1): void { this.stretch = Math.max(this.stretch, 0.09 * power); }

  at(x: number, ground: number, vx: number, face: number, dt: number, dashing = false, safe = 0): void {
    this.hold -= dt;
    this.breath += dt;
    this.stretch *= Math.exp(-dt * 9);
    this.lean += (clamp(-vx * 0.012, -9, 9) - this.lean) * Math.min(1, dt * 10);
    const still = Math.abs(vx) < 60, slow = this.breath % 4.6;
    const pose = this.hold > 0 ? this.held : dashing ? 'dash' : !still ? 'run' : slow > 4.4 ? 'blink' : slow % 2.3 > 1.15 ? 'breathe' : 'stand';
    if (pose !== this.pose) { this.pose = pose; this.body.play(pose); }
    const sy = 1 - this.stretch, sx = 1 + this.stretch * 0.8;
    this.body.scaleX = sx * (face < 0 && (pose === 'run' || pose === 'dash' || pose === 'hurt') ? -1 : 1);
    this.body.scaleY = sy;
    this.body.angle = pose === 'run' ? this.lean : 0;
    this.body.x = x;
    this.body.y = ground + (BEAR.height / 2 - BEAR.feet) * this.size * sy;
    // While nothing can touch it the bear is paler; it does not blink on and off.
    this.body.alpha = safe > 0 ? 0.55 + 0.45 * (1 - Math.min(1, safe * 2)) : 1;
    this.shade.x = x;
    this.shade.y = GROUND + 3;
    this.shade.scaleX = clamp(1 - (ground - GROUND) / 260, 0.4, 1);
  }
}

/** The picture in the sky: pale dots that become stars one by one, and lines once it is whole. */
export class Chart {
  dots: Actor[] = [];
  spots: [number, number][];
  private lines: Actor[] = [];
  private s: Stage;
  private pic: Picture;
  private cx: number;
  private cy: number;
  private r: number;
  private big: number;
  private layer: number;

  constructor(s: Stage, pic: Picture, goal: number, cx: number, cy: number, r: number, layer: number, lit = 0) {
    this.s = s; this.pic = pic; this.cx = cx; this.cy = cy; this.r = r; this.layer = layer;
    this.big = r > 100 ? 1 : 0.42;
    this.spots = places(pic, goal).map(([x, y]) => [cx + x * r, cy + y * r]);
    this.dots = this.spots.map(([x, y]) => { const a = s.dot(x, y, 6 * this.big, '#eaf6ff', layer); a.alpha = 0.42; return a; });
    for (let i = 0; i < lit; i++) this.light(i);
  }

  light(i: number): void {
    const [x, y] = this.spots[i];
    this.dots[i].kill();
    const a = this.s.pic('star', x, y, this.layer + 0.2, 0.38 * this.big);
    this.dots[i] = a;
    void this.s.run(0.35, (k) => { if (a.alive) a.scaleX = a.scaleY = 1 + 0.7 * Math.sin(k * Math.PI); });
  }

  /** Draws the lines one after another. */
  async join(seconds: number, color = GOLD): Promise<void> {
    const all = this.pic.lines.flatMap((line) => line.slice(1).map((b, i) => [line[i], b] as const));
    for (const [a, b] of all) {
      const ax = this.cx + a[0] * this.r, ay = this.cy + a[1] * this.r, bx = this.cx + b[0] * this.r, by = this.cy + b[1] * this.r;
      const l = this.s.box((ax + bx) / 2, (ay + by) / 2, Math.hypot(bx - ax, by - ay), 5 * Math.max(0.55, this.big), color, this.layer + 0.1, 2, (Math.atan2(by - ay, bx - ax) * 180) / Math.PI);
      l.alpha = 0.8;
      this.lines.push(l);
      if (seconds) await this.s.run(seconds / all.length, (k) => { if (!l.alive) return; l.scaleX = Math.max(0.01, k); l.x = ax + ((bx - ax) * k) / 2; l.y = ay + ((by - ay) * k) / 2; });
    }
  }

  fade(alpha: number): void { for (const a of [...this.dots, ...this.lines]) if (a.alive) a.alpha = alpha; }
  kill(): void { for (const a of [...this.dots, ...this.lines]) if (a.alive) a.kill(); }
}

/** Three hearts in the corner. */
export function hearts(s: Stage): (n: number) => void {
  s.skin('plate', -236, 618, 224, 82, L.hud - 1);
  const row = Array.from({ length: HEARTS }, (_, i) => s.pic('heart', -302 + i * 66, 618, L.hud, 0.94));
  let now = HEARTS;
  return (n) => {
    row.forEach((a, i) => {
      a.alpha = i < n ? 1 : 0.22;
      if ((i < n) !== (i < now)) void s.run(0.4, (k) => { a.scaleX = a.scaleY = 1 + 0.35 * Math.sin(k * Math.PI); });
    });
    now = n;
  };
}

export class Panel {
  parts: Actor[] = [];
  private shade: Actor;
  private s: Stage;

  constructor(s: Stage, height: number, title: string, width = 610) {
    this.s = s;
    this.shade = s.box(0, 0, W + 40, H + 40, '#0a1820', L.shade);
    this.shade.alpha = 0;
    void s.run(0.2, (k) => { if (this.shade.alive) this.shade.alpha = 0.6 * k; });
    // The shade also keeps taps away from the buttons under it.
    this.shade.onTap(() => undefined);
    const top = height / 2;
    this.parts = [
      s.skin('panel', 0, 0, width, height, L.panel),
      s.skin('banner', 0, top - 4, width - 50, 112, L.panel + 0.2), s.sign(0, top + 2, title, title.length > 16 ? 40 : 50, CREAM, L.panel + 1),
    ];
  }

  text(x: number, y: number, text: string, size: number, color = INK): Actor {
    const a = this.s.text(x, y, text, size, color, L.panel + 1);
    this.parts.push(a);
    return a;
  }
  left(x: number, y: number, text: string, size: number, color = INK): Actor {
    const a = this.s.left(x, y, text, size, color, L.panel + 1);
    this.parts.push(a);
    return a;
  }
  sign(x: number, y: number, text: string, size: number, color = INK): Actor {
    const a = this.s.sign(x, y, text, size, color, L.panel + 1);
    this.parts.push(a);
    return a;
  }
  pic(name: string, x: number, y: number, scale = 1): Actor {
    const a = this.s.pic(name, x, y, L.panel + 1, scale);
    this.parts.push(a);
    return a;
  }
  button(x: number, y: number, w: number, h: number, label: string, color: string, tag: string, fn: () => void): void {
    this.parts.push(...this.s.button(x, y, w, h, label, color, L.panel + 1, tag, fn));
  }
  close(): void {
    for (const a of this.parts) if (a.alive) a.kill();
    void this.s.run(0.15, (k) => { this.shade.alpha = 0.6 * (1 - k); }).then(() => this.shade.kill());
  }
}

