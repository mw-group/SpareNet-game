// What the scenes share: the look of the stage, the colours of the hours, talking, and what is kept.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import type { Game, Gear, Hero } from './rules';
import { hear, MUSIC } from './sounds';
import { Heap, lengthOf, Stage, type Lang } from './stage';
import { NAME, say, WORDS, type Line, type Word } from './words';

export const L = { sky: -60, ground: -40, shadow: -30, spot: -20, folk: 10, hud: 60, tip: 120, fly: 200, veil: 300, sheet: 310, talk: 400 };
export interface Fight { g: Game; /** The pages before, for taking back. */ past: string[]; undos: number; from: number[]; lampFrom: number }
export class Kept { coins = 0; gear: Gear = {}; won: boolean[] = []; sealA: boolean[] = []; sealB: boolean[] = []; frost: boolean[] = []; heard: number[] = []; told: string[] = []; at = 0; winter = false; ended = false; fight: Fight | null = null; }
/** What lies behind and what is walked on, hour by hour: lilac morning, white noon, orange and violet evening. The last is night. */
export const HOURS: [back: string, ground: string][] = [['#8d7fb5', '#d9c8dc'], ['#a48bb8', '#e8d2d8'], ['#c79fae', '#f3dcc8'], ['#dcb394', '#f8e3bd'], ['#e6bf83', '#fbe8bb'], ['#eac77c', '#fdeec4'], ['#edca78', '#fef0c6'], ['#edc070', '#fdebb9'], ['#ecac60', '#fbdda0'], ['#e8934f', '#f8cb8a'], ['#de7443', '#f3b377'], ['#c45849', '#ea9a6c'], ['#97435a', '#db8069'], ['#241a48', '#6b5b9e']];
export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string, back: string = C.plum) {
    const art = new Art(ctx);
    super(ctx, { ink: C.cream, soft: C.pale, pale: C.cream, ring: C.cream, plate: (kind, w, h) => art.plate(kind, w, h), body: (lang) => (lang as Lang) === 'zh' ? ['body-zh', 1] : (lang as Lang) === 'ja' ? ['body-ja', 0.94] : ['body', 1.06], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1] : (lang as Lang) === 'ja' ? ['sign-ja', 0.94] : ['sign', 1.1],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.3 : 0.5 }) });
    this.art = art; this.box(0, 0, 4000, 4000, back, L.sky - 1); this.kept = Object.assign(new Kept(), ctx.save.get<Partial<Kept>>('kept', {})); if (song) this.play(song);
  }
  play(song: string): void { this.ctx.audio.music(MUSIC[song], { volume: 0.32, fade: 1.5 }); }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line): string { return say(l, this.lang); }
  /** Words on a plate of their own, by their middle. */
  tag(x: number, y: number, text: string, size: number, layer = L.tip, kind = 'dark', wide = 900): Actor[] { const t = this.wrapped(text, size, wide - 50), rows = t.split('\n'), f = this.look.body(this.lang)[1], w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size * f))) + 50), h = rows.length * size * 1.34 + 20; return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 1, t, size, kind === 'paper' || kind === 'main' || kind === 'light' ? C.night : C.cream, layer + 1)]; }
  veil(alpha = 0.55): Actor { const v = this.box(0, 0, 2600, 1600, C.night, L.veil); v.alpha = alpha; return v; }
  save(): void { this.ctx.save.set('kept', this.kept); }
  tell(id: string): boolean { if (this.kept.told.includes(id)) return false; this.kept.told.push(id); this.save(); return true; }
  warm(names: string[]): void { let i = 0; this.each(() => { while (i < names.length && this.art.has(names[i])) i++; if (i < names.length) this.art.part(names[i], 6); }, () => i < names.length); }
  /** Lines spoken one after the other; a press goes on. */
  async talk(lines: [Hero | 'dial', Line][]): Promise<void> {
    if (!lines.length) return; let tap: (() => void) | null = null, on = true; const was = this.onBack, first = this.first; this.deep++; this.onBack = () => { const f = tap; tap = null; f?.(); }; this.spot({ x: 0, y: 0, w: 2600, h: 1600, layer: L.talk, tag: 'talk', alive: () => on, go: () => this.onBack?.() }); this.lead('talk');
    for (const [who, l] of lines) { const h = new Heap(), t = this.line(l); h.add(this.plate('paper', 60, -240, 1080, 190, L.talk)); h.add(this.pic(this.art.get(who === 'dial' ? 's-keeper' : 's-' + who), -490, -200, L.talk + 1, { width: 190, height: 260 })); h.add(this.text(-360, -178, this.line(NAME[who]), 27, C.wine, L.talk + 1, { align: 'left' })); h.add(this.text(-360, -254, this.wrapped(t, 33, 900), 33, C.night, L.talk + 1, { align: 'left' })); hear(this.ctx, 'talk', { volume: 0.3, rate: { yan: 1, chun: 1.3, geng: 0.8, mo: 0.66, dial: 0.72 }[who] }); await new Promise<void>((ok) => { tap = ok; }); hear(this.ctx, 'move', { volume: 0.4 }); h.clear(); }
    on = false; this.deep--; this.onBack = was; this.lead(first);
  }
  /** The sheet for a short rest. */
  rest(rows: [Word, string, () => void][]): void {
    if (this.deep) return; this.deep = 1; const h = new Heap(), was = this.onBack, from = this.first, tall = 210 + rows.length * 100; this.ctx.platform.mayLeave(true); h.add(this.veil()); h.add(this.plate('dark', 0, 0, 600, tall, L.sheet)); h.add(this.sign(0, tall / 2 - 66, this.word('pause'), 48, C.amber, L.sheet + 1)); h.add(this.text(0, 44 - tall / 2, this.word('keep'), 26, C.pale, L.sheet + 1)); const close = (): void => { h.clear(); this.deep = 0; this.onBack = was; this.ctx.platform.mayLeave(false); this.lead(from); }; this.onBack = close;
    rows.forEach(([w, tag, go], i) => { h.add(this.button({ x: 0, y: tall / 2 - 160 - i * 100, w: 430, h: 86, label: this.word(w), size: 33, kind: i ? 'button' : 'main', color: i ? C.cream : C.night, layer: L.sheet + 1, tag: tag, go: () => { close(); go(); } })); }); this.lead(rows[0][1]);
  }
}
export { Heap };
