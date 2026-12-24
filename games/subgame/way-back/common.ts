// What the scenes share: the look of the stage, what is kept, which road is meant by a number.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import { copper, ROADS } from './roads';
import type { Good, Road, Trip } from './rules';
import { hear, MUSIC } from './sounds';
import { clamp, Heap, lengthOf, Stage, type Lang } from './stage';
import { ASKS, PLACES, say, WORDS, type Line, type Word } from './words';

export const L = { sky: -60, ground: -40, light: -34, house: -30, sack: -24, sign: -20, walker: 0, air: 10, hud: 20, tip: 60, shade: 90, sheet: 100, top: 140 };
/** Pixels of the pictures to units of the screen: the middle is 0, up is more. */
export const X = (x: number): number => x * 4 - 640, Y = (y: number): number => 360 - y * 4;

/** One thing done in a day: food put down (or taken, below zero) before going on, back, or staying. */
export interface Step { put: number; by: -1 | 0 | 1 }
export interface Out { pack: number; item: number }
/** Steps since the camp was left, how one left it, the last whole round, and what was moved this morning. */
interface Round { t: Trip; steps: Step[]; out: Out | null; round: (Out & { steps: Step[] }) | null; moved: number }
export interface Walk extends Round { road: number; good: Good | null; box: number; past: Round[] }
export interface Kept {
  walk: Walk | null; /** Per road: fewest days so far, and the pins. */ done: { days: number; copper: boolean; silver: boolean; gold: boolean }[];
  thanks: number; own: Good[]; room: number[]; told: string[]; last: Good | null; later: { n: number; road: Road; few: number } | null; walked: number; said: number;
}
export const fresh = (): Kept => ({ walk: null, done: [], thanks: 0, own: [], room: [], told: [], last: null, later: null, walked: 0, said: -1 });
/** Roads 0 to 9, and 100 for the one that comes after those. */
export const LATER = 100;
export const roadOf = (k: Kept, n: number): Road & { few: number; par: number; best: number } => n < LATER ? ROADS[n] : { ...k.later!.road, few: k.later!.few, par: k.later!.few + 2, best: k.later!.few };
export { copper };

export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string) {
    const art = new Art(ctx);
    super(ctx, { ink: C.ink, soft: C.dim, pale: C.cream, ring: C.red, plate: (kind, w, h) => art.plate(kind, w, h),
      body: (lang) => (lang as Lang) === 'zh' ? ['body-zh', 1] : ['body', (lang as Lang) === 'ja' ? 1 : 1.04], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1.05] : ['body', 1],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.35 : 0.6 }) });
    this.art = art; this.kept = { ...fresh(), ...ctx.save.get<Partial<Kept>>('kept', {}) }; ctx.audio.music(MUSIC[song] ? song : 'road', { volume: 0.4, fade: 2 });
  }
  /** The letters are thin: a line of their own colour gives them body. */
  override text(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number } = {}): Actor { return super.text(x, y, text, size, color, layer, o.line ? o : { ...o, line: color, width: size / 20 }); }
  override sign(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number } = {}): Actor { return super.sign(x, y, text, size, color, layer, o.line ? o : { ...o, line: color, width: size / 20 }); }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line): string { return say(l, this.lang); }
  /** Words on a plate of their own. */
  tag(x: number, y: number, text: string, size: number, layer = L.hud, kind = 'dark', wide = 900): Actor[] {
    const t = this.wrapped(text, size, wide - 60), rows = t.split('\n'), f = this.look.body(this.lang)[1], w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size * f))) + 60), h = rows.length * size * 1.4 + 28;
    return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 1, t, size, kind === 'dark' || kind === 'panel' || kind === 'sheet' || kind === 'green' ? C.cream : C.ink, layer + 1)];
  }
  save(): void { this.ctx.save.set('kept', this.kept); }
  nameOf(n: number): string { return n < LATER ? this.line(PLACES[n].name) : this.line(ASKS[this.kept.later!.n % 3].name); }
  /** Paints pictures ahead of time, one now and then. */
  warm(names: string[]): void { let i = 0, rest = 0.3; this.each((dt) => { rest -= dt; if (rest > 0) return; while (i < names.length && this.art.has(names[i])) i++; if (i < names.length) { this.art.get(names[i++]); rest = 0.05; } }, () => i < names.length); }
}
export { clamp, Heap };
