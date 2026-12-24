// What the scenes share: the look of the stage and what is kept.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import type { State } from './rules';
import { hear, MUSIC } from './sounds';
import { Heap, lengthOf, Stage, type Lang } from './stage';
import { say, WORDS, type Line, type Word } from './words';

export const L = { sky: -60, floor: -40, mark: -20, body: 0, air: 60, num: 70, hud: 100, tip: 120, veil: 150, sheet: 160, top: 200 };
/** house: against a neighbour; second: he begins; end: an ending; duo: two people. */
export type Mode = 'house' | 'second' | 'end' | 'duo';
export interface Game { mode: Mode; n: number; /** What is in the pocket, '' when used or nothing. */ thing: string; bare: boolean; backs: number; wasted: number; st: State | null; past: { st: State; thing: string; wasted: number }[] }
export const PRICE: Record<string, number> = { quick: 5, tea: 6, own: 6 }, SUIT = 4;
export class Kept {
  game: Game | null = null; won: boolean[] = []; second: boolean[] = []; ends: boolean[] = []; bells: boolean[] = []; cakes = 0; own: string[] = []; suits: number[] = []; suit = -1; thing = ''; told: string[] = []; ended = false; after = false; duoFirst = 0;
}
export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string) {
    const art = new Art(ctx);
    super(ctx, { ink: C.ink, soft: C.pale, pale: C.cream, ring: C.cream, plate: (kind, w, h) => art.plate(kind, w, h), body: (lang) => (lang as Lang) === 'zh' ? ['body-zh', 1] : (lang as Lang) === 'ja' ? ['body-ja', 0.96] : ['body', 0.98], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1.04] : (lang as Lang) === 'ja' ? ['sign-ja', 1] : ['sign', 1],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.35 : 0.6 }) });
    this.art = art; this.kept = Object.assign(new Kept(), ctx.save.get<Partial<Kept>>('kept', {})); ctx.audio.music(MUSIC[song], { volume: 0.34, fade: 1.5 });
  }
  /** Thin letters get body from a line of their own colour. */
  override text(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number } = {}): Actor { return super.text(x, y, text, size, color, layer, o.line ? o : { ...o, line: color, width: size / 20 }); }
  override sign(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number } = {}): Actor { const [, f] = this.look.sign(this.lang), long = Math.max(...text.split('\n').map((t) => lengthOf(t, f))) * (this.lang === 'en' ? 1.2 : 1); size = Math.min(size, (o.align === 'left' ? 520 : 680) / long); return super.sign(x, y, text, size, color, layer, o.line || this.lang === 'en' ? o : { ...o, line: color, width: size / 24 }); }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line): string { return say(l, this.lang); }
  /** Words on a plate of their own, by their middle. */
  tag(x: number, y: number, text: string, size: number, layer = L.hud, kind = 'dark', wide = 660): Actor[] {
    const t = this.wrapped(text, size, wide - 56), rows = t.split('\n'), f = this.look.body(this.lang)[1], w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size * f))) + 56), h = rows.length * size * 1.34 + 28;
    return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 1, t, size, kind === 'dark' || kind === 'none' || kind === 'theirs' || kind === 'mine' ? C.cream : C.ink, layer + 1)];
  }
  veil(alpha = 0.6): Actor { const v = this.box(0, 0, 1900, 1900, '#12061a', L.veil); v.alpha = alpha; return v; }
  save(): void { this.ctx.save.set('kept', this.kept); }
  tell(id: string): boolean { if (this.kept.told.includes(id)) return false; this.kept.told.push(id); this.save(); return true; }
  /** Paints pictures ahead of time, one now and then. */
  warm(names: string[]): void { let i = 0, rest = 0.2; this.each((dt) => { rest -= dt; if (rest > 0) return; while (i < names.length && this.art.has(names[i])) i++; if (i < names.length && this.art.part(names[i], 5)) rest = 0.03; }, () => i < names.length); }
}
export { Heap };
