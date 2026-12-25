// What the scenes share: the look of the stage, what is kept, faces, the pause sheet, and how a night is begun.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import { BEST, COOKIES, HOUSES, start, type House, type Slip, type State } from './rules';
import { hear, MUSIC } from './sounds';
import { Heap, lengthOf, Stage, type Button } from './stage';
import { PEOPLE, say, WORDS, type Line, type Word } from './words';

export const L = { back: -60, floor: -50, sign: -40, folk: 0, air: 300, hud: 500, tip: 540, veil: 600, sheet: 610 };
/** match: run, then run after. spoon: only the second half, for the spoon. flee, catch: the butler. duo: two people on one device. fresh: a house made tonight. */
export type Mode = 'match' | 'spoon' | 'flee' | 'catch' | 'duo' | 'fresh';
/** A night that is being played. half 0: the first player runs; half 1: runs after. ran: rounds the first player lasted (13: until the morning). was: the room each one came from. */
export interface Run { n: number; mode: Mode; half: 0 | 1; state: State; round: number; ran: number; was: [number | null, number | null]; who: number; house?: House; best: number }
export class Kept { won: boolean[] = []; spoon: boolean[] = []; lost: number[] = []; keys: [boolean, boolean][] = []; cookies = 0; have: Slip[] = ['plain']; shoe: Slip = 'plain'; told: string[] = []; ended = false; ring = false; at = 0; two = false; run: Run | null = null }
export const done = (k: Kept): number => { let n = 0; while (n < HOUSES.length && k.won[n]) n++; return n; };
export const keysOf = (k: Kept): number => k.keys.reduce((a, v) => a + (v?.[0] ? 1 : 0) + (v?.[1] ? 1 : 0), 0);
export const houseOf = (r: Run): House => r.house ?? HOUSES[r.n];
export const FIRST_HALF = (m: Mode): 0 | 1 => m === 'spoon' || m === 'catch' ? 1 : 0;
export function begin(k: Kept, n: number, mode: Mode, house?: House, best = BEST[n] ?? 5): void { const h = house ?? HOUSES[n], old = k.run?.n === n && k.run.mode === 'match' && mode === 'spoon' ? k.run.ran : 0; k.at = Math.max(0, n); k.run = { n: n, mode: mode, half: FIRST_HALF(mode), state: start(h), round: 1, ran: old, was: [null, null], who: mode === 'flee' || mode === 'catch' ? 14 : mode === 'fresh' ? 7 + Math.floor(Math.random() * 7) : n, best: best, ...(house ? { house: house } : {}) }; }
/** The round in which the one who is run after has to be caught, at the latest; 12 if there is no such round. */
export const target = (r: Run): number => r.half === 0 || r.mode === 'duo' ? 12 : r.mode === 'spoon' ? r.best + 1 : r.mode === 'catch' ? r.best : Math.min(12, r.ran);
/** A night is won: cookies for the first time. */
export function win(k: Kept, r: Run): boolean { if (r.mode !== 'match' || k.won[r.n]) return false; k.won[r.n] = true; k.cookies += COOKIES; return true; }

