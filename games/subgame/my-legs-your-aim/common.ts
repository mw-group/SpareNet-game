// What the scenes share: the look of the stage, what is kept, speech bubbles and the pause sheet.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import { kitOf, type Kit } from './rules';
import { hear, MUSIC } from './sounds';
import { Heap, lengthOf, Stage } from './stage';
import { say, WORDS, type Line, type Word } from './words';

export const L = { back: -60, floor: -50, mark: -40, folk: 0, air: 400, hud: 500, tip: 540, veil: 600, sheet: 610 };
export interface Mate { rooms: number; ups: number }
export class Kept {
  won: boolean[] = []; clean: boolean[] = []; corks = 0; have: string[] = []; hats: string[] = []; /** What each of the two wears. */ wear: [string, string] = ['cap', 'cap']; goes: number[] = []; at = 0; two = false; own = false; ended = false; told: string[] = [];
  /** A room that was left in the middle: which wave comes next. */
  run: { n: number; wave: number; sat: boolean } | null = null; with: [Mate, Mate] = [{ rooms: 0, ups: 0 }, { rooms: 0, ups: 0 }];
}
export const wins = (k: Kept): number => k.won.filter(Boolean).length;
export const kit = (k: Kept, more: number): Kit => kitOf(k.have, wins(k), more);

export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string, back = '#5a4fc0') {
    const art = new Art(ctx);
    super(ctx, { ink: C.ink, soft: C.soft, pale: C.paper, ring: C.red, plate: (kind, w, h) => art.plate(kind, w, h), body: (lang) => lang === 'zh' ? ['body-zh', 1] : lang === 'ja' ? ['body-ja', 1] : ['body', 1.04], sign: (lang) => lang === 'zh' ? ['sign-zh', 1] : lang === 'ja' ? ['sign-ja', 1] : ['sign', 1.05],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.25 : 0.4 }) });
    Stage.use = 'fire'; Stage.use2 = 'fire2'; Stage.back2 = 'back'; this.art = art; this.box(0, 0, 4000, 4000, back, L.back - 1); this.kept = Object.assign(new Kept(), ctx.save.get<Partial<Kept>>('kept', {})); if (song) this.ctx.audio.music(MUSIC[song], { volume: 0.3, fade: 2 });
  }
  /** Pictures are as large as they are shown; plates have their black shadow outside. */
  plate(kind: string, x: number, y: number, w: number, h: number, layer: number): Actor { return this.pic(this.look.plate(kind, w, h), x, y, layer, { width: w + 12, height: h + 12 }); }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line, n: string | number = ''): string { return say(l, this.lang, n); }
  save(): void { this.ctx.save.set('kept', this.kept); }
  tell(id: string): boolean { if (this.kept.told.includes(id)) return false; this.kept.told.push(id); this.save(); return true; }
  warm(names: () => string[]): void { this.each(() => { const n = names().find((v) => !this.art.has(v)); if (n) this.art.part(n, 5); }); }
  veil(alpha = 0.55): Actor { const v = this.box(0, 0, 2600, 1600, C.ink, L.veil); v.alpha = alpha; return v; }
  /** A name on a small plate, as wide as its words. */
  tag(x: number, y: number, text: string, size: number, layer: number, kind = 'tip', wide = 900): Actor[] { const t = this.wrapped(text, size, wide - 50), rows = t.split('\n'), w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size * this.look.body(this.lang)[1]))) + 52), h = rows.length * size * 1.32 + 28; return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 1, t, size, kind === 'dark' ? C.paper : C.ink, layer + 1)]; }
  /** A face and what it says, in a bubble. who: o, g or p. */
  talk(h: Heap, who: string, text: string, x: number, y: number, wide: number, layer: number): void { const t = this.wrapped(text, 29, wide - 60), tall = Math.max(84, t.split('\n').length * 39 + 38); h.add(this.pic(this.art.get('face-' + who), x - wide / 2 - 74, y, layer, { width: 138, height: 138 })); h.add(this.plate('tip', x, y, wide, tall, layer)); const a = h.add(this.pic(this.art.get('call'), x - wide / 2 + 1, y - 2, layer + 1, { width: 40, height: 30 })); a.angle = -90; h.add(this.text(x, y + 1, t, 29, C.ink, layer + 2)); }
  sheet(rows: [Word, string, () => void][], head: Word, foot: Word): void {
    if (this.deep) return; this.deep = 1; const h = new Heap(), was = this.onBack, from = this.first, tall = 210 + rows.length * 94; this.ctx.platform.mayLeave(true); h.add(this.veil()); h.add(this.plate('sheet', 0, 0, 620, tall, L.sheet)); h.add(this.sign(0, tall / 2 - 64, this.word(head), 44, C.ink, L.sheet + 1)); h.add(this.text(0, 50 - tall / 2, this.word(foot), 26, C.soft, L.sheet + 1)); const close = (): void => { h.clear(); this.deep = 0; this.onBack = was; this.ctx.platform.mayLeave(false); if (this.steer) this.lead(from); }; this.onBack = close;
    rows.forEach(([w, tag, go], i) => { h.add(this.button({ x: 0, y: tall / 2 - 154 - i * 94, w: 460, h: 82, label: this.word(w), size: 31, kind: i ? 'button' : 'main', layer: L.sheet + 1, tag: tag, go: () => { close(); go(); } })); }); this.lead(rows[0][1]);
  }
}
export { Heap };
