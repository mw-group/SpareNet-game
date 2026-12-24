// Ringpond: letters, paper sheets with buttons for finger, mouse, keys and gamepad, and the saved state.
import type { Actor, Color, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Skin, type SkinStyle } from '../../../engine/api/skin';
import { C, need } from './art';
import { FROGS, PONDS, type Bud, type FrogId, type Page as Picture } from './ponds';
import type { Frog } from './rules';

export const W = 540, H = 960;
export const LAYER = { back: -50, water: -40, float: -20, bud: 10, frog: 30, air: 60, hud: 80, shade: 100, sheet: 102, text: 106 };

// ───────── Saved state ─────────
export interface Kept { frogs: Frog[]; /** Frogs still to come, the next ones first. */ pool: FrogId[]; signs: boolean[]; t: number; neat?: boolean }
export interface Shot { pond: number; frogs: Frog[] }
export interface Store {
  dew: number; at: number; open: number;
  ponds: (Kept | null)[];
  pages: Partial<Record<Picture, Shot>>;
  notes: Record<string, Frog[]>;
  seen: Record<string, boolean>;
  white: { buds: Bud[]; frogs: Frog[] };
  done: boolean;
}
const FRESH: Store = { dew: 0, at: 0, open: 0, ponds: [], pages: {}, notes: {}, seen: {}, white: { buds: [{ x: 32, y: 86 }, { x: 68, y: 86 }, { x: 50, y: 52 }], frogs: [] }, done: false };
export const load = (ctx: Ctx): Store => ({ ...FRESH, ...ctx.save.get<Partial<Store>>('ringpond', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('ringpond', s);
export const keptOf = (s: Store, n: number): Kept => s.ponds[n] ?? { frogs: [], pool: [...PONDS[n].frogs], signs: [false, false, false], t: 0 };

/** An arrangement for the white pond as 32 letters, and back. Six buds and six frogs at most. */
const ABC = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', IDS = Object.keys(FROGS) as FrogId[];
export function encode(buds: Bud[], frogs: Frog[]): string {
  const bits: number[] = [], put = (v: number, n: number): void => { for (let i = n - 1; i >= 0; i--) bits.push((v >> i) & 1); };
  const g = (v: number, from: number, to: number, n: number): number => Math.max(0, Math.min(n, Math.round(((v - from) / (to - from)) * n)));
  put(Math.min(6, buds.length), 3); put(Math.min(6, frogs.length), 3);
  for (let i = 0; i < 6; i++) { const b = buds[i]; put(b ? g(b.x, 5, 95, 15) : 0, 4); put(b ? g(b.y, 8, 132, 31) : 0, 5); }
  for (let i = 0; i < 6; i++) { const f = frogs[i]; put(f ? g(f.x, 5, 95, 15) : 0, 4); put(f ? g(f.y, 8, 132, 15) : 0, 4); put(f ? f.beat : 0, 3); put(f ? IDS.indexOf(f.id) : 0, 4); }
  put(bits.reduce((s, b, i) => (s * 3 + b * (i + 7)) % 1021, 11), 10);
  let out = '';
  for (let i = 0; i < 160; i += 5) out += ABC[bits.slice(i, i + 5).reduce((s, b) => s * 2 + b, 0)];
  return out;
}
export function decode(text: string): { buds: Bud[]; frogs: Frog[] } | null {
  const t = text.toUpperCase().replace(/[^A-Z0-9]/g, '');
  if (t.length !== 32 || [...t].some((c) => !ABC.includes(c))) return null;
  const bits = [...t].flatMap((c) => { const v = ABC.indexOf(c); return [4, 3, 2, 1, 0].map((i) => (v >> i) & 1); });
  let at = 0; const get = (n: number): number => { let v = 0; for (let i = 0; i < n; i++) v = v * 2 + bits[at++]; return v; };
  const nb = get(3), nf = get(3), buds: Bud[] = [], frogs: Frog[] = [];
  for (let i = 0; i < 6; i++) { const x = 5 + get(4) * 6, y = 8 + get(5) * 4; if (i < nb) buds.push({ x, y }); }
  for (let i = 0; i < 6; i++) { const x = 5 + get(4) * 6, y = 8 + (get(4) * 124) / 15, beat = get(3), id = IDS[get(4)]; if (i < nf && id) frogs.push({ id, x, y, beat }); }
  const sum = bits.slice(0, 150).reduce((s, b, i) => (s * 3 + b * (i + 7)) % 1021, 11);
  return nb < 7 && nf < 7 && get(10) === sum ? { buds, frogs } : null;
}

// ───────── Letters and sheets ─────────
const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    paper: { color: '#fbf5e6', color2: '#efe4ca', radius: 26, border: { color: '#cbb98f', width: 2 }, edge: 0, gloss: 0, highlight: 0.6, shadow: { color: '#0b252a80', dy: 8, blur: 20 } },
    main: { color: '#f3b0a6', color2: '#dd7f86', radius: 27, border: { color: '#fbe5d8', width: 2 }, edge: 4, edgeColor: '#a9525e', gloss: 0.12, shadow: { color: '#0b252a50', dy: 4, blur: 8 } },
    side: { color: '#8db07a', color2: '#68905f', radius: 24, border: { color: '#dfe8c4', width: 1.5 }, edge: 3, edgeColor: '#43633f', gloss: 0.08, shadow: { color: '#0b252a40', dy: 3, blur: 6 } },
    quiet: { color: '#f7efda', color2: '#e9ddc0', radius: 22, border: { color: '#cbb98f', width: 1.5 }, edge: 0, gloss: 0 },
    pick: { color: '#ffdf9a55', color2: '#ffdf9a55', radius: 30, border: { color: '#e08f2e', width: 5 }, edge: 0, gloss: 0, highlight: 0 },
    strip: { color: '#12343acc', color2: '#12343acc', radius: 20, edge: 0, gloss: 0, highlight: 0 },
  },
};
export let sk: Skin;
/** Every scene starts with its own set of plates. */
export function dress(ctx: Ctx): void { sk = skin(ctx, STYLE); }

/** Words at a place; with `room` they shrink until they fit into one line, with `width` they break into lines. */
export function write(ctx: Ctx, x: number, y: number, text: string, size: number, color: Color, layer: number, more: Partial<TextDef> & { room?: number } = {}): Actor {
  size = Math.max(18, size); // 13 real pixels on a phone 390 wide
  const { room, ...look } = more, a = ctx.world.spawn({ x, y, layer, text: { text, size, color, font: 'text', align: 'center', ...look } });
  if (room && a.width > room) a.scaleX = a.scaleY = room / a.width;
  if (!look.width && look.align === 'left') a.x = x + (a.width * a.scaleX) / 2;
  return a;
}
interface Key { x: number; y: number; w: number; h: number; fn: () => void }

/** A sheet of paper over the pond. */
export class Sheet {
  private all: { kill(): void }[] = [];
  private keys: Key[] = [];
  private mark: Actor | null = null;
  private at = 0; private held = true; private age = 0; private dead = false;
  readonly ctx: Ctx;
  back: (() => void) | null = null;
  tick: ((dt: number) => void) | null = null;
  constructor(ctx: Ctx) { this.ctx = ctx; }
  keep<T extends { kill(): void }>(a: T): T { this.all.push(a); return a; }
  shade(alpha = 0.55): void { const a = this.keep(this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 3, height: H * 2, color: '#0c2a30' }, layer: LAYER.shade })); a.alpha = 0; void a.tween({ alpha }, 0.2); }
  panel(x: number, y: number, width: number, height: number, style = 'paper', lift = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: LAYER.sheet + lift })); }
  text(x: number, y: number, text: string, size: number, color: Color = C.ink, more: Partial<TextDef> & { room?: number } = {}): Actor { return this.keep(write(this.ctx, x, y, text, size, color, LAYER.text, more)); }
  image(x: number, y: number, image: string, width: number, height = width, lift = 0): Actor { need(this.ctx, [image]); return this.keep(this.ctx.world.spawn({ x, y, image, size: { width, height }, layer: LAYER.text + lift })); }
  button(x: number, y: number, w: number, h: number, label: string, fn: () => void, style = 'side', size = 23): void {
    const a = this.panel(x, y, w, h, style, 1);
    if (label) this.text(x, y + 1, label, size, style === 'quiet' ? C.ink : '#fffaf0', { room: w - 26, ...(style === 'quiet' ? {} : { shadow: { color: '#3a2a2a66', dy: -1.5, blur: 2 } }) });
    this.key(x, y, w, h, fn, a);
  }
  key(x: number, y: number, w: number, h: number, fn: () => void, on: Actor): void {
    const k: Key = { x, y, w, h, fn };
    this.keys.push(k);
    on.onTap(() => { if (this.age > 0.2 && !this.dead) { this.at = this.keys.indexOf(k); this.press(k); } });
  }
  private press(k: Key): void { this.ctx.audio.play('tap', { volume: 0.7 }); k.fn(); }
  first(i: number): void { this.at = i; }
  update(dt: number): void {
    if (this.dead) return;
    this.age += dt;
    this.tick?.(dt);
    if (this.dead) return;
    const { input } = this.ctx, v = input.stick('move');
    if (Math.hypot(v.x, v.y) < 0.4) this.held = false;
    else if (!this.held && this.keys.length) {
      this.held = true;
      if (this.mark) {
        const c = this.keys[this.at], x = Math.abs(v.x) > Math.abs(v.y) ? Math.sign(v.x) : 0, y = x ? 0 : Math.sign(v.y);
        let best = -1, least = 1e9;
        this.keys.forEach((k, i) => { const dx = k.x - c.x, dy = k.y - c.y, along = dx * x + dy * y, off = Math.abs(dx * y) + Math.abs(dy * x); if (along > 8 && along + off * 2 < least) { best = i; least = along + off * 2; } });
        if (best >= 0) this.at = best;
      }
      const k = this.keys[this.at];
      this.mark?.kill(); this.mark = sk.panel({ x: k.x, y: k.y, width: k.w + 10, height: k.h + 10, style: 'pick', layer: LAYER.sheet + 2 });
    }
    if (input.device === 'touch' && this.mark) { this.mark.kill(); this.mark = null; }
    if (this.age < 0.2) return;
    if (this.back && (input.pressed('pause') || input.pressed('slow'))) { this.ctx.audio.play('tap', { volume: 0.7 }); this.back(); return; }
    if (input.pressed('ok') && this.keys.length) this.press(this.keys[Math.min(this.at, this.keys.length - 1)]);
  }
  kill(): void { if (this.dead) return; this.dead = true; this.mark?.kill(); for (const a of this.all) a.kill(); this.all = []; }
}

