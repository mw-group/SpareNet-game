// Spider: one game on the table. The rules live in rules.ts; here moves become gliding cards, and fingers, mouse, keys and pad become moves.
import type { Actor, Ctx } from '../../../engine/api/core';
import { known } from './deals';
import { COLS, DEAL, STOCK, allowed, deal, faceOf, hidden, ideas, last, loose, mayDeal, play, raw, taken, targets, won, type CardId, type Move, type State } from './rules';
import { hear } from './sounds';
import { Solver } from './solve';
import { CARD, Table, type Rest, type View } from './table';
import { LAYER, Notes, PAL, clock, langOf, sk, write } from './ui';
import { T, say } from './words';

export interface Saved { n: number; suits: number; moves: number[]; time: number; counted?: boolean }
export interface Look { suits: number; sure: boolean; right: boolean; four: boolean; back: number; felt: number }
export const LOOK: Look = { suits: 1, sure: true, right: false, four: false, back: 0, felt: 0 };

const pack = ([a, b, n]: Move): number => a * 10000 + b * 100 + n;
const unpack = (v: number): Move => [Math.floor(v / 10000), Math.floor(v / 100) % 100, v % 100];

const SIZE = 0.87, TOP = 207, PITCH = 85, DOWN = 9, UP = 27, FLOOR = -262, SIDE = -428, DONE = 82, NOTE = -238;
const TALL = CARD.h * SIZE, WIDE = CARD.w * SIZE;

interface Hand { from: number; n: number; views: View[]; dx: number; dy: number; x0: number; y0: number; drag: boolean }

export class Game {
  private ctx: Ctx;
  readonly saved: Saved;
  private look: Look;
  private table: Table;
  private notes: Notes;
  state: State;
  private past: State[] = [];
  private hand: Hand | null = null;
  private wasDown = false;
  private tapped = { card: -1, from: -1, at: -9, x: 0, y: 0 };
  private now = 0;
  private solver: { s: Solver; left: number } | null = null;
  /** The way the last hint was taken from, as long as the player follows it. */
  private plan: Move[] = [];
  private sure = false;
  /** Moves still to be played by themselves at the end. */
  private auto: Move[] = [];
  private autoWait = 0;
  private ending: Move[] = [];
  /** A finished suit lies complete for a moment before it leaves the table. */
  private leaving = 0;
  private words: { time: Actor; moves: Actor };
  private finishKey: { visible: boolean }[] = [];
  private hintKey: { visible: boolean }[] = [];
  private allKeys: { visible: boolean }[] = [];
  /** Where the keys stand: a place, and in a column how many cards from the front. `pick` holds the possible targets while cards are chosen. */
  private cursor = { on: false, at: 0, n: 1, held: false, pick: null as { from: number; n: number; list: number[]; i: number } | null };
  over = false;
  private ring = 0;
  private wreath: { v: View; x: number; y: number; k: number }[] = [];
  private onWin: () => void;
  private onMenu: () => void;
  private fade = 0;

