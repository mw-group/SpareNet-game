// What the scenes share: the look of the stage, what is kept, faces, the pause sheet, and how a match is set up.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import { BELLS, MARKS, open, TABLES, type Hand, type Match, type Rules, type Skill } from './rules';
import { hear, MUSIC } from './sounds';
import { Heap, lengthOf, Stage } from './stage';
import { PEOPLE, say, WORDS, type Line, type Rule, type Word } from './words';

export const L = { back: -60, floor: -50, mark: -40, folk: 0, hand: 100, air: 300, hud: 500, tip: 540, veil: 600, sheet: 610 };
/** A match that is being played: table (-1: one of their own making), who sits on each seat (-1: somebody holding this device), how the others play. */
export interface Run { n: number; m: Match; who: number[]; hands: Hand[]; begun: boolean; /** Claims of the first seat: how many, how many right. */ hit: [number, number] }
export class Kept {
  strokes: number[] = []; corner: boolean[] = []; bells = 0; have: Skill[] = []; bring: Skill | null = null; bags: string[] = ['old']; bag = 'old'; met: number[] = [0, 0, 0, 0, 0, 0, 0, 0]; heard: number[] = [0, 0, 0, 0, 0, 0, 0, 0]; cups = 0; told: string[] = []; ended = false; at = 0; run: Run | null = null;
  own: { n: number; humans: number; h: number; hard: boolean; rules: Rule[] } = { n: 4, humans: 2, h: 5, hard: false, rules: [] };
}
export const passed = (k: Kept, n: number): boolean => (k.strokes[n] ?? 0) >= MARKS;
export const done = (k: Kept): number => { let n = 0; while (n < TABLES.length && passed(k, n)) n++; return n; };
export const rulesOf = (r: Rules): Rule[] => [...(r.light ? ['light'] : []), ...(r.last ? ['last' + r.last] : []), ...(r.same ? ['same'] : []), ...(r.low ? ['low'] : []), ...(r.two ? ['two'] : []), ...(r.sheet !== 'plain' ? [r.sheet] : [])] as Rule[];
/** The very first hand is always the same one: somebody points at the two best the player has. */
const FIRST = 7;
export function sit(k: Kept, n: number): void { const t = TABLES[n], seed = n === 0 && !k.told.includes('weight') ? FIRST : (Date.now() ^ n * 7919) | 0; k.at = n; k.run = { n: n, m: open(t.folk.length + 1, t.h, t.rules, [k.bring, ...t.folk.map(() => null)], seed), who: [-1, ...t.folk.map(([w]) => w)], hands: [{ old: true, slip: 0 }, ...t.folk.map(([w, slip]) => ({ old: w > 3, slip: slip }))], begun: false, hit: [0, 0] }; }
/** A table of one's own: people round this device first, then the computer's. */
export function sitOwn(k: Kept): void { const o = k.own, pool = o.hard ? [4, 5, 6, 7] : [0, 1, 2, 3], from = Math.floor(Math.random() * 4), who = Array.from({ length: o.n }, (_, i) => i < o.humans ? -1 : pool[(from + i) % 4]), has = (r: Rule): boolean => o.rules.includes(r), rules: Rules = { sheet: has('bitter') ? 'bitter' : has('wild') ? 'wild' : 'plain', ...(has('light') ? { light: true } : {}), ...(has('last2') ? { last: 2 } : {}), ...(has('same') ? { same: true } : {}), ...(has('low') ? { low: true } : {}), ...(has('two') && o.n > 3 ? { two: true } : {}) }; k.run = { n: -1, m: open(o.n, o.h, rules, who.map(() => null), Date.now() | 0), who: who, hands: who.map((w) => ({ old: w > 3, slip: 12 })), begun: false, hit: [0, 0] }; }
/** Counts a finished match. Gives whether the next table has opened by it. */
export function count(k: Kept, r: Run, place: number): boolean { if (r.n < 0) return false; const was = passed(k, r.n); k.strokes[r.n] = Math.min(99, (k.strokes[r.n] ?? 0) + place); if (place === 3) k.corner[r.n] = true; for (const w of r.who) if (w >= 0) k.met[w]++; const now = !was && passed(k, r.n); if (now) k.bells += BELLS; return now; }

