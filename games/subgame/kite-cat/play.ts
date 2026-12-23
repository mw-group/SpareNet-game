// One flight: the finger steers, the valley shows what the rules did.
import type { Actor, Ctx } from '../../../engine/api/core';
import { H, PAL, W } from './look';
import { Panel } from './panel';
import { ROUTES, build, enough, starsFor } from './routes';
import { CEILING, Flight, RINGS, START, hangFish, ridgeAt, type News } from './rules';
import { TEXT, fill, langOf, type Words } from './text';
import { Valley } from './valley';

const STEP = 1 / 60; // longest step of the rules, seconds
const TRACK = { y: H / 2 - 104, w: 420 };
const GAUGE = { x: W / 2 - 26, y: 60, h: 420 };

export interface Saved { stars: number[]; best: number[] }
export const loadSaved = (ctx: Ctx): Saved => ctx.save.get<Saved>('kites', { stars: [], best: [] });

export class Play {
  readonly flight: Flight;
  private valley: Valley;
  private words: Words;
  private bar: Panel;
  private dot: Actor;
  private count: Actor;
  private high: Actor;
  private top: Actor;
  private pass: Actor;
  private note: Actor;
  private plate: Actor;
  private noteLeft = 0;
  private hints: string[];
  private menu: Panel | null = null;
  private want = 0;
  private dive = 0;
  private from: { x: number; y: number } | null = null;
  private keyed = false;
  private after = 0;
  private done = false;
  private readonly need: number;

  constructor(private ctx: Ctx, private level: number, higher = false) {
    const w = (this.words = TEXT[langOf(ctx)]), route = hangFish(build(level));
    this.flight = new Flight(route, START + (higher ? 4 : 0));
    this.need = enough(route);
    this.valley = new Valley(ctx, this.flight, Math.floor(level / 2));
    this.hints = [...(w.hints[level + 1] ?? [])];
    ctx.audio.music('valley', { volume: 0.4 });
    ctx.platform.event('level_start', { level: level + 1 });

    const b = (this.bar = new Panel(ctx, 38, 0)), y = H / 2 - 48;
    b.plate(-50, y, 400, 68, PAL.bar, 22);
    b.dot(-210, y, 25, PAL.side, 1); b.text(-210, y, String(level + 1), 26);
    this.count = b.text(-10, y, fill(w.fish, { a: 0, b: route.fish.length }), 28);
    b.button(W / 2 - 50, y, 80, 68, PAL.bar, () => this.pause());
    for (const d of [-9, 9]) b.plate(W / 2 - 50 + d, y, 8, 26, PAL.paper, 3, 5);
    b.plate(0, TRACK.y, TRACK.w + 40, 26, PAL.bar, 13); b.plate(0, TRACK.y, TRACK.w, 5, '#8c9cd0', 2, 1);
    b.dot(TRACK.w / 2, TRACK.y, 9, PAL.main, 2);
    this.dot = b.dot(0, TRACK.y, 11, PAL.gold, 4);
    // Height at the right edge. Two lines show the ridge ahead: its top and its pass.
    b.plate(GAUGE.x, GAUGE.y, 28, GAUGE.h + 24, PAL.bar, 14); b.plate(GAUGE.x, GAUGE.y, 4, GAUGE.h, '#8c9cd0', 2, 1);
    this.top = b.plate(GAUGE.x, 0, 26, 7, PAL.main, 3, 2); this.pass = b.plate(GAUGE.x, 0, 26, 7, '#3fc46a', 3, 2);
    this.high = b.dot(GAUGE.x, 0, 11, PAL.gold, 4);
    this.plate = b.plate(0, H / 2 - 156, 516, 52, PAL.bar, 18);
    this.note = b.text(0, H / 2 - 156, ' ', 23, PAL.gold);
    this.say(this.hints.shift() ?? '', 4.5);
    this.show();
  }

  private say(text: string, seconds: number): void {
    this.noteLeft = text ? seconds : 0;
    this.plate.visible = this.note.visible = !!text;
    if (text) { this.note.setText(text); this.note.scaleX = this.note.scaleY = Math.min(1, 492 / this.note.width); }
  }
  private tap(): void { this.ctx.audio.play('tap', { volume: 0.7 }); }

  update(dt: number): void {
    const { input } = this.ctx, p = input.pointer, { flight: f } = this;
    this.bar.update(dt);
    if (this.menu) {
      this.menu.update(dt);
      if (p.pressed) this.menu.press(p.x, p.y); else this.menu.keys();
      if (!this.done) return;
    } else if (!this.after) {
      if (input.pressed('pause') || (p.pressed && this.bar.press(p.x, p.y))) { if (!this.menu) this.pause(); return; }
      this.steer();
    }
    if (this.noteLeft > 0 && (this.noteLeft -= dt) <= 0) this.say(this.hints.shift() ?? '', 5);
    // As many steps as the frame needs, all alike and none left over: a rest carried to the next frame shows as a jerk.
    const time = Math.min(dt, 0.1), steps = Math.max(1, Math.ceil(time / STEP - 0.1));
    if (!this.done) for (let k = 0; k < steps; k++) for (const n of f.step(time / steps, this.want, this.after ? 0 : this.dive)) this.hear(n);
    this.valley.update(dt, this.dive);
    this.show();
    if (f.state === 'down' || f.z > f.route.goal + RINGS[2] + 4) {
      if (!this.after) { this.dive = 0; for (const a of this.bar.all) a.visible = false; this.bar.open = false; this.noteLeft = 0; }
      this.after += dt;
      if (!this.done && this.after > 1.7) { this.done = true; void this.result(); }
    }
  }

