// The card kit, second half: cards that lie on a table, glide, turn over and follow the finger.
// The game only says where each card belongs (`lay`); how it gets there is decided here.
// klondike and spider each have their own copy of this file.
import type { Actor, Ctx, SheetDef } from '../../../engine/api/core';
import { LAYER } from './ui';

/** A card is 92 x 128; its picture has a margin for the shadow. */
export const CARD = { w: 92, h: 128 };
const FRAME = { w: 100, h: 136 };
export const FRAMES = { back: 52, slot: 55, suit: 56 };
const sheet = (file: string): SheetDef => ({ file, frameWidth: 250, frameHeight: 340, anims: Object.fromEntries(Array.from({ length: 60 }, (_, i) => ['f' + i, { frames: [i], fps: 1 }])) });
export const SHEETS: Record<string, SheetDef> = { cards: sheet('img/cards.png'), cards4: sheet('img/cards4.png') };
export const KIT_IMAGES: Record<string, string> = Object.fromEntries(['glow', 'lift', 'round', 'panel', 'btnMain', 'btnSide', 'iUndo', 'iHint', 'iMenu', 'iDone'].map((n) => [n, `img/${n}.png`]));

/** Where a card belongs: its middle, its order in the pile, and which side shows. */
export interface Rest { x: number; y: number; z: number; up: boolean; k?: number; /** Deep in a pile where nobody sees it. */ off?: boolean }

export interface View {
  readonly face: number;
  readonly actor: Actor;
  rest: Rest;
  x: number; y: number; k: number;
  up: boolean;
  /** The way it is on. */
  go: { x0: number; y0: number; k0: number; x1: number; y1: number; k1: number; t: number; span: number; wait: number; z: number; bend: number } | null;
  turn: { t: number; wait: number; up: boolean } | null;
  held: boolean;
}

/** Not drawn: buried, and nothing moves. */
const buried = (v: View): boolean => !!v.rest.off && !v.go && !v.turn && !v.held;
const FLIP = 0.24;
const out = (t: number): number => 1 - (1 - t) ** 3;

export class Table {
  readonly views: View[] = [];
  private ctx: Ctx;
  /** Size of the cards on this table, 1 is 92 x 128. */
  readonly size: number;
  back: number;
  private name: string;
  private air = 0;
  private shadows: Actor[] = [];
  private glows = new Map<string, Actor>();
  private ghosts: { a: Actor; x0: number; y0: number; x1: number; y1: number; t: number }[] = [];
  /** Called when a card has turned its face up, or has arrived. */
  onTurn: ((v: View) => void) | null = null;

  constructor(ctx: Ctx, faces: number[], opts: { size: number; back: number; four: boolean }) {
    this.ctx = ctx; this.size = opts.size; this.back = opts.back;
    this.name = opts.four ? 'cards4' : 'cards';
    for (const face of faces) {
      const actor = this.sprite(this.name, FRAMES.back + this.back, 1);
      this.views.push({ face, actor, rest: { x: 0, y: 900, z: 0, up: false }, x: 0, y: 900, k: 1, up: false, go: null, turn: null, held: false });
    }
  }

  /** One picture of the sheet. */
  sprite(name: string, frame: number, k: number): Actor {
    return this.ctx.world.spawn({ x: 0, y: 900, sheet: { name, anim: 'f' + frame }, size: { width: FRAME.w * this.size * k, height: FRAME.h * this.size * k }, layer: LAYER.card });
  }
  /** An empty place on the table. */
  place(x: number, y: number, frame = FRAMES.slot): Actor { const a = this.sprite('cards', frame, 1); a.x = x; a.y = y - this.size; a.layer = LAYER.slot; return a; }

  /** Puts a card down at once, without a way. */
  drop(v: View, r: Rest): void { v.rest = r; v.x = r.x; v.y = r.y; v.k = r.k ?? 1; v.up = r.up; v.go = null; v.turn = null; this.show(v); }

  /** Sends a card to where it belongs. Nothing happens when it lies there already. */
  lay(v: View, r: Rest, opts: { wait?: number; span?: number; bend?: number } = {}): boolean {
    const old = v.rest, k = r.k ?? 1, same = !v.held && old.x === r.x && old.y === r.y && old.up === r.up && old.z === r.z && (old.k ?? 1) === k;
    v.rest = r;
    if (same) { this.show(v); return false; }
    const wait = opts.wait ?? 0, far = Math.hypot(r.x - v.x, r.y - v.y);
    v.held = false;
    if (far > 0.5 || v.k !== k) v.go = { x0: v.x, y0: v.y, k0: v.k, x1: r.x, y1: r.y, k1: k, t: 0, span: opts.span ?? Math.min(0.34, 0.13 + far / 2600), wait, z: far > 40 ? LAYER.air + ++this.air * 0.01 + r.z * 0.001 : r.z, bend: opts.bend ?? 0 };
    else v.go = null;
    if (v.up !== r.up || v.turn) v.turn = v.up === r.up ? null : { t: 0, wait: wait + (far > 40 ? 0.04 : 0), up: r.up };
    this.show(v);
    return true;
  }

  get busy(): boolean { return this.views.some((v) => v.go !== null || v.turn !== null); }
  /** Lets every way end now. */
  hurry(): void { for (const v of this.views) if (!v.held && (v.go || v.turn)) this.drop(v, v.rest); this.air = 0; }

