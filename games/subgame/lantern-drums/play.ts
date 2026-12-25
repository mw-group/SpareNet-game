// One song on the screen: the clock drives the lanterns, strokes go to the rules, and what the rules say is seen and heard.
import type { Actor, Ctx } from '../../../engine/api/core';
import type { Fx } from '../../../engine/api/fx';
import type { Bar } from '../../../engine/api/skin';
import { Clock } from './clock';
import { AIR, STREAK } from './effects';
import { GREAT, Round, type Hand, type News } from './judge';
import { dress, plates, words } from './panel';
import type { Saved } from './save';
import { GILT, PAL, W } from './skin';
import { chartOf, SONGS, type Sheet } from './songs';
import { hear } from './sounds';
import { Lane, Place } from './stage';
import { fill, langOf, TEXT, type Words } from './text';

/** `sheets`: what each player strikes, as the platform handed it out. */
export interface Setup { song: number; levels: number[]; sheets: Sheet[] }
/** Seconds from the far end of the rope to the ring, for the three speeds, and what each difficulty makes of it. */
const TRAVEL = [2.6, 2.1, 1.6], QUICKER = [1.1, 1, 0.88];
const HANDS: Hand[] = ['L', 'R'];

/** The words and numbers of one player. */
class Board {
  private score: Actor;
  private left: number;
  private combo: Actor;
  private under: Actor;
  private bar: Bar;
  private greats: Actor[];
  /** How many great lanterns it will be if the player goes on like this. */
  private pace: Actor;
  private paced = 0;
  /** Lanterns gone by one after the other. */
  private lost = 0;
  private said: Record<string, Actor> = {};
  private helps: Record<Hand, { parts: Actor[]; left: number } | null> = { L: null, R: null };
  private tip: Actor | null = null;

  /** `help` names what each hand presses; null for somebody who knows the game. */
  constructor(private ctx: Ctx, private w: Words, readonly round: Round, readonly place: Place, half: number, help: string[] | null) {
    const s = place.size, duo = s < 1;
    this.left = place.cx - half + 24;
    const wide = duo ? 190 : 270;
    this.bar = plates().bar({ x: this.left + wide / 2, y: 242, width: wide, height: duo ? 18 : 22, value: 0, layer: 40 });
    this.greats = GREAT.map((g) => ctx.world.spawn({ x: this.left + wide * g, y: 242, image: 'great-off', size: duo ? { width: 25, height: 30 } : { width: 32, height: 38 }, layer: 42 }));
    this.score = words(ctx, this.left, duo ? 210 : 202, '0', duo ? 26 : 36, { font: 'number', align: 'left', width: 300 });
    this.combo = words(ctx, place.cx, 92, '', 60 * s, { font: 'number', ...GILT });
    this.under = words(ctx, place.cx, 92 - 44 * s, w.combo, 18, { color: PAL.gold });
    this.under.visible = false;
    this.pace = duo ? words(ctx, this.left + wide + 100, 242, '', 16, { color: PAL.gold }) : words(ctx, 296, 242, '', 21, { color: PAL.gold });
    const say: [string, string, string][] = [['perfect', w.perfect, PAL.gold], ['good', w.good, PAL.good], ['miss', w.miss, PAL.miss], ['next', w.next, PAL.paper], ['early', w.early, PAL.miss], ['late', w.late, PAL.miss], ['goodEarly', w.goodEarly, PAL.good], ['goodLate', w.goodLate, PAL.good]];
    for (const [kind, text, color] of say) { const a = (this.said[kind] = words(ctx, 0, 900, text, 31 * s, { color, font: 'title', outline: { color: PAL.ink, width: 4 } }, 41)); a.alpha = 0; }
    if (help) HANDS.forEach((hand, i) => {
      // A finger needs a place to tap; somebody at the keys only needs the name of the key.
      const touch = ctx.input.device === 'touch', x = place.cx + (i ? 1 : -1) * (duo ? 178 : touch ? 330 : 222), y = duo ? -84 : touch ? -110 : -70, r = touch ? (duo ? 42 : 62) : duo ? 27 : 34, color = i ? PAL.right : PAL.left;
      this.helps[hand] = { left: 3, parts: [
        ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: r + 4, color: color + 'a0' }, layer: 20 }), ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: r, color: PAL.ink + 'd8' }, layer: 21 }),
        ...(touch ? [words(ctx, x, y + (duo ? 0 : r * 0.28), i ? w.right : w.left, 26, { color }, 22, r * 1.7), ...(duo ? [] : [words(ctx, x, y - r * 0.3, help[i], 24, {}, 22, r * 1.6)])] : [words(ctx, x, y, help[i], duo ? 24 : 30, { color }, 22, r * 1.5)]),
      ] };
    });
  }

  /** A line above the drum that goes by itself. */
  say(text: string): void {
    this.tip?.kill();
    const a = (this.tip = words(this.ctx, this.place.cx, 128, text, 28 * this.place.size, { color: PAL.gold, outline: { color: PAL.ink, width: 5 } }, 42));
    this.ctx.time.after(3, () => { if (this.tip === a) void a.tween({ alpha: 0 }, 0.4); });
  }

  private word(kind: string, hand: Hand): void {
    const a = this.said[kind], r = this.place.ring(hand), y = r.y + 74 * this.place.size;
    a.x = r.x + (hand === 'L' ? -16 : 16); a.y = y; a.alpha = 1;
    void a.tween({ y: y + 16, alpha: 0 }, 0.5, 'in');
  }

  news(n: News): void {
    const gentle = this.round.level === 0;
    this.place.news(n);
    if (n.kind === 'hit') {
      this.lost = 0;
      this.word(n.grade === 'perfect' ? 'perfect' : Math.abs(n.off) < 0.07 ? 'good' : n.off < 0 ? 'goodEarly' : 'goodLate', n.hand);
      const h = this.helps[n.hand];
      if (h && --h.left <= 0) { this.helps[n.hand] = null; for (const a of h.parts) void a.tween({ alpha: 0 }, 0.4).then(() => a.kill()); }
      this.combo.scaleX = this.combo.scaleY = 1.08;
      void this.combo.tween({ scaleX: 1, scaleY: 1 }, 0.12, 'out');
    } else if (n.kind === 'miss') this.word(n.off === null ? (gentle ? 'next' : 'miss') : n.off < 0 ? 'early' : 'late', n.note.hand === 'R' ? 'R' : 'L');
    if (n.kind === 'miss' && ++this.lost % 4 === 0) this.say(this.w.hint);
    if (n.kind === 'stray' && this.round.combo > 0) return;
    const { combo, score, light } = this.round;
    this.combo.setText(combo >= 5 ? String(combo) : '');
    this.under.visible = combo >= 5;
    this.score.setText(score.toLocaleString('en-US'));
    // Every eight lanterns, so that the words do not change back and forth.
    const { done } = this.round, all = this.round.chart.notes.length;
    if (done >= this.paced + 8) { this.paced = done; const n = GREAT.filter((g) => (light * all) / done >= g).length; this.pace.setText(n ? fill(this.w.pace, n) : ''); }
    this.bar.value = light;
    this.greats.forEach((a, i) => { if (light >= GREAT[i] && !a.state.on) { a.state.on = true; a.setImage('great-on'); } });
  }
}

