// The board in the player's hands: pegs that are taken, carried and put into holes, films that are popped or blown, the
// basin that dips everything anew. The title page, the twenty-four films and the bare board all use it.
import type { Actor, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { APART, COLS, Film, ROWS, far, type Dot, type Spot, type Strip } from './film';
import { hear } from './sounds';
import type { Glass } from './view';

/** A finger covers what lies under it, so a carried peg floats this much higher. */
const FLOAT = 46;
export interface Rules {
  /** Own pegs that may be used, and where the loose ones stand. */
  own: number;
  tray: (i: number) => { x: number; y: number };
  dropped?: () => void;
  popped?: () => void;
  layer?: number;
}
interface Hand { dot: Dot; actor: Actor; fresh: boolean; keys: boolean; lift: number; moved: number }

export class Table {
  film = new Film();
  hand: Hand | null = null;
  /** Popping and dragging, or blowing bubbles on joins. */
  blowing = false;
  /** Whether anything still slides, and how lively it is, 0 to 1. */
  still = true;
  lively = 0;
  cursor: { c: number; r: number } | null = null;
  readonly fx: Fx;
  private look = new Map<Dot, Actor>();
  private loose: Actor[] = [];
  private ring: Actor | null = null;
  private hole: Actor;
  private step = { x: 0, y: 0, wait: 0 };
  private blow: Dot | null = null;
  private emerge = 0;
  private layer: number;
  private ctx: Ctx;
  readonly glass: Glass;
  private rules: Rules;
  constructor(ctx: Ctx, glass: Glass, rules: Rules) {
    this.ctx = ctx; this.glass = glass; this.rules = rules; this.layer = rules.layer ?? 4; this.fx = fx(ctx, { layer: this.layer + 6 });
    this.hole = ctx.world.spawn({ x: 0, y: 0, image: 'glow', size: { width: 40, height: 40 }, layer: this.layer - 1 }); this.hole.visible = false;
  }
  get own(): Dot[] { return this.film.pegs.filter((p) => p.own); }
  get spots(): Spot[] { return this.own.map((p): Spot => [Math.round(p.x), Math.round(p.y)]); }
  get left(): number { return this.rules.own - this.own.length - (this.hand && !this.film.pegs.includes(this.hand.dot) ? 1 : 0); }
  set most(n: number) { this.rules.own = n; this.stock(); }
  /** Sets the pegs and dips them. */
  set(nailed: readonly Spot[], own: readonly Spot[], slow = false): void {
    this.drop(); this.clearLook();
    this.film = new Film();
    for (const [x, y] of nailed) this.film.pegs.push({ x, y, peg: true });
    for (const [x, y] of own) this.film.pegs.push({ x, y, peg: true, own: true });
    for (const p of this.film.pegs) this.dress(p);
    this.film.dip(); this.stock();
    if (slow) this.rise();
  }
  private clearLook(): void { for (const a of this.look.values()) a.kill(); this.look.clear(); }
  private dress(p: Dot): Actor {
    const { glass } = this, a = this.ctx.world.spawn({ x: glass.x(p.x), y: glass.y(p.y) + 8, image: p.own ? 'peg-own' : 'peg-nailed', layer: this.layer });
    this.look.set(p, a);
    return a;
  }
  /** Draws the loose pegs. */
  private stock(): void {
    const n = Math.max(0, this.left);
    while (this.loose.length > n) this.loose.pop()!.kill();
    while (this.loose.length < n) { const { x, y } = this.rules.tray(this.loose.length); this.loose.push(this.ctx.world.spawn({ x, y, image: 'peg-own', layer: this.layer })); }
  }
  /** The film comes out of the water anew, from the left to the right. */
  dip(): void {
    if (this.emerge > 0) return;
    for (const j of this.film.joints) j.air = 0;
    this.film.dip();
    for (const j of this.film.joints) { j.sx = j.x; j.sy = j.y; }
    this.rise(); hear(this.ctx, 'dip', { volume: 0.7 });
  }
  private rise(): void { this.emerge = 0.75; this.glass.front = -1; }
  get dipping(): boolean { return this.emerge > 0; }
  /** Takes all own pegs back. */
  clear(): void { for (const p of this.own) { this.film.remove(p); this.look.get(p)?.kill(); this.look.delete(p); } this.stock(); hear(this.ctx, 'lift'); }
  private take(dot: Dot, fresh: boolean, keys: boolean): void {
    const actor = this.look.get(dot) ?? this.dress(dot);
    actor.layer = this.layer + 3; void actor.tween({ scaleX: 1.18, scaleY: 1.18 }, 0.12, 'out');
    this.hand = { dot, actor, fresh, keys, lift: !keys && this.ctx.input.device === 'touch' ? FLOAT : 8, moved: 0 };
    hear(this.ctx, 'lift', { volume: 0.7 });
  }
  /** The nearest hole where a peg may stand. */
  private hole4(dot: Dot): Spot | null {
    let best: Spot | null = null, least = 9;
    for (let r = Math.max(0, Math.round(dot.y) - 3); r <= Math.min(ROWS - 1, Math.round(dot.y) + 3); r++) for (let c = Math.max(0, Math.round(dot.x) - 3); c <= Math.min(COLS - 1, Math.round(dot.x) + 3); c++) {
      const d = Math.hypot(c - dot.x, r - dot.y);
      if (d < least && this.film.pegs.every((p) => p === dot || Math.hypot(p.x - c, p.y - r) >= APART - 0.01)) { least = d; best = [c, r]; }
    }
    return best;
  }
  /** Lets go of the peg in hand: into a hole, or back to the tray when it is off the glass. */
  drop(): void {
    const h = this.hand;
    if (!h) return;
    this.hand = null; this.hole.visible = false; h.actor.layer = this.layer; void h.actor.tween({ scaleX: 1, scaleY: 1 }, 0.12, 'out');
    const to = this.film.pegs.includes(h.dot) ? this.hole4(h.dot) : null;
    if (to) { [h.dot.x, h.dot.y] = to; hear(this.ctx, 'peg', { volume: 0.75 }); this.fx.burst([{ look: 'ring', count: 1, life: 0.35, size: [14, 52], grow: 'out', color: '#ffe0cf', alpha: [0.6, 0], sizeVary: 0 }], this.glass.x(to[0]), this.glass.y(to[1])); }
    else { this.film.remove(h.dot); this.look.delete(h.dot); h.actor.kill(); this.stock(); hear(this.ctx, 'lift', { volume: 0.5 }); }
    this.still = false;
    this.rules.dropped?.();
  }
  private stripAt(c: number, r: number, within: number): Strip | null {
    let best: Strip | null = null, least = within;
    for (const s of this.film.strips) { const dx = s.b.x - s.a.x, dy = s.b.y - s.a.y, l = dx * dx + dy * dy || 1, t = Math.max(0, Math.min(1, ((c - s.a.x) * dx + (r - s.a.y) * dy) / l)), d = Math.hypot(s.a.x + dx * t - c, s.a.y + dy * t - r); if (d < least) { least = d; best = s; } }
    return best;
  }
  private pop(s: Strip): void {
    const { glass } = this, n = Math.max(3, Math.round(far(s.a, s.b) * 1.6));
    for (let i = 0; i <= n; i++) { const t = i / n; this.fx.burst([{ look: 'drop', count: 1, life: [0.25, 0.5], speed: [20, 90], gravity: 260, size: [9, 3], color: ['#ffffff', '#bfe6ff'], alpha: [0.9, 0], face: 'flight' }, { look: 'ring', count: i % 2, life: 0.3, size: [4, 22], grow: 'out', color: '#e8dcff', alpha: [0.6, 0] }], glass.x(s.a.x + (s.b.x - s.a.x) * t), glass.y(s.a.y + (s.b.y - s.a.y) * t) + 4); }
    this.film.pop(s); this.still = false; hear(this.ctx, 'pop', { volume: 0.8, rate: 0.94 + this.ctx.random.next() * 0.16 });
    this.rules.popped?.();
  }
  /** A press on the board or the tray. Tells whether it was for something here. */
  press(x: number, y: number): boolean {
    const { glass } = this, c = glass.col(x), r = glass.row(y);
    this.cursor = null; this.ring?.kill(); this.ring = null;
    if (this.hand || this.emerge > 0) return false;
    const near = this.own.map((p) => ({ p, d: Math.hypot(glass.x(p.x) - x, glass.y(p.y) + 4 - y) })).sort((a, b) => a.d - b.d)[0];
    if (near && near.d < 30) { this.take(near.p, false, false); return true; }
    if (this.left > 0 && this.loose.some((a) => Math.hypot(a.x - x, a.y - y) < 34)) { this.fetch(x, y, false); return true; }
    if (c < -0.8 || r < -0.8 || c > COLS - 0.2 || r > ROWS - 0.2) return false;
    if (this.blowing) { const j = this.film.joins().sort((a, b) => Math.hypot(a.x - c, a.y - r) - Math.hypot(b.x - c, b.y - r))[0]; if (j && Math.hypot(j.x - c, j.y - r) < 1.3) { this.blow = j; hear(this.ctx, 'blow', { volume: 0.6 }); return true; } return false; }
    // Beside a peg nothing is popped: that press was meant for the peg.
    if (this.film.pegs.some((p) => Math.hypot(p.x - c, p.y - r) < 0.75)) return false;
    const s = this.stripAt(c, r, 0.5);
    if (s) this.pop(s);
    return !!s;
  }
  /** Takes a loose peg into the hand at a place on the screen. */
  private fetch(x: number, y: number, keys: boolean): void {
    const dot: Dot = { x: this.glass.col(x), y: this.glass.row(y), peg: true, own: true }, a = this.dress(dot);
    a.x = x; a.y = y; this.take(dot, true, keys); this.stock();
  }
  private carry(x: number, y: number): void {
    const h = this.hand!, { glass, film } = this, c = glass.col(x), r = glass.row(y), inside = c > -0.9 && r > -0.9 && c < COLS - 0.1 && r < ROWS - 0.1, has = film.pegs.includes(h.dot);
    const nx = Math.max(0, Math.min(COLS - 1, c)), ny = Math.max(0, Math.min(ROWS - 1, r));
    h.moved = Math.max(h.moved, Math.hypot(nx - h.dot.x, ny - h.dot.y)); this.lively = Math.min(1, this.lively + Math.hypot(nx - h.dot.x, ny - h.dot.y) * 0.5);
    if (inside) { h.dot.x = nx; h.dot.y = ny; if (!has) film.add(h.dot); } else if (has) { film.remove(h.dot); hear(this.ctx, 'pop', { volume: 0.35 }); }
    h.actor.x = inside ? glass.x(nx) : x; h.actor.y = (inside ? glass.y(ny) : y) + 8;
    const to = inside ? this.hole4(h.dot) : null;
    this.hole.visible = !!to; if (to) { this.hole.x = glass.x(to[0]); this.hole.y = glass.y(to[1]); }
    this.still = false;
  }
  /** Fingers and keys. `quiet` leaves the keys alone, while a menu has them. */
  control(dt: number, quiet = false): void {
    const { input } = this.ctx, p = input.pointer, h = this.hand;
    if (h && !h.keys) { if (p.down) this.carry(p.x, p.y + h.lift - 8); else this.drop(); return; }
    if (this.blow) { if (p.down) { const j = this.blow, room = Math.min(...this.film.strips.filter((s) => s.a === j || s.b === j).map((s) => { const o = s.a === j ? s.b : s.a; return far(s.a, s.b) - (o.air ?? 0.35) - 0.2; })); j.air = Math.max(0, Math.min(room, 3.4, (j.air ?? 0) + dt * 1.1)); this.lively = 0.5; } else { if ((this.blow.air ?? 0) < 0.25) this.blow.air = 0; this.blow = null; } return; }
    if (quiet) return;
    const s = input.stick('move'), way = (v: number): number => (v > 0.45 ? 1 : v < -0.45 ? -1 : 0), x = way(s.x), y = way(s.y), turned = x !== this.step.x || y !== this.step.y;
    this.step.wait -= dt; this.step.x = x; this.step.y = y;
    const act = ['ok', 'take', 'pop'].some((a) => input.pressed(a));
    if (!this.cursor) { if ((x || y) && turned || act) { this.cursor = { c: 8, r: 6 }; this.point(); if (!input.pressed('take')) return; } else return; }
    const at = this.cursor!;
    if ((x || y) && (turned || this.step.wait <= 0)) { this.step.wait = turned ? 0.24 : 0.07; at.c = Math.max(h ? -1 : 0, Math.min(COLS - 1, at.c + x)); at.r = Math.max(0, Math.min(ROWS - 1, at.r - y)); this.point(); }
    if (h) { const k = 1 - Math.exp(-dt * 18), tx = this.glass.x(at.c), ty = this.glass.y(at.r); this.carry(h.actor.x + (tx - h.actor.x) * k, h.actor.y - 8 + (ty - h.actor.y + 8) * k); if (input.pressed('ok')) { h.dot.x = Math.max(0, at.c); h.dot.y = at.r; this.drop(); } else if (input.pressed('back')) { this.film.remove(h.dot); this.drop(); } return; }
    if (input.pressed('ok')) { const near = this.own.find((q) => Math.hypot(q.x - at.c, q.y - at.r) < 1.1); if (near) { at.c = near.x; at.r = near.y; this.point(); this.take(near, false, true); } else if (this.left > 0) this.fetch(this.glass.x(at.c), this.glass.y(at.r), true); }
    // The next own peg, whether it stands in the glass or still in the tray.
    if (input.pressed('take')) { const list = this.own; if (this.left > 0 && !list.some((q) => q.x === at.c && q.y === at.r)) this.fetch(this.glass.x(at.c), this.glass.y(at.r), true); else if (list.length) { const i = list.findIndex((q) => q.x === at.c && q.y === at.r), q = list[(i + 1) % list.length]; at.c = q.x; at.r = q.y; this.point(); } }
    if (input.pressed('pop')) { if (this.blowing) { const j = this.film.joins().sort((a, b) => Math.hypot(a.x - at.c, a.y - at.r) - Math.hypot(b.x - at.c, b.y - at.r))[0]; if (j) { const room = Math.min(...this.film.strips.filter((q) => q.a === j || q.b === j).map((q) => far(q.a, q.b) - ((q.a === j ? q.b : q.a).air ?? 0.35) - 0.2)); j.air = Math.max(0, Math.min(room, 3.4, (j.air ?? 0) + 0.7)); hear(this.ctx, 'blow', { volume: 0.6 }); } } else { const q = this.stripAt(at.c, at.r, 1.2); if (q) this.pop(q); } }
  }
  private point(): void { const { glass, cursor: c } = this; this.ring?.kill(); this.ring = c ? this.ctx.world.spawn({ x: glass.x(c.c), y: glass.y(c.r), image: 'cursor', layer: this.layer + 2 }) : null; }
  /** The film slides, joins change partners, everything is drawn. */
  update(dt: number): void {
    const { film, glass } = this, time = this.ctx.time.now;
    if (this.emerge > 0) { this.emerge -= dt; glass.front = this.emerge > 0 ? (1 - this.emerge / 0.75) * (COLS + 1) - 1 : 99; }
    const move = film.relax(40);
    if (move < 0.05) film.turn();
    let most = 0; const k = 1 - Math.exp(-dt * 15);
    for (const j of film.joints) { const sx = j.sx ?? j.x, sy = j.sy ?? j.y, d = Math.hypot(j.x - sx, j.y - sy); most = Math.max(most, d); j.sx = sx + (j.x - sx) * k; j.sy = sy + (j.y - sy) * k; if (j.air) { const room = Math.min(...film.strips.filter((s) => s.a === j || s.b === j).map((s) => far(s.a, s.b) * 0.55)); j.air = Math.min(j.air, room); } }
    this.lively = Math.max(0, Math.min(1, Math.max(this.lively - dt * 1.6, most * 0.6)));
    this.still = !this.hand && this.emerge <= 0 && most < 0.02 && move < 0.004;
    for (const p of film.pegs) { const a = this.look.get(p); if (a && a !== this.hand?.actor) { const x = glass.x(p.x), y = glass.y(p.y) + 8; a.x += (x - a.x) * Math.min(1, dt * 22); a.y += (y - a.y) * Math.min(1, dt * 22); } }
    glass.show(film, time, this.lively);
  }
}
