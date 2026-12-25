// What the scenes share: the look of the stage, what is kept, the little sheets.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import { costOf, FIELDS, forceWith, landOf, purse, type Face, type Land, type Plan } from './rules';
import { hear, MUSIC } from './sounds';
import { Heap, lengthOf, Stage, type Lang } from './stage';
import { say, WORDS, type Line, type Word } from './words';

export const L = { back: -60, far: -50, floor: -40, line: -30, tower: -10, folk: 10, shot: 20, hud: 60, tip: 120, fly: 200, veil: 300, sheet: 310 };
/** A field being held: which wave is next, what is left, the dearest set of towers so far. */
export interface Run { n: number; wave: number; lives: number; bugs: number; top: number; toy: boolean }
export class Kept {
  won: boolean[] = []; clean: boolean[] = []; least: number[] = []; screws = 0; have: string[] = []; coats: string[] = []; coat = ''; goes: number[] = [];
  /** For each field the towers of every wave, as text. */
  plans: string[][] = []; at = 0; run: Run | null = null; ended = false; told: string[] = [];
  /** Where the gun has been put, once it may be moved. */
  moved: Record<number, { gun: number; face: Face }> = {}; fast = 1;
}
export const write = (p: Plan): string => [...p].join('');
export const read = (t: string | undefined): Plan => { const p = new Uint8Array(96); if (t) for (let i = 0; i < 96; i++) p[i] = +t[i] || 0; return p; };
export const landFor = (k: Kept, n: number): Land => { const m = k.ended ? k.moved[n] : undefined; return landOf(FIELDS[n], m?.gun, m?.face); };
export const forceOf = (k: Kept): number => forceWith(k.have);
export const purseOf = (k: Kept, n: number, wave: number): number => purse(wave, k.have, k.goes[n] ?? 1);
export { costOf };

export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string, back: string = C.back) {
    const art = new Art(ctx);
    super(ctx, { ink: C.cream, soft: C.soft, pale: C.cream, ring: '#ffe27a', plate: (kind, w, h) => art.plate(kind, w, h), body: (lang) => (lang as Lang) === 'zh' ? ['body-zh', 1] : (lang as Lang) === 'ja' ? ['body-ja', 1] : ['body', 1], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1] : (lang as Lang) === 'ja' ? ['sign-ja', 0.96] : ['sign', 1],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.25 : 0.4 }) });
    Stage.back2 = 'back'; this.art = art; this.box(0, 0, 4000, 4000, back, L.back - 1); this.kept = Object.assign(new Kept(), ctx.save.get<Partial<Kept>>('kept', {})); if (song) this.ctx.audio.music(MUSIC[song], { volume: 0.3, fade: 2 });
  }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line): string { return say(l, this.lang); }
  tag(x: number, y: number, text: string, size: number, layer = L.tip, kind = 'tip', wide = 900): Actor[] { const t = this.wrapped(text, size, wide - 60), rows = t.split('\n'), f = this.look.body(this.lang)[1], w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size * f))) + 64), h = rows.length * size * 1.34 + 30; return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 2, t, size, kind === 'tip' || kind === 'board' || kind === 'sheet' ? C.ink : C.cream, layer + 1)]; }
  mini(n: number): string { return this.art.mini(n); }
  veil(alpha = 0.55): Actor { const v = this.box(0, 0, 2600, 1600, '#0d2020', L.veil); v.alpha = alpha; return v; }
  save(): void { this.ctx.save.set('kept', this.kept); }
  tell(id: string): boolean { if (this.kept.told.includes(id)) return false; this.kept.told.push(id); this.save(); return true; }
  warm(names: () => string[]): void { this.each(() => { const n = names().find((v) => !this.art.has(v)); if (n) this.art.part(n, 5); }); }
  /** Somebody of tin says something. */
  talk(h: Heap, who: 0 | 1, text: string, x: number, y: number, layer: number, wide = 620): void { const t = this.wrapped(text, 30, wide - 250), rows = t.split('\n').length, tall = Math.max(190, rows * 41 + 50); h.add(this.plate('board', x, y, wide, tall, layer)); h.add(this.pic(this.art.get(who ? 'mina' : 'hob'), x - wide / 2 + 108, y + 4, layer + 1, { width: 140, height: 166 })); h.add(this.text(x - wide / 2 + 200, y + 2, t, 30, C.ink, layer + 1, { align: 'left' })); }
  sheet(rows: [Word, string, () => void][], head: Word, foot: Word): void {
    if (this.deep) return; this.deep = 1; const h = new Heap(), was = this.onBack, from = this.first, tall = 210 + rows.length * 92; this.ctx.platform.mayLeave(true); h.add(this.veil()); h.add(this.plate('sheet', 0, 0, 600, tall, L.sheet)); h.add(this.sign(0, tall / 2 - 66, this.word(head), 46, C.red, L.sheet + 1)); h.add(this.text(0, 52 - tall / 2, this.word(foot), 25, C.soft, L.sheet + 1)); const close = (): void => { h.clear(); this.deep = 0; this.onBack = was; this.ctx.platform.mayLeave(false); this.lead(from); }; this.onBack = close;
    rows.forEach(([w, tag, go], i) => { h.add(this.button({ x: 0, y: tall / 2 - 156 - i * 92, w: 450, h: 84, label: this.word(w), size: 31, kind: i ? 'button' : 'main', layer: L.sheet + 1, tag: tag, go: () => { close(); go(); } })); }); this.lead(rows[0][1]);
  }
}
export { Heap };
