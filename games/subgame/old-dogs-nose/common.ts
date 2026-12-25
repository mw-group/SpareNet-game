// What the scenes share: the look of the stage, talking, and what is kept.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import { CASES, type Case, type Knack, type Nose, type Who } from './rules';
import { hear, MUSIC } from './sounds';
import { Heap, lengthOf, Stage, type Lang } from './stage';
import { DOG, say, WHO, WORDS, type Line, type Word } from './words';

export const L = { back: -60, far: -50, air: -20, folk: 10, hud: 60, tip: 120, fly: 200, veil: 300, sheet: 310, talk: 400 };
export interface Run { n: number; nose: Nose; /** Whom the player has crossed out. */ met: number[] }
export class Kept { bones = 0; done: number[] = []; paws: boolean[] = []; why: boolean[] = []; gifts: number[] = []; knacks: Knack[] = []; take: Knack[] = []; told: string[] = []; at = 0; run: Run | null = null; plain: Case | null = null; plainDone = 0; ended = false; /** The evening still to come. */ eve = -1 }
export const PLAIN = 12;
export const caseOf = (k: Kept, n: number): Case => n === PLAIN ? k.plain ?? CASES[0] : CASES[n];
export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string, back: string = C.paper) {
    const art = new Art(ctx);
    super(ctx, { ink: C.chalk, soft: C.pale, pale: C.chalk, ring: '#fff3cf', plate: (kind, w, h) => art.plate(kind, w, h), body: (lang) => (lang as Lang) === 'zh' ? ['body-zh', 1] : (lang as Lang) === 'ja' ? ['body-ja', 0.96] : ['body', 1.04], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1.12] : (lang as Lang) === 'ja' ? ['sign-ja', 0.96] : ['sign', 1.02],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.25 : 0.4 }) });
    this.art = art; this.box(0, 0, 4000, 4000, back, L.back - 1); this.kept = Object.assign(new Kept(), ctx.save.get<Partial<Kept>>('kept', {})); if (song) this.play(song);
  }
  play(song: string, volume = 0.3): void { this.ctx.audio.music(song ? MUSIC[song] : null, { volume: volume, fade: 2 }); }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line): string { return say(l, this.lang); }
  tag(x: number, y: number, text: string, size: number, layer = L.tip, kind = 'board', wide = 900): Actor[] { const t = this.wrapped(text, size, wide - 50), rows = t.split('\n'), f = this.look.body(this.lang)[1], w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size * f))) + 54), h = rows.length * size * 1.34 + 22; return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 1, t, size, kind === 'paper' || kind === 'main' ? C.ink : C.chalk, layer + 1)]; }
  veil(alpha = 0.6): Actor { const v = this.box(0, 0, 2600, 1600, '#121118', L.veil); v.alpha = alpha; return v; }
  save(): void { this.ctx.save.set('kept', this.kept); }
  tell(id: string): boolean { if (this.kept.told.includes(id)) return false; this.kept.told.push(id); this.save(); return true; }
  warm(names: () => string[]): void { this.each(() => { const n = names().find((v) => !this.art.has(v)); if (n) this.art.part(n, 5); }); }
  /** Lines spoken one after the other; a press goes on. 'dog' only thinks. */
  async talk(lines: [Who | 'dog', Line][]): Promise<void> {
    if (!lines.length) return; let tap: (() => void) | null = null, on = true; const was = this.onBack, first = this.first; this.deep++; this.onBack = () => { const f = tap; tap = null; f?.(); }; this.spot({ x: 0, y: 0, w: 2600, h: 1600, layer: L.talk, tag: 'talk', alive: () => on, go: () => this.onBack?.() }); this.lead('talk');
    for (const [who, l] of lines) { const h = new Heap(), dog = who === 'dog'; h.add(this.plate('paper', 60, -252, 1090, 184, L.talk)); h.add(dog ? this.pic(this.art.get('dog-sit'), -520, -210, L.talk + 1, { width: 250, height: 174 }) : this.pic(this.art.get('p-' + who), -505, -190, L.talk + 1, { width: 190, height: 300 })); h.add(this.text(-370, -194, this.line(dog ? DOG : WHO[who][0]), 27, C.rust, L.talk + 1, { align: 'left' })); h.add(this.text(-370, -268, this.wrapped(this.line(l), 32, 900), 32, dog ? '#5b5560' : C.ink, L.talk + 1, { align: 'left' })); hear(this.ctx, dog ? 'move' : 'talk', { volume: 0.26, rate: dog ? 0.6 : { bean: 1.45, mai: 0.95, qi: 1.1, fang: 0.74, su: 1.25, shui: 0.88, bai: 1.12, head: 0.8, gran: 0.7 }[who] }); await new Promise<void>((ok) => { tap = ok; }); hear(this.ctx, 'move', { volume: 0.3 }); h.clear(); }
    on = false; this.deep--; this.onBack = was; this.lead(first);
  }
  rest(rows: [Word, string, () => void][]): void {
    if (this.deep) return; this.deep = 1; const h = new Heap(), was = this.onBack, from = this.first, tall = 210 + rows.length * 100; this.ctx.platform.mayLeave(true); h.add(this.veil()); h.add(this.plate('sheet', 0, 0, 640, tall, L.sheet)); h.add(this.sign(0, tall / 2 - 66, this.word('pause'), 46, C.gold, L.sheet + 1)); h.add(this.text(0, 44 - tall / 2, this.word('keep'), 26, C.pale, L.sheet + 1)); const close = (): void => { h.clear(); this.deep = 0; this.onBack = was; this.ctx.platform.mayLeave(false); this.lead(from); }; this.onBack = close;
    rows.forEach(([w, tag, go], i) => { h.add(this.button({ x: 0, y: tall / 2 - 160 - i * 100, w: 470, h: 86, label: this.word(w), size: 33, kind: i ? 'button' : 'main', color: i ? C.chalk : C.ink, layer: L.sheet + 1, tag: tag, go: () => { close(); go(); } })); }); this.lead(rows[0][1]);
  }
}
export { Heap };