export class Play {
  readonly rounds: Round[];
  over = false;
  private clock: Clock;
  private lane: Lane;
  private fire: Fx;
  private boards: Board[];
  private wait: Actor | null;
  private stick = 0;
  private told = new Set<string>();
  private busy = false;
  private w: Words;

  constructor(private ctx: Ctx, readonly setup: Setup, private saved: Saved) {
    const w = (this.w = TEXT[langOf(ctx)]), song = SONGS[setup.song], duo = setup.levels.length > 1, half = duo ? W / 4 : W / 2, { device } = ctx.input;
    this.fire = dress(ctx);
    this.lane = new Lane(ctx, setup.levels.length);
    this.fire.emitter(AIR, { x: 0, y: -40, rate: 2, layer: 1 });
    this.rounds = setup.levels.map((l, i) => new Round(chartOf(setup.sheets[i]), l));
    const names = (i: number): string[] => (device === 'touch' ? [w.tap, w.tap] : device === 'pad' ? (i ? ['X', 'A'] : ['X', 'B']) : duo ? [['D', 'F'], ['J', 'K']][i] : ['F', 'J']);
    this.boards = this.rounds.map((r, i) => new Board(ctx, w, r, new Place(ctx, this.fire, duo ? (i ? half : -half) : 0, half, r, TRAVEL[saved.speed] * QUICKER[r.level], this.lane.garland), half, duo || saved.played < 3 ? names(i) : null));
    if (duo) ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 3, height: 540, color: '#ffd25760' }, layer: 1 });
    else if (saved.played < 2) this.boards[0].say(device === 'touch' ? w.tapHere : fill(fill(w.keysHere, names(0)[0]), names(0)[1]));
    if (duo && saved.played < 3) for (const b of this.boards) b.say(w.hint);
    this.wait = words(ctx, 0, 60, w.loading, 24, { color: PAL.dim });
    this.clock = new Clock(ctx, song.id, 0.62);
    ctx.platform.event('level_start', { song: song.id, levels: setup.levels });
  }

  /** Which player struck with which hand in this frame, and how many seconds ago. */
  private strokes(): [who: number, hand: Hand, ago: number][] {
    const { input } = this.ctx, out: [number, Hand, number][] = [], duo = this.rounds.length > 1, pad = input.device === 'pad', x = input.stick('move').x, now = x > 0.5 ? 1 : x < -0.5 ? -1 : 0;
    for (const f of input.pointers) {
      // The pause button has its own corner.
      if (!f.pressed || (f.x > 400 && f.y > 190)) continue;
      const who = duo && f.x >= 0 ? 1 : 0, middle = duo ? (who ? W / 4 : -W / 4) : 0;
      out.push([who, f.x < middle ? 'L' : 'R', input.age()]);
    }
    if (input.pressed('d')) out.push([0, 'L', input.age('d')]);
    if (input.pressed('f')) out.push([0, duo || pad ? 'R' : 'L', input.age('f')]);
    if (input.pressed('j')) out.push([duo ? 1 : 0, duo ? 'L' : 'R', input.age('j')]);
    if (input.pressed('k')) out.push([duo ? 1 : 0, 'R', input.age('k')]);
    if (now && now !== this.stick && (!duo || pad)) out.push([0, now < 0 ? 'L' : 'R', 0]);
    this.stick = now;
    return out;
  }

  private react(i: number, n: News): void {
    const { ctx } = this, b = this.boards[i], { combo } = b.round;
    b.news(n);
    if (n.kind === 'hit') {
      if (n.grade === 'perfect') hear(ctx, 'glow', { volume: 0.5 });
      if (combo % 50 === 0) { ctx.audio.play('streak', { volume: 0.8 }); this.fire.burst(STREAK, b.place.cx, -60, { layer: 13 }); }
    } else if (n.kind === 'both') ctx.audio.play('both', { volume: 0.7 });
    else if (n.kind === 'miss') hear(ctx, 'slip', { volume: 0.35 });
  }

  update(dt: number): void {
    const { ctx, w } = this;
    if (this.over || this.busy) return;
    const raw = this.clock.time;
    const light = this.rounds.reduce((s, r) => s + r.light, 0) / this.rounds.length;
    if (raw === null) { this.strokes(); this.lane.update(dt, light); return; }
    if (this.wait) { this.wait.kill(); this.wait = null; }
    if (this.clock.failed) { void this.fail(); return; }
    if (this.clock.over) { this.over = true; return; }
    if (ctx.input.pressed('pause')) { void this.pause(); return; }
    // The player's own sound may come later than the clock says: everything goes by what he hears.
    const t = raw - this.saved.offset;
    for (const [i, hand, ago] of this.strokes()) {
      hear(ctx, hand === 'L' ? 'skin' : 'rim');
      this.boards[i].place.beat(hand);
      this.react(i, this.rounds[i].strike(hand, t - Math.min(ago, 0.2)));
    }
    this.rounds.forEach((r, i) => { for (const n of r.advance(t)) this.react(i, n); });
    const soon = (at: number): boolean => at > t && at < t + 2.4;
    this.boards.forEach((b, i) => {
      b.place.update(dt, t);
      const { notes, rolls } = b.round.chart, once = (what: string, text: string): void => { if (!this.told.has(what + i)) { this.told.add(what + i); b.say(text); } };
      if (rolls.some((r) => soon(r.t))) once('roll', w.roll);
      else if (notes.some((n) => n.hand === 'B' && soon(n.t))) once('gold', w.gold);
    });
    this.lane.update(dt, light, (Math.max(0, t) * this.setup.sheets[0].bpm) / 60);
  }

  /** Without its song there is nothing to play: say so instead of ending with nothing. */
  private async fail(): Promise<void> {
    this.busy = true;
    const n = await this.ctx.ui.dialog({ title: this.w.failed, text: this.w.failedWhy, buttons: [this.w.retry, this.w.songs] });
    if (n === 0) this.ctx.goto('play', this.setup);
    else this.ctx.goto('songs', this.rounds.length);
  }

  async pause(): Promise<void> {
    if (this.busy || this.over) return;
    this.busy = true;
    const n = await this.ctx.ui.dialog({ title: this.w.pause, buttons: [this.w.resume, this.w.restart, SONGS.length > 1 ? this.w.songs : this.w.change] });
    this.busy = false;
    // Two bars again: what was struck stays struck, and the hands get time to come back.
    if (n === 0) { const [p] = this.setup.sheets; this.clock = this.clock.back((2 * p.beatsPerBar * 60) / p.bpm); }
    if (n === 1) this.ctx.goto('play', this.setup);
    else if (n === 2) this.ctx.goto('songs', this.rounds.length);
  }
  leave(): void { this.clock.stop(); }
}
