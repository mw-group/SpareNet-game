// What the scenes share: the look of the stage, the armour laid out in ten cells, and what is kept.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import { bare, cellsOf, copy, pieceOf, ROAD, type Armour, type Seam, type War } from './rules';
import { hear, MUSIC } from './sounds';
import { Heap, lengthOf, Stage, type Lang, type Spot } from './stage';
import { say, WORDS, type Line, type Word } from './words';

export const L = { sky: -60, ground: -40, folk: 10, cell: 40, hud: 60, tip: 120, fly: 200, veil: 300, sheet: 310 };
/** A journey that is under way. place: where the page opens again. */
export interface Run { back: boolean; station: number; fight: number; losses: number; armour: Armour; dust: number; war: War | null; place: 'road' | 'fight' | 'camp' | 'bell'; /** What was cracked at this station. */ notes: Seam[]; given: Seam[] }
export class Kept { run: Run | null = null; stamps: string[] = []; sources: string[] = []; endings: number[] = []; ended = false; homeward = 0; worn: Armour | null = null; best: Record<string, number> = {}; told: string[] = []; }
export const fresh = (worn: Armour | null = null): Run => ({ back: !!worn, station: worn ? 11 : 0, fight: 0, losses: 0, armour: worn ? copy(worn) : bare(), dust: 0, war: null, place: 'road', notes: [], given: [] });
/** On the way home the bell is mended and does not fight, and the others have had time to grow. */
export const fightsAt = (r: Run) => r.back ? ROAD[r.station].filter((f) => f.foe !== 'great').map((f) => ({ foe: f.foe, hp: Math.round(f.hp * 1.6) })) : ROAD[r.station];
export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string) {
    const art = new Art(ctx);
    super(ctx, { ink: C.bone, soft: C.shade, pale: C.bone, ring: C.gold, plate: (kind, w, h) => art.plate(kind, w, h), body: (lang) => (lang as Lang) === 'zh' ? ['body-zh', 1] : (lang as Lang) === 'ja' ? ['body-ja', 0.98] : ['body', 0.98], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1.06] : (lang as Lang) === 'ja' ? ['sign-ja', 1] : ['sign', 1],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.35 : 0.5 }) });
    this.art = art; this.box(0, 0, 4000, 4000, C.black, L.sky - 1); this.kept = Object.assign(new Kept(), ctx.save.get<Partial<Kept>>('kept', {})); if (song) this.play(song);
  }
  play(song: string): void { this.ctx.audio.music(MUSIC[song], { volume: 0.32, fade: 1.5 }); }
  override sign(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number } = {}): Actor { if (/\d/.test(text)) return this.text(x, y, text, Math.min(size, 1000 / lengthOf(text, 1)), color, layer, o); const [, f] = this.look.sign(this.lang), long = Math.max(1, ...text.split('\n').map((t) => lengthOf(t, f))); size = Math.min(size, 1100 / long); return super.sign(x, y, text, size, color, layer, o); }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line): string { return say(l, this.lang); }
  /** Words on a tablet of their own, by their middle. */
  tag(x: number, y: number, text: string, size: number, layer = L.hud, kind = 'dark', wide = 900): Actor[] {
    const t = this.wrapped(text, size, wide - 50), rows = t.split('\n'), f = this.look.body(this.lang)[1], w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size * f))) + 44), h = rows.length * size * 1.34 + 18;
    return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 1, t, size, kind === 'paper' || kind === 'main' ? C.black : C.bone, layer + 1)];
  }
  veil(alpha = 0.6): Actor { const v = this.box(0, 0, 2600, 1600, C.black, L.veil); v.alpha = alpha; return v; }
  save(): void { this.ctx.save.set('kept', this.kept); }
  tell(id: string): boolean { if (this.kept.told.includes(id)) return false; this.kept.told.push(id); this.save(); return true; }
  warm(names: string[]): void { let i = 0; this.each(() => { while (i < names.length && this.art.has(names[i])) i++; if (i < names.length) this.art.part(names[i], 6); }, () => i < names.length); }
  /** A sheet over everything; returns what puts it away. */
  pause(leave: () => void): void {
    if (this.deep) return; this.deep = 1; const h = new Heap(), top = L.sheet, was = this.onBack, from = this.first; this.ctx.platform.mayLeave(true); h.add(this.veil(0.66)); h.add(this.plate('dark', 0, 0, 620, 470, top)); h.add(this.sign(0, 168, this.word('pause'), 52, C.gold, top + 1)); h.add(this.text(0, -176, this.wrapped(this.word('keep'), 26, 540), 26, C.bone, top + 1)); const close = (): void => { h.clear(); this.deep = 0; this.onBack = was; this.ctx.platform.mayLeave(false); this.lead(from); }; this.onBack = close;
    h.add(this.button({ x: 0, y: 66, w: 440, h: 92, label: this.word('resume'), size: 36, kind: 'main', color: C.black, layer: top + 1, tag: 'resume', go: close })); h.add(this.button({ x: 0, y: -44, w: 440, h: 92, label: this.word('home'), size: 34, layer: top + 1, tag: 'home', go: leave })); this.lead('resume');
  }
}