export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string, back = '#d3e0c6') {
    const art = new Art(ctx);
    super(ctx, { ink: C.ink, soft: C.soft, pale: C.paper, ring: C.brick, plate: (kind, w, h) => art.plate(kind, w, h), body: (lang) => lang === 'zh' ? ['body-zh', 1] : lang === 'ja' ? ['body-ja', 1] : ['body', 1], sign: (lang) => lang === 'zh' ? ['sign-zh', 1] : lang === 'ja' ? ['sign-ja', 1] : ['sign', 1],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.25 : 0.4 }) });
    Stage.use = 'use'; Stage.use2 = 'use'; Stage.back2 = 'back'; this.art = art; this.box(0, 0, 4000, 4000, back, L.back - 1); this.kept = Object.assign(new Kept(), ctx.save.get<Partial<Kept>>('kept', {})); if (song) this.ctx.audio.music(MUSIC[song], { volume: 0.3, fade: 2 });
  }
  /** Pictures are as large as they are shown; plates have their shadow outside. */
  plate(kind: string, x: number, y: number, w: number, h: number, layer: number): Actor { return this.pic(this.look.plate(kind, w, h), x, y, layer, { width: w + 10, height: h + 10 }); }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line, n: string | number = ''): string { return say(l, this.lang, n); }
  save(): void { this.ctx.save.set('kept', this.kept); }
  tell(id: string): boolean { if (this.kept.told.includes(id)) return false; this.kept.told.push(id); this.save(); return true; }
  warm(names: () => string[]): void { this.each(() => { const n = names().find((v) => !this.art.has(v)); if (n) this.art.part(n, 5); }); }
  veil(alpha = 0.55): Actor { const v = this.box(0, 0, 2600, 1600, C.night, L.veil); v.alpha = alpha; return v; }
  /** Words on a small plate, as wide as they are. */
  tag(x: number, y: number, text: string, size: number, layer: number, kind = 'tip', wide = 900): Actor[] { const t = this.wrapped(text, size, wide - 50), rows = t.split('\n'), w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size))) + 52), h = rows.length * size * 1.32 + 24; return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 1, t, size, kind === 'dark' || kind === 'on' ? C.cream : C.ink, layer + 1)]; }
  face(who: number, mood: number, x: number, y: number, size: number, layer: number): Actor { return this.pic(this.art.get(`f${who}-${mood}`), x, y, layer, { width: size, height: size }); }
  /** The round place of somebody who holds this device. */
  human(seat: number, x: number, y: number, size: number, layer: number): Actor[] { return [this.pic(this.art.get('mark'), x, y, layer, { width: size * 1.1, height: size * 1.1 }), this.dot(x, y, size * 0.36, C.brick, layer + 1), this.sign(x, y + 1, String(seat + 1), size * 0.5, C.cream, layer + 2)]; }
  /** What somebody on a seat is called. */
  called(r: Run, seat: number): string { const w = r.who[seat]; return w >= 0 ? this.line(PEOPLE[w].name) : r.who.filter((v) => v < 0).length === 1 ? this.word('you') : this.word('player', seat + 1); }
  price(p: number | null, x: number, y: number, size: number, layer: number): Actor[] {
    if (p === null) return [this.pic(this.art.get('veil'), x, y, layer, { width: size * 1.35, height: size * 0.7 })];
    const k = p > 0 ? 'good' : p < 0 ? 'bad' : 'zero', q = k === 'bad' ? size * 60 / 68 : k === 'zero' ? size * 54 / 68 : size; return [this.pic(this.art.get('tag-' + k), x, y, layer, { width: k === 'zero' ? size * 60 / 68 : size, height: q }), this.sign(x - (k === 'bad' ? size * 0.04 : 0), y + 1, num(p), size * 0.5, C.ink, layer + 1)];
  }
  sheet(rows: [Word, string, () => void][], head: Word, foot: Word): void {
    if (this.deep) return; this.deep = 1; const h = new Heap(), was = this.onBack, from = this.first, tall = 220 + rows.length * 96; this.ctx.platform.mayLeave(true); h.add(this.veil()); h.add(this.plate('sheet', 0, 0, 620, tall, L.sheet)); h.add(this.sign(0, tall / 2 - 72, this.word(head), 44, C.ink, L.sheet + 1)); h.add(this.text(0, 58 - tall / 2, this.word(foot), 26, C.soft, L.sheet + 1)); const close = (): void => { h.clear(); this.deep = 0; this.onBack = was; this.ctx.platform.mayLeave(false); this.lead(from); }; this.onBack = close;
    rows.forEach(([w, tag, go], i) => { h.add(this.button({ x: 0, y: tall / 2 - 160 - i * 94, w: 460, h: 82, label: this.word(w), size: 31, kind: i ? 'button' : 'main', layer: L.sheet + 1, tag: tag, go: () => { close(); go(); } })); }); this.lead(rows[0][1]);
  }
}
/** Below zero with a real minus. */
export const num = (p: number): string => p < 0 ? '−' + -p : String(p);
export { Heap };
