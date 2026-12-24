// One valley on the table: dragging things, clapping, watching the sound walk, comparing with what the guest hummed.
import type { Actor, Ctx } from '../../../engine/api/core';
import { nine, plate } from './art';
import { Desk, type Hot, type Sheet } from './desk';
import { BEAT, CELLS, CENTRE, COLS, FROM, LONGEST, PRICE, REQUESTS, ROWS, TRAY, clap, count, fault, ground, heard, kindOf, lay, nameOf, passes, print, reward, same, unprint, type Cells, type Ground, type Heard, type Land, type Note, type Piece, type Voice } from './rules';
import { hear } from './sounds';
import { load, store, type Kept } from './store';
import { FRIEND, GUESTS, PASSER, at, pick, words, type Words } from './words';

export type Mode = { kind: 'ask'; i: number } | { kind: 'free'; land: Land } | { kind: 'hour'; h: number; land: Land } | { kind: 'hum' } | { kind: 'name'; want: Note[]; name: string };
/** The part of the field that is shown. The first three guests need only a piece around the stone, so its squares are larger. */
interface View { c: number; r: number; cols: number; rows: number; side: number }
const WHOLE: View = { c: 0, r: 0, cols: COLS, rows: ROWS, side: 75 }, NEAR: View[] = [{ c: 1, r: 4, cols: 7, rows: 8, side: 96 }, { c: 1, r: 0, cols: 7, rows: 8, side: 96 }, { c: 1, r: 0, cols: 7, rows: 9, side: 96 }];
let view = WHOLE;
const viewOf = (m: Mode): View => (m.kind === 'ask' && NEAR[m.i]) || WHOLE;
export const groundOf = (m: Mode): string => { const v = viewOf(m); return v === WHOLE ? 'valley' : `valley-${v.cols}x${v.rows}`; };
export const cx = (cell: number): number => ((cell % COLS) - view.c - (view.cols - 1) / 2) * view.side;
export const cy = (cell: number): number => 28 + ((view.rows - 1) / 2 - Math.floor(cell / COLS) + view.r) * view.side;
const inView = (cell: number): boolean => { const c = (cell % COLS) - view.c, r = Math.floor(cell / COLS) - view.r; return c >= 0 && r >= 0 && c < view.cols && r < view.rows; };
export const PIC: Record<string, string> = { D: 'jar', B: 'bamboo', L: 'bell', R: 'back', '/': 'slant', '\\': 'slant', S: 'fork', w: 'puddle', F: 'frog', M: 'moss' };
const TRAY_Y = -486;
export const theme = (font = 'text') => ({ font, ink: '#4a3f37', plate, nine, hear });

/** Everything that walks and rings after a clap, on the screen. Also used by the clock page and the title. */
export class Sounding {
  private waves: Actor[] = []; private rings: { a: Actor; left: number }[] = []; private next = 0;
  private t = -1; private rung = 0; private step = 0; private run: Heard | null = null; private filter: number | null = null; private loud = 1;
  constructor(private ctx: Ctx, private on: { ring?: (cell: number, voice: Voice, n: number, filtered: boolean) => void; frog?: (cell: number) => void; end?: (filtered: boolean) => void } = {}, private map: (cell: number) => { x: number; y: number } = (c) => ({ x: cx(c), y: cy(c) }), private size = 1, layer = 30) {
    for (let i = 0; i < 26; i++) { const a = ctx.world.spawn({ x: 0, y: 0, image: 'wave', size: { width: 54 * size, height: 66 * size }, layer }); a.visible = false; this.waves.push(a); }
    for (let i = 0; i < 34; i++) { const a = ctx.world.spawn({ x: 0, y: 0, image: 'ripple', size: { width: 72 * size, height: 72 * size }, layer: layer - 24 }); a.visible = false; this.rings.push({ a, left: 0 }); }
  }
  get busy(): boolean { return !!this.run; }
  get beat(): number { return this.t; }
  start(run: Heard, filter: number | null = null, loud = 1): void {
    this.stop(); this.run = run; this.t = 0; this.rung = this.step = 0; this.filter = filter; this.loud = loud;
    this.ctx.audio.play('clap', { volume: 0.9 * loud });
    run.walks.sort((a, b) => a.t1 - b.t1);
  }
  stop(): void { this.run = null; for (const w of this.waves) w.visible = false; }
  update(dt: number): void {
    for (const r of this.rings) if (r.left > 0) { r.left -= dt; r.a.alpha = Math.max(0, r.left / 0.55) * 0.55; r.a.scaleX = r.a.scaleY = 1.25 - r.left * 0.9; if (r.left <= 0) r.a.visible = false; }
    const { run } = this;
    if (!run) return;
    this.t += dt / BEAT;
    const soon = this.t + 0.08, voices = new Map<string, number>();
    while (this.rung < run.rings.length && run.rings[this.rung].t <= soon) {
      const r = run.rings[this.rung++], key = r.t + r.voice, ours = this.filter === null || passes(r.way, this.filter);
      if (!ours) continue;
      // The same thing twice in one moment is one sound; more than four at once would only be noise.
      if (!voices.has(key) && voices.size < 4) this.ctx.audio.play(r.voice, { volume: 0.85 * this.loud });
      voices.set(key, 1);
      this.on.ring?.(r.cell, r.voice, this.rung - 1, this.filter !== null);
    }
    while (this.step < run.walks.length && run.walks[this.step].t1 <= this.t) { const w = run.walks[this.step++]; if (this.filter !== null && !passes(w.way, this.filter)) continue; const r = this.rings[this.next++ % this.rings.length], p = this.map(w.to); r.a.x = p.x; r.a.y = p.y; r.left = 0.2 + 0.35 * (w.loud / 9); r.a.visible = Math.abs(p.x) < 350 && p.y > -420; if (this.on.frog) this.on.frog(w.to); }
    let k = 0;
    for (const w of run.walks) {
      if (w.t0 > this.t || w.t1 <= this.t || k >= this.waves.length || (this.filter !== null && !passes(w.way, this.filter))) continue;
      const a = this.waves[k++], p = this.map(w.from), q = this.map(w.to), f = (this.t - w.t0) / (w.t1 - w.t0);
      a.x = p.x + (q.x - p.x) * f; a.y = p.y + (q.y - p.y) * f; a.angle = [90, 0, -90, 180][w.d]; a.alpha = 0.25 + 0.75 * (w.loud / 9); a.visible = Math.abs(a.x) < 350 && a.y > -425; a.scaleX = 0.85; a.scaleY = 0.7 + 0.4 * (w.loud / 9);
    }
    for (; k < this.waves.length; k++) this.waves[k].visible = false;
    if (this.t > run.end + 1.5) { const f = this.filter !== null; this.run = null; this.on.end?.(f); }
  }
}

