// One town: fingers and keys go to the rules, the globe shows what the rules did.
import type { Actor, Ctx } from '../../../engine/api/core';
import type { Fx } from '../../../engine/api/fx';
import { STAR } from './effects';
import { Globe } from './globe';
import { marks, openTown, pointsFor, starsFor, type Visit } from './levels';
import { H, PAL, W } from './look';
import { Panel, dress } from './panel';
import { NORMALS, Town, minus, type V } from './rules';
import type { Frame } from './space';
import { TEXT, langOf, type Words } from './text';
import { hear } from './sounds';

/** Fewest steps and stars by town. Which towns are open and the points are the platform's. */
export interface Saved { best: number[]; stars: number[] }
export const loadSaved = (ctx: Ctx): Saved => ctx.save.get<Saved>('towns', { best: [], stars: [] });

const SWIPE = 26; // how far a finger moves for one step
const wayOf = (v: V): number => NORMALS.findIndex((n) => n.every((x, i) => x === v[i]));

export class Play {
  readonly town: Town;
  readonly globe: Globe;
  private words: Words;
  private bar: Panel;
  private count: Actor;
  private stars: Actor[] = [];
  private fire: Fx;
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
  private told = false;
  private last = { x: 0, y: 0 };

  private readonly level: number;
  /** The fewest steps this town can be done in. */
  private readonly least: number;

  constructor(private ctx: Ctx, { level, town: def, help }: Visit) {
    const w = (this.words = TEXT[langOf(ctx)]);
    this.level = level; this.least = def.answer.length;
    this.town = new Town(def);
    this.fire = dress(ctx);
    this.globe = new Globe(ctx, this.town, def.size, Math.floor(level / 6), this.fire);
    ctx.audio.music('town', { volume: 0.4 });
    ctx.platform.event('level_start', { level: level + 1 });
    const b = (this.bar = new Panel(ctx, 38, 0)), top = H / 2 - 52;
    b.board(-48, top, 408, 78, 'plaque');
    b.dot(-210, top, 25, PAL.main, 1); b.text(-210, top, String(level + 1), 27, PAL.paper, 'center', undefined, { font: 'number' });
    b.text(-126, top + 20, w.steps, 18, PAL.dim);
    this.count = b.title(-126, top - 11, '0', 34, { font: 'number' });
    marks(this.least).forEach((m, i) => {
      const x = -36 + i * 76;
      this.stars.push(b.star(x, top + 11, 15, true));
      b.text(x, top - 22, `≤${m}`, 18, PAL.dim);
    });
    b.button(W / 2 - 50, top, 76, 78, 'plaque', () => this.pause());
    for (const d of [-9, 9]) b.plate(W / 2 - 50 + d, top, 8, 28, '#ffe3a6', 3, 5);
    // Undo, look round, start over.
    const low = -H / 2 + 62;
    ([[-150, 'ic-undo', () => this.undo()], [0, 'ic-look', () => this.look()], [150, 'ic-again', () => this.again()]] as [number, string, () => void][]).forEach(([x, name, fn]) => { const q = b.button(x, low, 130, 84, 'side', fn); q.parts.push(b.picture(x, low + 1, name, 54)); });
    this.plate = b.board(0, H / 2 - 130, 516, 56, 'plaque');
    this.note = b.text(0, H / 2 - 129, ' ', 24, PAL.gold);
    this.say('');
    if (help) { this.helped = true; const all = [...def.answer].map(Number); this.script = all.slice(0, Math.ceil(all.length / 2)); }
    else if (w.hints[level + 1]) this.say(w.hints[level + 1], 14);
  }

