// Cocos implementation of the cards module.
// A card is a small group of ordinary actors (background, picture, texts) that this module moves together.
// Nothing here touches the base engine, so the same logic ports to another base engine unchanged.

import type { Card, CardLook, Cards, CardsOpts, MoveOpts, Pile, PileDef } from '../api/cards';
import type { ActorDef, Off } from '../api/core';
import { registerModule, type ActorImpl, type Runtime } from './runtime';

const RAD = Math.PI / 180;
/** Layer distance between neighbouring cards of one pile, and between the parts of one card. */
const CARD_STEP = 0.01, PART_STEP = 0.001;
/** Added to the layer of a card that is moving or being dragged, so it passes over everything. */
const ABOVE = 1000;
/** Pixels the pointer must travel before a press becomes a drag. */
const DRAG_START = 10;
const easeOut = (t: number) => 1 - (1 - t) ** 3;

interface Part { actor: ActorImpl; dx: number; dy: number; sx: number; sy: number }
interface Slot { x: number; y: number; angle: number }

class PileImpl<T> implements Pile<T> {
  list: CardImpl<T>[] = [];
  constructor(readonly name: string, readonly def: PileDef) {}
  get cards() { return this.list; }
  get top() { return this.list[this.list.length - 1] ?? null; }
  get size() { return this.list.length; }
}

class CardImpl<T> implements Card<T> {
  parts: Part[] = [];
  x = 0; y = 0; angle = 0;
  up = false;
  marked = false;
  /** Running glide to the card's slot. */
  glide: { fromX: number; fromY: number; fromAngle: number; t: number; dur: number; done?: () => void } | null = null;
  /** Running turn: the look is swapped when the card is edge-on. */
  turn: { t: number; dur: number; to: boolean; swapped: boolean; done: () => void } | null = null;
  dragged = false;
  home!: PileImpl<T>;
  constructor(readonly owner: Module<T>, public data: T) {}
  get pile() { return this.home.name; }
  get faceUp() { return this.up; }
  get moving() { return !!this.glide || !!this.turn; }
  flip(faceUp?: boolean): Promise<void> { return this.owner.flip(this, faceUp ?? !this.up); }
  refresh(): void { this.owner.draw(this); }
  mark(on: boolean): void { if (this.marked !== on) { this.marked = on; this.owner.relayout(this.home, 0.12); } }
}

class Module<T> {
  piles = new Map<string, PileImpl<T>>();
  all: CardImpl<T>[] = [];
  locked = false;
  private press: { card: CardImpl<T>; x: number; y: number; offX: number; offY: number } | null = null;
  private wasDown = false;
  private waiters: (() => void)[] = [];
  private movedFns: ((card: Card<T>, from: string, to: string) => void)[] = [];

  constructor(readonly rt: Runtime, readonly opts: CardsOpts<T>) {}

  get moveTime() { return this.opts.moveTime ?? 0.25; }

  // ───── looks ─────

  /** Build the actors of one side of a card. Positions are set by place(). */
  draw(card: CardImpl<T>): void {
    for (const p of card.parts) p.actor.kill();
    card.parts = [];
    const { width: w, height: h } = this.opts;
    const look: CardLook = card.up ? this.opts.face(card.data) : this.opts.back;
    const radius = Math.round(Math.min(w, h) * 0.08);
    const add = (def: Omit<ActorDef, 'x' | 'y'>, dx = 0, dy = 0, sx = 1, sy = 1) => {
      const actor = this.rt.spawn({ ...def, x: card.x, y: card.y });
      card.parts.push({ actor, dx, dy, sx, sy });
      return actor;
    };
    const edge = look.border ? Math.max(2, Math.round(Math.min(w, h) * 0.035)) : 0;
    if (look.border) add({ shape: { kind: 'rect', width: w, height: h, color: look.border, radius } });
    add({ shape: { kind: 'rect', width: w - edge * 2, height: h - edge * 2, color: look.color, radius: Math.max(0, radius - edge) } });
    const ink = look.ink ?? '#1d2233', font = look.font, pad = Math.round(Math.min(w, h) * 0.09);
    if (look.image) {
      // The picture keeps its shape and fits into the middle of the card.
      const pic = add({ image: look.image });
      const fit = Math.min((w * 0.72) / (pic.width || 1), (h * 0.5) / (pic.height || 1));
      const part = card.parts[card.parts.length - 1];
      part.sx = part.sy = fit;
      part.dy = look.caption || look.text ? h * 0.08 : 0;
    }
    if (look.text) add({ text: { text: look.text, size: Math.round(h * (look.image ? 0.14 : 0.3)), color: ink, font } }, 0, look.image ? -h * 0.26 : 0);
    if (look.corner) {
      const c = add({ text: { text: look.corner, size: Math.round(h * 0.15), color: ink, font } });
      const part = card.parts[card.parts.length - 1];
      part.dx = -w / 2 + pad + c.width / 2; part.dy = h / 2 - pad - c.height / 2;
    }
    if (look.caption) {
      const c = add({ text: { text: look.caption, size: Math.round(h * 0.1), color: ink, font } });
      card.parts[card.parts.length - 1].dy = -h / 2 + pad + c.height / 2;
    }
    this.place(card);
  }

