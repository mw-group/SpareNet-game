// What the scenes share: the look of the stage and what is kept.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import type { Charm, Kind, State } from './rules';
import { hear, MUSIC } from './sounds';
import { Heap, lengthOf, Stage, type Lang } from './stage';
import { say, WORDS, type Line, type Word } from './words';

export const L = { sky: -60, floor: -40, low: -20, beast: 0, line: 40, air: 60, num: 70, hud: 100, tip: 120, veil: 150, sheet: 160, top: 200 };
export interface Run { night: number; i: number; charms: Charm[]; cakes: number; flute: boolean; woke: number; gifts: number; seed: number; /** The clearing as it stands, so that leaving does not begin it anew. */ st: State | null; fire: [number, number] | null }
export class Kept {
  run: Run | null = null; done: boolean[] = []; quiet: boolean[] = []; got: string[] = []; sweets = 0; own: number[] = []; under: Partial<Record<Kind, number>> = {}; told: string[] = []; fails: number[] = []; cold = false; ended = false;
}
export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string) {
    const art = new Art(ctx);
    super(ctx, { ink: C.ink, soft: '#56609a', pale: C.cream, ring: C.amber, plate: (kind, w, h) => art.plate(kind, w, h), body: (lang) => (lang as Lang) === 'zh' ? ['body-zh', 1] : (lang as Lang) === 'ja' ? ['body-ja', 0.96] : ['body', 1.06], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1.06] : (lang as Lang) === 'ja' ? ['sign-ja', 1] : ['sign', 1],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.35 : 0.6 }) });
    this.art = art; this.kept = Object.assign(new Kept(), ctx.save.get<Partial<Kept>>('kept', {})); ctx.audio.music(MUSIC[song], { volume: 0.36, fade: 1.5 });
  }
  /** Thin letters get body from a line of their own colour. */
  override text(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number } = {}): Actor { return super.text(x, y, text, size, color, layer, o.line ? o : { ...o, line: color, width: size / (this.lang === 'zh' ? 20 : 30) }); }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line): string { return say(l, this.lang); }
  /** Words on a plate of their own, by their middle. */
  tag(x: number, y: number, text: string, size: number, layer = L.hud, kind = 'dark', wide = 660): Actor[] {
    const t = this.wrapped(text, size, wide - 56), rows = t.split('\n'), f = this.look.body(this.lang)[1], w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size * f))) + 56), h = rows.length * size * 1.34 + 30;
    return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 1, t, size, kind === 'dark' || kind === 'none' ? C.cream : C.ink, layer + 1)];
  }
  /** One of the two speaks: a small portrait and a plate. */
  speak(who: 'm' | 'r', text: string, y: number, layer: number, size = 28): Actor[] {
    const t = this.wrapped(text, size, 470), rows = t.split('\n').length, h = Math.max(92, rows * size * 1.34 + 34), z = who === 'r' ? { width: 84, height: 96 } : { width: 84, height: 103 };
    return [this.plate('paper', 0, y, 660, h, layer), this.pic(this.art.get(who === 'r' ? 'reed' : 'walk-1'), -272, y + 4, layer + 1, z), this.text(42, y + 1, t, size, C.ink, layer + 1)];
  }
  veil(alpha = 0.55): Actor { const v = this.box(0, 0, 1900, 1900, '#070a22', L.veil); v.alpha = alpha; return v; }
  save(): void { this.ctx.save.set('kept', this.kept); }
  tell(id: string): boolean { if (this.kept.told.includes(id)) return false; this.kept.told.push(id); this.save(); return true; }
  /** Paints pictures ahead of time, one now and then. */
  warm(names: string[]): void { let i = 0, rest = 0.3; this.each((dt) => { rest -= dt; if (rest > 0) return; while (i < names.length && this.art.has(names[i])) i++; if (i < names.length && this.art.part(names[i], 5)) rest = 0.03; }, () => i < names.length); }
}
export { Heap };