  private say(text: string, seconds = 0): void {
    this.noteLeft = seconds;
    this.plate.visible = !!text;
    this.note = this.bar.swap(this.note, 0, H / 2 - 129, text || ' ', 24, PAL.gold, 470);
    this.note.visible = !!text;
  }
  private tap(): void { hear(this.ctx, 'tap', { volume: 0.7 }); }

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
      if (this.over > 1.7 && !this.told) { this.told = true; void this.result(); }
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
    marks(this.least).forEach((m, i) => { this.stars[i].alpha = this.town.steps <= m ? 1 : 0.22; });
  }

  private undo(): void {
    if (this.over >= 0 || this.script.length || !this.town.undo()) return;
    this.globe.rewind(this.faces.pop()!);
    this.want = null; this.held = -1e9;
    this.show();
    hear(this.ctx, 'undo', { volume: 0.5 });
  }
  private look(): void {
    if (this.script.length) return;
    this.tap();
    this.want = null;
    if (this.globe.loose) { this.globe.home(); this.say(''); } else if (!this.globe.busy) { this.globe.loose = true; this.say(this.words.look, 1e9); }
  }
  private again(): void { this.tap(); void openTown(this.ctx, this.level); }

  pause(): void {
    const { ctx, words: w, level } = this, m = (this.menu = new Panel(ctx));
    this.tap();
    const ad = ctx.platform.ads.rewardReady;
    m.plate(0, 0, W * 3, H * 2, '#17102eb0', 0);
    m.board(0, ad ? 38 : 82, 500, ad ? 556 : 456);
    ctx.platform.mayLeave(true);
    m.title(0, 236, w.pause, 50);
    m.button(0, 138, 390, 80, 'main', () => { this.tap(); m.close(); this.menu = null; this.from = null; ctx.platform.mayLeave(false); }, w.resume, 30);
    m.button(0, 46, 390, 74, 'side', () => this.again(), w.retry);
    m.button(0, -40, 390, 74, 'side', () => { this.tap(); ctx.goto('map'); }, w.home);
    if (ad) m.button(0, -140, 390, 74, 'main', async () => {
      m.open = false;
      const seen = await ctx.platform.ads.reward();
      m.open = true;
      if (seen) void openTown(ctx, level, true);
    }, w.hint, 22);
  }

  private finish(): void {
    this.over = 0;
    this.say('');
    this.globe.celebrate();
    hear(this.ctx, 'win', { volume: 0.9 });
    for (const a of this.bar.all) a.visible = false;
    this.bar.open = false;
  }

  private async result(): Promise<void> {
    const { ctx, words: w, level, town, least } = this;
    const won = ctx.content.won('towns', level);
    // Help brings on, but no points.
    const verdict = await ctx.content.result('towns', level, { won: true, score: this.helped ? 0 : pointsFor(least, town.steps) });
    const saved = loadSaved(ctx), before = won ? saved.best[level] ?? 0 : 0;
    const stars = Math.min(this.helped ? 2 : 3, starsFor(least, town.steps)), better = !before || town.steps < before;
    const m = (this.menu = new Panel(ctx, 50, 0.3));
    if (verdict.ok) {
      if (better && !this.helped) saved.best[level] = town.steps;
      saved.stars[level] = Math.max(saved.stars[level] ?? 0, stars);
      ctx.save.set('towns', saved);
    }
    ctx.platform.event('level_complete', { level: level + 1, score: town.steps });
    await ctx.platform.ads.break();
    const last = level + 1 >= ctx.content.count('towns'), y = -H / 2 + 186;
    m.board(0, H / 2 - 126, 516, 226);
    m.title(0, H / 2 - 66, last ? w.end : town.steps === least ? w.perfect : w.done, 32);
    for (let i = 0; i < 3; i++) {
      const x = -168 + i * 62, sy = H / 2 - 138, a = m.star(x, sy, i === 1 ? 27 : 22, false);
      if (i < stars) ctx.time.after(0.3 + i * 0.28, () => { if (!a.alive) return; a.alpha = 1; a.scaleX = a.scaleY = 1.7; void a.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'out'); this.fire.burst(STAR, x, sy, { layer: 58 }); });
    }
    m.text(96, H / 2 - 122, `${w.steps} ${town.steps}`, 32);
    m.text(96, H / 2 - 164, better && before && !this.helped ? w.newBest : `${w.fewest} ${least}${before ? `   ${w.best} ${before}` : ''}`, 20, PAL.dim);
    if (!last && level < verdict.reached) m.button(0, y, 390, 80, 'main', () => { this.tap(); void openTown(ctx, level + 1); }, w.next, 30);
    m.button(-100, y - 92, 190, 74, last ? 'main' : 'side', () => this.again(), w.retry, 23);
    m.button(100, y - 92, 190, 74, 'side', () => { this.tap(); ctx.goto('map'); }, w.home, 23);
  }
}