  constructor(ctx: Ctx, saved: Saved, look: Look, fresh: boolean, onMenu: () => void, onWin: () => void) {
    this.ctx = ctx; this.saved = saved; this.look = look; this.onMenu = onMenu; this.onWin = onWin;
    this.state = deal(saved.n, saved.suits);
    for (const m of saved.moves) { this.past.push(this.state); this.state = play(this.state, unpack(m)); }
    ctx.world.spawn({ x: 0, y: 0, image: 'felt' + look.felt, size: { width: 960, height: 540 }, layer: LAYER.back });
    this.table = new Table(ctx, Array.from({ length: 104 }, (_, i) => faceOf(i, saved.suits)), { size: SIZE, back: look.back, four: look.four });
    this.table.onTurn = () => hear(ctx, 'flip', { volume: 0.45 });
    this.notes = new Notes(ctx);
    const x = this.sx(SIDE), lang = langOf(ctx);
    this.table.place(x, TOP); this.table.place(x, DONE);
    for (let i = 0; i < COLS; i++) this.table.place(this.colX(i), TOP);
    this.words = { time: write(ctx, x, -100, '0:00', 21, PAL.cream, LAYER.hud), moves: write(ctx, x, -121, '0', 16, PAL.cream, LAYER.hud) };
    const key = (y: number, icon: string, text: string, fn: () => void, style = 'side'): { visible: boolean }[] => {
      const b = sk.button({ x, y, width: 100, height: 42, onTap: fn, style: { image: style === 'main' ? 'btnMain' : 'btnSide', inset: [78, 66, 78, 66], scale: 0.3, press: 'shrink' }, layer: LAYER.hud });
      const i = ctx.world.spawn({ x: x - 33, y: y + 1, image: icon, size: { width: 20, height: 20 }, layer: LAYER.hud + 1 });
      const t = write(ctx, x + 13, y + 1, text, 17, style === 'main' ? PAL.ink : PAL.cream, LAYER.hud + 1, { room: 60 });
      return [b, i, t];
    };
    const undo = key(-153, 'iUndo', say(T.undo, lang), () => { if (this.free) this.undo(); });
    this.hintKey = key(-198, 'iHint', say(T.hint, lang), () => { if (this.free) this.hint(); });
    this.finishKey = key(-198, 'iDone', say(T.finish, lang), () => { if (this.free) this.finish(); }, 'main');
    for (const a of this.finishKey) a.visible = false;
    const menu = key(-243, 'iMenu', say(T.menu, lang), () => { if (!this.over) this.onMenu(); });
    this.allKeys = [undo, menu, this.hintKey, this.finishKey].flat();
    this.deal(fresh);
    if (fresh && !ctx.save.get('spider.told', false)) { ctx.save.set('spider.told', true); this.tellNote(say(T.first, lang), 9); }
    this.after();
  }

  /** Everything beside the columns changes sides with the setting. */
  private sx(x: number): number { return this.look.right ? -x : x; }
  private colX(i: number): number { return (this.look.right ? -432 : -333) + i * PITCH; }
  private get free(): boolean { return !this.over && !this.auto.length && this.leaving <= 0; }
  private tellNote(text: string, seconds: number): void { this.notes.say(text, seconds, NOTE, this.sx(50)); }

  // ───────── Where the cards lie ─────────

  private gap(col: number, s = this.state): number {
    const { down, up } = s.cols[col];
    return up.length > 1 ? Math.min(UP, (TOP - down.length * DOWN - (FLOOR + TALL / 2)) / (up.length - 1)) : UP;
  }
  private rests(s = this.state): Rest[] {
    const r: Rest[] = [], x = this.sx(SIDE);
    s.stock.forEach((c, i) => { r[c] = { x: x + (Math.floor(i / COLS) - 2) * 5, y: TOP, z: i, up: false, off: i % COLS !== COLS - 1 }; });
    s.done.forEach((suit, i) => suit.forEach((c, k) => { r[c] = { x, y: DONE - i * 15, z: i * 13 + 12 - k, up: true, off: k > 0 }; }));
    s.cols.forEach(({ down, up }, i) => {
      const gap = this.gap(i, s);
      down.forEach((c, k) => { r[c] = { x: this.colX(i), y: TOP - k * DOWN, z: k, up: false }; });
      up.forEach((c, k) => { r[c] = { x: this.colX(i), y: TOP - down.length * DOWN - k * gap, z: down.length + k, up: true }; });
    });
    return r;
  }
  private deal(fresh: boolean): void {
    const rests = this.rests();
    if (!fresh) { this.table.views.forEach((v, c) => this.table.drop(v, rests[c])); return; }
    this.table.views.forEach((v, c) => this.table.drop(v, { x: this.sx(SIDE), y: TOP, z: rests[c].z, up: false }));
    hear(this.ctx, 'deal', { volume: 0.7 });
    let k = 0;
    for (let row = 0; row < 6; row++) for (let i = 0; i < COLS; i++) {
      const col = this.state.cols[i], c = [...col.down, ...col.up][row];
      if (c !== undefined) this.table.lay(this.table.views[c], rests[c], { wait: 0.15 + k++ * 0.026, span: 0.3 });
    }
    this.table.views.forEach((v, c) => this.table.lay(v, rests[c]));
  }
  /** Sends all cards to their places; `order` go one after the other. */
  private settle(order: CardId[] = [], each = 0.05, rests = this.rests()): void {
    order.forEach((c, i) => this.table.lay(this.table.views[c], rests[c], { wait: i * each }));
    this.table.views.forEach((v, c) => this.table.lay(v, rests[c]));
  }

