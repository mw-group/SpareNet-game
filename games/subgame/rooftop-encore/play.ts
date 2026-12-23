// One dance on the screen: the clock of the song drives rows, strikes and dancer; the rules judge.
import type { Actor, Ctx } from '../../../engine/api/core';
import type { Fx } from '../../../engine/api/fx';
import type { Bar } from '../../../engine/api/skin';
import { Clock } from './clock';
import { Dancer, levelAfter } from './dancer';
import { spark, SWELL } from './effects';
import { Dance, STARS, type Dir, type News } from './judge';
import { dress, plates, words } from './panel';
import type { Saved } from './save';
import { DIRS, GILT, PAL } from './skin';
import { mapOf, rowsOf, sectionAt, SONGS, type SongMap } from './songs';
import { hear } from './sounds';
import { Roof } from './stage';
import { fill, langOf, TEXT, type Words } from './text';

export interface Setup { song: number; level: number; seed: number }
const ROW = -166, LINE = -219, SLOT = 58, PACE = 74;
/** Where fingers press: the four arrows on the left, the strike on the right. */
const PAD = { x: -366, y: -146, step: 66, r: 37 }, HIT = { x: 372, y: -146, r: 66 };
const NAMES = ['left', 'down', 'up', 'right'];
const padAt = (d: Dir): [number, number] => [PAD.x + [-1, 0, 0, 1][d] * PAD.step, PAD.y + [0, -1, 1, 0][d] * PAD.step];

export class Play {
  readonly dance: Dance;
  over = false;
  private clock: Clock;
  private roof: Roof;
  private dancer: Dancer;
  private fire: Fx;
  private map: SongMap;
  private w: Words;
  private busy = false;
  private wait: Actor | null;
  /** Arrows on the screen, plates below, and the two lights that run towards the ring. */
  private tiles: Actor[] = [];
  private shown = -1;
  private runners: Actor[][] = [];
  private ring: Actor;
  private said: Actor;
  private sub: Actor;
  private chain: Actor;
  private score: Actor;
  private bar: Bar;
  private stars: Actor[];
  private tip: Actor | null = null;
  private pads: Actor[] = [];
  private stick = { x: 0, y: 0 };
  private power = 0;
  /** The bar the dancer has been told about last, and what she shall dance next. */
  private told = -1;
  private richness = 1;
  private slipped = false;
  private lost = 0;
  private cheered = 0;

  constructor(private ctx: Ctx, readonly setup: Setup, private saved: Saved) {
    const w = (this.w = TEXT[langOf(ctx)]), song = SONGS[setup.song], { world, input } = ctx, touch = input.device === 'touch';
    this.map = mapOf(song);
    this.dance = new Dance(rowsOf(song, setup.level, setup.seed), setup.level);
    this.fire = dress(ctx);
    this.roof = new Roof(ctx);
    this.roof.look = 0.68;
    this.roof.view(-10, 5.5, 1.45, true);
    this.dancer = new Dancer(this.roof.stage, 'rin', 0, 0, 0, this.map.bpm);
    const sk = plates(), layer = 20;
    sk.panel({ x: 0, y: -191, width: 620, height: 136, style: 'plaque', layer });
    // The line: marks for the four beats on both sides, the ring in the middle where the lights meet.
    world.spawn({ x: 0, y: LINE, shape: { kind: 'rect', width: 508, height: 3, color: '#6a72b880', radius: 1 }, layer: layer + 1 });
    for (const s of [-1, 1]) for (let i = 1; i < 4; i++) world.spawn({ x: s * i * PACE, y: LINE, shape: { kind: 'rect', width: 2, height: 12, color: '#8f98e0a0' }, layer: layer + 1 });
    this.ring = world.spawn({ x: 0, y: LINE, shape: { kind: 'circle', radius: 17, color: PAL.cyan }, layer: layer + 2 });
    world.spawn({ x: 0, y: LINE, shape: { kind: 'circle', radius: 13, color: PAL.ink }, layer: layer + 3 });
    for (let k = 0; k < 2; k++) this.runners.push([-1, 1].map(() => { const a = world.spawn({ x: 0, y: LINE, shape: { kind: 'rect', width: 9, height: 24, color: '#ffffff', radius: 4 }, layer: layer + 4 }); a.visible = false; return a; }));
    for (let i = 0; i < 8; i++) { const a = world.spawn({ x: 0, y: ROW, image: 'done-0', size: { width: 54, height: 54 }, layer: layer + 3 }); a.visible = false; this.tiles.push(a); }
    // Over the arrows for the thumb, which take the place beside the shoes.
    if (touch) this.sayAt = -8;
    this.said = words(ctx, -212, this.sayAt, '', 40, { font: 'title', outline: { color: '#160b3a', width: 6 } }, 42);
    this.sub = words(ctx, -212, this.sayAt - 30, '', 18, { color: PAL.paper }, 42);
    this.chain = words(ctx, 330, 40, '', 58, { font: 'number', ...GILT }, 41);
    this.score = words(ctx, -456, 204, '0', 34, { font: 'number', align: 'left', width: 260 });
    this.bar = sk.bar({ x: -326, y: 240, width: 260, height: 18, value: 0, layer: 40 });
    this.stars = STARS.map((s) => world.spawn({ x: -456 + 260 * s, y: 240, image: 'star-off', size: { width: 34, height: 34 }, layer: 42 }));
    if (touch) this.fingers();
    if (saved.played < 3) this.tell(touch ? w.howTouch : input.device === 'pad' ? w.howPad : w.howKeys, 7);
    this.wait = words(ctx, 0, 60, w.loading, 24, { color: PAL.dim });
    this.clock = new Clock(ctx, song.id, 0.72);
    ctx.platform.event('level_start', { song: song.id, level: setup.level });
  }