  /** Put the card's actors where the card is, turned and squeezed like the card. */
  place(card: CardImpl<T>): void {
    const turn = card.turn ? Math.abs(1 - 2 * Math.min(1, card.turn.t / card.turn.dur)) : 1;
    const cos = Math.cos(card.angle * RAD), sin = Math.sin(card.angle * RAD);
    const index = card.home.list.indexOf(card);
    const base = (card.home.def.layer ?? 0) + index * CARD_STEP + (card.glide || card.dragged ? ABOVE : 0);
    card.parts.forEach((p, i) => {
      const dx = p.dx * turn, dy = p.dy;
      p.actor.x = card.x + dx * cos - dy * sin;
      p.actor.y = card.y + dx * sin + dy * cos;
      p.actor.angle = card.angle;
      p.actor.scaleX = p.sx * Math.max(0.0001, turn);
      p.actor.scaleY = p.sy;
      const layer = base + i * PART_STEP;
      if (p.actor.layer !== layer) p.actor.layer = layer;
    });
  }

  // ───── layout ─────

  slot(pile: PileImpl<T>, index: number, count = pile.list.length): Slot {
    const d = pile.def, { width: w, height: h } = this.opts;
    const mid = index - (count - 1) / 2;
    const squeeze = (gap: number) => (d.maxWidth && count > 1 && gap * (count - 1) + w > d.maxWidth ? Math.max(1, (d.maxWidth - w) / (count - 1)) : gap);
    switch (d.layout) {
      case 'stack': return { x: d.x, y: d.y + index * (d.gap ?? 0.5), angle: 0 };
      case 'row': return { x: d.x + mid * squeeze(d.gap ?? w + 12), y: d.y, angle: 0 };
      case 'column': return { x: d.x, y: d.y - index * (d.gap ?? 32), angle: 0 };
      case 'fan': return { x: d.x + mid * squeeze(d.gap ?? w * 0.7), y: d.y - mid * mid * 3, angle: -mid * Math.min(6, 40 / Math.max(1, count)) };
      case 'grid': {
        const cols = Math.max(1, d.cols ?? 4);
        return { x: d.x + ((index % cols) - (cols - 1) / 2) * (d.gap ?? w + 12), y: d.y - Math.floor(index / cols) * ((d.gap ?? w + 12) - w + h), angle: 0 };
      }
    }
  }

  /** Where a card belongs right now, including the lift of a marked card. */
  goal(card: CardImpl<T>): Slot {
    const s = this.slot(card.home, card.home.list.indexOf(card));
    return card.marked ? { ...s, y: s.y + this.opts.height * 0.12 } : s;
  }

  /** Send every card of a pile to its slot. Cards already gliding keep their own timing. */
  relayout(pile: PileImpl<T>, seconds: number): void {
    for (const card of pile.list) {
      if (card.glide || card.dragged) continue;
      const g = this.goal(card);
      if (Math.abs(g.x - card.x) < 0.01 && Math.abs(g.y - card.y) < 0.01 && Math.abs(g.angle - card.angle) < 0.01) { this.place(card); continue; }
      if (seconds <= 0) { card.x = g.x; card.y = g.y; card.angle = g.angle; this.place(card); }
      else card.glide = { fromX: card.x, fromY: card.y, fromAngle: card.angle, t: 0, dur: seconds };
    }
  }

