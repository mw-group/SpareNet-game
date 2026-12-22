// One race: the finger steers, pilots steer the others, the water shows what the rules did.
import type { Actor, Ctx } from '../../../engine/api/core';
import { H, PAL, TEAM, W } from './look';
import { Panel } from './panel';
import { Pilot, Race, type News } from './rules';
import { STREAMS, build, rivals, starsFor } from './streams';
import { TEXT, langOf, type Words } from './text';
import { Water } from './water';

const STEP = 1 / 60; // longest step of the rules, seconds
const TRACK = { x: 0, y: H / 2 - 104, w: 420 };

export interface Saved { stars: number[]; best: number[] }
export const loadSaved = (ctx: Ctx): Saved => ctx.save.get<Saved>('streams', { stars: [], best: [] });
export const clock = (t: number): string => { const n = Math.round(t * 10) / 10; return `${Math.floor(n / 60)}:${String(Math.floor(n % 60)).padStart(2, '0')}.${Math.floor((n * 10) % 10)}`; };

export class Play {
  readonly race: Race;
  readonly pilots: Pilot[];
  private water: Water;
  private words: Words;
  private bar: Panel;
  private place: Actor;
  private dots: Actor[] = [];
  private gauge: Actor;
  private drop: Actor;
  private big: Actor;
  private note: Actor;
  private plate: Actor;
  private noteLeft = 0;
  private menu: Panel | null = null;
  private want: number;
  private from: number | null = null;
  private keyed = false;
  /** Seconds until the start. */
  private count = 3.4;
  private said = 4;
  private shown = 0;
  private after = 0;
  private done = false;
  private damp = false;
  private hints: string[];
  private rows: { all: Actor[]; time: Actor }[] = [];
  private top = 0;

  constructor(private ctx: Ctx, private level: number, wax = false) {
    const w = (this.words = TEXT[langOf(ctx)]), stream = build(level), { random } = ctx;
    this.race = new Race(stream);
    this.race.boats[0].wax = wax;
    this.pilots = rivals(STREAMS[level].skill).map((n) => new Pilot(n, () => random.next()));
    this.water = new Water(ctx, stream, Math.floor(level / 2), this.race);
    this.want = this.race.boats[0].x;
    this.hints = [...(wax ? [w.waxed] : []), ...(w.hints[level + 1] ?? [])];
    ctx.audio.music('stream', { volume: 0.42 });
    ctx.platform.event('level_start', { level: level + 1 });

    const b = (this.bar = new Panel(ctx, 38, 0)), top = H / 2 - 48;
    b.plate(-50, top, 400, 68, PAL.bar, 22);
    b.dot(-210, top, 25, PAL.side, 1); b.text(-210, top, String(level + 1), 26);
    this.place = b.text(-100, top, w.place[3], 28);
    // The gauge: how wet the paper is.
    b.plate(76, top, 126, 20, '#0d2733', 10, 2);
    this.gauge = b.plate(76, top, 122, 16, PAL.wet, 8, 3);
    this.drop = b.dot(-8, top - 4, 11, PAL.wet, 4); b.plate(-8, top + 6, 12, 12, PAL.wet, 2, 4).angle = 45;
    b.button(W / 2 - 50, top, 80, 68, PAL.bar, () => this.pause());
    for (const d of [-9, 9]) b.plate(W / 2 - 50 + d, top, 8, 26, PAL.paper, 3, 5);
    b.plate(TRACK.x, TRACK.y, TRACK.w + 40, 26, PAL.bar, 13); b.plate(TRACK.x, TRACK.y, TRACK.w, 5, '#6fa3b3', 2, 1);
    [3, 2, 1, 0].forEach((i) => { this.dots[i] = b.dot(0, TRACK.y, i ? 8 : 11, TEAM[i], i ? 3 : 5); });
    this.dots.push(b.dot(0, TRACK.y, 13, PAL.paper, 4));
    this.big = b.text(0, 150, ' ', 110);
    this.plate = b.plate(0, H / 2 - 156, 516, 52, PAL.bar, 18);
    this.note = b.text(0, H / 2 - 156, ' ', 24, PAL.gold);
    this.say(this.hints.shift() ?? '', 4.5);
    this.show();
  }

  private say(text: string, seconds: number): void {
    this.noteLeft = text ? seconds : 0;
    this.plate.visible = this.note.visible = !!text;
    if (text) this.note.setText(text);
  }
  private tap(): void { this.ctx.audio.play('tap', { volume: 0.7 }); }