  private sayAt = -78;

  private fingers(): void {
    const { world } = this.ctx;
    this.sayAt = -8;
    for (const d of [0, 1, 2, 3] as Dir[]) { const [x, y] = padAt(d); this.pads.push(world.spawn({ x, y, image: 'arrow-' + d, size: { width: PAD.r * 2, height: PAD.r * 2 }, layer: 30 })); }
    this.pads.push(world.spawn({ x: HIT.x, y: HIT.y, shape: { kind: 'circle', radius: HIT.r, color: '#ff4faecc' }, layer: 30 }));
    world.spawn({ x: HIT.x, y: HIT.y, shape: { kind: 'circle', radius: HIT.r - 6, color: '#3a1050e6' }, layer: 31 });
    words(this.ctx, HIT.x, HIT.y, this.w.hit, 24, { color: '#ffffff' }, 32, HIT.r * 1.6);
  }

  /** A line of help over the row that goes by itself. */
  private tell(text: string, seconds = 3.5): void {
    this.tip?.kill();
    const a = (this.tip = words(this.ctx, 0, 176, text, 23, { color: PAL.gold, outline: { color: PAL.ink, width: 5 } }, 43, 560));
    this.ctx.time.after(seconds, () => { if (this.tip === a) { this.tip = null; void a.tween({ alpha: 0 }, 0.4).then(() => a.kill()); } });
  }

  /** What was pressed in this frame: arrows, or the strike with the seconds since the finger came down. */
  private presses(): { dirs: Dir[]; strike: number | null } {
    const { input } = this.ctx, dirs: [Dir, number][] = [];
    let strike: number | null = input.pressed('hit') ? input.age('hit') : null;
    for (const d of [0, 1, 2, 3] as Dir[]) if (input.pressed(NAMES[d])) dirs.push([d, input.age(NAMES[d])]);
    if (input.device === 'pad') {
      const s = input.stick('move'), x = Math.abs(s.x) > 0.55 && Math.abs(s.x) >= Math.abs(s.y) ? Math.sign(s.x) : 0, y = !x && Math.abs(s.y) > 0.55 ? Math.sign(s.y) : 0;
      if (x && x !== this.stick.x) dirs.push([x < 0 ? 0 : 3, 0]);
      if (y && y !== this.stick.y) dirs.push([y < 0 ? 1 : 2, 0]);
      this.stick = { x, y };
    }
    if (this.pads.length || input.device === 'touch') {
      if (!this.pads.length) this.fingers();
      for (const f of input.pointers) {
        if (!f.pressed || (f.x > 390 && f.y > 190)) continue;
        if (f.x > 120) { strike = input.age(); this.press(this.pads[4]); continue; }
        if (f.x > -210) continue;
        // The nearest of the four, so that a thumb need not look.
        const x = f.x - PAD.x, y = f.y - PAD.y, d: Dir = Math.abs(x) > Math.abs(y) ? (x < 0 ? 0 : 3) : y < 0 ? 1 : 2;
        dirs.push([d, input.age()]); this.press(this.pads[d]);
      }
    }
    return { dirs: dirs.sort((a, b) => b[1] - a[1]).map((d) => d[0]), strike };
  }
  private press(a: Actor): void { a.scaleX = a.scaleY = 0.9; void a.tween({ scaleX: 1, scaleY: 1 }, 0.14, 'out'); }

