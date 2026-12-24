// What all scenes of Aim Below share: the look of the stage, what is kept, layers, places on the screen.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C, SURFACE } from './art';
import { fresh, type Kept } from './rules';
import { hear, MUSIC } from './sounds';
import { lengthOf, Stage, type Lang } from './stage';
import { say, WORDS, type Line, type Word } from './words';

export const L = { back: -40, far: -30, drain: -26, post: -14, glow: -12, stone: -6, lamp: 0, pole: 6, clear: 10, ice: 20, girl: 30, boat: 32, held: 34, bubble: 40, hud: 60, talk: 70, shade: 100, sheet: 110, top: 200 };
/** One step is this many units; the left bank is here. */
export const STEP = 44, BANK = -484;
export const px = (x: number): number => BANK + x * STEP;
export const py = (depth: number): number => SURFACE - depth * STEP;

export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('kept', {}) });
export const keep = (ctx: Ctx, k: Kept): void => ctx.save.set('kept', k);

export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string) {
    const art = new Art(ctx);
    super(ctx, {
      ink: C.pencil, soft: C.slate, pale: C.cream, ring: C.light,
      plate: (kind, w, h) => art.plate(kind as Parameters<Art['plate']>[0], w, h),
      body: () => ['body', 1], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1.12] : ['sign', 1],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.4 : 0.7 }),
    });
    this.art = art; this.kept = load(ctx);
    if (MUSIC[song]) ctx.audio.music(song, { volume: 0.42, fade: 1.2 });
  }
  word(w: Word, n: string | number = ''): string { return say(WORDS[w], this.lang, n); }
  line(l: Line): string { return say(l, this.lang); }
  /** A line of advice on a plate of its own, so that it can be read on any ground. */
  advice(y: number, text: string, size = 28): Actor[] { const t = this.text(0, y, text, size, C.pencil, L.hud + 1), w = Math.min(1240, lengthOf(text, size) + 80); return [this.plate('button', 0, y - 1, w, size + 32, L.hud), t]; }
  save(): void { keep(this.ctx, this.kept); }
  /** Paints what will be needed soon, one picture at a time, while nothing else is going on. */
  warm(names: string[]): void {
    let i = 0, rest = 0.5;
    this.each((dt) => { rest -= dt; if (rest > 0) return; while (i < names.length && this.art.has(names[i])) i++; if (i < names.length) { this.art.get(names[i++]); rest = 0.12; } }, () => i < names.length);
  }
}