  update(dt: number): void {
    const { input, audio } = this.ctx, p = input.pointer, { race } = this, me = race.boats[0];
    this.bar.update(dt);
    if (this.menu) {
      this.menu.update(dt);
      if (p.pressed) this.menu.press(p.x, p.y); else this.menu.keys();
      if (!this.done) return;
    } else if (!me.time) {
      if (input.pressed('pause') || (p.pressed && this.bar.press(p.x, p.y))) { if (!this.menu) this.pause(); return; }
      this.steer();
    }
    if (this.noteLeft > 0 && (this.noteLeft -= dt) <= 0) { const next = this.hints.shift(); this.say(next ?? '', 5); }
    if (this.count > -0.8) {
      this.count -= dt;
      const n = Math.ceil(this.count);
      if (n !== this.said && n <= 3) { this.said = n; if (n >= 0) { audio.play(n > 0 ? 'ready' : 'go', { volume: 0.7 }); this.big.setText(n > 0 ? String(n) : this.words.go); } }
      this.big.visible = this.count <= 3 && this.count > -0.8;
      this.big.scaleX = this.big.scaleY = n > 0 ? 0.8 + (this.count - n + 1) * 0.4 : 0.75;
    }
    if (this.count <= 0) {
      // As many steps as the frame needs, all alike and none left over: a rest carried to the next frame shows as a jerk.
      const time = Math.min(dt, 0.1), steps = Math.max(1, Math.ceil(time / STEP - 0.1)), step = time / steps;
      for (let k = 0; k < steps; k++) {
        const wants = [this.want, ...this.pilots.map((q, i) => q.think(race, i + 1, step))];
        for (const n of race.step(step, wants)) { this.hear(n); if (n.what === 'finish' && this.rows.length) this.list(); }
      }
    }
    if (me.time) this.after += dt;
    this.water.update(dt, [false, ...this.pilots.map((q) => q.dreaming > 0)], 0, Math.min(1, this.after / 2.5) ** 2 * 0.8);
    this.show();
    if (me.time && !this.done && this.after > 2.4) { this.done = true; void this.result(); }
  }

  /** A drag moves the place the boat steers to; the finger may be anywhere. */
  private steer(): void {
    const { input } = this.ctx, p = input.pointer, me = this.race.boats[0], dir = (input.down('right') ? 1 : 0) - (input.down('left') ? 1 : 0);
    if (dir) { this.want = me.x + dir * 3; this.keyed = true; this.from = null; }
    else if (this.keyed) { this.keyed = false; this.want = me.x + me.vx * 0.2; }
    if (p.pressed) this.from = p.x;
    if (!p.down) this.from = null;
    if (this.from !== null) { this.want += ((p.x - this.from) / W) * 12; this.from = p.x; }
    this.want = Math.max(-5, Math.min(5, this.want));
  }

  private hear(n: News): void {
    const { audio } = this.ctx, b = this.race.boats[n.boat], me = this.race.boats[0], mine = n.boat === 0 || (n.what === 'knock' && n.other === 0), far = Math.abs(b.s - me.s);
    if (far > 40) return;
    const loud = mine ? 0.8 : Math.max(0.05, 0.3 - far * 0.01);
    if (n.what === 'bump' || n.what === 'bank') {
      audio.play('bump', { volume: loud }); this.water.splash(b.s, b.x, mine ? 14 : 8, 1);
      if (mine) this.water.stage.view.shake(0.07, 0.2);
      const duck = this.race.stream.bars.some((o) => o.kind === 'duck' && Math.abs(o.s - b.s) < 2.5);
      if (duck) audio.play('quack', { volume: loud });
    } else if (n.what === 'splash') { audio.play('splash', { volume: loud }); this.water.splash(b.s, b.x, 14, 1); }
    else if (n.what === 'glide') audio.play('glide', { volume: loud });
    else if (n.what === 'pad') audio.play('pad', { volume: loud });
    else if (n.what === 'knock') audio.play('knock', { volume: loud });
    else if (mine) { audio.play(this.race.order[0] === 0 ? 'win' : 'end', { volume: 0.85 }); for (const a of this.bar.all) a.visible = false; this.bar.open = false; this.noteLeft = 0; }
  }