// ───────── the armour ─────────

export const cellX = (c: number): number => -564 + 53 + c * 106 + pieceOf(c) * 34;
interface One { base: Actor; over: Actor[]; spot: Spot }
/** Ten cells side by side; what lies on them follows the armour that is shown. */
export class Plates {
  readonly cells: One[] = []; private up: boolean[] = []; private lift: number[] = Array(10).fill(0); hot = -1; /** Nothing to be chosen any more. */ off = false;
  constructor(private s: Scene, readonly y: number, press: (c: number) => void, look: (c: number) => void = () => undefined) {
    for (let c = 0; c < 10; c++) { const base = s.pic(s.art.get('cell-up'), cellX(c), y, L.cell, { width: 104, height: 154 }); this.cells.push({ base: base, over: [], spot: s.spot({ x: cellX(c), y: y, w: 104, h: 168, layer: L.cell - 1, tag: 'c' + c, alive: () => base.alive && !this.off, go: () => press(c), focus: () => look(c) }) }); this.up.push(true); }
    s.each((dt) => { this.cells.forEach((v, c) => { const to = this.up[c] ? (this.hot === c ? 16 : 8) : -4; this.lift[c] += (to - this.lift[c]) * Math.min(1, dt * 12); const loose = v.base.angle !== 0; v.base.y = y + this.lift[c]; for (const o of v.over) { o.y = v.base.y; o.angle = v.base.angle; } void loose; }); });
  }
  show(a: Armour, up: (c: number) => boolean): void {
    const { s } = this; this.cells.forEach((v, c) => { const q = a.cells[c]; this.up[c] = up(c); v.base.setImage(s.art.get(up(c) ? 'cell-up' : 'cell-flat')); v.base.angle = q.loose ? (c % 2 ? 7 : -7) : 0; for (const o of v.over) o.kill(); v.over = []; const put = (n: string): Actor => { const o = s.pic(s.art.get(n), cellX(c), v.base.y, L.cell + 1 + v.over.length, { width: 104, height: 154 }); o.angle = v.base.angle; v.over.push(o); return o; }; if (a.lined[pieceOf(c)]) put('lining'); q.gold.forEach((g, i) => put(`seam-${g.k}-${i}`)); if (q.crack) put(`crack-${q.crack.k}-${Math.min(1, q.gold.length)}`); if (!up(c)) for (const o of v.over) o.alpha = 0.6; });
  }
  /** The last thing laid on a cell comes in slowly: a crack that runs, gold that flows. */
  grow(c: number, span: number): Promise<void> { const o = this.cells[c].over[this.cells[c].over.length - 1]; if (!o) return Promise.resolve(); o.alpha = 0; return this.s.run(span, (k) => { if (o.alive) { o.alpha = k; o.scaleX = 0.35 + 0.65 * k; } }); }
  names(y: number): void { (['arm', 'chest', 'boot'] as Word[]).forEach((w, p) => { const all = cellsOf(p); this.s.text((cellX(all[0]) + cellX(all[all.length - 1])) / 2, y, this.s.word(w), 24, C.shade, L.hud); }); }
}
export { Heap };