  /** Lays out the present row. */
  private lay(): void {
    const { dance } = this, row = dance.row;
    if (dance.index !== this.shown) {
      this.shown = dance.index;
      this.tiles.forEach((a, i) => {
        a.visible = !!row && i < row.keys.length;
        if (row && a.visible) { a.x = (i - (row.keys.length - 1) / 2) * SLOT; a.setImage('arrow-' + row.keys[i]); a.alpha = 0; a.scaleX = a.scaleY = 0.86; void a.tween({ alpha: 1, scaleX: 1, scaleY: 1 }, 0.16, 'out'); }
      });
    }
  }

  private news(n: News, beat: number): void {
    const { ctx, w, dance } = this;
    if (n.kind === 'step') {
      const a = this.tiles[n.at - 1];
      a.setImage('done-' + n.row.keys[n.at - 1]);
      this.fire.burst(spark(DIRS[n.row.keys[n.at - 1]]), a.x, a.y, { layer: 26 });
      ctx.audio.play('press' + Math.min(8, n.at + 8 - n.row.keys.length), { volume: 0.5 });
    } else if (n.kind === 'slip') {
      ctx.audio.play('slip', { volume: 0.45 });
      if (n.back) n.row.keys.forEach((k, i) => this.tiles[i].setImage('arrow-' + k));
      if (dance.count.perfect + dance.count.good < 2) this.tell(n.back ? w.again1 : w.wrong);
    } else if (n.kind === 'grade') {
      const g = n.grade, color = { perfect: '#ffffff', good: PAL.good, fair: PAL.fair, miss: PAL.miss }[g];
      this.said.kill(); this.sub.kill();
      const text = g === 'miss' ? (n.why === 'none' && this.setup.level === 0 ? w.next : w.miss) : w[g];
      this.said = words(ctx, -212, this.sayAt, text, g === 'perfect' ? 44 : 36, g === 'perfect' ? { font: 'title', ...GILT, outline: { color: '#a01468', width: 6 } } : { font: 'title', color, outline: { color: '#160b3a', width: 6 } }, 42, 184);
      this.sub = words(ctx, -212, this.sayAt - 30, g === 'perfect' ? '' : g === 'miss' ? { none: '', unfinished: w.unfinished, early: w.early, late: w.late }[n.why] : n.why === 'early' ? w.early : w.late, 18, { color: PAL.paper }, 42);
      const said = this.said, sub = this.sub;
      said.scaleX = said.scaleY = 0.9;
      void said.tween({ scaleX: 1, scaleY: 1 }, 0.14, 'back');
      ctx.time.after(0.75, () => { if (said.alive) void said.tween({ alpha: 0 }, 0.3); if (sub.alive) void sub.tween({ alpha: 0 }, 0.3); });
      if (g === 'perfect') hear(ctx, 'perfect', { volume: 0.75 }); else ctx.audio.play(g, { volume: g === 'good' ? 0.65 : 0.5 });
      if (g !== 'miss') { this.lost = 0; this.fire.burst(SWELL[g], 0, LINE, { layer: 25 }); } else if (++this.lost % 3 === 0) this.tell(n.why === 'none' || n.why === 'unfinished' ? (ctx.input.device === 'touch' ? w.howTouch : w.howKeys) : w.listen, 5);
      this.chain.setText(dance.perfects >= 2 ? '×' + dance.perfects : '');
      if (dance.perfects >= 2) { this.chain.scaleX = this.chain.scaleY = 1.15; void this.chain.tween({ scaleX: 1, scaleY: 1 }, 0.2, 'out'); }
      if (g === 'perfect' && [3, 6, 10, 16].includes(dance.perfects)) ctx.audio.play('streak' + ([3, 6, 10, 16].indexOf(dance.perfects) + 1), { volume: 0.7 });
      if (dance.perfects >= 6 && dance.perfects >= this.cheered + 6) { this.cheered = dance.perfects; hear(ctx, 'cheer', { volume: 0.6 }); }
      if (g !== 'perfect') this.cheered = 0;
      this.richness = levelAfter(g, dance.perfects, dance.chain);
      this.slipped = g === 'miss';
      this.score.setText(dance.score.toLocaleString('en-US'));
      this.bar.value = dance.shine;
      this.stars.forEach((a, i) => { if (dance.shine >= STARS[i] && !a.state.on) { a.state.on = true; a.setImage('star-on'); this.press(a); } });
      if (n.index === dance.rows.length - 1) this.dancer.pose(beat);
    }
  }

