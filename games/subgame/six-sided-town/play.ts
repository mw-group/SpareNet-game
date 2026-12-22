// One town: fingers and keys go to the rules, the globe shows what the rules did.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Globe } from './globe';
import { LEVELS, marks, starsFor } from './levels';
import { H, PAL, W } from './look';
import { Panel } from './panel';
import { NORMALS, Town, minus, type V } from './rules';
import type { Frame } from './space';
import { TEXT, langOf, type Words } from './text';

export interface Saved { best: number[]; stars: number[] }
export const loadSaved = (ctx: Ctx): Saved => ctx.save.get<Saved>('towns', { best: [], stars: [] });
/** Towns that may be played: three unsolved ones at a time, so that nobody is stuck at one. */
export function openTowns(s: Saved): number { let free = 3, i = 0; while (i < LEVELS.length && (s.stars[i] || free-- > 0)) i++; return i; }

const SWIPE = 26; // how far a finger moves for one step
const wayOf = (v: V): number => NORMALS.findIndex((n) => n.every((x, i) => x === v[i]));

export class Play {
  readonly town: Town;
  readonly globe: Globe;
  private words: Words;
  private bar: Panel;
  private count: Actor;
  private stars: Actor[][] = [];
  private note: Actor;
  private plate: Actor;
  private noteLeft = 0;
  private menu: Panel | null = null;
  private faces: Frame[] = [];
  private from: { x: number; y: number } | null = null;
  /** The way a finger or key asks for, on the screen: right, left, up, down. */
  private want: 0 | 1 | 2 | 3 | null = null;
  private hold: 0 | 1 | 2 | 3 | null = null;
  private held = 0;
  private script: number[] = [];
  private helped = false;
  private over = -1;
  private last = { x: 0, y: 0 };

  constructor(private ctx: Ctx, private level: number, help = false) {
    const w = (this.words = TEXT[langOf(ctx)]), def = LEVELS[level];
    this.town = new Town(def);
    this.globe = new Globe(ctx, this.town, def.size, Math.floor(level / 6));
    ctx.audio.music('town', { volume: 0.4 });
    ctx.platform.event('level_start', { level: level + 1 });
    const b = (this.bar = new Panel(ctx, 38, 0)), top = H / 2 - 52;
    b.plate(-50, top, 400, 76, PAL.bar, 22);
    b.dot(-206, top, 27, PAL.side, 1); b.text(-206, top, String(level + 1), 28);
    b.text(-118, top + 17, w.steps, 17, PAL.dim);
    this.count = b.text(-118, top - 12, '0', 34);
    marks(level).forEach((m, i) => {
      const x = -30 + i * 78, before = b.all.length;
      b.star(x, top + 13, 13, true);
      this.stars.push(b.all.slice(before));
      b.text(x, top - 20, `≤${m}`, 18, PAL.dim);
    });
    b.button(W / 2 - 50, top, 80, 76, PAL.bar, () => this.pause());
    for (const d of [-9, 9]) b.plate(W / 2 - 50 + d, top, 8, 28, PAL.paper, 3, 5);
    // Undo, look round, start over.
    const low = -H / 2 + 62;
    b.button(-150, low, 124, 84, PAL.side, () => this.undo(), '↶', 46);
    b.button(0, low, 124, 84, PAL.side, () => this.look());
    b.plate(0, low, 58, 34, PAL.paper, 17, 4); b.dot(0, low, 13, PAL.ink, 5); b.dot(4, low + 4, 4, PAL.paper, 6);
    b.button(150, low, 124, 84, PAL.side, () => this.again(), '↻', 46);
    this.plate = b.plate(0, H / 2 - 128, 516, 52, PAL.bar, 18);
    this.note = b.text(0, H / 2 - 128, ' ', 23, PAL.gold);
    this.say('');
    if (help) { this.helped = true; const all = [...def.answer].map(Number); this.script = all.slice(0, Math.ceil(all.length / 2)); }
    else if (w.hints[level + 1]) this.say(w.hints[level + 1], 14);
  }

