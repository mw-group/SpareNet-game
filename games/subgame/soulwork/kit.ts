// The flat screen: letters, the sheet that lies on top, and what moves for a moment. The papers themselves are in slips.ts.

import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Skin, type SkinStyle } from '../../../engine/api/skin';
import { LANGS } from './langs';
import { hear } from './sounds';
import { pick, WORDS, type Lang, type Line } from './words';

export const W = 1280, H = 720;
/** Ink on old paper; the one warm colour is that of the lamps, red is the colour of a seal. */
export const INK = '#24211e', FAINT = '#6b655c', AMBER = '#95500f', PAPER = '#e9e4d9', RED = '#9c3226', GREEN = '#66715c';
export const L = { hud: 30, big: 60, shade: 80, sheet: 90 };
/** Keys, buttons of a gamepad and places on the glass, by what they do. */
const KEYS: Record<string, [keys: string, pad: string, touch: string]> = {
  move: ['wasd', 'stickL', 'ring'], look: ['mouse', 'stickR', 'drag'], light: ['mouseL', 'RB', 't-light'], heavy: ['shiftL', 'RT', 't-heavy'], guard: ['mouseR', 'LB', 't-guard'], parry: ['mouseR', 'LB', 't-guard'], roll: ['space', 'B', 't-roll'],
  lock: ['mouseM', 'LT', 't-lock'], drink: ['R', 'X', 't-drink'], use: ['E', 'A', 't-use'], toss: ['Q', 'LB + Y', 't-toss'], lay: ['G', 'Y', 'II'], menu: ['esc', 'Start', 'Ⅱ'],
};
/** The words on the round buttons of a touch screen; the hints in words.ts (t-…) call them by the same names. The faces are paper with a ring of ink. */
const word = (k: string): { label: Record<string, string> } => { const [en, ja, zh] = WORDS['t-' + k]; return { label: { en, ja, zh } }; };
const TOUCH: SkinStyle = { font: 'body', controls: { alpha: 0.88, button: { image: 'ui-pad', text: { color: INK, size: 25 } }, stick: { base: { image: 'ui-stick' }, knob: { image: 'ui-knob' } },
  buttons: { ...Object.fromEntries(['heavy', 'guard', 'roll', 'lock', 'drink', 'use', 'toss'].map((k) => [k, word(k)])), light: { image: 'ui-pad-big', ...word('light') } } } };
/** What lies on the screen and takes the hands: one at a time, the one opened last. */
export interface Lying { show(on: boolean): void; steer(dt: number): void; kill(at?: boolean): void }