  // ───────── Moves ─────────

  private make(m: Move): void {
    const before = this.state, cards = m[0] === STOCK ? before.stock.slice(-COLS).reverse() : taken(before, m[0], m[2]), next = this.plan[0];
    const plan = next && next.join() === m.join() ? this.plan.slice(1) : [];
    this.past.push(before);
    this.state = play(before, m);
    this.saved.moves.push(pack(m));
    this.quiet();
    this.plan = plan;
    if (m[0] === STOCK) hear(this.ctx, 'row', { volume: 0.65 }); else hear(this.ctx, 'place', { volume: 0.7 });
    const each = m[0] === STOCK ? 0.055 : 0;
    if (this.state.done.length > before.done.length) { this.settle(cards, each, this.rests(raw(before, m))); this.leaving = m[0] === STOCK ? 0.95 : 0.38; }
    else this.settle(cards, each);
    this.after();
  }
  /** The finished suit runs together into its pile, ace first, so that the king ends on top. */
  private collect(): void {
    hear(this.ctx, 'suit', { volume: 0.75 });
    this.settle([...(last(this.state.done) ?? [])].reverse(), 0.035);
  }
  private after(): void {
    this.store();
    if (won(this.state)) { this.win(); return; }
    // With every card in sight and the stock gone, the rest can often be played without thinking.
    this.ending = this.auto.length ? this.auto : !hidden(this.state) && !this.state.stock.length ? this.end() : [];
    for (const a of this.finishKey) a.visible = this.ending.length > 0;
    for (const a of this.hintKey) a.visible = !this.ending.length;
    if (!this.auto.length && !ideas(this.state).length) this.tellNote(say(T.noMove, langOf(this.ctx)), 9);
  }
  private end(): Move[] {
    const s = new Solver(this.state, [8]);
    s.run(700);
    return s.verdict === 'yes' ? s.path() : [];
  }
  /** The whole game is kept as the list of its moves. */
  private store(): void { this.ctx.save.set('spider.now', won(this.state) ? null : this.saved); }
  /** The clock is written down now and then, and when the game is left. */
  leave(): void { if (!this.over) this.store(); }

  undo(): void {
    this.drop();
    const s = this.past.pop();
    if (!s) { this.tellNote(say(T.nothing, langOf(this.ctx)), 2); return; }
    const row = s.stock.length > this.state.stock.length ? s.stock.slice(-COLS) : s.done.length < this.state.done.length ? last(this.state.done) as CardId[] : [];
    this.state = s; this.saved.moves.pop();
    this.quiet();
    hear(this.ctx, 'undo', { volume: 0.55 });
    this.settle(row, 0.025);
    this.after();
  }
  /** Ends hints and words that belong to the position before. */
  private quiet(): void { this.solver = null; this.plan = []; this.notes.clear(); this.table.clearGhosts(); this.table.glow('from'); this.table.glow('to'); this.cursor.pick = null; }
  finish(): void { if (this.ending.length) { const list = this.ending.slice(); this.quiet(); this.auto = list; this.autoWait = 0.2; } }
  /** Ten more cards, one for each column; says why when that is not possible. */
  private more(): void {
    this.drop();
    if (mayDeal(this.state)) this.make(DEAL);
    else if (this.state.stock.length) { hear(this.ctx, 'nope', { volume: 0.4 }); this.tellNote(say(T.fill, langOf(this.ctx)), 4); }
  }

  // ───────── Hints ─────────