interface Held { p: Piece; from: number; ghost: Actor }
interface Press { cell: number; slot: number; x: number; y: number; t: number; solo: boolean }

export class Play {
  private keep: Kept; private w: Words; private land: Ground; private terrain: Land; private cells: Cells; private saveAt: string;
  private want: Note[] | null = null; private guest = ''; private say: { ask: string; idle: string; done: string } | null = null;
  private desk: Desk; private base: Sheet; private sounding: Sounding;
  private things = new Map<number, Actor>(); private breath = new Map<number, number>();
  private slots: { pic: Actor; count: Actor; plate: Actor; price: Actor; bead: Actor }[] = [];
  private stones!: Actor; private bubble!: Actor; private bubbleText!: Actor; private who!: Actor;
  private dots: { a: Actor; n: Note }[] = []; private extra: Actor[] = []; private head!: Actor; private x0 = -188; private perBeat = 20;
  private got: Note[] = []; private lastRun: Heard | null = null;
  private held: Held | null = null; private press: Press | null = null; private aim: Actor; private cursor: Actor;
  private zone: 'grid' | 'tray' | 'buttons' = 'grid'; private at = CENTRE + COLS; private slot = 0; private shelf: Piece[] = []; private wide = 77; private keys = false;
  private phase: 'set' | 'quiet' | 'won' | 'walk' = 'set'; private still = 0; private hum: number | null = null; private hummed = 0; private claps = 0;
  private toast: Actor | null = null; private tips: string[] = []; private stride = 0; private pausing: Sheet | null = null;
  private buttons: Hot[] = [];

  constructor(private ctx: Ctx, private mode: Mode) {
    view = viewOf(mode); const keep = (this.keep = load(ctx)); this.w = words(ctx);
    this.terrain = mode.kind === 'free' || mode.kind === 'hour' ? mode.land : 'plain';
    this.land = ground(this.terrain);
    if (mode.kind === 'ask') { const q = REQUESTS[mode.i], g = GUESTS[q.id]; this.want = q.want; this.guest = q.id; this.say = { ask: at(ctx, g.ask), idle: at(ctx, g.idle), done: at(ctx, g.done) }; this.saveAt = q.id; }
    else if (mode.kind === 'hum') { this.want = keep.hum!.want; this.guest = 'passer'; this.say = { ask: at(ctx, PASSER.ask[keep.hum!.line % 3]), idle: at(ctx, PASSER.idle), done: at(ctx, PASSER.done) }; this.saveAt = 'hum'; }
    else if (mode.kind === 'name') { this.want = mode.want; this.guest = 'friend'; this.say = { ask: at(ctx, FRIEND.ask), idle: at(ctx, FRIEND.idle), done: at(ctx, FRIEND.done) }; this.saveAt = 'name'; if (keep.nameOf !== mode.name) { keep.nameOf = mode.name; delete keep.at.name; } }
    else this.saveAt = mode.kind === 'free' ? 'free-' + mode.land : 'hour-' + mode.h;
    this.cells = unprint(keep.at[this.saveAt] ?? '');
    this.land.fixed.forEach((f, i) => { if (f && f !== 'w') this.cells[i] = ''; }); for (const c of this.land.claps) this.cells[c.cell] = '';
    this.scenery();
    this.desk = new Desk(ctx, theme()); this.base = this.desk.sheet(40); this.base.own = true;
    this.sounding = new Sounding(ctx, { ring: (c, v, n, f) => this.rang(c, v, n, f), frog: (c) => { if (this.cells[c] === 'F') this.sing(c); }, end: (f) => this.ended(f) }, undefined, view.side / 75);
    this.aim = ctx.world.spawn({ x: 0, y: 0, image: 'aim', size: { width: view.side + 1, height: view.side + 1 }, layer: 9 }); this.aim.visible = false;
    this.cursor = ctx.world.spawn({ x: 0, y: 0, image: plate(ctx, 'focus', view.side + 11, view.side + 11), size: { width: view.side + 11, height: view.side + 11 }, layer: 36 }); this.cursor.visible = false;
    this.cells.forEach((_, i) => this.show(i));
    this.frame();
    this.lend();
    this.paintBag();
    ctx.platform.event('level_start', { mode: mode.kind, level: mode.kind === 'ask' ? mode.i + 1 : this.saveAt });
    if (this.want) this.hum = -0.9 / BEAT;
  }