  private show(): void {
    const { race, words: w } = this, me = race.boats[0], at = race.order.indexOf(0) + 1, { audio } = this.ctx;
    if (at !== this.shown) {
      if (this.shown && !me.time && race.time > 1.5) audio.play(at < this.shown ? 'up' : 'down', { volume: 0.4 });
      this.shown = at; this.place.setText(w.place[at - 1]);
    }
    if (me.wet > 0.3) this.damp = true; else if (this.damp && me.wet < 0.05) { this.damp = false; audio.play('dry', { volume: 0.5 }); }
    const wide = Math.max(0.02, me.wet);
    this.gauge.scaleX = wide; this.gauge.x = 76 - 61 + 61 * wide;
    this.drop.scaleX = this.drop.scaleY = 1 + (me.wet > 0.6 ? Math.sin(race.time * 9) * 0.15 : 0);
    race.boats.forEach((b, i) => { this.dots[i].x = TRACK.x - TRACK.w / 2 + Math.min(1, b.s / race.stream.finish) * TRACK.w; });
    this.dots[4].x = this.dots[0].x;
  }

  pause(): void {
    const { ctx, words: w, level } = this, m = (this.menu = new Panel(ctx));
    this.tap();
    m.plate(0, 0, W * 3, H * 2, '#173a4ab8', 0);
    m.text(0, 190, w.pause, 46);
    m.button(0, 80, 340, 76, PAL.main, () => { this.tap(); m.close(); this.menu = null; this.from = null; }, w.resume, 30);
    m.button(0, -14, 340, 68, PAL.side, () => { this.tap(); ctx.goto('play', { level }); }, w.retry);
    m.button(0, -102, 340, 68, PAL.side, () => { this.tap(); ctx.goto('map'); }, w.home);
  }

  private list(): void {
    this.race.order.forEach((i, k) => {
      const row = this.rows[i], b = this.race.boats[i];
      for (const a of [...row.all, row.time]) a.y = this.top - k * 44;
      row.time.setText(b.time ? clock(b.time) : this.words.racing);
    });
  }

  private async result(): Promise<void> {
    const { ctx, words: w, level, race } = this, me = race.boats[0], place = race.order.indexOf(0) + 1, saved = loadSaved(ctx), before = saved.best[level] ?? 0, stars = Math.max(0, starsFor(place));
    const time = Math.round(me.time * 100) / 100, better = !before || time < before;
    if (better) saved.best[level] = time;
    saved.stars[level] = Math.max(saved.stars[level] ?? 0, stars);
    ctx.save.set('streams', saved);
    // Points: metres in ten seconds on every stream, added up.
    ctx.platform.rank.submit(saved.best.reduce((a, t, i) => a + (t ? Math.round(((STREAMS[i].row.split(' ').length * 40 - 20) / t) * 10) : 0), 0));
    ctx.platform.event(stars ? 'level_complete' : 'level_fail', { level: level + 1, score: place });
    await ctx.platform.ads.break();
    const m = (this.menu = new Panel(ctx, 50, 0.35)), last = level + 1 >= STREAMS.length, next = !last && (saved.stars[level] ?? 0) > 0, y = 90;
    m.plate(0, y + 80, 480, 470, PAL.bar, 30);
    m.text(0, y + 270, last && stars ? w.end : w.place[place - 1], last && stars ? 32 : 44, place === 1 ? PAL.gold : PAL.paper);
    for (let i = 0; i < 3; i++) m.star(-84 + i * 84, y + 205, i === 1 ? 30 : 24, i < stars);
    // Those who are still on the way get their time, and perhaps another place, when they arrive.
    m.plate(0, y + 140 - (place - 1) * 44, 440, 42, PAL.side, 12, 1);
    for (let k = 0; k < 4; k++) m.text(-200, y + 140 - k * 44, String(k + 1), 24, PAL.dim, 'left');
    this.rows = race.boats.map((_, i) => ({ all: [m.dot(-160, 0, 10, TEAM[i], 4), m.text(-136, 0, w.crew[i], 24, PAL.paper, 'left')], time: m.text(150, 0, w.racing, 24) }));
    this.top = y + 140;
    this.list();
    m.text(0, y - 58, better && before ? w.newBest : before ? `${w.record} ${clock(before)}` : '', 22, PAL.gold);
    m.text(0, y - 110, stars || next ? '' : w.again, 22, PAL.gold);
    if (next) m.button(0, -226, 360, 76, PAL.main, () => { this.tap(); ctx.goto('play', { level: level + 1 }); }, w.next, 30);
    else if (place > 1 && ctx.platform.ads.rewardReady) m.button(0, -226, 420, 72, '#c98a1c', async () => {
      m.open = false;
      const seen = await ctx.platform.ads.reward();
      m.open = true;
      if (seen) ctx.goto('play', { level, wax: true });
    }, w.wax, 24);
    m.button(-94, -318, 172, 66, next ? PAL.side : PAL.main, () => { this.tap(); ctx.goto('play', { level }); }, w.retry, 23);
    m.button(94, -318, 172, 66, PAL.side, () => { this.tap(); ctx.goto('map'); }, w.home, 23);
  }
}