  hint(): void {
    this.drop();
    const { plan } = this;
    this.quiet();
    if (plan.length && allowed(this.state, plan[0])) { this.plan = plan; this.show(plan[0]); }
    else this.solver = { s: new Solver(this.state, [12, 60, 250]), left: 1.6 };
  }
  private think(dt: number): void {
    const h = this.solver;
    if (!h) return;
    const until = Date.now() + 7;
    while (!h.s.verdict && Date.now() < until) h.s.run(20);
    h.left -= dt;
    if (!h.s.verdict && h.left > 0) return;
    this.solver = null;
    this.sure = h.s.verdict === 'yes';
    this.plan = h.s.path();
    if (!this.plan.length) { const m = mayDeal(this.state) ? DEAL : ideas(this.state)[0]; if (m) this.plan = [m]; }
    if (this.plan.length) this.show(this.plan[0]); else this.tellNote(say(T.noMove, langOf(this.ctx)), 5);
  }
  private show(m: Move): void {
    hear(this.ctx, 'hint', { volume: 0.5 });
    if (!this.sure) this.tellNote(say(T.unsure, langOf(this.ctx)), 3.5);
    this.fade = 2.4;
    if (m[0] === STOCK) { this.table.glow('from', { x: this.sx(SIDE) + (this.state.stock.length / COLS - 3) * 5, y: TOP, z: 60 }); return; }
    const cards = taken(this.state, m[0], m[2]).map((c) => this.table.views[c]), top = cards[0].rest, end = cards[cards.length - 1].rest, to = this.spot(m[1]);
    this.table.glow('from', { x: top.x, y: top.y, z: end.z + 0.5, long: top.y - end.y });
    this.table.glow('to', { x: to.x, y: to.y, z: 60 }, 0.6);
    this.table.ghost(cards, to.x, to.y - (this.state.cols[m[1]].up.length ? UP : 0), this.gap(m[0]));
  }
  /** The front of a pile: its last card, or the bare place. */
  private spot(p: number): { x: number; y: number } {
    if (p === STOCK) return { x: this.sx(SIDE), y: TOP };
    const c = last(this.state.cols[p].up);
    return c === undefined ? { x: this.colX(p), y: TOP } : this.table.views[c].rest;
  }

  // ───────── Finger and mouse ─────────