  // ───── actions ─────

  pile(name: string): PileImpl<T> {
    const p = this.piles.get(name);
    if (!p) throw new Error(`cards: there is no pile called "${name}"`);
    return p;
  }

  flip(card: CardImpl<T>, to: boolean): Promise<void> {
    if (card.up === to && !card.turn) return Promise.resolve();
    return new Promise((done) => {
      const earlier = card.turn?.done;
      card.turn = { t: 0, dur: Math.max(0.0001, this.opts.flipTime ?? 0.2), to, swapped: false, done: () => { earlier?.(); done(); } };
    });
  }

  move(card: CardImpl<T>, to: string, o: MoveOpts = {}): Promise<void> {
    const target = this.pile(to), source = card.home;
    source.list.splice(source.list.indexOf(card), 1);
    const index = Math.max(0, Math.min(target.list.length, o.index ?? target.list.length));
    target.list.splice(index, 0, card);
    card.home = target;
    card.dragged = false;
    const up = o.faceUp ?? target.def.faceUp ?? card.up;
    if (up !== card.up) void this.flip(card, up);
    const moved = new Promise<void>((done) => {
      card.glide = { fromX: card.x, fromY: card.y, fromAngle: card.angle, t: 0, dur: Math.max(0.0001, o.seconds ?? this.moveTime), done: () => {
        for (const fn of this.movedFns) fn(card, source.name, target.name);
        done();
      } };
    });
    if (source !== target) this.relayout(source, 0.15);
    this.relayout(target, 0.15);
    return moved;
  }

  onMoved(fn: (card: Card<T>, from: string, to: string) => void): Off {
    this.movedFns.push(fn);
    return () => { this.movedFns = this.movedFns.filter((f) => f !== fn); };
  }

  settled(): Promise<void> {
    if (!this.all.some((c) => c.moving)) return Promise.resolve();
    return new Promise((done) => { this.waiters.push(done); });
  }

  // ───── every frame ─────

  /** The topmost resting card under a point. */
  private cardAt(x: number, y: number): CardImpl<T> | null {
    const hw = this.opts.width / 2, hh = this.opts.height / 2;
    let best: CardImpl<T> | null = null, bestLayer = -Infinity;
    for (const c of this.all) {
      if (c.moving || Math.abs(x - c.x) > hw || Math.abs(y - c.y) > hh) continue;
      const layer = (c.home.def.layer ?? 0) + c.home.list.indexOf(c) * CARD_STEP;
      if (layer >= bestLayer) { bestLayer = layer; best = c; }
    }
    return best;
  }

  /** The pile a point is over: the nearest one whose cards, or whose next free place, reach the point. */
  private pileAt(x: number, y: number): PileImpl<T> | null {
    const hw = this.opts.width / 2, hh = this.opts.height / 2;
    let best: PileImpl<T> | null = null, bestD = Infinity;
    for (const p of this.piles.values()) {
      const n = p.list.length + 1;
      for (let i = 0; i < n; i++) {
        const s = this.slot(p, i, n);
        if (Math.abs(x - s.x) > hw || Math.abs(y - s.y) > hh) continue;
        const d = (x - s.x) ** 2 + (y - s.y) ** 2;
        if (d < bestD) { bestD = d; best = p; }
      }
    }
    return best;
  }

  private input(): void {
    const p = this.rt.ctx.input.pointer;
    if (this.locked) { if (this.press?.card.dragged) { this.press.card.dragged = false; this.relayout(this.press.card.home, 0.15); } this.press = null; this.wasDown = p.down; return; }
    if (p.pressed && !this.press) {
      const card = this.cardAt(p.x, p.y);
      if (card) this.press = { card, x: p.x, y: p.y, offX: card.x - p.x, offY: card.y - p.y };
    }
    const press = this.press;
    if (press && p.down) {
      const card = press.card;
      if (!card.dragged && Math.hypot(p.x - press.x, p.y - press.y) > DRAG_START && this.opts.canDrag?.(card)) { card.dragged = true; card.angle = 0; }
      if (card.dragged) { card.x = p.x + press.offX; card.y = p.y + press.offY; this.place(card); }
    }
    if (press && !p.down && (this.wasDown || p.pressed)) {
      this.press = null;
      const card = press.card;
      if (card.dragged) {
        const from = card.home;
        this.opts.onDrop?.(card, this.pileAt(p.x, p.y));
        // A drop the game did not accept: the card goes back.
        if (card.dragged) { card.dragged = false; this.relayout(from, 0.15); }
      } else if (Math.hypot(p.x - press.x, p.y - press.y) <= DRAG_START) this.opts.onTap?.(card);
    }
    this.wasDown = p.down;
  }