  /** The two lights: `left` beats until they meet in the ring. */
  private lights(k: number, left: number | null): void {
    const show = left !== null && left < 3.6 && left > -0.35;
    this.runners[k].forEach((a, i) => { a.visible = show; if (show) { a.x = (i ? 1 : -1) * Math.max(0, left!) * PACE; a.alpha = left! < 0 ? 1 + left! / 0.35 : Math.min(1, (3.6 - left!) * 2.2) * (k ? 0.55 : 1); } });
  }

  update(dt: number): void {
    const { ctx, dance, map } = this;
    if (this.over || this.busy) return;
    const raw = this.clock.time;
    if (raw === null) { this.presses(); this.dancer.update(0); this.roof.update(dt, null, 0); return; }
    if (this.wait) { this.wait.kill(); this.wait = null; }
    if (this.clock.failed) { void this.fail(); return; }
    if (this.clock.over) { this.over = true; return; }
    if (ctx.input.pressed('pause')) { void this.pause(); return; }
    // The player's own sound may come later than the clock says: everything goes by what he hears.
    const t = raw - this.saved.offset, one = 60 / map.bpm, beat = t / one;
    const { dirs, strike } = this.presses();
    for (const d of dirs) { const n = dance.press(d); if (n) this.news(n, beat); }
    if (strike !== null) { const n = dance.strike(t - Math.min(strike, 0.2)); if (n.kind !== 'idle' || dance.at) this.news(n, beat); }
    for (const n of dance.advance(t)) this.news(n, beat);
    this.lay();
    this.lights(0, dance.row ? (dance.row.t - t) / one : null);
    const after = dance.rows[dance.index + 1];
    this.lights(1, after ? (after.t - t) / one : null);
    const near = dance.row ? Math.max(0, 1 - Math.abs(dance.row.t - t) / (one * 0.5)) : 0;
    this.ring.scaleX = this.ring.scaleY = 1 + near * 0.18;

    // The dancer: at the beginning of every bar she hears what to dance next.
    const bar = Math.floor((beat + 0.12) / 4);
    if (bar !== this.told && bar >= 0 && bar < map.last) {
      this.told = bar;
      const s = sectionAt(map, bar);
      if (bar < 2) this.dancer.next(bar * 4, bar ? 1 : 0, 'cool');
      else if (this.slipped) this.dancer.slip(bar * 4);
      else this.dancer.next(bar * 4, Math.max(1, this.richness), s.feel);
      this.slipped = false;
      if (bar % 4 === 0) { const k = (bar / 4) % 6; this.roof.view([-8, 14, -22, 6, 26, -14][k], [5.4, 5.1, 5.5, 4.9, 5.4, 5.0][k] - this.power * 0.15, [1.5, 1.1, 1.9, 1.35, 0.8, 1.6][k]); }
    }
    if (bar >= map.last && this.told !== 999) { this.told = 999; if (!dance.rows[dance.rows.length - 1]?.grade) this.dancer.pose(map.last * 4); this.roof.view(4, 5.0, 1.2); }
    this.power += (Math.min(1, dance.perfects / 8 + dance.chain / 40) - this.power) * Math.min(1, dt * 0.8);
    this.dancer.update(beat);
    this.roof.update(dt, beat, this.power);
  }

  /** Without its song there is nothing to dance to: say so instead of ending with nothing. */
  private async fail(): Promise<void> {
    this.busy = true;
    const n = await this.ctx.ui.dialog({ title: this.w.failed, text: this.w.failedWhy, buttons: [this.w.retry, this.w.menu], back: 1 });
    this.ctx.goto(n === 0 ? 'play' : 'songs', this.setup);
  }

  async pause(): Promise<void> {
    if (this.busy || this.over) return;
    this.busy = true;
    const { ctx, w } = this, touch = ctx.input.device === 'touch';
    const n = await ctx.ui.dialog({ title: w.pause, text: (touch ? w.howTouch : ctx.input.device === 'pad' ? w.howPad : w.howKeys).replace(/([。，,]) ?/, '$1\n'), buttons: [w.resume, w.restart, w.menu], back: 0 });
    this.busy = false;
    // Two bars again: what was danced stays, and the hands get time to come back.
    if (n === 0) { this.clock = this.clock.back((8 * 60) / this.map.bpm); this.told = -1; }
    else ctx.goto(n === 1 ? 'play' : 'songs', this.setup);
  }
  leave(): void { this.clock.stop(); }
}