  /** What lies under a point: a pile, and how many cards from there to its front. */
  private find(x: number, y: number): { from: number; n: number } | null {
    if (Math.abs(x - this.sx(SIDE)) < 50) return Math.abs(y - TOP) < 60 ? { from: STOCK, n: 0 } : null;
    const v = this.table.at(x, y, 2.5), c = v ? this.table.views.indexOf(v) : -1;
    for (let i = 0; i < COLS && v; i++) { const k = this.state.cols[i].up.indexOf(c); if (k >= 0) return { from: i, n: this.state.cols[i].up.length - k }; }
    return null;
  }
  private pointer(dt: number): void {
    const p = this.ctx.input.pointer;
    if (p.pressed && !this.hand) {
      this.cursor.on = false; this.cursor.pick = null; this.table.glow('cursor');
      const hit = this.find(p.x, p.y);
      if (hit?.from === STOCK) { if (!this.twice(p.x, p.y)) { this.tapped = { card: -1, from: STOCK, at: this.now, x: p.x, y: p.y }; this.more(); } }
      else if (hit) {
        const views = taken(this.state, hit.from, hit.n).map((c) => this.table.views[c]);
        if (views.length) this.hand = { ...hit, views, dx: views[0].x - p.x, dy: views[0].y - p.y, x0: p.x, y0: p.y, drag: false };
        else if (!this.twice(p.x, p.y)) this.refuse(hit.from, hit.n);
      }
    }
    const h = this.hand;
    if (h && p.down) {
      if (!h.drag && Math.hypot(p.x - h.x0, p.y - h.y0) > 9) { h.drag = true; this.quiet(); hear(this.ctx, 'lift', { volume: 0.5 }); }
      if (h.drag) this.table.hold(h.views, p.x + h.dx, p.y + h.dy, h.views.length > 1 ? this.gap(h.from) : UP, dt);
    }
    if (h && !p.down && (this.wasDown || !h.drag)) { if (h.drag) this.release(h); else this.tap(h, p.x, p.y); }
    this.wasDown = p.down;
  }
  private release(h: Hand): void {
    this.hand = null; this.table.letGo();
    const v = h.views[0];
    let best = -1, most = 14;
    for (let to = 0; to < COLS; to++) {
      if (!allowed(this.state, [h.from, to, h.n])) continue;
      // A column takes cards along its whole length, not only at its front.
      const s = this.spot(to), w = Math.min(v.x, s.x) + WIDE - Math.max(v.x, s.x);
      if (w > most && v.y > s.y - TALL * 1.3) { most = w; best = to; }
    }
    if (best >= 0) this.make([h.from, best, h.n]);
    else { this.settle(); hear(this.ctx, 'place', { volume: 0.35 }); }
  }
  private drop(): void { if (this.hand) { this.hand = null; this.table.letGo(); this.settle(); } }
  /** The second half of a double click must not move the card that has just come to light. */
  private twice(x: number, y: number): boolean { return this.now - this.tapped.at < 0.3 && Math.hypot(x - this.tapped.x, y - this.tapped.y) < 14; }
  private tap(h: Hand, x: number, y: number): void { this.hand = null; if (!this.twice(x, y)) this.send(h.from, h.n, x, y); }
  /** These cards cannot move: the ones that could, light up for a moment. */
  private refuse(from: number, n: number): void {
    const { up } = this.state.cols[from], able = Math.min(n, loose(up, this.state.suits)), a = this.table.views[up[up.length - able]].rest, b = this.table.views[up[up.length - 1]].rest;
    hear(this.ctx, 'nope', { volume: 0.4 });
    this.table.glow('from', { x: a.x, y: a.y, z: b.z + 0.5, long: a.y - b.y }, 0.45); this.fade = 0.4;
  }
  /** Moves by itself to the best place; the same card again goes on to the next one. */
  private send(from: number, n: number, x = 0, y = 0): void {
    const card = taken(this.state, from, n)[0], list = targets(this.state, from, n);
    const other = this.tapped.card === card ? list.filter((to) => to !== this.tapped.from) : list, to = other[0] ?? list[0];
    if (to === undefined) { this.refuse(from, n); return; }
    this.tapped = { card, from, at: this.now, x, y };
    this.make([from, to, n]);
  }

  // ───────── Keys and pad ─────────

  private keys(): void {
    const { input } = this.ctx, c = this.cursor, v = input.stick('move');
    if (input.pressed('draw')) { this.more(); return; }
    if (input.pressed('undo')) { this.undo(); return; }
    if (input.pressed('finish') && this.ending.length) { this.finish(); return; }
    if (input.pressed('hint') || input.pressed('finish')) { this.hint(); return; }
    const x = Math.abs(v.x) > 0.5 ? Math.sign(v.x) : 0, y = !x && Math.abs(v.y) > 0.5 ? Math.sign(v.y) : 0;
    if (!x && !y) c.held = false;
    else if (!c.held) { c.held = true; if (!c.on) c.on = true; else if (c.pick) c.pick.i = (c.pick.i + (x || -y) + c.pick.list.length) % c.pick.list.length; else this.step(x, y); }
    if (input.pressed('back')) c.pick = null;
    if (input.pressed('ok')) {
      if (!c.on) c.on = true;
      else if (c.pick) { const p = c.pick; this.make([p.from, p.list[p.i], p.n]); c.n = 1; }
      else if (c.at === STOCK) this.more();
      else if (this.state.cols[c.at].up.length) {
        const list = targets(this.state, c.at, c.n);
        if (list.length < 2) this.send(c.at, c.n); else { c.pick = { from: c.at, n: c.n, list, i: 0 }; hear(this.ctx, 'lift', { volume: 0.5 }); }
        if (list.length === 1) c.n = 1;
      }
    }
    if (!this.over) this.showCursor();
  }
  private step(x: number, y: number): void {
    const c = this.cursor, edge = this.look.right ? COLS - 1 : 0;
    hear(this.ctx, 'tap', { volume: 0.2 });
    if (c.at === STOCK) { if (x) c.at = x === (this.look.right ? -1 : 1) ? edge : COLS - 1 - edge; }
    // Up and down take more or fewer cards of the row that can move together.
    else if (y) { c.n = Math.max(1, Math.min(loose(this.state.cols[c.at].up, this.state.suits), c.n + y)); return; }
    else { const to = c.at + x; c.at = to >= 0 && to < COLS ? to : STOCK; }
    c.n = 1;
  }
  private showCursor(): void {
    const c = this.cursor, t = this.table;
    if (!c.on || this.over || this.ctx.input.device === 'touch') { t.glow('cursor'); t.glow('target'); return; }
    const frame = (p: number, n: number): { x: number; y: number; z: number; long: number } => {
      const front = this.spot(p), cards = p < COLS ? taken(this.state, p, n) : [], first = cards.length ? t.views[cards[0]].rest : front;
      return { x: front.x, y: first.y, z: 58, long: first.y - front.y };
    };
    t.glow('cursor', frame(c.at, c.n), c.pick ? 0.55 : 1);
    if (c.pick) t.glow('target', frame(c.pick.list[c.pick.i], 1)); else t.glow('target');
  }