  private say(text: string, seconds = 0): void {
    this.noteLeft = seconds;
    this.plate.visible = this.note.visible = !!text;
    if (text) this.note.setText(text);
  }
  private tap(): void { this.ctx.audio.play('tap', { volume: 0.7 }); }

  update(dt: number): void {
    const { input } = this.ctx, p = input.pointer, { globe } = this;
    this.bar.update(dt);
    if (this.noteLeft > 0 && (this.noteLeft -= dt) <= 0) this.say('');
    if (this.menu) {
      this.menu.update(dt);
      if (p.pressed) this.menu.press(p.x, p.y); else this.menu.keys();
      if (this.over >= 0) globe.update(dt);
      return;
    }
    if (this.over >= 0) {
      this.over += dt;
      globe.update(dt);
      if (this.over > 1.7) void this.result();
      return;
    }
    if (input.pressed('pause')) { this.pause(); return; }
    const onButton = p.pressed && this.bar.press(p.x, p.y);
    if (this.menu) return;
    if (!onButton) this.finger(dt);
    if (input.pressed('undo')) this.undo();
    if (input.pressed('look')) this.look();
    if (input.pressed('again')) { this.again(); return; }
    this.go();
    globe.update(dt);
  }

  /** Swipe for a step, keep holding to go on. The place where the finger turns becomes the new middle. */
  private finger(dt: number): void {
    const { input } = this.ctx, p = input.pointer, keys = ['right', 'left', 'up', 'down'], { globe } = this;
    if (globe.loose) {
      const kx = (input.down('right') ? 1 : 0) - (input.down('left') ? 1 : 0), ky = (input.down('up') ? 1 : 0) - (input.down('down') ? 1 : 0);
      if (kx || ky) globe.drag(-kx * dt * 2, -ky * dt * 2);
      if (p.pressed) this.from = { x: p.x, y: p.y };
      else if (p.down && this.from) globe.drag((p.x - this.last.x) * 0.0085, (p.y - this.last.y) * 0.0085);
      this.last = { x: p.x, y: p.y };
      if (!p.down) this.from = null;
      return;
    }
    let hold: 0 | 1 | 2 | 3 | null = null;
    keys.forEach((k, i) => { if (input.pressed(k)) { this.want = i as 0; this.held = 0; } if (input.down(k)) hold = i as 0; });
    if (p.pressed) this.from = { x: p.x, y: p.y };
    if (!p.down) this.from = null;
    if (this.from) {
      const dx = p.x - this.from.x, dy = p.y - this.from.y, far = Math.max(Math.abs(dx), Math.abs(dy));
      if (far > SWIPE) {
        const way = (Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 0 : 1) : dy > 0 ? 2 : 3) as 0;
        if (way !== this.hold) { this.want = way; this.held = 0; }
        hold = way;
        // The middle follows the finger, so that a short turn back is enough for the other way.
        const k = 1 - (SWIPE + 1) / far;
        this.from = { x: this.from.x + dx * k, y: this.from.y + dy * k };
      } else hold = this.hold;
    }
    this.hold = hold;
    if (hold === null) this.held = 0; else this.held += dt;
  }

  private go(): void {
    const { globe, town } = this;
    if (globe.busy) return;
    if (town.done) { this.finish(); return; }
    if (this.script.length) { this.act(this.script.shift()!); if (!this.script.length) this.say(this.words.hintOn, 5); return; }
    let ask = this.want;
    if (ask === null && this.hold !== null && this.held > 0.32) ask = this.hold;
    if (ask === null || globe.loose) return;
    this.want = null;
    const [r, , u] = globe.face, v = [r, minus(r), u, minus(u)][ask];
    // After a stop, going on needs a new swipe.
    if (!this.act(wayOf(v))) this.held = -1e9;
  }
  private act(way: number): boolean {
    const { globe, town } = this, face = globe.face, m = town.step(way);
    if (!m) { globe.bump(way); return false; }
    this.faces.push(face);
    globe.walk(m);
    this.show();
    return true;
  }
  private show(): void {
    this.count.setText(String(this.town.steps));
    marks(this.level).forEach((m, i) => { for (const a of this.stars[i]) a.alpha = this.town.steps <= m ? 1 : 0.18; });
  }

  private undo(): void {
    if (this.over >= 0 || this.script.length || !this.town.undo()) return;
    this.globe.rewind(this.faces.pop()!);
    this.want = null; this.held = -1e9;
    this.show();
    this.ctx.audio.play('undo', { volume: 0.5 });
  }
  private look(): void {
    if (this.script.length) return;
    this.tap();
    this.want = null;
    if (this.globe.loose) { this.globe.home(); this.say(''); } else if (!this.globe.busy) { this.globe.loose = true; this.say(this.words.look, 1e9); }
  }
  private again(): void { this.tap(); this.ctx.goto('play', { level: this.level }); }

  pause(): void {
    const { ctx, words: w, level } = this, m = (this.menu = new Panel(ctx));
    this.tap();
    m.plate(0, 0, W * 3, H * 2, '#2a2350b8', 0);
    m.text(0, 220, w.pause, 46);
    m.button(0, 115, 380, 76, PAL.main, () => { this.tap(); m.close(); this.menu = null; this.from = null; }, w.resume, 30);
    m.button(0, 22, 380, 68, PAL.side, () => this.again(), w.retry);
    m.button(0, -66, 380, 68, PAL.side, () => { this.tap(); ctx.goto('map'); }, w.home);
    if (ctx.platform.ads.rewardReady) m.button(0, -166, 380, 68, '#2f7f7a', async () => {
      m.open = false;
      const seen = await ctx.platform.ads.reward();
      m.open = true;
      if (seen) ctx.goto('play', { level, help: true });
    }, w.hint, 22);
  }

  private finish(): void {
    this.over = 0;
    this.say('');
    this.globe.celebrate();
    this.ctx.audio.play('win', { volume: 0.9 });
    for (const a of this.bar.all) a.visible = false;
    this.bar.open = false;
  }

  private async result(): Promise<void> {
    const { ctx, words: w, level, town } = this, saved = loadSaved(ctx), before = saved.best[level] ?? 0, least = LEVELS[level].answer.length;
    const stars = Math.min(this.helped ? 2 : 3, starsFor(level, town.steps)), better = !before || town.steps < before;
    const m = (this.menu = new Panel(ctx, 50, 0.3));
    if (better && !this.helped) saved.best[level] = town.steps;
    saved.stars[level] = Math.max(saved.stars[level] ?? 0, stars);
    ctx.save.set('towns', saved);
    ctx.platform.rank.submit(saved.best.reduce((a, b, i) => a + (b ? Math.round((LEVELS[i].answer.length / b) * 100) : 0), 0));
    ctx.platform.event('level_complete', { level: level + 1, score: town.steps });
    await ctx.platform.ads.break();
    const last = level + 1 >= LEVELS.length, y = -H / 2 + 186;
    m.plate(0, H / 2 - 104, 500, 176, PAL.bar, 30);
    m.text(0, H / 2 - 52, last ? w.end : town.steps === least ? w.perfect : w.done, 28, PAL.gold);
    for (let i = 0; i < 3; i++) m.star(-172 + i * 58, H / 2 - 120, i === 1 ? 25 : 20, i < stars);
    m.text(84, H / 2 - 104, `${w.steps} ${town.steps}`, 32);
    m.text(84, H / 2 - 146, better && before && !this.helped ? w.newBest : `${w.fewest} ${least}${before ? `   ${w.best} ${before}` : ''}`, 20, PAL.dim);
    if (!last) m.button(0, y, 380, 78, PAL.main, () => { this.tap(); ctx.goto('play', { level: level + 1 }); }, w.next, 30);
    m.button(-100, y - 92, 180, 68, last ? PAL.main : PAL.side, () => this.again(), w.retry, 23);
    m.button(100, y - 92, 180, 68, PAL.side, () => { this.tap(); ctx.goto('map'); }, w.home, 23);
  }
}
