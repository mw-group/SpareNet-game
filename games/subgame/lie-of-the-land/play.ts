// Lie of the Land: one plot: laying, rain, counting, houses.
import type { Actor, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { C, TILE, cellX, cellY, need } from './art';
import { CELLS, DECK, EMPTY, HOUSES, N, ORDERS, PER, WALL, anywhere, asked, begin, fits, may, rng, shuffled, stamps, tally, worth, type Board, type House, type Order, type Stamp, type Tally } from './land';
import { LAYER, Notes, sk, store, write, type Store } from './ui';
import { LandView } from './view';
import { GOOD, NAME, T, TALK, langOf, say, type Lang } from './words';

export type Mode = { kind: 'first' } | { kind: 'order'; n: number } | { kind: 'day'; day: string } | { kind: 'free' };
export interface Result { total: number; tally: Tally; homes: Partial<Record<House, number>>; stamps: Stamp[]; board: Board; /** A gap and a piece that once would have fitted. */ slip: { cell: number; h: number } | null }
export interface Asks { pause(): void; end(r: Result): void; first(): void }

/** The first nine pieces of a new player, in order, with the spot for each. */
const LESSON: [number, number][] = [[3, 14], [2, 8], [3, 7], [1, 19], [2, 13], [2, 20], [2, 21], [2, 15], [2, 9]];
const HAND_Y = -262;
type Phase = 'lay' | 'rain' | 'count' | 'build' | 'end';
interface Zone { x: number; y: number; w: number; h: number; fn: () => void; on?: () => boolean }
interface Count { cell: number; add: number; text: string; sound: string; wait: number; color: string }

export class Play {
  readonly view: LandView; phase: Phase = 'lay';
  private lang: Lang; private notes: Notes; private fx: Fx;
  private order: Order | null; private goal = 0;
  private deck: number[] = []; private hand: number[] = []; private cuts = 0; private sel = 0; private cell = 14; private byKeys = false;
  private back: { board: Board; deck: number[]; hand: number[]; cuts: number; cell: number } | null = null;
  private log: { board: Board; hand: number[] }[] = [];
  private cards: { a: Actor; n: Actor }[] = []; private soon: Actor[] = []; private cutKeys: Actor[] = []; private cutting = false;
  private zones: Zone[] = []; private leftText: Actor; private cutText: Actor | null = null; private spot: Actor;
  private drag: { id: number; from: number; x: number; y: number; moved: boolean; a: Actor | null } | null = null;
  private press: { id: number; cell: number; age: number; told: boolean } | null = null;
  private small: Actor[] = [];
  private go: { p: Actor; t: Actor } | null = null;
  private bubble: Actor[] = [];
  private t = 0; private age = 0; private fast = 1; private held = 0;
  private list: Count[] = []; private wait = 0; private total = 0; private base = 0; private result: Tally | null = null; private score: { big: Actor; bar: Actor | null } | null = null;
  private houses: House[] = []; private homes: Partial<Record<House, number>> = {}; private numbers: Actor[] = []; private popped: Actor[] = [];
  private stream: { volume: number; stop(): void } | null = null; private shower: { volume: number; stop(): void } | null = null;
  readonly ctx: Ctx; readonly s: Store; readonly mode: Mode; private ask: Asks;

  constructor(ctx: Ctx, s: Store, mode: Mode, ask: Asks) {
    this.ctx = ctx; this.s = s; this.mode = mode; this.ask = ask; this.lang = langOf(ctx);
    this.notes = new Notes(ctx); this.fx = fx(ctx, { layer: LAYER.mark + 2 });
    this.order = mode.kind === 'order' ? ORDERS[mode.n] : null;
    this.goal = mode.kind === 'order' ? asked(mode.n, s.misses[mode.n] ?? 0) : 0;
    need(ctx, ['table', 'b-pause', 'b-undo', 'spot', 'drop']);
    ctx.world.spawn({ x: 0, y: 0, image: 'table', size: { width: 600, height: 1200 }, layer: LAYER.back });
    const kept = s.plot && s.plot.key === this.key ? s.plot : null;
    let board: Board;
    if (kept) { board = [...kept.board]; this.deck = [...kept.deck]; this.hand = [...kept.hand]; this.cuts = kept.cuts; }
    else if (mode.kind === 'first') { board = Array<number>(CELLS).fill(WALL); for (const [, i] of LESSON) board[i] = EMPTY; this.deck = LESSON.map(([h]) => h); this.hand = [this.deck.shift()!]; }
    else if (mode.kind === 'free') { board = s.free ? [...s.free] : Array<number>(CELLS).fill(EMPTY); this.hand = [0, 1, 2, 3, 4, 5]; }
    else {
      const day = mode.kind === 'day', r = rng(day ? [...mode.day].reduce((v, c) => (v * 31 + c.charCodeAt(0)) >>> 0, 7) : Math.floor(Math.random() * 4294967296));
      board = this.order ? begin(this.order) : begin(ORDERS[0]); this.deck = shuffled(this.order?.deck ?? DECK, r);
      const own = new Set(s.own); this.hand = this.deck.splice(0, !day && own.has('tray') ? 4 : 3); this.cuts = !day && own.has('shovel') ? 2 : 0;
    }
    const bare = mode.kind === 'first' ? board.map((h) => (h === WALL ? EMPTY : h)) : board;
    this.view = new LandView(ctx, bare, this.order?.rock ? this.order.start.map(([i]) => i) : []);
    if (mode.kind === 'first') this.view.board = board;
    this.spot = ctx.world.spawn({ x: 0, y: 0, image: 'spot', size: { width: 88, height: 72 }, layer: LAYER.mark + 1 }); this.spot.visible = false;
    this.icon('b-pause', 236, 436, () => ask.pause());
    if (mode.kind !== 'first' && mode.kind !== 'free') this.icon('b-undo', -236, -436, () => this.undo(), () => this.phase === 'lay');
    if (this.cuts || (mode.kind === 'order' && s.own.includes('shovel'))) { this.icon('b-shovel', -172, -436, () => this.shovel(), () => this.phase === 'lay'); this.cutText = write(ctx, -148, -462, String(this.cuts), 22, '#fff6d8', LAYER.hud + 3, { outline: { color: '#3b2f3a', width: 4 } }); }
    this.leftText = write(ctx, 190, -436, '', 22, '#e6eaf6', LAYER.hud);
    sk.panel({ x: 0, y: -270, width: 524, height: 214, style: 'shelf', layer: LAYER.hud - 4 });
    this.speech();
    this.deal(); this.keep();
    ctx.audio.music('eaves', { volume: 0.34 });
    ctx.platform.event('level_start', { kind: mode.kind, order: mode.kind === 'order' ? mode.n + 1 : 0 });
    if (mode.kind === 'first') this.notes.say(say(T.drag, this.lang), 60);
    else if (mode.kind === 'free') this.notes.say(say(T.freeHow, this.lang), 6);
    else if (mode.kind === 'day') this.notes.say(say(T.dayHow, this.lang), 4);
    else if (!s.seen.hold) { s.seen.hold = true; this.notes.say(say(T.hold, this.lang), 6); }
  }
  get key(): string { const m = this.mode; return m.kind === 'order' ? 'o' + m.n : m.kind === 'day' ? 'd' + m.day : m.kind; }

  // ───────── The frame around it ─────────
  private icon(image: string, x: number, y: number, fn: () => void, on?: () => boolean): void {
    need(this.ctx, [image]); const a = this.ctx.world.spawn({ x, y, image, size: { width: 60, height: 60 }, layer: LAYER.hud }); if (on) this.small.push(a);
    this.zones.push({ x, y, w: 62, h: 62, on, fn: () => { this.ctx.audio.play('tap', { volume: 0.7 }); fn(); } });
  }
  /** Who ordered the land and how much is wanted. */
  private speech(): void {
    const { ctx, order, lang } = this, m = this.mode;
    sk.panel({ x: 22, y: 432, width: 344, height: 84, style: 'quiet', layer: LAYER.hud - 1 });
    if (order) {
      need(ctx, ['who-' + order.who]); ctx.world.spawn({ x: -206, y: 432, image: 'who-' + order.who, size: { width: 100, height: 100 }, layer: LAYER.hud });
      this.bubble = [write(ctx, 26, 446, say(TALK[order.who][0], lang), 21, C.ink, LAYER.hud, { width: 316 })];
      const g = sk.panel({ x: 22, y: 372, width: 344, height: 38, style: 'strip', layer: LAYER.hud - 1 }), w = write(ctx, 22, 373, say(T.wants, lang, this.goal), 24, '#ffe9a8', LAYER.hud);
      this.bubble.push(g, w); this.bubble[0].y = 432;
    } else this.bubble = [write(ctx, 22, 432, m.kind === 'first' ? say(T.step, lang) : m.kind === 'free' ? say(T.free, lang) : `${say(T.today, lang)}  ${m.kind === 'day' ? m.day : ''}`, m.kind === 'first' ? 20 : 26, C.ink, LAYER.hud, { width: 320 })];
  }
  private slotX(k: number): number { return this.mode.kind === 'free' ? -205 + k * 82 : this.mode.kind === 'first' ? 0 : (this.hand.length > 3 ? -206 : -190) + k * (this.hand.length > 3 ? 88 : 96); }
  /** Lays out the pieces to choose from and the two after them. */
  private deal(): void {
    const { ctx } = this, w = this.mode.kind === 'free' ? 0.88 : 1;
    for (const c of this.cards) { c.a.kill(); c.n.kill(); } for (const a of this.soon) a.kill(); this.cards = []; this.soon = [];
    this.hand.forEach((h, k) => {
      const im = `tile-${h}-${k % 3}`; need(ctx, [im]);
      this.cards.push({ a: ctx.world.spawn({ x: this.slotX(k), y: HAND_Y + 4, image: im, size: { width: TILE.width * w, height: TILE.height * w }, layer: LAYER.hud }), n: write(ctx, this.slotX(k), -352, String(h), 25, '#fff4dc', LAYER.hud + 1, { outline: { color: '#2b2440', width: 4 } }) });
    });
    const next = this.mode.kind === 'free' ? [] : this.deck.slice(0, this.mode.kind === 'first' ? 1 : 2);
    if (next.length) this.soon.push(write(ctx, 210, -196, say(T.next, this.lang), 18, '#b9b2cf', LAYER.hud));
    next.forEach((h, k) => { const im = `tile-${h}-0`; need(ctx, [im]); this.soon.push(ctx.world.spawn({ x: 184 + k * 50, y: HAND_Y - 6, image: im, size: { width: 44, height: 74 }, layer: LAYER.hud }), write(ctx, 184 + k * 50, -324, String(h), 20, '#cfc8e2', LAYER.hud + 1)); });
    if (this.sel >= this.hand.length) this.sel = Math.max(0, this.hand.length - 1);
    this.leftText.setText(this.mode.kind === 'free' || this.mode.kind === 'first' ? '' : say(T.left, this.lang, this.deck.length + this.hand.length));
    this.cutText?.setText(String(this.cuts));
    this.choose(this.sel, true);
    if (this.mode.kind === 'free') this.rainKey(true); else if (this.phase === 'lay' && !this.view.board.includes(EMPTY)) { this.rainKey(true); if (this.hand.length) this.notes.say(say(T.early, this.lang), 4); }
    else if (this.phase === 'lay' && !this.hand.length) { this.view.light(-1); this.ctx.time.after(0.5, () => this.pour()); this.phase = 'end'; }
    else if (this.stuck) this.notes.say(say(T.stuck, this.lang), 60);
  }
  private get stuck(): boolean { return this.phase === 'lay' && this.hand.length > 0 && this.view.board.includes(EMPTY) && this.hand.every((h) => !anywhere(this.view.board, h)); }
  private rainKey(on: boolean): void {
    this.go?.p.kill(); this.go?.t.kill(); this.go = null; this.zones = this.zones.filter((z) => z.fn !== this.pour);
    if (!on) return;
    this.pour = this.pour.bind(this);
    this.go = { p: sk.panel({ x: 12, y: -436, width: 210, height: 62, style: 'main', layer: LAYER.hud }), t: write(this.ctx, 12, -434, say(T.rain, this.lang), 26, '#fffaf0', LAYER.hud + 1, { room: 186 }) };
    this.zones.push({ x: 12, y: -436, w: 210, h: 66, fn: this.pour, on: () => this.phase === 'lay' });
  }
  choose(k: number, quiet = false): void {
    if (!this.hand.length) { this.view.light(-1); return; }
    this.sel = (k + this.hand.length) % this.hand.length;
    if (!quiet) this.ctx.audio.play('tap', { volume: 0.5 });
    this.cards.forEach((c, i) => { c.a.y = HAND_Y + (i === this.sel ? 16 : 0); c.a.alpha = i === this.sel ? 1 : 0.86; });
    if (this.phase === 'lay') this.view.light(this.hand[this.sel], this.mode.kind === 'first' ? LESSON[9 - this.hand.length - this.deck.length]?.[1] : -1);
    this.cutOff();
  }
  private keep(): void {
    const m = this.mode;
    if (m.kind === 'free') this.s.free = [...this.view.board]; else if (m.kind !== 'first') this.s.plot = this.phase === 'lay' ? { key: this.key, board: [...this.view.board], deck: [...this.deck], hand: [...this.hand], cuts: this.cuts } : null;
    store(this.ctx, this.s);
  }

  // ───────── Laying ─────────
  private place(k: number, i: number): boolean {
    const h = this.hand[k], b = this.view.board, m = this.mode;
    if (i < 0 || h === undefined || !may(b, i, h) || (m.kind === 'first' && LESSON[9 - this.hand.length - this.deck.length][1] !== i)) {
      if (i >= 0 && b[i] === EMPTY) { this.ctx.audio.play('no', { volume: 0.5 }); this.notes.say(say(T.steep, this.lang), 1.8); }
      return false;
    }
    if (m.kind !== 'free') { this.back = { board: [...b], deck: [...this.deck], hand: [...this.hand], cuts: this.cuts, cell: i }; this.log.push({ board: [...b], hand: [...this.hand] }); }
    this.view.put(i, h); this.ctx.audio.play('lay' + h, { volume: 0.8 });
    this.fx.burst('dust', cellX(i), cellY(i, h) - 26, { scale: 0.5 });
    if (m.kind !== 'free') { this.hand.splice(k, 1); if (this.deck.length) this.hand.splice(k, 0, this.deck.shift()!); }
    this.notes.clear();
    if (m.kind === 'first') { const left = this.hand.length + this.deck.length; if (left === 6) this.notes.say(say(T.step, this.lang), 60); else if (left > 6) this.notes.say(say(T.drag, this.lang), 60); }
    this.deal(); this.keep(); return true;
  }
  private undo(): void {
    if (!this.back || this.phase !== 'lay') return;
    const o = this.back; this.back = null; this.log.pop();
    this.view.take(o.cell); this.deck = o.deck; this.hand = o.hand; this.cuts = o.cuts; this.rainKey(false);
    this.ctx.audio.play('take', { volume: 0.6 }); this.notes.clear(); this.deal(); this.keep();
  }
  private toss(k: number): void {
    this.log.push({ board: [...this.view.board], hand: [...this.hand] }); this.back = null;
    this.hand.splice(k, 1); if (this.deck.length) this.hand.splice(k, 0, this.deck.shift()!);
    this.ctx.audio.play('throw', { volume: 0.7 }); this.notes.clear(); this.deal(); this.keep();
  }
  private shovel(): void {
    if (this.cutting) { this.cutOff(); return; }
    if (!this.cuts) { this.notes.say(say(T.noShovel, this.lang), 2.4); return; }
    if (!this.hand.length) return;
    this.cutting = true; const x = Math.max(-190, Math.min(190, this.slotX(this.sel)));
    this.notes.say(say(T.shovel, this.lang), 4);
    for (const [d, dx, label] of [[-1, -42, '−1'], [1, 42, '+1']] as [number, number, string][]) this.cutKeys.push(sk.panel({ x: x + dx, y: -168, width: 76, height: 54, style: 'side', layer: LAYER.drag }), write(this.ctx, x + dx, -166, label, 26, C.ink, LAYER.drag + 1)), this.zones.push({ x: x + dx, y: -168, w: 80, h: 60, fn: () => this.cut(d), on: () => this.cutting });
  }
  private cutOff(): void { for (const a of this.cutKeys) a.kill(); this.cutKeys = []; this.cutting = false; }
  private cut(d: number): void {
    const h = this.hand[this.sel] + d; if (!this.cutting || h < 0 || h > 5) return;
    this.cuts--; this.back = null; this.hand[this.sel] = h; this.cutOff(); this.ctx.audio.play('cut', { volume: 0.7 }); this.notes.clear(); this.deal(); this.keep();
  }
  private tell(i: number): void { const [a, b] = fits(this.view.board, i), l = this.lang; this.notes.say(a > b ? say(T.never, l) : a === b ? say(T.exact, l, a) : say(T.range, l, a, b), 2.2); }

  // ───────── Fingers, mouse, keys, pad ─────────
  update(dt: number, open: boolean): void {
    this.age += dt; this.view.update(dt);
    if (open) { this.notes.update(dt); this.hands(dt); this.keysAndPad(dt); this.run(dt * this.fast); }
  }
  private hands(dt: number): void {
    for (const f of this.ctx.input.pointers) {
      if (f.pressed && this.age > 0.25) {
        this.byKeys = false; this.spot.visible = false;
        const z = [...this.zones].reverse().find((q) => (!q.on || q.on()) && Math.abs(f.x - q.x) < q.w / 2 && Math.abs(f.y - q.y) < q.h / 2);
        if (z) { z.fn(); return; }
        if (this.phase === 'rain' || this.phase === 'count') { this.fast = 3.5; return; }
        const n = this.phase === 'build' ? this.houses.length : this.hand.length, card = Array.from({ length: n }, (_, k) => k).find((k) => Math.abs(f.x - this.slotNow(k)) < (this.mode.kind === 'free' ? 41 : 46) && f.y < -168 && f.y > -376);
        if (card !== undefined && (this.phase === 'lay' || this.phase === 'build')) {
          if (this.stuck) { this.toss(card); return; }
          if (this.phase === 'lay') { this.choose(card); this.ctx.audio.play('take', { volume: 0.4 }); } else this.pickHouse(card);
          this.drag = { id: f.id, from: card, x: f.x, y: f.y, moved: false, a: null };
        } else if (this.phase === 'lay' || this.phase === 'build') { const i = this.view.at(f.x, f.y, this.phase === 'lay' ? this.hand[this.sel] : 0); if (i >= 0) this.press = { id: f.id, cell: i, age: 0, told: false }; }
      }
      const d = this.drag;
      if (d && f.id === d.id) {
        const lift = this.ctx.input.device === 'touch' ? 44 : 6, h = this.hand[d.from];
        if (!d.moved && Math.hypot(f.x - d.x, f.y - d.y) > 12) { d.moved = true; const im = this.phase === 'build' ? this.houses[d.from] : `tile-${h}-${d.from % 3}`; d.a = this.ctx.world.spawn({ x: f.x, y: f.y, image: im, size: this.phase === 'build' ? { width: 88, height: 100 } : TILE, layer: LAYER.drag }); if (this.phase === 'lay') this.cards[d.from].a.alpha = 0.25; }
        if (d.a) {
          const i = this.view.at(f.x, f.y + lift, h ?? 0), ok = i >= 0 && (this.phase === 'build' ? this.mayBuild(this.houses[d.from], i) : may(this.view.board, i, h));
          if (ok && this.phase === 'lay') { d.a.x = cellX(i); d.a.y = cellY(i) + 24 + 9; } else { d.a.x = f.x; d.a.y = f.y + lift + 14; }
          d.a.alpha = ok ? 1 : 0.86;
          if (!f.down) { d.a.kill(); this.drag = null; if (this.phase === 'build') { if (ok) this.settle(this.houses[d.from], i); } else if (!this.place(d.from, i)) this.choose(d.from, true); }
        } else if (!f.down) this.drag = null;
      }
      const p = this.press;
      if (p && f.id === p.id) {
        p.age += dt;
        if (this.phase === 'lay' && !p.told && p.age > 0.38 && this.view.board[p.cell] === EMPTY) { p.told = true; this.tell(p.cell); }
        if (!f.down) {
          this.press = null;
          if (this.phase === 'build') { const h = this.houses[this.sel]; if (this.mayBuild(h, p.cell)) this.settle(h, p.cell); }
          else if (this.phase === 'lay' && !p.told) { if (this.mode.kind === 'free' && this.view.board[p.cell] >= 0) { this.view.take(p.cell); this.ctx.audio.play('take', { volume: 0.5 }); this.choose(this.sel, true); this.keep(); } else this.place(this.sel, p.cell); }
        }
      }
    }
  }
  private keysAndPad(dt: number): void {
    const { input } = this.ctx, v = input.stick('move'), ph = this.phase;
    if (input.pressed('pause')) { this.ask.pause(); return; }
    if (ph === 'rain' || ph === 'count') { if (input.pressed('ok')) this.fast = 3.5; return; }
    if (ph !== 'lay' && ph !== 'build') return;
    const n = ph === 'build' ? this.houses.length : this.hand.length;
    this.held = Math.hypot(v.x, v.y) < 0.4 ? 0 : this.held;
    if (Math.hypot(v.x, v.y) >= 0.4) {
      if (this.held <= 0) {
        this.byKeys = true; const x = this.cell % N, y = Math.floor(this.cell / N), sx = Math.abs(v.x) > Math.abs(v.y) ? Math.sign(v.x) : 0, sy = sx ? 0 : -Math.sign(v.y), lo = this.mode.kind === 'first' ? 1 : 0, hi = this.mode.kind === 'first' ? 3 : N - 1;
        this.cell = Math.max(lo, Math.min(hi, y + sy)) * N + Math.max(lo, Math.min(hi, x + sx)); this.held = this.held === 0 ? 0.3 : 0.12;
        if (ph === 'lay' && this.view.board[this.cell] === EMPTY && !may(this.view.board, this.cell, this.hand[this.sel])) this.tell(this.cell);
      } else { this.held -= dt; if (this.held <= 0) this.held = -0.001; }
    }
    const pick = (k: number): void => { if (ph === 'build') this.pickHouse((k + n) % n); else this.choose(k); };
    if (input.pressed('next')) pick(this.sel + 1); if (input.pressed('prev')) pick(this.sel - 1);
    for (let k = 0; k < 6; k++) if (input.pressed('pick' + (k + 1)) && k < n) pick(k);
    if (input.pressed('undo')) this.undo();
    if (input.pressed('shovel') && this.cutText && ph === 'lay') this.shovel();
    if (this.cutting && input.pressed('less')) this.cut(-1); if (this.cutting && input.pressed('more')) this.cut(1);
    if (input.pressed('toss') && this.stuck) this.toss(this.sel);
    if (input.pressed('rain') && this.go) { this.pour(); return; }
    if (input.pressed('ok')) {
      if (ph === 'build') { const h = this.houses[this.sel]; if (this.byKeys && this.mayBuild(h, this.cell) && this.homes[h] !== this.cell) this.settle(h, this.cell); else if (this.byKeys && this.houses.every((q) => this.homes[q] !== undefined)) this.finish(); }
      else if (this.stuck) this.toss(this.sel);
      else if (this.go && this.mode.kind !== 'free') this.pour();
      else if (this.mode.kind === 'free' && this.view.board[this.cell] >= 0) { this.view.take(this.cell); this.choose(this.sel, true); this.keep(); }
      else { this.byKeys = true; this.place(this.sel, this.cell); }
    }
    this.spot.visible = this.byKeys;
    if (this.byKeys) { const b = this.view.board[this.cell], h = b >= 0 ? b : ph === 'lay' && may(this.view.board, this.cell, this.hand[this.sel]) ? this.hand[this.sel] : 0; this.spot.x = cellX(this.cell); this.spot.y = cellY(this.cell, h); }
  }

  // ───────── Rain and counting ─────────
  private pour(): void {
    if (this.phase !== 'lay' && this.phase !== 'end') return;
    this.phase = 'rain'; this.t = 0; this.fast = 1; this.cutOff(); this.view.light(-1); this.spot.visible = false; this.rainKey(false); this.notes.clear();
    for (const c of this.cards) { c.a.kill(); c.n.kill(); } for (const a of this.soon) a.kill(); this.cards = []; this.soon = []; this.leftText.setText(''); for (const a of this.small) a.visible = false; if (this.cutText) this.cutText.visible = false;
    if (this.mode.kind === 'first') this.view.board = this.view.board.map((h) => (h === WALL ? EMPTY : h));
    this.result = tally(this.mode.kind === 'first' ? this.view.board.map((h) => (h === EMPTY ? WALL : h)) : this.view.board, this.order ?? undefined);
    this.view.rain.plan(this.view.board, this.result); this.view.pour();
    this.ctx.audio.music(null, { fade: 1 }); this.shower = this.ctx.audio.loop('rain', { volume: 0 }); this.stream = this.ctx.audio.loop('stream', { volume: 0 });
    this.keep();
  }
  private run(dt: number): void {
    this.t += dt;
    const r = this.result, END = this.view.rain.end;
    if (this.phase === 'rain' && r) {
      const t = this.t - 1.3; if (this.shower) this.shower.volume = Math.min(0.5, this.t * 0.4) * (t > END * 0.7 ? Math.max(0, 1 - (t - END * 0.7)) : 1);
      if (this.stream) this.stream.volume = Math.max(0, Math.min(0.42, t * 0.12)) * Math.min(1, r.river.length / 5);
      if (t > 0) this.view.water(t);
      if (t > END * 0.7 && this.t - dt - 1.3 <= END * 0.7) this.view.dryUp();
      if (t > END + 0.5) { this.shower?.stop(); this.shower = null; this.view.water(99); this.startCount(r); }
    }
    if (this.phase === 'count') {
      this.wait -= dt;
      if (this.wait <= 0) {
        const c = this.list.shift();
        if (!c) { this.phase = 'end'; this.counted(); return; }
        this.wait = c.wait; this.total += c.add;
        const a = write(this.ctx, cellX(c.cell), cellY(c.cell, Math.max(0, this.view.board[c.cell])) + 2, c.text, 27, c.color, LAYER.number, { outline: { color: '#1d3450', width: 5 } }), k = a.scaleX;
        a.scaleX = a.scaleY = k * 0.4; void a.tween({ scaleX: k, scaleY: k }, 0.14, 'out'); this.popped.push(a);
        this.ctx.audio.play(c.sound, { volume: 0.5 }); this.showTotal();
      }
    }
  }
  private startCount(r: Tally): void {
    this.phase = 'count'; this.t = 0; this.wait = 0.2; this.total = 0; this.list = [];
    r.river.forEach((i, k) => this.list.push({ cell: i, add: PER.river, text: String((k + 1) * PER.river), sound: 'river' + Math.min(11, k), wait: k === r.river.length - 1 ? 0.6 : 0.2, color: '#eafcff' }));
    r.lakes.forEach((l) => l.forEach((i, k) => this.list.push({ cell: i, add: this.order?.lake ?? PER.lake, text: '+' + (this.order?.lake ?? PER.lake), sound: k ? 'count' : 'lake', wait: k === l.length - 1 ? 0.5 : 0.2, color: '#bff3ff' })));
    r.springs.forEach((i, k) => this.list.push({ cell: i, add: PER.spring, text: '+' + PER.spring, sound: 'spring', wait: k === r.springs.length - 1 ? 0.5 : 0.24, color: '#fff6c4' }));
    if (r.both) this.list.push({ cell: r.river[0], add: r.both, text: '+' + r.both, sound: 'lake', wait: 0.6, color: '#ffd9e0' });
    this.view.board.forEach((h, i) => { if (h === EMPTY && this.mode.kind !== 'first' && this.mode.kind !== 'free') this.list.push({ cell: i, add: -PER.hole, text: '−' + PER.hole, sound: 'hole', wait: 0.13, color: '#ffb9a4' }); });
    if (this.mode.kind !== 'free') {
      for (const a of this.bubble) a.kill(); this.bubble = [];
      const big = write(this.ctx, 22, 440, '0', 42, C.ink, LAYER.hud, { font: 'title' });
      if (this.goal) { sk.panel({ x: 22, y: 404, width: 300, height: 14, style: 'bed', layer: LAYER.hud }); }
      this.score = { big, bar: null };
    }
  }
  private showTotal(): void {
    if (!this.score) return;
    this.score.big.setText(this.goal ? `${this.total} / ${this.goal}` : String(this.total));
    if (this.goal) { this.score.bar?.kill(); const w = Math.max(14, Math.min(1, Math.max(0, this.total) / this.goal) * 300); this.score.bar = sk.panel({ x: 22 - 150 + w / 2, y: 404, width: w, height: 14, style: 'bar', layer: LAYER.hud + 1 }); }
  }
  private counted(): void {
    const r = this.result!; this.base = this.total; this.fast = 1;
    this.view.grow(r); this.ctx.audio.music('eaves', { volume: 0.3, fade: 2 });
    if (this.mode.kind === 'first') { this.notes.say(say(T.won, this.lang), 5); this.ctx.audio.play('won', { volume: 0.6 }); this.ctx.time.after(3.2, () => this.ask.first()); return; }
    this.houses = this.mode.kind === 'order' ? HOUSES.filter((h) => this.s.own.includes(h)) : [...HOUSES];
    this.ctx.time.after(0.9, () => { for (const a of this.popped) if (a.alive) void a.tween({ alpha: 0 }, 0.4).then(() => a.kill()); this.popped = []; });
    if (!this.houses.length) { this.ctx.time.after(1.5, () => this.finish()); return; }
    this.ctx.time.after(1.2, () => this.startBuild());
  }

  // ───────── Houses ─────────
  private startBuild(): void {
    const { ctx } = this; this.phase = 'build'; this.sel = 0; this.byKeys = ctx.input.device !== 'touch' && this.byKeys;
    this.notes.say(say(this.s.seen.build ? T.build : T.tap, this.lang), 6); this.s.seen.build = true;
    this.cards = this.houses.map((h, k) => { need(ctx, [h]); return { a: ctx.world.spawn({ x: this.slotNow(k), y: -250, image: h, size: { width: 86, height: 97 }, layer: LAYER.hud }), n: write(ctx, this.slotNow(k), -322, say(GOOD[h][0], this.lang), 20, '#fff4dc', LAYER.hud + 1, { room: 92 }) }; });
    const p = sk.panel({ x: 0, y: -436, width: 260, height: 62, style: 'main', layer: LAYER.hud + 4 }), t = write(ctx, 0, -434, say(T.built, this.lang), 25, '#fffaf0', LAYER.hud + 5, { room: 236 });
    this.zones.push({ x: 0, y: -436, w: 260, h: 66, on: () => this.phase === 'build', fn: () => { ctx.audio.play('tap'); p.kill(); t.kill(); this.finish(); } });
    this.pickHouse(0);
  }
  private slotNow(k: number): number { return this.phase === 'build' ? (k - (this.houses.length - 1) / 2) * 102 : this.slotX(k); }
  private mayBuild(h: House, i: number): boolean { return i >= 0 && this.view.board[i] >= 0 && !HOUSES.some((q) => q !== h && this.homes[q] === i); }
  private pickHouse(k: number): void {
    this.sel = k; const h = this.houses[k];
    this.cards.forEach((c, i) => { c.a.y = -250 + (i === k ? 12 : 0); c.a.alpha = i === k ? 1 : this.homes[this.houses[i]] === undefined ? 0.75 : 0.35; });
    for (const a of this.numbers) a.kill(); this.numbers = [];
    const l = this.view.board.map((_, i) => (this.mayBuild(h, i) ? worth(this.view.board, this.result!.flow, h, i) : 0)), top = Math.max(...l);
    l.forEach((v, i) => { if (v > 0) this.numbers.push(write(this.ctx, cellX(i), cellY(i, this.view.board[i]) + (this.homes[h] === i ? 34 : 0), String(v), v === top ? 30 : 24, v === top ? '#ffe680' : '#ffffff', LAYER.number, { outline: { color: '#2b2036', width: 5 } })); });
  }
  private settle(h: House, i: number): void {
    this.homes[h] = i; this.view.house(h, i); this.ctx.audio.play('house', { volume: 0.7 }); this.fx.burst('dust', cellX(i), cellY(i, this.view.board[i]), { scale: 0.6 });
    this.total = this.base + this.houses.reduce((s, q) => s + (this.homes[q] === undefined ? 0 : worth(this.view.board, this.result!.flow, q, this.homes[q]!)), 0); this.showTotal();
    const next = this.houses.findIndex((q) => this.homes[q] === undefined); this.pickHouse(next < 0 ? this.sel : next);
  }
  private finish(): void {
    if (this.phase === 'end' && this.houses.length) return;
    this.phase = 'end'; this.spot.visible = false; for (const a of this.numbers) a.kill(); this.numbers = [];
    if (this.stream) this.stream.volume = 0.16;
    let slip: Result['slip'] = null;
    for (let q = this.log.length - 1; q >= 0 && !slip; q--) { const l = this.log[q]; this.view.board.forEach((h, i) => { if (h === EMPTY && !slip) { const f = l.hand.find((p) => may(l.board, i, p)); if (f !== undefined) slip = { cell: i, h: f }; } }); }
    this.ask.end({ total: this.total, tally: this.result!, homes: this.homes, stamps: this.mode.kind === 'free' ? [] : stamps(this.view.board, this.result!, this.homes), board: [...this.view.board], slip });
  }
  /** Shows a gap and the piece that once would have fitted. */
  showSlip(s: { cell: number; h: number }): void {
    need(this.ctx, [`tile-${s.h}-0`]); this.view.light(-1);
    const a = this.ctx.world.spawn({ x: cellX(s.cell), y: cellY(s.cell) + 24, image: `tile-${s.h}-0`, size: TILE, layer: LAYER.mark }); a.alpha = 0.8;
    this.ctx.world.spawn({ x: cellX(s.cell), y: cellY(s.cell, s.h), image: 'spot', size: { width: 88, height: 72 }, layer: LAYER.mark + 1 });
    this.notes.say(say(T.lookHow, this.lang, s.h), 60);
  }
}
void NAME;