  // What stands on the table before anything happens.
  private scenery(): void {
    const { ctx } = this, spawn = (image: string, x: number, y: number, w: number, h: number, layer: number): Actor => ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer });
    const k = view.side / 75; spawn(groundOf(this.mode), 0, 0, 720, 1280, 0);
    if (this.terrain === 'brook') spawn('brook', 0, cy(3 * COLS), 740, 84, 1);
    if (this.terrain === 'shore') spawn('surf', 0, 28, 720, 940, 1);
    this.land.fixed.forEach((f, i) => { if (!f || f === 'w') return; const a = spawn(f === '/' || f === '\\' ? 'oldslant' : PIC[f], cx(i), cy(i), 72 * k, 72 * k, 8); if (f === '\\') a.scaleX = -1; this.things.set(i, a); });
    for (const c of this.land.claps) { const halo = spawn('halo', cx(c.cell), cy(c.cell), 130 * k, 130 * k, 5); halo.alpha = 0.5; const a = spawn('stone', cx(c.cell), cy(c.cell), 84 * k, 84 * k, 8); this.things.set(c.cell, a); }
  }
  private frame(): void {
    const { base: s, w } = this;
    if (this.want) {
      this.who = this.ctx.world.spawn({ x: -296, y: 566, image: 'who-' + this.guest, size: { width: 142, height: 170 }, layer: 34 });
      this.bubble = s.plate('bubble', 24, 592, 500, 84); this.bubbleText = s.text(30, 592, '', 25, { width: 460 });
      this.speak(this.say!.ask);
      s.plate('strip', 52, 515, 556, 62);
      const last = this.want[this.want.length - 1].t; this.perBeat = Math.min(26, 500 / Math.max(16, last + 2)); this.x0 = -196;
      for (let b = 0; b * this.perBeat <= 506; b += 4) s.put(this.ctx.world.spawn({ x: this.x0 + b * this.perBeat, y: 515, shape: { kind: 'rect', width: 1.5, height: 40, color: '#54484030' }, layer: 41 }));
      for (const n of this.want) this.dots.push({ n, a: s.pic('ring' + n.v, this.x0 + n.t * this.perBeat, this.lane(n.v), 27, 27, 3) });
      this.head = s.put(this.ctx.world.spawn({ x: this.x0, y: 515, shape: { kind: 'rect', width: 3, height: 50, color: '#4f93b0', radius: 1.5 }, layer: 44 })); this.head.alpha = 0;
    } else {
      s.plate('strip', -40, 566, 590, 90);
      const m = this.mode; s.text(-316, 588, m.kind === 'hour' ? `${w.hour(m.h || 12)}  ${w.lands[this.terrain]}` : w.lands[this.terrain], 27, { at: 'left', font: 'title' });
      this.perBeat = 560 / LONGEST; this.x0 = -316; this.head = s.put(this.ctx.world.spawn({ x: this.x0, y: 548, shape: { kind: 'rect', width: 3, height: 40, color: '#4f93b0', radius: 1.5 }, layer: 44 })); this.head.alpha = 0;
    }
    s.pic('pebble', 274, 512 + (this.want ? -2 : 6), 30, 30, 5); this.stones = s.text(312, 0, '', 25, { at: 'left', font: 'number' }); this.stones.y = 512 + (this.want ? -2 : 6);
    if (this.want) { this.stones.y = 535; s.parts[s.parts.length - 2].x = 0; s.parts[s.parts.length - 2].visible = false; this.stones.visible = false; }
    // Only what one has or can buy stands on the shelf, as large as there is room for.
    this.shelf = TRAY.filter((p) => this.open(p)); this.wide = Math.min(124, Math.floor(698 / this.shelf.length)); const pic = Math.min(62, this.wide - 14);
    this.shelf.forEach((p, i) => { const x = this.slotX(i); this.slots.push({ plate: s.plate('slot', x, TRAY_Y, this.wide - 4, 94), pic: s.pic(PIC[p], x, TRAY_Y + 13, pic, pic, 2), count: s.text(x, TRAY_Y - 30, '', 26, { font: 'number' }), price: s.text(x + 12, TRAY_Y - 30, '', 25, { color: '#8a5a3a', font: 'number' }), bead: s.pic('pebble', x - 17, TRAY_Y - 30, 22, 22, 3) }); });
    const small = (x: number, icon: string, label: string, fn: () => void): Hot => { const parts = [s.plate('side', x, -582, 118, 100, 2), s.pic(icon, x, -562, 42, 42, 4), s.text(x, -606, label, 25)], t = parts[2]; if (t.width > 102) t.scaleX = t.scaleY = 102 / t.width; const h = s.hot(x, -582, 118, 100, parts, fn); this.buttons.push(h); return h; };
    if (this.want) small(-299, 'ear', w.again, () => this.humAgain()); else small(-299, 'gate', w.gate, () => this.leave());
    small(-178, 'sack', w.back, () => this.clearAll());
    this.buttons.push(s.button(0, -580, 224, 100, 'main', w.clap, () => this.clap(), { size: 38, color: '#fff8ea', icon: 'clap', font: 'title' }));
    if (this.want) small(178, 'sign', w.ask, () => this.askWay()); else small(178, 'tag', w.name, () => this.nameSheet());
    small(299, 'rest', w.pause, () => this.pause());
    s.first = 2;
  }
  private slotX(i: number): number { return (i - (this.shelf.length - 1) / 2) * this.wide; }
  private lane(v: Voice): number { return this.want ? { D: 501, B: 515, L: 529 }[v] : { D: 535, B: 548, L: 561 }[v]; }

  // Things in the valley.
  private show(i: number): void {
    if ((this.land.fixed[i] && this.land.fixed[i] !== 'w') || this.land.claps.some((c) => c.cell === i)) return;
    this.things.get(i)?.kill(); this.things.delete(i);
    const p = this.cells[i];
    if (!p) return;
    const a = this.ctx.world.spawn({ x: cx(i), y: cy(i) + (p === 'w' ? 0 : 3), image: PIC[p], size: { width: view.side * 0.93, height: view.side * 0.93 }, layer: p === 'w' ? 7 : 8 });
    if (p === '\\') a.scaleX = -1;
    this.things.set(i, a);
  }
  private free(p: Piece): number { const k = kindOf(p); return (this.keep.own[k] ?? 0) - this.cells.filter((c) => c && kindOf(c) === k).length - (this.held && kindOf(this.held.p) === k && this.held.from < 0 ? 1 : 0); }
  private open(p: Piece): boolean { return (FROM[p] ?? 1) <= Math.max(Object.keys(this.keep.done).length + 1, this.mode.kind === 'ask' ? this.mode.i + 1 : 0) || (this.keep.own[p] ?? 0) > 0; }
  private paintBag(): void {
    this.shelf.forEach((p, i) => { const s = this.slots[i], n = this.free(p); s.pic.alpha = n > 0 ? 1 : 0.5; s.count.visible = n > 0; s.count.setText('× ' + n); const sell = n <= 0; s.price.visible = s.bead.visible = sell; s.price.setText(String(PRICE[p])); });
    if (!this.want) this.stones.setText(String(this.keep.stones));
  }
  private save(): void { this.keep.at[this.saveAt] = print(this.cells); store(this.ctx, this.keep); }
  private changed(): void { this.save(); this.paintBag(); this.still = 0; this.dots.forEach((d) => d.a.setImage('ring' + d.n.v)); this.wipe(); }
  private wipe(): void { for (const e of this.extra) e.kill(); this.extra = []; }
  private room(i: number): boolean { return i >= 0 && i < CELLS && inView(i) && !(this.land.fixed[i] && this.land.fixed[i] !== 'w') && !this.land.claps.some((c) => c.cell === i); }

  private take(p: Piece, from: number): void {
    if (from >= 0) { this.cells[from] = ''; this.show(from); }
    hear(this.ctx, 'pick');
    this.held = { p, from, ghost: this.ctx.world.spawn({ x: 0, y: 0, image: PIC[p], size: { width: view.side * 1.12, height: view.side * 1.12 }, layer: 60 }) };
    if (p === '\\') this.held.ghost.scaleX = -1;
    this.paintBag();
  }
  private drop(cell: number): void {
    const h = this.held!;
    this.held = null; h.ghost.kill(); this.aim.visible = false;
    if (this.room(cell) && (!this.cells[cell] || h.from >= 0)) {
      const other = this.cells[cell];
      this.cells[cell] = h.p; this.show(cell); hear(this.ctx, 'drop');
      if (other && h.from >= 0) { this.cells[h.from] = other; this.show(h.from); }
      const a = this.things.get(cell)!, s = Math.sign(a.scaleX); a.scaleX = 1.2 * s; a.scaleY = 0.85; void a.tween({ scaleX: s, scaleY: 1 }, 0.18, 'back');
      this.tip('far');
    } else if (this.room(cell) && this.cells[cell]) { hear(this.ctx, 'back'); } else { hear(this.ctx, 'back'); if (h.from >= 0) this.tip('hold'); }
    this.changed();
  }
  private turn(cell: number): void {
    const p = this.cells[cell];
    if (p !== '/' && p !== '\\') return;
    this.cells[cell] = p === '/' ? '\\' : '/'; this.show(cell); hear(this.ctx, 'turn'); this.changed();
  }
  private bring(cell: number): void { if (!this.cells[cell]) return; this.cells[cell] = ''; this.show(cell); hear(this.ctx, 'back'); this.changed(); }
  private clearAll(): void { if (!count(this.cells)) return; this.cells = lay(''); for (let i = 0; i < CELLS; i++) this.show(i); hear(this.ctx, 'back'); this.changed(); }
  
  // Clapping and listening.
  private clap(solo: number | null = null): void {
    if (this.phase === 'won' || this.phase === 'walk') return;
    this.hum = null; this.hummed = 0; this.still = 0; this.claps++;
    this.wipe(); this.dots.forEach((d) => d.a.setImage('ring' + d.n.v));
    const run = clap(this.cells, this.land); this.lastRun = run; this.got = heard(run.rings);
    this.sounding.start(run, solo);
    for (const c of this.land.claps) { const a = this.things.get(c.cell)!; a.scaleX = a.scaleY = 0.88; void a.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'back'); }
    if (solo === null && this.want && same(this.got, this.want)) this.phase = 'quiet';
  }
  private rang(cell: number, v: Voice, n: number, solo: boolean): void {
    this.breath.set(cell, 0.22);
    const run = this.lastRun!, t = run.rings[n].t - run.rings[0].t;
    if (this.phase === 'won') { this.dots.filter((d) => d.n.t === t && d.n.v === v).forEach((d) => this.pop(d.a)); return; }
    const hit = this.dots.find((d) => d.n.t === t && d.n.v === v);
    if (hit) { hit.a.setImage('dot' + v); this.pop(hit.a); return; }
    if (solo && this.want) return;
    const x = this.x0 + t * this.perBeat;
    if (x > (this.want ? 322 : 252) || this.extra.length > 40) return;
    const a = this.base.pic((this.want ? 'ring' : 'dot') + v, x, this.lane(v), this.want ? 17 : 20, this.want ? 17 : 20, 4); this.extra.push(a); this.pop(a);
  }
  private pop(a: Actor): void { a.scaleX = a.scaleY = 1.45; void a.tween({ scaleX: 1, scaleY: 1 }, 0.22, 'out'); }
  private sing(cell: number): void { const a = this.things.get(cell); if (!a) return; a.setImage('frogsings'); this.breath.set(cell, 0.3); this.ctx.time.after(4.4 * BEAT, () => { if (a.alive) a.setImage('frog'); }); }
  private ended(solo: boolean): void {
    if (this.phase === 'quiet') { this.right(); return; }
    if (this.phase === 'won') { this.walkOff(); return; }
    if (solo || !this.want) return;
    if (this.claps === 1) this.tip('far'); else if (this.claps === 4) this.tip('hold');
  }
  private humAgain(): void { if (this.phase !== 'set') return; this.sounding.stop(); this.hum = 0; this.hummed = 0; this.still = 0; this.speak(this.say!.ask); this.dots.forEach((d) => d.a.setImage('ring' + d.n.v)); this.wipe(); }

  // What the guest says.
  private speak(t: string): void { if (!this.bubbleText) return; this.bubbleText.setText(t); this.bubbleText.scaleX = this.bubbleText.scaleY = 1; const h = this.bubbleText.height; if (h > 70) this.bubbleText.scaleX = this.bubbleText.scaleY = 70 / h; }
  /** Each piece of advice comes once in a lifetime. */
  private tip(k: keyof Words['tip']): void { if (!this.want || this.keep.tips.includes(k)) return; if (k === 'hold' && !this.keep.tips.includes('far')) return; this.keep.tips.push(k); store(this.ctx, this.keep); this.tips.push(pick(this.ctx, this.w.tip[k])); }
  private note(t: string): void {
    this.toast?.kill();
    const a = (this.toast = this.ctx.world.spawn({ x: 0, y: -404, text: { text: t, size: 25, font: 'text', color: '#fff7e6', outline: { color: '#4a3f37', width: 5 }, width: 640 }, layer: 70 }));
    this.ctx.time.after(2.2, () => { if (a.alive) void a.tween({ alpha: 0 }, 0.5).then(() => a.kill()); });
  }
  private askWay(): void {
    if (this.phase !== 'set') return;
    const f = fault(heard(clap(this.cells, this.land).rings), this.want!);
    if (!f) { this.speak(this.w.right); return; }
    if (this.keep.stones < 10) { this.note(this.w.poor); return; }
    const s = this.desk.over(); s.back = () => s.close();
    s.plate('paper', 0, 0, 560, 300); s.text(0, 74, this.w.askCost, 26, { width: 460 }); s.pic('pebble', -30, 4, 32, 32, 4); s.text(20, 4, String(this.keep.stones), 26, { font: 'number' });
    s.button(-128, -78, 220, 74, 'side', this.w.close === '好' ? '算了' : this.w.close === 'よし' ? 'やめる' : 'Not now', () => s.close());
    s.button(128, -78, 220, 74, 'main', '- 10', () => { s.close(); this.keep.stones -= 10; store(this.ctx, this.keep); hear(this.ctx, 'coin'); this.speak(this.w.fault(f)); this.still = 0; if ('n' in f && f.kind !== 'extra') { const d = this.dots[f.n - 1]; if (d) this.pop(d.a); } }, { icon: 'pebble', color: '#fff8ea', size: 30 });
  }
  /** Nobody is ever stuck for want of pebbles: the guest pays the difference for what one known way needs. */
  private lend(): void {
    if (this.mode.kind !== 'ask') return;
    const need: Record<string, number> = {}; for (const p of REQUESTS[this.mode.i].kit) need[p] = (need[p] ?? 0) + 1;
    let cost = 0; for (const p in need) cost += Math.max(0, need[p] - (this.keep.own[p] ?? 0)) * PRICE[p];
    const more = cost - this.keep.stones;
    if (more > 0 && !this.keep.done[this.saveAt]) { this.keep.stones += more; store(this.ctx, this.keep); this.note(this.w.lent(more)); }
    if (this.mode.i === 0) this.tips.push(pick(this.ctx, this.w.tip.drag)); if (this.mode.i === 2) this.tip('back'); if (this.mode.i === 5) this.tip('turn');
  }
  /** What a thing does and what it costs. */
  private card(i: number): void {
    const p = this.shelf[i], s = this.desk.over(), info = this.w.pieces[p], on = this.open(p);
    s.back = () => s.close();
    s.plate('paper', 0, -40, 560, 430); s.pic(PIC[p], 0, 92, 110, 110, 3); s.text(0, 16, info.name, 32, { font: 'title' }); s.text(0, -40, info.what, 25, { width: 460 });
    s.pic('pebble', -150, -106, 28, 28, 4); s.text(-130, -106, String(this.keep.stones), 25, { at: 'left', font: 'number' }); s.text(150, -106, this.w.have(this.keep.own[p] ?? 0), 25);
    s.button(-140, -178, 200, 76, 'side', this.w.close, () => s.close());
    const b = s.button(120, -178, 270, 76, 'main', on ? `${this.w.buy}  ${PRICE[p]}` : this.w.notYet(FROM[p] - 1), () => { this.keep.stones -= PRICE[p]; this.keep.own[p] = (this.keep.own[p] ?? 0) + 1; store(this.ctx, this.keep); hear(this.ctx, 'coin'); s.close(); this.paintBag(); }, { icon: on ? 'pebble' : undefined, color: '#fff8ea', size: 26 });
    s.able(b, on && this.keep.stones >= PRICE[p]); s.first = on && this.keep.stones >= PRICE[p] ? 1 : 0;
  }

  // When it is right.
  private right(): void { this.phase = 'won'; this.sounding.stop(); this.ctx.time.after(0.75, () => { this.speak(this.say!.done); this.sounding.start(this.lastRun!, null, 1.15); }); }
  private walkOff(): void {
    this.phase = 'walk'; this.stride = 0;
    const a = this.who; void a.tween({ x: 460 }, 2.6, 'linear').then(() => this.result());
    this.ctx.time.every(0.3, () => { if (this.phase !== 'walk' || a.x > 440) return; this.stride++; const f = this.ctx.world.spawn({ x: a.x - 4, y: 492 + (this.stride % 2 ? 5 : -4), image: 'foot', size: { width: 13, height: 16 }, layer: 33 }); f.angle = -90; this.ctx.time.after(6, () => void f.tween({ alpha: 0 }, 2)); });
  }
  private result(): void {
    const { keep, w, mode } = this, used = count(this.cells), way = print(this.cells), run = this.lastRun!, one = new Set(run.rings.map((r) => r.way.start)).size === 1;
    const lines: string[] = []; let got = 0, best = false, all = false;
    if (mode.kind === 'ask') {
      const q = REQUESTS[mode.i], old = keep.done[q.id], d = old ?? { least: 999, ways: [], one: false };
      if (!old) { got = reward(mode.i + 1); all = Object.keys(keep.done).length + 1 === REQUESTS.length; }
      const fresh = !d.ways.includes(way);
      if (fresh && old && d.ways.length < 6) got += 3;
      if (fresh && d.ways.length < 30) d.ways.push(way);
      best = used < Math.min(d.least, q.least) || (!!old && used < d.least);
      d.least = Math.min(d.least, used); d.one ||= one; keep.done[q.id] = d;
      lines.push(w.used(used, Math.min(q.least, d.least)), w.ways(d.ways.length));
      if (used < q.least) lines.push(w.best);
    } else if (mode.kind === 'hum' && !keep.hum!.done) { keep.hum!.done = true; got = 6; }
    if (one) lines.push(w.oneWay);
    keep.stones += got; store(this.ctx, keep);
    this.ctx.platform.event('level_complete', { mode: mode.kind, level: mode.kind === 'ask' ? mode.i + 1 : 0, used, claps: this.claps, best });
    const s = this.desk.over(), h = 330 + lines.length * 40; s.back = undefined;
    s.plate('paper', 0, 40, 580, h); let y = 40 + h / 2 - 84;
    s.pic('who-' + this.guest, 0, 40 + h / 2 + 44, 150, 180, 3); s.text(0, y, this.say!.done, 27, { width: 490 }); y -= 66;
    if (got) { s.pic('pebble', -70, y, 36, 36, 4); s.text(16, y, w.reward(got), 27, { color: '#a5502f' }); hear(this.ctx, 'coin'); y -= 48; }
    for (const l of lines) { s.text(0, y, l, 25, { width: 500, color: '#6a5c50' }); y -= 38; }
    const by = 40 - h / 2 + 62;
    s.button(-140, by, 240, 78, 'side', w.stay, () => { s.close(); this.stayOn(); }, { size: 25 });
    s.button(140, by, 260, 78, 'main', w.next, () => this.ctx.goto(all ? 'end' : 'gate'), { size: 26, color: '#fff8ea' }); s.first = 1;
  }
  private stayOn(): void { this.phase = 'set'; this.who.x = -420; void this.who.tween({ x: -296 }, 0.8, 'out'); }

  private pause(): void {
    if (this.pausing || this.phase === 'walk') return;
    this.sounding.stop(); this.hum = null; if (this.phase !== 'set') this.phase = 'set';
    const { w, ctx } = this, s = (this.pausing = this.desk.over()), shut = (): void => { s.close(); this.pausing = null; ctx.platform.mayLeave(false); };
    ctx.platform.mayLeave(true); s.back = shut;
    s.plate('paper', 0, 0, 480, 520); s.text(0, 196, w.pause, 36, { font: 'title' });
    s.button(0, 104, 340, 80, 'main', w.resume, shut, { color: '#fff8ea', size: 30 });
    const wind = s.button(0, 12, 340, 74, 'side', '', () => { this.keep.wind = !this.keep.wind; store(ctx, this.keep); t.setText(`${w.music}  ${this.keep.wind ? w.on : w.off}`); }), t = s.text(0, 14, `${w.music}  ${this.keep.wind ? w.on : w.off}`, 27); wind.parts.push(t);
    s.button(0, -76, 340, 74, 'side', w.help, () => helpSheet(this.desk, w), { size: 27 });
    s.button(0, -164, 340, 74, 'side', w.leave, () => this.leave(), { size: 27 });
  }
  private leave(): void { this.save(); this.ctx.goto(this.mode.kind === 'hour' ? 'clock' : 'gate'); }
  private nameSheet(): void { const run = clap(this.cells, this.land), n = nameOf(heard(run.rings)); nameSheet(this.desk, this.w, n); }

  // Every frame.
  update(dt: number): void {
    const { ctx } = this;
    this.sounding.update(dt);
    if (this.sounding.busy && this.lastRun?.rings.length) { const b = this.sounding.beat - this.lastRun.rings[0].t, x = this.x0 + b * this.perBeat; this.head.alpha = b >= 0 && x < (this.want ? 322 : 252) ? 0.8 : 0; this.head.x = x; } else if (this.hum === null) this.head.alpha = 0;
    for (const [c, left] of this.breath) { const a = this.things.get(c), l = left - dt; if (!a?.alive || l <= 0) { this.breath.delete(c); if (a?.alive) { a.scaleY = 1; a.scaleX = Math.sign(a.scaleX) || 1; } continue; } this.breath.set(c, l); const k = 1 + 0.17 * Math.sin((l / 0.22) * Math.PI); a.scaleY = k; a.scaleX = (Math.sign(a.scaleX) || 1) * k; }
    this.humming(dt);
    if (this.phase === 'walk') { this.who.angle = Math.sin(ctx.time.now * 10) * 2.5; }
    else if (this.who) this.who.angle = 0;
    if (this.desk.stack.length > 1) { if (ctx.input.pressed('pause') && this.pausing && this.desk.top === this.pausing) this.pausing.back!(); else this.desk.update(dt); this.cursor.visible = false; return; }
    if (ctx.input.pressed('pause')) { this.pause(); return; }
    if (this.phase !== 'set' && this.phase !== 'quiet') return;
    // Forty quiet seconds: the guest hums once more and says something useful.
    this.still += dt;
    if (this.want && this.still > 40 && this.phase === 'set' && !this.sounding.busy) { this.humAgain(); this.speak(this.say!.idle); this.still = -30; }
    if (this.tips.length && this.hum === null && !this.sounding.busy && this.still > 0.6 && this.phase === 'set') { this.speak(this.tips.shift()!); this.still = 0; }
    this.pointer(dt); this.byKeys(dt);
  }
  /** The guest sings the wanted rhythm: the dots light up as they sound. */
  private humming(dt: number): void {
    if (this.hum === null || !this.want || this.desk.stack.length > 1) return;
    // Below zero is a breath before it begins.
    if (this.hum < 0) { this.hum = Math.min(0, this.hum + dt / BEAT); return; }
    const b = this.hum;
    while (this.hummed < this.want.length && this.want[this.hummed].t <= b + 0.08) { const n = this.want[this.hummed]; this.ctx.audio.play(n.v, { volume: 0.5 }); this.pop(this.dots[this.hummed].a); this.hummed++; this.who.scaleY = 1.05; void this.who.tween({ scaleY: 1 }, 0.16); }
    this.head.alpha = 0.5; this.head.x = this.x0 + b * this.perBeat;
    this.hum += dt / BEAT;
    if (this.hum > this.want[this.want.length - 1].t + 3) { this.hum = null; this.hummed = 0; this.head.alpha = 0; }
  }
  private cellAt(x: number, y: number): number { const c = view.c + Math.round(x / view.side + (view.cols - 1) / 2), r = view.r + Math.round((28 - y) / view.side + (view.rows - 1) / 2), cell = r * COLS + c; return c < 0 || c >= COLS || r < 0 || !inView(cell) || Math.abs(x) > 345 || y < -428 ? -1 : cell; }
  private pointer(dt: number): void {
    const { ctx } = this, p = ctx.input.pointer, touch = ctx.input.device === 'touch';
    if (this.desk.update(dt, false)) return;
    if (ctx.input.pressed('take')) { const c = this.cellAt(p.x, p.y); if (c >= 0 && !this.held) this.bring(c); }
    if (p.pressed) {
      this.keys = false; this.cursor.visible = false;
      const cell = this.cellAt(p.x, p.y), slot = Math.abs(p.y - TRAY_Y) < 48 ? Math.round(p.x / this.wide + (this.shelf.length - 1) / 2) : -1;
      if (this.held && this.held.from !== -2) { this.drop(-1); return; }
      if (cell >= 0 || (slot >= 0 && slot < this.shelf.length)) this.press = { cell, slot: cell >= 0 ? -1 : slot, x: p.x, y: p.y, t: 0, solo: false };
      return;
    }
    const s = this.press;
    if (!s) return;
    s.t += dt;
    if (p.down) {
      if (!this.held && !s.solo && Math.hypot(p.x - s.x, p.y - s.y) > 13) {
        if (s.cell >= 0 && this.cells[s.cell]) this.take(this.cells[s.cell] as Piece, s.cell);
        else if (s.slot >= 0 && this.free(this.shelf[s.slot]) > 0) this.take(this.shelf[s.slot], -1);
        else if (s.slot >= 0) { this.press = null; this.card(s.slot); return; } else { this.press = null; return; }
      }
      if (this.held) {
        const g = this.held.ghost, lift = touch ? 58 : 0; g.x = p.x; g.y = p.y + lift;
        const c = this.cellAt(p.x, p.y + lift), ok = this.room(c) && (!this.cells[c] || this.held.from >= 0);
        this.aim.visible = ok; if (ok) { this.aim.x = cx(c); this.aim.y = cy(c); }
      } else if (s.cell >= 0 && s.t > 0.4 && !s.solo && this.phase === 'set') { s.solo = true; this.aim.visible = true; this.aim.x = cx(s.cell); this.aim.y = cy(s.cell); this.clap(s.cell); }
      return;
    }
    this.press = null; this.aim.visible = s.solo && this.sounding.busy; if (s.solo) { this.ctx.time.after(0.8, () => { if (!this.held) this.aim.visible = false; }); return; }
    if (this.held) { this.drop(this.cellAt(this.held.ghost.x, this.held.ghost.y)); return; }
    if (s.slot >= 0) { this.card(s.slot); hear(ctx, 'tap'); return; }
    if (this.land.claps.some((c) => c.cell === s.cell)) this.clap();
    else if (this.cells[s.cell] === '/' || this.cells[s.cell] === '\\') this.turn(s.cell);
    else if (this.cells[s.cell]) { this.breath.set(s.cell, 0.22); if (this.cells[s.cell] === 'R' && this.keep.tips.includes('back') && !this.keep.tips.includes('backed')) { this.keep.tips.push('backed'); this.speak(this.w.pieces.R.what); } else if ('DBL'.includes(this.cells[s.cell] as string)) ctx.audio.play(this.cells[s.cell] as string, { volume: 0.4 }); }
  }
  private byKeys(dt: number): void {
    const { ctx, desk } = this, { input } = ctx, d = desk.step(dt), ok = input.pressed('ok');
    if (input.pressed('clap')) { Desk.keyed = true; this.clap(); return; }
    if (input.pressed('hum') && this.want) this.humAgain();
    if (!d && !ok && !input.pressed('back') && !input.pressed('turn')) { this.placeCursor(); return; }
    Desk.keyed = true;
    if (!this.keys) { this.keys = true; if (d) { this.placeCursor(); return; } }
    if (d) {
      hear(ctx, 'move');
      if (this.zone === 'grid') { const c = (this.at % COLS) + d.x, r = Math.floor(this.at / COLS) - d.y; if (r >= view.r + view.rows) { if (!this.held) { this.zone = 'tray'; this.slot = this.nearSlot(cx(this.at)); } } else if (c >= 0 && c < COLS && r >= 0 && inView(r * COLS + c)) this.at = r * COLS + c; }
      else if (this.zone === 'tray') { if (d.y > 0) { this.zone = 'grid'; this.at = this.cellAt(Math.max(-330, Math.min(330, this.slotX(this.slot))), 28 - ((view.rows - 1) / 2) * view.side); } else if (d.y < 0) { this.zone = 'buttons'; desk.spot = 0; desk.stand(this.buttons[Math.max(0, Math.min(4, Math.round(this.slotX(this.slot) / 148 + 2)))]); } else this.slot = Math.max(0, Math.min(this.shelf.length - 1, this.slot + d.x)); }
      else if (d.y > 0) { this.zone = 'tray'; const x = this.base.hots[desk.spot]?.x ?? 0; this.slot = this.nearSlot(x); desk.spot = -1; desk.moved(); } else if (d.x) desk.walk(d);
      this.placeCursor(); return;
    }
    if (ok) {
      if (this.zone === 'buttons') { const h = this.base.hots[desk.spot]; if (h) { hear(ctx, 'tap'); h.fn(); } }
      else if (this.zone === 'tray') { const p = this.shelf[this.slot]; if (this.free(p) > 0) { this.take(p, -1); this.zone = 'grid'; } else this.card(this.slot); }
      else if (this.held) { if (this.room(this.at) && (!this.cells[this.at] || this.held.from >= 0)) this.drop(this.at); else hear(ctx, 'no'); }
      else if (this.land.claps.some((c) => c.cell === this.at)) this.clap();
      else if (this.cells[this.at]) this.take(this.cells[this.at] as Piece, this.at);
      else { this.zone = 'tray'; this.slot = this.nearSlot(cx(this.at)); }
    }
    if (input.pressed('turn')) { if (this.held && kindOf(this.held.p) === '/') { this.held.p = this.held.p === '/' ? '\\' : '/'; this.held.ghost.scaleX *= -1; hear(ctx, 'turn'); } else if (this.zone === 'grid') this.turn(this.at); }
    if (input.pressed('back')) { if (this.held) this.drop(-1); else if (this.zone === 'grid') this.bring(this.at); }
    this.placeCursor();
  }
  private nearSlot(x: number): number { return Math.max(0, Math.min(this.shelf.length - 1, Math.round(x / this.wide + (this.shelf.length - 1) / 2))); }
  private placeCursor(): void {
    const on = this.keys && this.zone !== 'buttons' && this.desk.stack.length === 1; this.cursor.visible = on;
    if (!on) return;
    this.cursor.x = this.zone === 'grid' ? cx(this.at) : this.slotX(this.slot); this.cursor.y = this.zone === 'grid' ? cy(this.at) : TRAY_Y; this.cursor.layer = this.zone === 'grid' ? 36 : 48;
    if (this.held && this.zone === 'grid') { this.held.ghost.x = cx(this.at); this.held.ghost.y = cy(this.at) + 16; }
  }
}