/** A few words on a dark strip that leave by themselves. */
export class Notes {
  private now: Actor[] = [];
  private left = 0;
  private wait: [string, number][] = [];
  private ctx: Ctx;
  constructor(ctx: Ctx) { this.ctx = ctx; }
  /** Says something at once, or after what is being said when `later`. */
  say(text: string, seconds = 3.4, later = false): void {
    if (later && this.now.length) { this.wait.push([text, seconds]); return; }
    this.clear();
    let t = write(this.ctx, 0, 352, text, 23, '#fdf6e2', LAYER.hud + 9);
    if (t.width > 440) { t.kill(); t = write(this.ctx, 0, 352, text, 23, '#fdf6e2', LAYER.hud + 9, { width: 452 }); }
    const p = sk.panel({ x: 0, y: 352, width: Math.min(496, t.width + 44), height: t.height + 22, style: 'strip', layer: LAYER.hud + 8 });
    this.now = [p, t]; this.left = seconds;
    for (const a of this.now) { a.alpha = 0; void a.tween({ alpha: 1 }, 0.25); }
  }
  clear(): void { for (const a of this.now) a.kill(); this.now = []; }
  update(dt: number): void {
    if (!this.now.length) return;
    this.left -= dt;
    if (this.left < 0.35) for (const a of this.now) a.alpha = Math.max(0, this.left / 0.35);
    if (this.left <= 0) { this.clear(); const n = this.wait.shift(); if (n) this.say(n[0], n[1]); }
  }
}