export class Screen {
  readonly ctx: Ctx; readonly lang: Lang; readonly body: string; readonly head: string; readonly skin: Skin;
  private sheets: Lying[] = []; private anims: { t: number; wait: number; span: number; fn: (k: number) => void }[] = [];
  constructor(ctx: Ctx) { this.ctx = ctx; this.skin = skin(ctx, TOUCH); const l = LANGS.find((k) => k === ctx.platform.lang.slice(0, 2)) ?? 'en'; this.lang = l; this.body = l === 'ja' ? 'body-ja' : 'body'; this.head = l === 'zh' ? 'title-zh' : 'title'; }
  say(key: string, a: string | number = '', b: string | number = ''): string {
    const text = pick(WORDS[key] ?? [key, key, key], this.lang).replace('#', String(a)).replace('@', String(b)), again = typeof a === 'string' ? this.again.get(a) : undefined; return again ? this.names(text, () => this.say(key, again(), b)) : text;
  }
  /** Words that name a key, and how they are said anew for whoever takes up the gamepad, the keyboard or the glass while they are read: see Slip.rename. */
  readonly again = new Map<string, () => string>(); readonly slips = new Set<{ rename(): void }>(); private hands = '';
  private names(text: string, again: () => string): string { this.again.set(text, again); return text; }
  pick(l: Line | readonly string[]): string { return pick(l as Line, this.lang); }
  /** What it is called where it is pressed. The round buttons bear words that also stand in the sentence, so they are quoted. */
  key(what: string): string {
    const k = KEYS[what][{ keys: 0, pad: 1, touch: 2 }[this.ctx.input.device]], word = WORDS[k] ? this.say(k) : k;
    return this.names(!WORDS[k] || !k.startsWith('t-') ? word : this.lang === 'ja' ? `「${word}」` : this.lang === 'en' ? `"${word}"` : `“${word}”`, () => this.key(what));
  }
  private pads = 0;
  /** The gamepad he plays with has just gone: pulled out, or its battery is flat. Asked once in every frame of play. */
  pulled(): boolean { const { pads, device } = this.ctx.input, gone = pads < this.pads && device === 'pad'; this.pads = pads; return gone; }
  /** Small and held in the hand: letters and places to press are larger. */
  get touch(): boolean { const d = this.ctx.input.device, g = globalThis as { innerWidth?: number; innerHeight?: number }; return d === 'touch' || (d === 'pad' && Math.min(g.innerWidth ?? 999, g.innerHeight ?? 999) < 500); }
  /** The least a finger needs: 44 points of the glass, in the measures of the papers. Nothing for a mouse, keys and a gamepad. */
  get finger(): number { const g = globalThis as { innerHeight?: number }; return this.ctx.input.device === 'touch' && g.innerHeight ? Math.ceil(44.2 * this.ctx.screen.full.height / g.innerHeight) : 0; }
  /** What a press does now, and with what it is pressed; a finger presses the word itself, which ends in a blank to be told from the same word on another place. */
  press(text: string): string { return this.names(this.ctx.input.device === 'touch' ? text + ' ' : `${this.key('use')}　${text}`, () => this.press(text)); }
  /** What leads back from a sheet. */
  leave(): string { const d = this.ctx.input.device, back = this.say('back'); return this.names(d === 'touch' ? back + ' ' : `${d === 'pad' ? 'B' : 'Esc'}  ${back}`, () => this.leave()); }
  /** The edges of what is seen, inside notch and home bar. */
  get edge(): { l: number; r: number; t: number; b: number } { const { full: f, safe: a } = this.ctx.screen; return { l: -f.width / 2 + a.left, r: f.width / 2 - a.right, t: f.height / 2 - a.top, b: -f.height / 2 + a.bottom }; }
  hear(name: string, volume = 1): void { hear(this.ctx, name, { volume }); }
  box(x: number, y: number, width: number, height: number, color: string, layer: number, radius = 0): Actor { return this.ctx.world.spawn({ x, y, shape: { kind: 'rect', width, height, color, radius }, layer }); }
  text(x: number, y: number, text: string, size: number, color: string, layer: number, more: Partial<TextDef> = {}): Actor { return this.ctx.world.spawn({ x, y, layer, text: { text, size, color, font: this.body, align: 'center', ...more } }); }
  run(span: number, fn: (k: number) => void, wait = 0): void { this.anims.push({ t: 0, wait, span, fn }); }

  /** Its scene has been left. What arrives after that shows nothing any more: it would stand in the next scene, where nobody takes it away before its picture goes. */
  over = false;
  private files = new Map<string, { users: number; here: boolean; /** How often it was given back. */ turn: number }>();
  /** Fetches a large picture of the interface and holds it until `give`; the graphics card is small on phones. */
  async take(name: string): Promise<void> { let f = this.files.get(name); if (!f) this.files.set(name, (f = { users: 0, here: false, turn: 0 })); f.users++; if (!f.here) { await this.ctx.load([name]); if (this.over) return new Promise(() => undefined); f.here = true; if (f.users <= 0) this.free(name); } }
  /** Nobody looks at it any more; it goes a moment later, when what showed it is gone for certain. Taken and given back again meanwhile, the moment begins anew. */
  give(name: string): void { const f = this.files.get(name); if (f && --f.users <= 0 && f.here) this.free(name); }
  private free(name: string): void { const turn = ++this.files.get(name)!.turn; void this.ctx.time.wait(0.5).then(() => { const f = this.files.get(name); if (!this.over && f && f.users <= 0 && f.here && f.turn === turn) { this.files.delete(name); this.ctx.release([name]); } }); }
  has(name: string): boolean { return !!this.files.get(name)?.here; }

  get open(): boolean { return this.sheets.length > 0; }
  sheet(s: Lying): void { this.sheets[this.sheets.length - 1]?.show(false); this.sheets.push(s); }
  shut(s: Lying): void { const top = this.sheets[this.sheets.length - 1] === s; this.sheets = this.sheets.filter((q) => q !== s); s.kill(); if (top) this.sheets[this.sheets.length - 1]?.show(true); }
  shutAll(): void { for (const s of this.sheets) s.kill(); this.sheets = []; }
  update(dt: number): void {
    const d = this.ctx.input.device; if (d !== this.hands) { if (this.hands) for (const q of this.slips) q.rename(); this.hands = d; }
    const all = this.anims; this.anims = []; for (const a of all) { if (a.wait > 0) { a.wait -= dt; this.anims.push(a); continue; } a.t = Math.min(1, a.t + dt / a.span); a.fn(a.t); if (a.t < 1) this.anims.push(a); }
    this.sheets[this.sheets.length - 1]?.steer(dt);
  }
}