  /** A drag moves the place to steer to; pulling the finger down dives. The finger may be anywhere. */
  private steer(): void {
    const { input } = this.ctx, p = input.pointer, f = this.flight, dir = (input.down('right') ? 1 : 0) - (input.down('left') ? 1 : 0);
    if (dir) { this.want = f.x + dir * 4; this.keyed = true; }
    else if (this.keyed) { this.keyed = false; this.want = f.x + f.vx * 0.25; }
    let dive = input.down('down') ? 1 : 0;
    if (p.pressed) this.from = { x: p.x, y: p.y };
    if (!p.down) this.from = null;
    if (this.from) {
      this.want += ((p.x - this.from.x) / W) * 20; this.from.x = p.x;
      this.from.y = Math.max(this.from.y, p.y);
      dive = Math.max(dive, Math.min(1, Math.max(0, this.from.y - p.y - 45) / 110));
    }
    this.want = Math.max(-9, Math.min(9, this.want));
    this.dive = dive;
  }

  private hear(n: News): void {
    const { audio } = this.ctx, { flight: f, words: w } = this;
    if (n === 'bump') { audio.play('bump', { volume: 0.7 }); this.valley.burst(8); }
    else if (n === 'warm') audio.play('warm', { volume: 0.55 });
    else if (n === 'cold') audio.play('cold', { volume: 0.45 });
    else if (n === 'fish') { audio.play('fish', { volume: 0.6 }); this.valley.burst(6); this.count.setText(fill(w.fish, { a: f.fish, b: f.route.fish.length })); }
    else { audio.play(f.ring < 3 ? 'win' : 'end', { volume: 0.8 }); if (f.ring < 3) this.valley.burst(26); }
  }

  private show(): void {
    const { flight: f } = this, at = (y: number): number => GAUGE.y - GAUGE.h / 2 + Math.min(1, y / CEILING) * GAUGE.h;
    this.dot.x = -TRACK.w / 2 + Math.min(1, f.z / f.route.goal) * TRACK.w;
    this.high.y = at(f.y);
    const r = this.after ? undefined : f.route.ridges.find((q) => q.z > f.z && q.z < f.z + 80);
    this.top.visible = this.pass.visible = !!r;
    if (r) { this.top.y = at(r.h + 0.7); this.pass.y = at(ridgeAt(r, r.x) + 0.7); }
  }

  pause(): void {
    const { ctx, words: w, level } = this, m = (this.menu = new Panel(ctx));
    this.tap();
    m.plate(0, 0, W * 3, H * 2, '#2a3560b8', 0);
    m.text(0, 190, w.pause, 46);
    m.button(0, 80, 340, 76, PAL.main, () => { this.tap(); m.close(); this.menu = null; this.from = null; }, w.resume, 30);
    m.button(0, -14, 340, 68, PAL.side, () => { this.tap(); ctx.goto('play', { level }); }, w.retry);
    m.button(0, -102, 340, 68, PAL.side, () => { this.tap(); ctx.goto('map'); }, w.home);
  }

  private async result(): Promise<void> {
    const { ctx, words: w, level, flight: f } = this, down = f.state === 'down', ring = down ? f.ring : 3, stars = starsFor(ring, f.fish, this.need);
    const points = stars ? 300 - ring * 100 + f.fish * 50 : 0, saved = loadSaved(ctx), before = saved.best[level] ?? 0, left = f.route.goal - f.z;
    if (points > before) saved.best[level] = points;
    saved.stars[level] = Math.max(saved.stars[level] ?? 0, stars);
    ctx.save.set('kites', saved);
    ctx.platform.rank.submit(saved.best.reduce((a, q) => a + (q ?? 0), 0));
    ctx.platform.event(stars ? 'level_complete' : 'level_fail', { level: level + 1, score: points });
    await ctx.platform.ads.break();
    const m = (this.menu = new Panel(ctx, 50, 0.35)), last = level + 1 >= ROUTES.length, next = !last && (saved.stars[level] ?? 0) > 0, y = 120;
    const head = stars ? (last ? w.end : w.rings[ring]) : !down ? w.past : left > RINGS[2] ? w.early : w.rings[3];
    m.plate(0, y + 65, 480, 360, PAL.bar, 30);
    m.text(0, y + 195, head, head.length > 16 ? 32 : 40, ring === 0 ? PAL.gold : PAL.paper);
    for (let i = 0; i < 3; i++) m.star(-84 + i * 84, y + 122, i === 1 ? 30 : 24, i < stars);
    m.text(0, y + 50, fill(w.fish, { a: f.fish, b: f.route.fish.length }), 28);
    if (!stars && left > RINGS[2]) m.text(0, y + 6, fill(w.left, { n: Math.ceil(left) }), 24, PAL.dim);
    m.text(0, y - 40, points > before ? fill(w.newBest, { n: points }) : before ? fill(w.best, { n: before }) : '', 24, PAL.gold);
    m.text(0, y - 82, stars || next ? '' : w.need, 22, PAL.gold);
    if (next) m.button(0, -226, 360, 76, PAL.main, () => { this.tap(); ctx.goto('play', { level: level + 1 }); }, w.next, 30);
    else if (!stars && ctx.platform.ads.rewardReady) m.button(0, -226, 420, 72, '#c98a1c', async () => {
      m.open = false;
      const seen = await ctx.platform.ads.reward();
      m.open = true;
      if (seen) ctx.goto('play', { level, higher: true });
    }, w.higher, 24);
    m.button(-94, -318, 172, 66, next ? PAL.side : PAL.main, () => { this.tap(); ctx.goto('play', { level }); }, w.retry, 23);
    m.button(94, -318, 172, 66, PAL.side, () => { this.tap(); ctx.goto('map'); }, w.home, 23);
  }
}