const LIGHT = ['main', 'light', 'tip'];
export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string) {
    const art = new Art(ctx);
    super(ctx, { ink: C.cream, soft: C.pale, pale: C.cream, ring: '#fff4cf', plate: (kind, w, h) => art.plate(kind, w, h), body: (lang) => lang === 'zh' ? ['body-zh', 1] : lang === 'ja' ? ['body-ja', 1] : ['body', 1], sign: (lang) => lang === 'zh' ? ['sign-zh', 1.08] : lang === 'ja' ? ['sign-ja', 1] : ['sign', 1.08],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.25 : 0.4 }) });
    Stage.use = 'use'; Stage.use2 = 'stay'; Stage.back2 = 'back'; this.art = art; this.box(0, 0, 4000, 4000, '#0c2a25', L.back - 1); this.kept = Object.assign(new Kept(), ctx.save.get<Partial<Kept>>('kept', {})); if (song) this.ctx.audio.music(MUSIC[song], { volume: 0.3, fade: 2 });
  }
  /** Pictures are as large as they are shown; plates have their shadow outside. */
  plate(kind: string, x: number, y: number, w: number, h: number, layer: number): Actor { return this.pic(this.look.plate(kind, w, h), x, y, layer, { width: w + 10, height: h + 10 }); }
  button(o: Parameters<Stage['button']>[0]): Button { return super.button({ ...o, color: o.color ?? (LIGHT.includes(o.kind ?? 'button') ? C.ink : C.cream) }); }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line, n: string | number = ''): string { return say(l, this.lang, n); }
  save(): void { this.ctx.save.set('kept', this.kept); }
  tell(id: string): boolean { if (this.kept.told.includes(id)) return false; this.kept.told.push(id); this.save(); return true; }
  warm(names: () => string[]): void { this.each(() => { const n = names().find((v) => !this.art.has(v)); if (n) this.art.part(n, 6); }); }
  /** A large picture that is painted piece by piece and then comes up; the page is there at once. */
  behind(name: string, w: number, h: number): Actor { const a = this.pic(this.art.get('him'), 0, 0, L.back, { width: w, height: h }); a.alpha = 0; let on = false; const show = (): void => { on = true; a.setImage(this.art.get(name)); }; if (this.art.has(name)) { show(); a.alpha = 1; } else this.each(() => { if (!on && this.art.part(name, 14)) { show(); void this.run(0.35, (k) => { a.alpha = k; }); } }, () => !on && a.alive); return a; }
  veil(alpha = 0.6): Actor { const v = this.box(0, 0, 2600, 1600, '#06150f', L.veil); v.alpha = alpha; return v; }
  /** Words on a small plate, as wide as they are. */
  tag(x: number, y: number, text: string, size: number, layer: number, kind = 'tip', wide = 900): Actor[] { const t = this.wrapped(text, size, wide - 60), rows = t.split('\n'), w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size))) + 64), h = rows.length * size * 1.32 + 26; return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 1, t, size, LIGHT.includes(kind) ? C.ink : C.cream, layer + 1)]; }
  /** who: 0 to 14 the hotel, 15 the player, 16 the second player. */
  face(who: number, mood: number, x: number, y: number, size: number, layer: number): Actor { return this.pic(this.art.get(this.faceName(who, mood)), x, y, layer, { width: size, height: size }); }
  faceName(who: number, mood: number): string { return who === 16 ? 'f15b-0' : `f${who}-${mood}`; }
  /** The picture of somebody on the floor. */
  figure(who: number, pose: number): string { return who === 15 ? `me-${this.kept.shoe}-${pose}` : `g${who === 16 ? 1 : who}-${pose}`; }
  nameOf(who: number, r: Run): string { return who === 15 ? this.word(r.mode === 'duo' ? 'one' : 'you') : who === 16 ? this.word('two') : this.line(PEOPLE[who].name); }
  sheet(rows: [Word, string, () => void][], head: Word, foot: Word): void {
    if (this.deep) return; this.deep = 1; const h = new Heap(), was = this.onBack, from = this.first, tall = 230 + rows.length * 96; this.ctx.platform.mayLeave(true); h.add(this.veil()); h.add(this.plate('sheet', 0, 0, 640, tall, L.sheet)); h.add(this.sign(0, tall / 2 - 74, this.word(head), 42, C.cream, L.sheet + 1)); h.add(this.text(0, 60 - tall / 2, this.word(foot), 25, C.pale, L.sheet + 1)); const close = (): void => { h.clear(); this.deep = 0; this.onBack = was; this.ctx.platform.mayLeave(false); this.lead(from); }; this.onBack = close;
    rows.forEach(([w, tag, go], i) => { h.add(this.button({ x: 0, y: tall / 2 - 164 - i * 94, w: 460, h: 82, label: this.word(w), size: 31, kind: i ? 'button' : 'main', layer: L.sheet + 1, tag: tag, go: () => { close(); go(); } })); }); this.lead(rows[0][1]);
  }
}
export { Heap };
