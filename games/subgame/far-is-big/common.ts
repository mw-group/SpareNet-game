// What the scenes share: the look of the stage, where a step of the room is on the screen, and what is kept.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C, U } from './art';
import { D, W, type Tool } from './rules';
import { hear, MUSIC } from './sounds';
import { Heap, lengthOf, Stage, type Lang } from './stage';
import { say, WORDS, type Line, type Word } from './words';

export const L = { sky: -60, ground: -40, shade: -20, line: 4, air: 90, nums: 88, hud: 100, tip: 130, veil: 150, sheet: 160 };
export const FX = (x: number): number => (x - W / 2) * U, FY = (y: number): number => (y - D / 2) * U;

export interface Best { biggest: number; most: number; stamp: boolean; shots: number }
export class Kept {
  /** The room one stands before, and whether in the heavy round. */ at = 0; heavy = false;
  done: Best[] = []; done2: Best[] = []; rice = 0; own: Tool[] = []; pick: Tool[] = []; tails: string[] = []; tail = ''; told: string[] = []; lost = { room: -1, heavy: false, times: 0 };
  best(n: number): Best | undefined { return (this.heavy ? this.done2 : this.done)[n]; }
}

export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string) {
    const art = new Art(ctx);
    super(ctx, { ink: C.ink, soft: C.dim, pale: C.cream, ring: C.red, plate: (kind, w, h) => art.plate(kind, w, h), body: (lang) => (lang as Lang) === 'zh' ? ['body-zh', 1] : ['body', (lang as Lang) === 'ja' ? 0.96 : 0.98], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1.08] : (lang as Lang) === 'ja' ? ['sign-ja', 1] : ['sign', 1.04],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.35 : 0.6 }) });
    this.art = art; this.kept = Object.assign(new Kept(), ctx.save.get<Partial<Kept>>('kept', {})); ctx.audio.music(MUSIC[song], { volume: 0.38, fade: 1.5 });
  }
  /** The Chinese letters are thin: a line of their own colour gives them body. */
  override text(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number } = {}): Actor { return super.text(x, y, text, size, color, layer, o.line || this.lang !== 'zh' ? o : { ...o, line: color, width: size / 18 }); }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line): string { return say(l, this.lang); }
  /** Words on a plate of their own, by their middle, or by their left edge. */
  tag(x: number, y: number, text: string, size: number, layer = L.hud, kind = 'dark', wide = 900): Actor[] {
    const t = this.wrapped(text, size, wide - 60), rows = t.split('\n'), f = this.look.body(this.lang)[1], w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size * f))) + 60), h = rows.length * size * 1.36 + 28;
    return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 2, t, size, kind === 'paper' ? C.ink : C.cream, layer + 1)];
  }
  tagAt(left: number, y: number, text: string, size: number, wide: number): Actor[] { const t = this.wrapped(text, size, wide - 50), rows = t.split('\n'), w = Math.max(...rows.map((r) => lengthOf(r, size * this.look.body(this.lang)[1]))) + 50; return this.tag(left + w / 2, y, t, size, L.sheet + 1, 'paper', w + 40); }
  save(): void { this.ctx.save.set('kept', this.kept); }
  /** Paints pictures ahead of time, one now and then. */
  warm(names: string[]): void { let i = 0, rest = 0.3; this.each((dt) => { rest -= dt; if (rest > 0) return; while (i < names.length && this.art.has(names[i])) i++; if (i < names.length) { this.art.get(names[i++]); rest = 0.05; } }, () => i < names.length); }
}
export { Heap };
