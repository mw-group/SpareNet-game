// What the scenes share: the look of the stage, what is kept, faces, sheets, and how a family that is over is written down.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import type { Family, Plot } from './rules';
import { hear, MUSIC } from './sounds';
import { Heap, lengthOf, Stage, type Button } from './stage';
import { PEOPLE, say, WORDS, type Line, type Word } from './words';

export const L = { back: -60, tint: -55, spot: -30, road: 10, tag: 120, hud: 500, tip: 540, veil: 600, sheet: 610 };
/** A family that is over. snaps: what stood on the ground at the end of each generation, written small. */
export interface Past { no: number; land: Family['land']; mixed: number; heirs: number[]; words: number[]; left: number[]; end: Family['end']; log: Family['log']; tablets: number; snaps: string[] }
export class Kept { fam: Family | null = null; autumn: Family | null = null; snaps: string[] = []; past: Past[] = []; told: string[] = []; /** The last evening that is still to be shown. */ show: Past | null = null }

/** Twelve plots in twenty-four letters: what it is and how old. */
export const snap = (p: (Plot | null)[]): string => p.map((v) => v ? { tree: 't', wall: 'w', hive: 'h', ditch: 'd' }[v.k] + Math.min(4, v.age) : '..').join('');
/** Which of the nine people is in charge in this generation. */
export const headOf = (f: { heirs: number[] }, gen: number): number => gen ? 1 + 2 * (gen - 1) + (f.heirs[gen - 1] ?? 0) : 0;
export function close(k: Kept, f: Family, end: 'held' | 'way' | 'half'): void { f.end = end; if (end !== 'held') f.left[14] = 10; const p: Past = { no: f.no, land: f.land, mixed: f.mixed, heirs: f.heirs, words: f.words, left: f.left, end: end, log: f.log, tablets: f.tablets, snaps: [...k.snaps, snap(f.plots)] }; k.past.push(p); if (k.past.length > 12) k.past.splice(1, 1); k.show = p; k.fam = null; k.autumn = null; k.snaps = []; }

const DARK = ['main', 'dark'];
export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string) {
    const art = new Art(ctx);
    super(ctx, { ink: C.ink, soft: C.soft, pale: C.cream, ring: C.red, plate: (kind, w, h) => art.plate(kind, w, h), body: (lang) => lang === 'zh' ? ['body-zh', 1] : lang === 'ja' ? ['body-ja', 1] : ['body', 1], sign: (lang) => lang === 'zh' ? ['sign-zh', 1.1] : lang === 'ja' ? ['sign-ja', 1] : ['sign', 1.05],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.25 : 0.4 }) });
    Stage.use = 'use'; Stage.use2 = 'use2'; Stage.back2 = 'back'; this.art = art; this.box(0, 0, 4000, 4000, '#2c4a66', L.back - 2); this.kept = Object.assign(new Kept(), ctx.save.get<Partial<Kept>>('kept', {})); if (song) this.ctx.audio.music(MUSIC[song], { volume: 0.3, fade: 2 });
  }
  /** Pictures are as large as they are shown; plates have their shadow outside. */
  plate(kind: string, x: number, y: number, w: number, h: number, layer: number): Actor { return this.pic(this.look.plate(kind, w, h), x, y, layer, { width: w + 10, height: h + 10 }); }
  button(o: Parameters<Stage['button']>[0]): Button { return super.button({ ...o, color: o.color ?? (DARK.includes(o.kind ?? 'button') ? C.cream : C.ink) }); }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line, n: string | number = '', m: string | number = ''): string { return say(l, this.lang, n, m); }
  save(): void { this.ctx.save.set('kept', this.kept); }
  tell(id: string): boolean { if (this.kept.told.includes(id)) return false; this.kept.told.push(id); this.save(); return true; }
  warm(names: () => string[]): void { this.each(() => { const n = names().find((v) => !this.art.has(v)); if (n) this.art.part(n, 6); }); }
  /** A large picture that is painted piece by piece and then comes up; the page is there at once. */
  behind(name: string, w: number, h: number, then?: () => void): Actor { const a = this.pic(this.art.get('puff'), 0, 0, L.back, { width: w, height: h }); a.alpha = 0; let on = false; const show = (): void => { on = true; a.setImage(this.art.get(name)); then?.(); }; if (this.art.has(name)) { show(); a.alpha = 1; } else this.each(() => { if (!on && this.art.part(name, 14)) { show(); void this.run(0.35, (k) => { a.alpha = k; }); } }, () => !on && a.alive); return a; }
  veil(alpha = 0.55): Actor { const v = this.box(0, 0, 2600, 1600, '#182338', L.veil); v.alpha = alpha; return v; }
  /** Words on a small plate, as wide as they are. */
  tag(x: number, y: number, text: string, size: number, layer: number, kind = 'tip', wide = 900): Actor[] { const t = this.wrapped(text, size, wide - 60), rows = t.split('\n'), w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size))) + 56), h = rows.length * size * 1.32 + 24; return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 1, t, size, DARK.includes(kind) ? C.cream : C.ink, layer + 1)]; }
  bust(who: number, mood: number, x: number, y: number, size: number, layer: number, kid = false): Actor { return this.pic(this.art.get(kid ? `k${who}-${Math.min(1, mood)}` : `p${who}-${mood}`), x, y, layer, { width: size, height: size }); }
  nameOf(who: number): string { return this.line(PEOPLE[who]); }
  /** Opens a sheet: everything below waits; the function that comes back closes it. */
  cover(h: Heap, w: number, tall: number, y = 0): () => void { const was = this.onBack, from = this.first, deep = this.deep, at = L.sheet + deep * 20; this.deep++; const v = h.add(this.veil()); v.layer = at - 5; h.add(this.plate('sheet', 0, y, w, tall, at)); this.onBack = null; return () => { h.clear(); this.deep = deep; this.onBack = was; this.lead(from); }; }
  sheet(rows: [Word, string, () => void][], head: Word, foot: Word): void {
    if (this.deep) return; const h = new Heap(), tall = 240 + rows.length * 96, shut = this.cover(h, 640, tall); this.ctx.platform.mayLeave(true); h.add(this.sign(0, tall / 2 - 74, this.word(head), 46, C.ink, L.sheet + 1)); h.add(this.text(0, 62 - tall / 2, this.word(foot), 26, C.soft, L.sheet + 1)); const end = (): void => { this.ctx.platform.mayLeave(false); shut(); }; this.onBack = end;
    rows.forEach(([w, tag, go], i) => { h.add(this.button({ x: 0, y: tall / 2 - 166 - i * 94, w: 460, h: 82, label: this.word(w), size: 31, kind: i ? 'button' : 'main', layer: L.sheet + 1, tag: tag, go: () => { end(); go(); } })); }); this.lead(rows[0][1]);
  }
}
export { Heap };