  update(dt: number): void {
    let any = false;
    for (const v of this.views) {
      if (v.go) {
        any = true;
        const g = v.go;
        if (g.wait > 0) g.wait -= dt;
        else {
          g.t = Math.min(1, g.t + dt / g.span);
          const e = out(g.t);
          v.x = g.x0 + (g.x1 - g.x0) * e; v.y = g.y0 + (g.y1 - g.y0) * e + g.bend * Math.sin(Math.PI * g.t); v.k = g.k0 + (g.k1 - g.k0) * e;
          if (g.t >= 1) v.go = null;
        }
      }
      if (v.turn) {
        any = true;
        const u = v.turn;
        if (u.wait > 0) u.wait -= dt;
        else {
          u.t = Math.min(1, u.t + dt / FLIP);
          if (u.t >= 0.5 && v.up !== u.up) { v.up = u.up; if (v.up) this.onTurn?.(v); }
          if (u.t >= 1) v.turn = null;
        }
      }
      if (v.go || v.turn || any) this.show(v);
    }
    if (!any) this.air = 0;
    for (const g of this.ghosts) {
      g.t += dt;
      const e = Math.max(0, Math.min(1, (g.t - 0.15) / 0.75)), s = e * e * (3 - 2 * e);
      g.a.x = g.x0 + (g.x1 - g.x0) * s; g.a.y = g.y0 + (g.y1 - g.y0) * s;
      g.a.alpha = 0.85 * Math.min(1, g.t / 0.15) * (g.t > 1.15 ? Math.max(0, 1 - (g.t - 1.15) / 0.25) : 1);
      if (g.t > 1.4) g.a.kill();
    }
    this.ghosts = this.ghosts.filter((g) => g.a.alive);
  }

  /** Brings the picture in line with the card. */
  show(v: View): void {
    const a = v.actor, half = v.turn && v.turn.wait <= 0 ? Math.abs(Math.cos(Math.PI * v.turn.t)) : 1;
    a.play('f' + (v.up ? v.face : FRAMES.back + this.back));
    a.x = v.x; a.y = v.y - this.size;
    a.scaleX = v.k * Math.max(0.02, half); a.scaleY = v.k * (1 + 0.04 * (1 - half));
    a.visible = !buried(v);
    const layer = v.go && v.go.wait <= 0 ? v.go.z : v.go ? Math.max(v.actor.layer, LAYER.card + v.rest.z) : LAYER.card + v.rest.z;
    if (!v.held && a.layer !== layer) a.layer = layer;
  }

  /** The cards in the hand: they lie over everything else, with a shadow of their own. */
  hold(list: View[], x: number, y: number, gap: number, dt: number): void {
    const f = Math.min(1, dt * 34);
    list.forEach((v, i) => {
      v.held = true; v.go = null; v.turn = null;
      v.x += (x - v.x) * f; v.y += (y - i * gap - v.y) * f; v.k += (1.045 - v.k) * f;
      v.actor.layer = LAYER.air + 100 + i * 0.01;
      this.show(v);
      const s = (this.shadows[i] ??= this.ctx.world.spawn({ x: 0, y: 900, image: 'lift', size: { width: 124 * this.size, height: 160 * this.size }, layer: LAYER.air + 99 }));
      s.x = v.x + 5; s.y = v.y - 9; s.alpha = i ? 0.35 : 0.8;
    });
  }
  /** The hand is empty again. */
  letGo(): void { for (const s of this.shadows) s.kill(); this.shadows = []; }

  /** The topmost card at a point; the ones on their way do not count. */
  at(x: number, y: number, grow = 0): View | null {
    const w = (CARD.w * this.size) / 2 + grow, h = (CARD.h * this.size) / 2;
    let best: View | null = null;
    for (const v of this.views) if (Math.abs(v.rest.x - x) <= w && Math.abs(v.rest.y - y) <= h && (!best || v.rest.z > best.rest.z)) best = v;
    return best;
  }

  /** A soft golden frame around a place; every name has one frame. Without a place it goes away. */
  glow(name: string, at?: { x: number; y: number; z: number; long?: number }, alpha = 1): void {
    const old = this.glows.get(name);
    if (!at) { old?.kill(); this.glows.delete(name); return; }
    const a = old ?? this.ctx.world.spawn({ x: 0, y: 0, image: 'glow', size: { width: 116 * this.size, height: 152 * this.size }, layer: LAYER.air - 1 });
    this.glows.set(name, a);
    const long = at.long ?? 0;
    a.x = at.x; a.y = at.y - long / 2; a.scaleY = 1 + long / (CARD.h * this.size); a.layer = LAYER.card + at.z; a.alpha = alpha;
  }

  /** Shows a move with pale copies of the cards that glide there once. */
  ghost(list: View[], x: number, y: number, gap: number): void {
    this.clearGhosts();
    list.forEach((v, i) => {
      const a = this.sprite(this.name, v.up ? v.face : FRAMES.back + this.back, 1);
      a.layer = LAYER.air + 90 + i * 0.01; a.alpha = 0;
      this.ghosts.push({ a, x0: v.x, y0: v.y - this.size, x1: x, y1: y - i * gap - this.size, t: 0 });
    });
  }
  clearGhosts(): void { for (const g of this.ghosts) g.a.kill(); this.ghosts = []; }
}
