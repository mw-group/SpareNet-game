// What the scenes of the Hearsay Atlas share: the look of the stage, what is kept, which isle is meant by a number.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import { ISLES } from './isles';
import { PAGES2 } from './pages';
import { fresh, type Isle, type Kept, type Kind } from './rules';
import { hear, MUSIC } from './sounds';
import { clamp, Heap, lengthOf, Stage, type Lang } from './stage';
import { ISLE, NAMES, say, WAYS, WORDS, type Line, type Word } from './words';

export const L = { cloth: -40, land: -30, line: -24, path: -20, patch: -10, walker: 0, hud: 20, drag: 40, talk: 60, shade: 90, sheet: 100, top: 140 };
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('kept', {}) });
/** Isles by number: 0 to 11 the first book, 100 to 119 the second, 120 the isle in the middle, 200 the pages without end. */
export const isleOf = (k: Kept, n: number): Isle => n < 100 ? ISLES[n] : n <= 120 ? PAGES2[n - 100] : k.moreIsle!;
export const kindOf = (k: Kept, n: number): Kind | -1 => n < 100 ? -1 : n < 120 ? (n - 100) % 5 as Kind : n === 120 ? 5 : k.more % 5 as Kind;

export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string) {
    const art = new Art(ctx);
    super(ctx, { ink: C.ink, soft: C.dim, pale: C.cream, ring: C.gold, plate: (kind, w, h) => art.plate(kind, w, h),
      body: (lang) => (lang as Lang) === 'zh' ? ['body-zh', 1] : ['body', 0.96], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1] : ['sign', 1],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.35 : 0.6 }) });
    this.art = art; this.kept = load(ctx); this.pic(art.get('cloth-' + this.kept.dye), 0, 0, L.cloth);
    if (MUSIC[song]) ctx.audio.music(song, { volume: 0.4, fade: 2 });
  }
  /** The fonts for running words are light; a line of the same colour gives them body. */
  override text(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number } = {}): Actor { return super.text(x, y, text, size, color, layer, o.line ? o : { ...o, line: color, width: size / 18 }); }
  override sign(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number } = {}): Actor { return super.sign(x, y, text, size, color, layer, o.line ? o : { ...o, line: color, width: size / 20 }); }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line): string { return say(l, this.lang); }
  tag(x: number, y: number, text: string, size: number, layer = L.hud, kind = 'dark', wide = 690): Actor[] {
    const t = this.wrapped(text, size, wide - 54), rows = t.split('\n'), f = this.look.body(this.lang)[1], w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size * f))) + 56), h = rows.length * size * 1.36 + 30;
    return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 1, t, size, kind === 'dark' ? C.cream : C.ink, layer + 1)];
  }
  save(): void { this.ctx.save.set('kept', this.kept); }
  nameOf(n: number): string {
    if (n < 100) return this.line(ISLE[n].name);
    if (n === 120) return this.word('middle');
    const id = n < 120 ? this.kept.names[n] : undefined; if (id === undefined) return n < 120 ? this.word('page', n - 99) : this.word('more', this.kept.more + 1);
    return this.named(id);
  }
  named(id: number): string { const [a, b] = NAMES, x = this.line(a[id % a.length]), y = this.line(b[Math.floor(id / a.length) % b.length]); return this.lang === 'en' ? `${x} ${y}` : this.lang === 'ja' ? `${x}の${y}` : `${x}${y}`; }
  way(n: number): string { const k = kindOf(this.kept, n); return k < 0 || k > 4 ? '' : this.line(WAYS[k]); }
  warm(names: string[]): void { let i = 0, rest = 0.3; this.each((dt) => { rest -= dt; if (rest > 0) return; while (i < names.length && this.art.has(names[i])) i++; if (i < names.length) { this.art.get(names[i++]); rest = 0.05; } }, () => i < names.length); }
}
export { clamp, Heap };
