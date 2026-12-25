// What the scenes share: the look of the stage and what is kept.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import type { Choice, Tool } from './rules';
import { hear, MUSIC } from './sounds';
import { Heap, lengthOf, Stage, type Lang } from './stage';
import { say, WORDS, type Line, type Word } from './words';

export const L = { sky: -60, ground: -40, folk: 20, wet: 45, hud: 60, tip: 120, veil: 300, sheet: 310 };
/** A day that is under way: only what has been done, everything else follows from it. n −1: the small street before the eighth. */
export interface Run { n: number; back: boolean; acts: Choice[] }
export class Kept { run: Run | null = null; done: boolean[] = []; fav: boolean[] = []; stamp: boolean[] = []; back: boolean[] = []; thread = 0; tools: Tool[] = []; patches: number[] = []; patch = -1; told: string[] = []; lesson = false; ended = false; page = 0; }
export const TOOL_PRICE = 3, PATCHES = 7;
/** The earliest arrival of each day, in half hours from ten o'clock (check.mjs proves them). */
export const EARLY = [11, 11, 12, 8, 14, 11, 10, 12, 13, 12, 14, 18];
export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string) {
    const art = new Art(ctx);
    super(ctx, { ink: C.ink, soft: C.slate, pale: C.white, ring: C.slate, plate: (kind, w, h) => art.plate(kind, w, h), body: (lang) => (lang as Lang) === 'zh' ? ['body-zh', 1.04] : (lang as Lang) === 'ja' ? ['body-ja', 1] : ['body', 1.02], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1.1] : (lang as Lang) === 'ja' ? ['sign-ja', 1] : ['sign', 1],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.35 : 0.55 }) });
    this.art = art; this.box(0, 0, 4000, 4000, C.paper, L.sky - 1); this.kept = Object.assign(new Kept(), ctx.save.get<Partial<Kept>>('kept', {})); if (song) this.play(song);
  }
  play(song: string): void { this.ctx.audio.music(MUSIC[song], { volume: 0.32, fade: 1.5 }); }
  override sign(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number } = {}): Actor { if (/\d/.test(text)) return this.text(x, y, text, size * 0.86, color, layer, o); const [, f] = this.look.sign(this.lang), long = Math.max(1, ...text.split('\n').map((t) => lengthOf(t, f))); size = Math.min(size, (o.align === 'left' ? 420 : 660) / long); return super.sign(x, y, text, size, color, layer, o); }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line): string { return say(l, this.lang); }
  /** Words on a plate of their own, by their middle. */
  tag(x: number, y: number, text: string, size: number, layer = L.hud, kind = 'paper', wide = 660): Actor[] {
    const t = this.wrapped(text, size, wide - 44), rows = t.split('\n'), f = this.look.body(this.lang)[1], w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size * f))) + 32), h = rows.length * size * 1.34 + 16;
    return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 1, t, size, kind === 'dark' ? C.white : C.ink, layer + 1)];
  }
  veil(alpha = 0.6): Actor { const v = this.box(0, 0, 1900, 1900, C.ink, L.veil); v.alpha = alpha; return v; }
  save(): void { this.ctx.save.set('kept', this.kept); }
  tell(id: string): boolean { if (this.kept.told.includes(id)) return false; this.kept.told.push(id); this.save(); return true; }
  /** Paints pictures ahead of time, a little in every frame. */
  warm(names: string[]): void { let i = 0; this.each(() => { while (i < names.length && this.art.has(names[i])) i++; if (i < names.length) this.art.part(names[i], 6); }, () => i < names.length); }
}
export { Heap };