export function helpSheet(desk: Desk, w: Words): void {
  const s = desk.over(), lines = w.helpLines, sizes = lines.map((l) => { const t = s.text(-252, 0, l, 23, { width: 504, at: 'left', align: 'left' }); return t; });
  const total = sizes.reduce((a, t) => a + t.height + 20, 0), h = total + 230; let y = h / 2 - 118;
  s.plate('paper', 0, 0, 620, Math.round(h)); s.text(0, h / 2 - 62, w.help, 34, { font: 'title' });
  for (const t of sizes) { t.y = y - t.height / 2; y -= t.height + 20; }
  s.back = () => s.close(); s.button(0, -h / 2 + 62, 240, 74, 'main', w.close, () => s.close(), { color: '#fff8ea', size: 28 });
}
export function nameSheet(desk: Desk, w: Words, name: string | null): void {
  const s = desk.over(); s.back = () => s.close();
  s.plate('paper', 0, 20, 620, 380); s.text(0, 152, w.nameHead, 32, { font: 'title' });
  if (name) { s.plate('strip', 0, 74, 548, 74); s.text(0, 74, name, 34, { font: 'number', color: '#a5502f' }); s.text(0, -22, w.nameText, 23, { width: 520 }); } else s.text(0, 30, w.nameNone, 25, { width: 500 });
  s.button(0, -112, 240, 74, 'main', w.close, () => s.close(), { color: '#fff8ea', size: 28 });
}
