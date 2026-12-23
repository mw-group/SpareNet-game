// Klondike: one game on the table. The rules live in rules.ts; here moves become gliding cards, and fingers, mouse, keys and pad become moves.
import type { Actor, Ctx } from '../../../engine/api/core';
import { known } from './deals';
import { DRAW, HOME, STOCK, WASTE, allowed, deal, hidden, ideas, last, play, rankOf, stockHelps, suitOf, taken, targets, won, type Move, type State } from './rules';
import { hear } from './sounds';
import { Solver } from './solve';
import { CARD, FRAMES, Table, type Rest, type View } from './table';
import { LAYER, Notes, PAL, clock, langOf, sk, write } from './ui';
import { T, say } from './words';

export interface Saved { n: number; step: number; moves: number[]; time: number; counted?: boolean }
export interface Look { step: number; sure: boolean; right: boolean; four: boolean; back: number; felt: number }
export const LOOK: Look = { step: 1, sure: true, right: false, four: false, back: 0, felt: 0 };

const pack = ([a, b, n]: Move): number => a * 10000 + b * 100 + n;
const unpack = (v: number): Move => [Math.floor(v / 10000), Math.floor(v / 100) % 100, v % 100];

const TOP = 196, PITCH = 101, DOWN = 11, UP = 30, FLOOR = -262, FAN = 26;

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
  /** Moves still to be played by themselves at the end. */
  private auto: Move[] = [];
  private autoWait = 0;
  private canFinish = false;
  private words: { time: Actor; moves: Actor };
  private finishKey: { visible: boolean }[] = [];
  private hintKey: { visible: boolean }[] = [];
  private allKeys: { visible: boolean }[] = [];
  private again: Actor;
  /** Where the keys stand: a place, and in a column how many cards from the front. `to` is the chosen target while cards are lifted. */
  private cursor = { on: false, at: 0, n: 1, held: false, pick: null as { from: number; n: number; list: number[]; i: number } | null };
  over = false;
  private ring = 0;
  private wreath: { v: View; x: number; y: number; k: number }[] = [];
  private onWin: () => void;
  private onMenu: () => void;

  constructor(ctx: Ctx, saved: Saved, look: Look, fresh: boolean, onMenu: () => void, onWin: () => void) {
    this.ctx = ctx; this.saved = saved; this.look = look; this.onMenu = onMenu; this.onWin = onWin;
    this.state = deal(saved.n);
    for (const m of saved.moves) { this.past.push(this.state); this.state = play(this.state, unpack(m), saved.step); }
    ctx.world.spawn({ x: 0, y: 0, image: 'felt' + look.felt, size: { width: 960, height: 540 }, layer: LAYER.back });
    this.table = new Table(ctx, Array.from({ length: 52 }, (_, i) => i), { size: 1, back: look.back, four: look.four });
    this.table.onTurn = () => hear(ctx, 'flip', { volume: 0.5 });
    this.notes = new Notes(ctx);
    this.table.place(this.sx(-418), TOP);
    this.table.place(this.sx(-418), 62);
    this.again = ctx.world.spawn({ x: this.sx(-418), y: TOP, image: 'round', size: { width: 44, height: 44 }, layer: LAYER.slot + 1 });
    for (let i = 0; i < 7; i++) this.table.place(this.colX(i), TOP);
    for (let i = 0; i < 4; i++) this.table.place(this.sx(418), TOP - i * 130, FRAMES.suit + i);
    // The column of buttons beside the stock.
    const x = this.sx(-418), lang = langOf(ctx);
    this.words = { time: write(ctx, x, -70, '0:00', 22, PAL.cream, LAYER.hud), moves: write(ctx, x, -95, '0', 17, PAL.cream, LAYER.hud) };
    const key = (y: number, icon: string, text: string, fn: () => void, style = 'side'): { visible: boolean }[] => {
      const b = sk.button({ x, y, width: 114, height: 46, onTap: fn, style: { image: style === 'main' ? 'btnMain' : 'btnSide', inset: [78, 66, 78, 66], scale: 1 / 3, press: 'shrink' }, layer: LAYER.hud });
      const i = ctx.world.spawn({ x: x - 36, y: y + 1, image: icon, size: { width: 22, height: 22 }, layer: LAYER.hud + 1 });
      const t = write(ctx, x + 14, y + 1, text, 18, style === 'main' ? PAL.ink : PAL.cream, LAYER.hud + 1, { room: 68 });
      return [b, i, t];
    };
    const undo = key(-134, 'iUndo', say(T.undo, lang), () => { if (this.free) this.undo(); });
    this.hintKey = key(-186, 'iHint', say(T.hint, lang), () => { if (this.free) this.hint(); });
    this.finishKey = key(-186, 'iDone', say(T.finish, lang), () => { if (this.free) this.finish(); }, 'main');
    for (const a of this.finishKey) a.visible = false;
    const menu = key(-238, 'iMenu', say(T.menu, lang), () => { if (!this.over) this.onMenu(); });
    this.allKeys = [undo, menu, this.hintKey, this.finishKey].flat();
    this.deal(fresh);
    if (fresh && !ctx.save.get('klondike.told', false)) { ctx.save.set('klondike.told', true); this.notes.say(say(T.first, lang), 8, -238, this.sx(20)); }
    this.after();
  }

  /** Everything beside the columns changes sides with the setting. */
  private sx(x: number): number { return this.look.right ? -x : x; }
  private colX(i: number): number { return (i - 3) * PITCH; }
  private get free(): boolean { return !this.over && !this.auto.length; }

  // ───────── Where the cards lie ─────────

  private gap(col: number): number {
    const { down, up } = this.state.cols[col];
    return up.length > 1 ? Math.min(UP, (TOP - down.length * DOWN - (FLOOR + CARD.h / 2)) / (up.length - 1)) : UP;
  }
  private rests(): Rest[] {
    const r: Rest[] = [], s = this.state, x = this.sx(-418);
    s.stock.forEach((c, i) => { r[c] = { x: x - i * 0.12, y: TOP + i * 0.32, z: i, up: false, off: i < s.stock.length - 1 && i % 6 !== 5 }; });
    const shown = Math.min(s.waste.length, this.saved.step), base = s.waste.length - shown;
    s.waste.forEach((c, i) => { r[c] = { x, y: 62 - Math.max(0, i - base) * FAN, z: i, up: true, off: i < base - 1 }; });
    s.home.forEach((n, suit) => { for (let k = 0; k < n; k++) r[suit * 13 + k] = { x: this.sx(418), y: TOP - suit * 130, z: k, up: true, off: k < n - 2 }; });
    s.cols.forEach(({ down, up }, i) => {
      const gap = this.gap(i);
      down.forEach((c, k) => { r[c] = { x: this.colX(i), y: TOP - k * DOWN, z: k, up: false }; });
      up.forEach((c, k) => { r[c] = { x: this.colX(i), y: TOP - down.length * DOWN - k * gap, z: down.length + k, up: true }; });
    });
    return r;
  }
  private deal(fresh: boolean): void {
    const rests = this.rests();
    if (!fresh) { this.table.views.forEach((v, c) => this.table.drop(v, rests[c])); return; }
    this.table.views.forEach((v, c) => this.table.drop(v, { x: this.sx(-418), y: TOP, z: rests[c].z, up: false }));
    hear(this.ctx, 'deal', { volume: 0.7 });
    let k = 0;
    for (let row = 0; row < 7; row++) for (let i = row; i < 7; i++) {
      const col = this.state.cols[i], c = [...col.down, ...col.up][row];
      this.table.lay(this.table.views[c], rests[c], { wait: 0.15 + k++ * 0.045, span: 0.3 });
    }
    this.table.views.forEach((v, c) => this.table.lay(v, rests[c]));
  }
  /** Sends all cards to their places; `order` go one after the other. */
  private settle(order: number[] = [], each = 0.05, bend = 0): void {
    const rests = this.rests();
    order.forEach((c, i) => this.table.lay(this.table.views[c], rests[c], { wait: i * each, bend }));
    this.table.views.forEach((v, c) => this.table.lay(v, rests[c]));
  }

  // ───────── Moves ─────────

  private make(m: Move): void {
    const before = this.state, cards = m[0] === STOCK ? [] : taken(before, m[0], m[2]), next = this.plan[0];
    const plan = next && next.join() === m.join() ? this.plan.slice(1) : [];
    this.past.push(before);
    this.state = play(before, m, this.saved.step);
    this.saved.moves.push(pack(m));
    this.quiet();
    this.plan = plan;
    if (m[0] === STOCK) {
      if (before.stock.length) { hear(this.ctx, 'draw', { volume: 0.6 }); this.settle(this.state.waste.slice(before.waste.length), 0.07); }
      else { hear(this.ctx, 'recycle', { volume: 0.6 }); this.settle([...before.waste].reverse(), 0.006); }
    } else {
      if (m[1] >= HOME) hear(this.ctx, 'home', { volume: 0.6, rate: 1 + rankOf(cards[0]) * 0.045 });
      else hear(this.ctx, 'place', { volume: 0.7 });
      this.settle(cards, 0);
    }
    this.after();
  }
  private after(): void {
    this.store();
    if (won(this.state)) { this.win(); return; }
    this.canFinish = !hidden(this.state) && (this.auto.length > 0 || this.greedy() !== null);
    for (const a of this.finishKey) a.visible = this.canFinish;
    for (const a of this.hintKey) a.visible = !this.canFinish;
    // Nothing left to decide: the rest goes home by itself.
    if (this.canFinish && !this.auto.length && !this.state.stock.length && !this.state.waste.length) this.finish();
    else if (!this.auto.length && !ideas(this.state, this.saved.step).length) this.notes.say(say(T.noMove, langOf(this.ctx)), 9, -238, this.sx(20));
  }
  /** The whole game is kept as the list of its moves. */
  private store(): void { this.ctx.save.set('klondike.now', won(this.state) ? null : this.saved); }
  /** The clock is written down now and then, and when the game is left. */
  leave(): void { if (!this.over) this.store(); }

  undo(): void {
    this.drop();
    const s = this.past.pop();
    if (!s) { this.notes.say(say(T.nothing, langOf(this.ctx)), 2, -238, this.sx(20)); return; }
    const back = this.state.waste.filter((c) => !s.waste.includes(c));
    this.state = s; this.saved.moves.pop();
    this.quiet();
    hear(this.ctx, 'undo', { volume: 0.55 });
    this.settle(back.reverse(), 0.03);
    this.after();
  }
  /** Ends hints and words that belong to the position before. */
  private quiet(): void { this.solver = null; this.plan = []; this.notes.clear(); this.table.clearGhosts(); this.table.glow('from'); this.table.glow('to'); this.cursor.pick = null; }

  /** The moves that bring everything home when no card is hidden any more, or null. */
  private greedy(): Move[] | null {
    let s = this.state, idle = 0;
    const list: Move[] = [];
    while (!won(s)) {
      let m: Move | null = null;
      for (let i = 0; i < 7 && !m; i++) { const c = last(s.cols[i].up); if (c !== undefined && allowed(s, [i, HOME + suitOf(c), 1])) m = [i, HOME + suitOf(c), 1]; }
      const w = last(s.waste);
      if (!m && w !== undefined && allowed(s, [WASTE, HOME + suitOf(w), 1])) m = [WASTE, HOME + suitOf(w), 1];
      if (m) idle = 0;
      else if (s.stock.length + s.waste.length && idle++ < 60) m = DRAW;
      else break;
      list.push(m); s = play(s, m, this.saved.step);
    }
    if (won(s)) return list;
    const solver = new Solver(this.state, this.saved.step, 3000, 1);
    solver.run(1e6);
    return solver.verdict === 'yes' ? solver.path() : null;
  }
  finish(): void { const list = this.canFinish ? this.greedy() : null; if (list) { this.quiet(); this.auto = list; this.autoWait = 0.25; } }

  // ───────── Hints ─────────

  hint(): void {
    this.drop();
    const { plan } = this;
    this.quiet();
    if (plan.length && allowed(this.state, plan[0])) { this.plan = plan; hear(this.ctx, 'hint', { volume: 0.5 }); this.point(plan[0]); }
    else this.solver = { s: new Solver(this.state, this.saved.step, 12000, 3), left: 1.6 };
  }
  private think(dt: number): void {
    const h = this.solver;
    if (!h) return;
    const until = Date.now() + 7;
    while (!h.s.verdict && Date.now() < until) h.s.run(60);
    h.left -= dt;
    if (!h.s.verdict && h.left > 0) return;
    this.solver = null;
    const lang = langOf(this.ctx), list = ideas(this.state, this.saved.step), way = h.s.verdict === 'yes' ? h.s.path() : [], m = way[0] ?? list[0];
    this.plan = way;
    hear(this.ctx, 'hint', { volume: 0.5 });
    if (h.s.verdict === 'no') this.notes.say(say(m ? T.lost : T.stuck, lang), 4.5, -238, this.sx(20));
    else if (!m) this.notes.say(say(T.noMove, lang), 5, -238, this.sx(20));
    if (m) this.point(m);
  }
  private point(m: Move): void {
    if (m[0] === STOCK) { this.table.glow('from', { x: this.sx(-418), y: TOP, z: 30 }); this.fade = 2; return; }
    const cards = taken(this.state, m[0], m[2]).map((c) => this.table.views[c]), top = cards[0].rest, end = cards[cards.length - 1].rest, to = this.spot(m[1]);
    this.table.glow('from', { x: top.x, y: top.y, z: end.z + 0.5, long: top.y - end.y });
    this.table.glow('to', { x: to.x, y: to.y, z: 40 }, 0.6);
    this.table.ghost(cards, to.x, to.y - (m[1] < HOME && this.state.cols[m[1]].up.length ? UP : 0), UP);
    this.fade = 2.4;
  }
  private fade = 0;
  /** The front of a pile: its last card, or the bare place. */
  private spot(p: number): { x: number; y: number } {
    if (p === STOCK) return { x: this.sx(-418), y: TOP };
    if (p === WASTE) { const c = last(this.state.waste); return c === undefined ? { x: this.sx(-418), y: 62 } : this.table.views[c].rest; }
    if (p >= HOME) return { x: this.sx(418), y: TOP - (p - HOME) * 130 };
    const c = last(this.state.cols[p].up);
    return c === undefined ? { x: this.colX(p), y: TOP } : this.table.views[c].rest;
  }

  // ───────── Finger and mouse ─────────

  /** What lies under a point: a pile, and how many cards from there to its front. */
  private find(x: number, y: number): { from: number; n: number } | null {
    if (Math.abs(x - this.sx(-418)) < 56) {
      if (Math.abs(y - TOP) < 68) return { from: STOCK, n: 0 };
      const front = this.spot(WASTE);
      return this.state.waste.length && y < 62 + 66 && y > front.y - 66 ? { from: WASTE, n: 1 } : null;
    }
    const v = this.table.at(x, y, 4);
    if (!v) return null;
    for (let i = 0; i < 7; i++) { const k = this.state.cols[i].up.indexOf(v.face); if (k >= 0) return { from: i, n: this.state.cols[i].up.length - k }; }
    return this.state.home[suitOf(v.face)] > rankOf(v.face) ? { from: HOME + suitOf(v.face), n: 1 } : null;
  }
  private pointer(dt: number): void {
    const p = this.ctx.input.pointer;
    if (p.pressed && !this.hand) {
      this.cursor.on = false; this.cursor.pick = null; this.table.glow('cursor');
      const hit = this.find(p.x, p.y);
      if (hit?.from === STOCK) { if (allowed(this.state, DRAW)) this.make(DRAW); }
      else if (hit) {
        const views = taken(this.state, hit.from, hit.n).map((c) => this.table.views[c]);
        this.hand = { ...hit, views, dx: views[0].x - p.x, dy: views[0].y - p.y, x0: p.x, y0: p.y, drag: false };
      }
    }
    const h = this.hand;
    if (h && p.down) {
      if (!h.drag && Math.hypot(p.x - h.x0, p.y - h.y0) > 9) { h.drag = true; this.quiet(); hear(this.ctx, 'lift', { volume: 0.5 }); }
      if (h.drag) this.table.hold(h.views, p.x + h.dx, p.y + h.dy, h.views.length > 1 && h.from < HOME ? this.gap(h.from) : UP, dt);
    }
    if (h && !p.down && (this.wasDown || !h.drag)) { if (h.drag) this.release(h); else this.tap(h, p.x, p.y); }
    this.wasDown = p.down;
  }
  private release(h: Hand): void {
    this.hand = null; this.table.letGo();
    const v = h.views[0];
    let best = -1, most = 0;
    for (let to = 0; to < WASTE; to++) {
      if (!allowed(this.state, [h.from, to, h.n])) continue;
      const s = this.spot(to), low = to < HOME ? s.y - UP : s.y;
      const w = Math.min(v.x, s.x) + CARD.w - Math.max(v.x, s.x), tall = Math.min(v.y, Math.max(s.y, low)) + CARD.h - Math.max(v.y, Math.min(s.y, low));
      // A column takes cards along its whole length, not only at its front.
      const high = to < HOME ? (v.y > s.y - CARD.h ? CARD.h : 0) : tall;
      if (w > 14 && high > 14 && w * high > most) { most = w * high; best = to; }
    }
    if (best >= 0) this.make([h.from, best, h.n]);
    else { this.settle(); hear(this.ctx, 'place', { volume: 0.35 }); }
  }
  private drop(): void { if (this.hand) { this.hand = null; this.table.letGo(); this.settle(); } }
  private tap(h: Hand, x: number, y: number): void {
    this.hand = null;
    // The second half of a double click must not move the card that has just come to light.
    if (this.now - this.tapped.at < 0.3 && Math.hypot(x - this.tapped.x, y - this.tapped.y) < 14) return;
    this.send(h.from, h.n, x, y);
  }
  /** Moves by itself to the best place; the same card again goes on to the next one. */
  private send(from: number, n: number, x = 0, y = 0): void {
    const card = taken(this.state, from, n)[0], list = targets(this.state, from, n).filter((to) => !(from >= HOME && from < WASTE && to >= HOME));
    const other = this.tapped.card === card ? list.filter((to) => to !== this.tapped.from) : list, to = other[0] ?? list[0];
    if (to === undefined) { hear(this.ctx, 'nope', { volume: 0.4 }); const v = this.table.views[card]; if (v) this.table.glow('from', { ...v.rest, z: v.rest.z + 0.5 }, 0.45); this.fade = 0.35; return; }
    this.tapped = { card, from, at: this.now, x, y };
    this.make([from, to, n]);
  }

  // ───────── Keys and pad ─────────

  private keys(): void {
    const { input } = this.ctx, c = this.cursor, v = input.stick('move');
    if (input.pressed('draw')) { c.pick = null; this.drop(); if (allowed(this.state, DRAW)) this.make(DRAW); return; }
    if (input.pressed('undo')) { this.undo(); return; }
    if (input.pressed('finish') && this.canFinish) { this.finish(); return; }
    if (input.pressed('hint') || (input.pressed('finish') && !this.canFinish)) { this.hint(); return; }
    const x = Math.abs(v.x) > 0.5 ? Math.sign(v.x) : 0, y = !x && Math.abs(v.y) > 0.5 ? Math.sign(v.y) : 0;
    if (!x && !y) c.held = false;
    else if (!c.held) { c.held = true; if (!c.on) c.on = true; else if (c.pick) c.pick.i = (c.pick.i + (x || -y) + c.pick.list.length) % c.pick.list.length; else this.step(x, y); }
    if (input.pressed('back')) c.pick = null;
    if (input.pressed('ok')) {
      if (!c.on) c.on = true;
      else if (c.pick) { const p = c.pick; this.make([p.from, p.list[p.i], p.n]); this.cursor.n = 1; }
      else if (c.at === STOCK) { if (allowed(this.state, DRAW)) this.make(DRAW); }
      else {
        const n = c.at < HOME ? c.n : 1, list = targets(this.state, c.at, n).filter((to) => !(c.at >= HOME && c.at < WASTE && to >= HOME));
        if (list.length < 2) this.send(c.at, n); else { c.pick = { from: c.at, n, list, i: 0 }; hear(this.ctx, 'lift', { volume: 0.5 }); }
        if (list.length === 1) c.n = 1;
      }
    }
    this.showCursor();
  }
  private step(x: number, y: number): void {
    const c = this.cursor, side = this.look.right ? -x : x, max = c.at < HOME ? Math.max(1, this.state.cols[c.at].up.length) : 1;
    hear(this.ctx, 'tap', { volume: 0.2 });
    if (c.at === STOCK || c.at === WASTE) { if (y) c.at = y < 0 ? WASTE : STOCK; else if (side > 0) c.at = this.look.right ? 6 : 0; }
    else if (c.at >= HOME) { if (y) c.at = Math.max(HOME, Math.min(HOME + 3, c.at - y)); else if (side < 0) c.at = this.look.right ? 0 : 6; }
    else if (y) { c.n = Math.max(1, Math.min(max, c.n + y)); return; }
    else { const to = c.at + x; c.at = to >= 0 && to < 7 ? to : side < 0 ? (this.state.waste.length ? WASTE : STOCK) : HOME; }
    c.n = 1;
  }
  private showCursor(): void {
    const c = this.cursor, t = this.table;
    if (!c.on || this.ctx.input.device === 'touch') { t.glow('cursor'); t.glow('target'); return; }
    const frame = (p: number, n: number): { x: number; y: number; z: number; long: number } => {
      const front = this.spot(p), cards = p < HOME ? taken(this.state, p, Math.min(n, this.state.cols[p].up.length)) : [], first = cards.length ? t.views[cards[0]].rest : front;
      return { x: front.x, y: first.y, z: 58, long: first.y - front.y };
    };
    t.glow('cursor', frame(c.at, c.n), c.pick ? 0.55 : 1);
    if (c.pick) t.glow('target', frame(c.pick.list[c.pick.i], 1)); else t.glow('target');
  }

  // ───────── The end ─────────

  private win(): void {
    this.over = true; this.auto = []; this.cursor.on = false; this.showCursor(); this.tell();
    for (const a of this.allKeys) a.visible = false;
    this.ring = -0.7;
    this.ctx.time.after(0.35, () => hear(this.ctx, 'win', { volume: 0.8 }));
    this.ctx.time.after(2.6, () => this.onWin());
  }
  /** All cards float into a wide wreath that turns slowly. */
  private float(dt: number): void {
    this.ring += dt;
    if (this.ring < 0) return;
    if (!this.wreath.length) { this.words.time.visible = this.words.moves.visible = false; this.table.hurry(); this.wreath = this.table.views.map((v) => { v.rest = { ...v.rest, off: false }; return { v, x: v.x, y: v.y, k: v.k }; }); }
    this.wreath.forEach(({ v, x, y, k }, i) => {
      const t = Math.max(0, Math.min(1, (this.ring - i * 0.014) / 1.5)), e = t * t * (3 - 2 * t), a = (i / 52) * Math.PI * 2 + this.ring * 0.07 + 1.2;
      v.x = x + (Math.cos(a) * 398 - x) * e; v.y = y + (Math.sin(a) * 196 - y) * e; v.k = k + (0.62 - k) * e;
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
    this.again.visible = !this.state.stock.length;
    this.again.alpha = this.state.waste.length && stockHelps(this.state, this.saved.step) ? 1 : 0.35;
    if (this.over) { this.float(dt); return; }
    if (!open) return;
    if (this.saved.moves.length && !this.over) this.saved.time += dt;
    this.tell();
    if (this.fade > 0 && (this.fade -= dt) <= 0) { this.table.glow('from'); this.table.glow('to'); }
    if (this.auto.length) {
      this.autoWait -= dt;
      if (this.autoWait <= 0) { const m = this.auto.shift() as Move; this.autoWait = m[0] === STOCK ? 0.06 : 0.085; this.make(m); }
      return;
    }
    this.think(dt);
    if (this.ctx.input.pressed('pause')) { if (this.cursor.pick) this.cursor.pick = null; else { this.drop(); this.onMenu(); return; } }
    this.pointer(dt);
    if (!this.over && !this.hand) this.keys();
  }
  /** What is known about this deal. */
  get verdict(): 'yes' | 'no' | 'unknown' { return known(this.saved.n, this.saved.step); }
}