  update(dt: number): void {
    this.input();
    for (const card of this.all) {
      let dirty = false;
      const g = card.glide;
      if (g) {
        g.t += dt;
        const k = easeOut(Math.min(1, g.t / g.dur)), goal = this.goal(card);
        card.x = g.fromX + (goal.x - g.fromX) * k;
        card.y = g.fromY + (goal.y - g.fromY) * k;
        card.angle = g.fromAngle + (goal.angle - g.fromAngle) * k;
        if (g.t >= g.dur) { card.glide = null; g.done?.(); }
        dirty = true;
      }
      const turn = card.turn;
      if (turn) {
        turn.t += dt;
        if (!turn.swapped && turn.t >= turn.dur / 2) { turn.swapped = true; card.up = turn.to; this.draw(card); }
        if (turn.t >= turn.dur) { card.turn = null; turn.done(); }
        dirty = true;
      }
      if (dirty) this.place(card);
    }
    if (this.waiters.length && !this.all.some((c) => c.moving)) {
      const waiting = this.waiters;
      this.waiters = [];
      for (const done of waiting) done();
    }
  }
}

function create<T>(rt: Runtime, opts: CardsOpts<T>) {
  const m = new Module<T>(rt, opts);
  const api: Cards<T> = {
    pile(name: string, def: PileDef): Pile<T> {
      if (m.piles.has(name)) throw new Error(`cards: the pile "${name}" already exists`);
      const p = new PileImpl<T>(name, def);
      m.piles.set(name, p);
      return p;
    },
    at: (name) => m.pile(name),
    add(pile: string, items: T[], faceUp?: boolean): Card<T>[] {
      const p = m.pile(pile);
      const made = items.map((data) => {
        const card = new CardImpl<T>(m, data);
        card.home = p;
        card.up = faceUp ?? p.def.faceUp ?? false;
        p.list.push(card);
        m.all.push(card);
        return card;
      });
      // Draw only after all are in, so every card knows its final place in the pile.
      for (const card of made) { const g = m.goal(card); card.x = g.x; card.y = g.y; card.angle = g.angle; m.draw(card); }
      m.relayout(p, 0);
      return made;
    },
    move: (card, to, o) => m.move(card as CardImpl<T>, to, o),
    async deal(from: string, to: string, count: number, o: MoveOpts & { gap?: number } = {}): Promise<Card<T>[]> {
      const source = m.pile(from), moved: CardImpl<T>[] = [], arrivals: Promise<void>[] = [];
      const { gap, ...moveOpts } = o;
      for (let i = 0; i < count; i++) {
        const card = source.top;
        if (!card) break;
        moved.push(card);
        arrivals.push(m.move(card, to, moveOpts));
        if (i < count - 1) await rt.ctx.time.wait(gap ?? 0.08);
      }
      await Promise.all(arrivals);
      return moved;
    },
    shuffle(pile: string): void {
      const p = m.pile(pile);
      rt.ctx.random.shuffle(p.list);
      m.relayout(p, 0);
    },
    remove(card: Card<T>): void {
      const c = card as CardImpl<T>;
      for (const part of c.parts) part.actor.kill();
      c.parts = [];
      c.home.list.splice(c.home.list.indexOf(c), 1);
      m.all.splice(m.all.indexOf(c), 1);
      c.glide?.done?.(); c.turn?.done();
      c.glide = null; c.turn = null;
      m.relayout(c.home, 0.15);
    },
    get locked() { return m.locked; },
    set locked(v: boolean) { m.locked = v; },
    settled: () => m.settled(),
    onMoved: (fn) => m.onMoved(fn),
  };
  return { api, update: (dt: number) => m.update(dt) };
}

registerModule('cards', (rt, opts) => create(rt, opts as CardsOpts<unknown>));