  // ───────── The end ─────────

  private win(): void {
    this.over = true; this.auto = []; this.cursor.on = false; this.showCursor(); this.tell();
    for (const a of this.allKeys) a.visible = false;
    this.ring = -1.5;
    this.ctx.time.after(1.3, () => hear(this.ctx, 'win', { volume: 0.8 }));
    this.ctx.time.after(3.6, () => this.onWin());
  }
  /** All cards float into a wide wreath that turns slowly. */
  private float(dt: number): void {
    this.ring += dt;
    if (this.ring < 0) return;
    if (!this.wreath.length) { this.words.time.visible = this.words.moves.visible = false; this.table.hurry(); this.wreath = this.table.views.map((v) => { v.rest = { ...v.rest, off: false }; return { v, x: v.x, y: v.y, k: v.k }; }); }
    this.wreath.forEach(({ v, x, y, k }, i) => {
      const t = Math.max(0, Math.min(1, (this.ring - i * 0.008) / 1.5)), e = t * t * (3 - 2 * t), a = (i / 104) * Math.PI * 2 + this.ring * 0.07 + 1.2;
      v.x = x + (Math.cos(a) * 398 - x) * e; v.y = y + (Math.sin(a) * 196 - y) * e; v.k = k + (0.66 - k) * e;
      this.table.show(v);
      v.actor.angle = -24 * Math.cos(a) * e; v.actor.layer = LAYER.air + i * 0.1;
    });
  }

  private tell(): void {
    this.words.time.setText(clock(this.saved.time));
    this.words.moves.setText(say(T.moves, langOf(this.ctx), this.saved.moves.length));
  }

  update(dt: number, open: boolean): void {
    this.now += dt;
    this.table.update(dt);
    this.notes.update(open ? dt : 0);
    if (this.leaving > 0 && (this.leaving -= dt) <= 0) this.collect();
    if (this.over) { this.float(dt); return; }
    if (!open) return;
    if (this.saved.moves.length) this.saved.time += dt;
    this.tell();
    if (this.fade > 0 && (this.fade -= dt) <= 0) { this.table.glow('from'); this.table.glow('to'); }
    if (this.ctx.input.pressed('pause')) { if (this.cursor.pick) this.cursor.pick = null; else { this.drop(); this.onMenu(); return; } }
    if (this.leaving > 0) return;
    if (this.auto.length) {
      this.autoWait -= dt;
      if (this.autoWait <= 0) { const m = this.auto.shift() as Move; this.autoWait = 0.16; this.make(m); }
      return;
    }
    this.think(dt);
    this.pointer(dt);
    if (!this.over && !this.hand && this.leaving <= 0) this.keys();
  }
  /** What is known about this deal. */
  get verdict(): 'yes' | 'unknown' { return known(this.saved.n, this.saved.suits); }
}
