// What the scenes share: the look of the stage and what is kept.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import type { Ask, Card, Way } from './rules';
import { hear, MUSIC } from './sounds';
import { Heap, lengthOf, Stage, type Lang } from './stage';
import { say, WORDS, type Line, type Word } from './words';

export const L = { sky: -60, guest: -50, ground: -40, cut: 20, card: 10, show: 40, talk: 70, hud: 60, tip: 120, fly: 200, veil: 300, sheet: 310 };
/** An evening that is under way: kept after every shuffle. */
export interface Run { street: number; guest: number; turn: number; row: Card[]; lamps: number; have: number; /** Ways this guest has not seen yet. */ left: Way[]; ask: Ask; next: Ask; /** Lost evenings in this street before. */ losses: number; begun: boolean; /** The guest has left a mark that is not on a card yet. */ marking: boolean; /** Who made the last lamp go out. */ worst: number; /** The way learnt just before. */ fresh: string }
export class Kept { run: Run | null = null; lamps: number[] = []; gold: boolean[] = []; losses: number[] = []; coins = 0; ways: Way[] = []; fresh = ''; told: string[] = []; cloth = 0; cloths: number[] = [0]; ended = false; solved: boolean[] = []; sign = false; }
export const CLOTH = 6;
export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string) {
    const art = new Art(ctx);
    super(ctx, { ink: C.cream, soft: C.violet, pale: C.cream, ring: C.pink, plate: (kind, w, h) => art.plate(kind, w, h), body: (lang) => (lang as Lang) === 'zh' ? ['body-zh', 1] : (lang as Lang) === 'ja' ? ['body-ja', 0.96] : ['body', 0.98], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1.04] : (lang as Lang) === 'ja' ? ['sign-ja', 1] : ['sign', 1],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.35 : 0.6 }) });
    this.art = art; this.kept = Object.assign(new Kept(), ctx.save.get<Partial<Kept>>('kept', {})); ctx.audio.music(MUSIC[song], { volume: 0.34, fade: 1.5 });
  }
  override sign(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number } = {}): Actor { const [, f] = this.look.sign(this.lang), long = Math.max(...text.split('\n').map((t) => this.lang === 'en' ? t.length : lengthOf(t, f))); size = Math.min(size, (o.align === 'left' ? 440 : x ? 450 : 650) / long); return super.sign(x, y, text, size, color, layer, o); }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line): string { return say(l, this.lang); }
  /** Words on a plate of their own, by their middle. */
  tag(x: number, y: number, text: string, size: number, layer = L.hud, kind = 'dark', wide = 660): Actor[] {
    const t = this.wrapped(text, size, wide - 56), rows = t.split('\n'), f = this.look.body(this.lang)[1], w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size * f))) + 56), h = rows.length * size * 1.34 + 28;
    return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 1, t, size, kind === 'dark' ? C.cream : C.black, layer + 1)];
  }
  veil(alpha = 0.6): Actor { const v = this.box(0, 0, 1900, 1900, C.black, L.veil); v.alpha = alpha; return v; }
  save(): void { this.ctx.save.set('kept', this.kept); }
  tell(id: string): boolean { if (this.kept.told.includes(id)) return false; this.kept.told.push(id); this.save(); return true; }
  /** Paints pictures ahead of time, one now and then. */
  warm(names: string[]): void { let i = 0, rest = 0.2; this.each((dt) => { rest -= dt; if (rest > 0) return; while (i < names.length && this.art.has(names[i])) i++; if (i < names.length) { this.art.get(names[i]); rest = 0.06; } }, () => i < names.length); }
}
export { Heap };
