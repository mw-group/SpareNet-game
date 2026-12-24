// One map: choose a mark, put it down, look at the dotted line, let everybody go.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CELL, CREAM, forget, GOLD, H, HUE, INK, PALE, W as WIDE } from './art';
import { clamp, easeBoth, easeOut, Stage } from './kit';
import { LEVELS } from './levels';
import { closed, encode, kindsOf, solve, spent, step, TURN, walk, type Level, type Walk } from './rules';
import { hear, stride } from './sounds';
import { PEOPLE, PLACES, say, TALK, W } from './words';

export const L = { back: 0, sheet: 4, wash: 6, mark: 10, dash: 14, home: 16, glow: 12, who: 20, tag: 26, panel: 40, panelText: 44, veil: 60, over: 64, overText: 68 };
const MID = 66;
export const cellAt = (c: number): { x: number; y: number } => ({ x: (c % 5 - 2) * CELL, y: MID + (2 - Math.floor(c / 5)) * CELL });
export const cellUnder = (x: number, y: number): number => { const i = Math.round(x / CELL) + 2, j = 2 - Math.round((y - MID) / CELL); return i < 0 || i > 4 || j < 0 || j > 4 ? -1 : j * 5 + i; };

export interface Order { id: string; map: number; level: Level; name: string; back: string }
export const orderOf = (ctx: Ctx, i: number): Order => ({ id: 'm' + i, map: i, level: LEVELS[i], name: `${say(PLACES[Math.floor(i / 3)], langOf(ctx))}  ${i + 1}`, back: 'country' });
/** A tool can also be dragged: `pick` says what lies under the finger, `drop` where it was let go. Returns the thing to call in every frame. */
export function carrying(ctx: Ctx, s: Stage, pick: (x: number, y: number) => [string, number] | null, drop: (x: number, y: number) => void): () => void {
  let what: [string, number] | null = null, ghost: Actor | null = null, x0 = 0, y0 = 0;
  return () => {
    const p = ctx.input.pointer;
    if (s.depth > 0) { ghost?.kill(); ghost = null; what = null; return; }
    if (p.pressed && s.calm <= 0) { what = pick(p.x, p.y); x0 = p.x; y0 = p.y; }
    if (!what) return;
    if (p.down && !ghost && Math.hypot(p.x - x0, p.y - y0) > 26) ghost = s.pic(what[0], p.x, p.y + 30, L.tag + 6, what[1]);
    if (ghost && p.down) { ghost.x = p.x; ghost.y = p.y + 30; }
    if (!p.down) { const held = ghost; ghost = null; what = null; if (held) { const x = held.x, y = held.y - 30; held.kill(); drop(x, y); } }
  };
}
export const langOf = (ctx: Ctx): number => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' ? 1 : l === 'zh' ? 2 : 0; };
export const best = (ctx: Ctx): Record<string, number> => ctx.save.get<Record<string, number>>('best', {});

interface Kept { marks: number[]; other: number[] | null; fails: number; tips: number; map?: string }
const ALL = 9, FAR = 15, DRAFT = 24;

class Play {
  readonly s: Stage;
  private level: Level;
  private marks: number[];
  private other: number[] | null = null;
  private past: number[][] = [];
  private fails = 0;
  private tips = 0;
  private brush = 1;
  private chosen = 0;
  private everybody = false;
  private phase: 'plan' | 'walk' | 'end' = 'plan';
  private pace = 1;
  private no: boolean[];
  private marksOn: (Actor | null)[] = new Array<Actor | null>(25).fill(null);
  private people: Actor[] = [];
  private looks: Actor[] = [];
  private glove: Actor;
  private line: Actor[] = [];
  private speech: Actor[] = [];
  private cards: Actor[] = [];
  private cups: Actor[] = [];
  private drops: Actor[] = [];
  private tools: { mark: number; plates: [Actor, Actor] }[] = [];
  private colour: Actor[] = [];
  private tipRing: Actor | null = null;
  private goLabel: Actor;
  private finger: Actor | null = null;
  private idle = 0;
  private shown = 0;
  private carry: () => void;

  constructor(readonly ctx: Ctx, readonly order: Order) {
    const s = this.s = new Stage(ctx), l = this.level = order.level, n = l.walkers.length;
    s.menu = false;
    this.no = closed(l);
    const found = ctx.save.get<Kept | null>('at-' + order.id, null), kept = found?.map === encode(l) ? found : null; // A sheet begun on an older form of this map is not used.
    this.marks = kept?.marks ?? l.marks.slice(); this.other = kept?.other ?? null; this.fails = kept?.fails ?? 0; this.tips = kept?.tips ?? 0;
    s.pic('ground', 0, 0, L.back);
    s.pic('sheet', 0, MID, L.sheet);
    for (const c of l.stains) { const p = cellAt(c); s.pic('stain', p.x, p.y, L.sheet + 1); }
    // Two people may live in one place.
    l.walkers.forEach((w, i) => { const p = cellAt(w.to), same = l.walkers.filter((o) => o.to === w.to), k = same.indexOf(w); s.pic('home' + w.who, p.x + (same.length > 1 ? (k - 0.5) * 48 : 0), p.y + 2, L.home + i * 0.1, same.length > 1 ? 0.72 : 1.08); });
    // Top: menu, name, ink.
    s.button(-312, 592, 76, 72, '', L.panel, 'pause', () => this.pause(), { icon: 'menu', back: true });
    const pot = l.ink + 2;
    s.print(-255 + 170, 593, order.name, 38, CREAM, L.panelText, 330);
    for (let i = 0; i < pot; i++) this.drops.push(s.pic('drop', 336 - (pot - 1 - i) * 38, 592, L.panelText, 1));
    // Everybody has a card that says how he reads.
    const w = Math.min(344, (704 - (n - 1) * 8) / n);
    l.walkers.forEach((p, i) => {
      const x = (i - (n - 1) / 2) * (w + 8), y = 482, plain = s.plate('card', x, y, w, 118, L.panel), on = s.plate('on', x, y, w, 118, L.panel), k = n > 3 ? 0.64 : 0.78, fx = x - w / 2 + (n > 3 ? 40 : n > 2 ? 48 : 62);
      s.box(x, y - 53, w - 20, 6, HUE[p.who], L.panelText, 3);
      s.pic('who' + p.who, fx, y + 4, L.panelText, k);
      const cup = s.pic('tea', fx + 22, y - 28, L.panelText + 1, 0.8); cup.visible = false; this.cups.push(cup);
      const rules = [1, 2, 3, 4].filter((m) => TURN[p.who][m] && (order.map !== 0 || m === 1)), rx = n > 3 ? x + 38 : n > 2 ? x + 52 : x + 58;
      rules.forEach((m, j) => { const yy = y + (rules.length > 1 ? (0.5 - j) * 54 : 0) + 4; s.pic('m' + m, rx - 24, yy, L.panelText, 0.44); s.pic(['', 'right', 'about', 'left'][TURN[p.who][m]], rx + 26, yy, L.panelText, 0.76); });
      s.press([plain, on], w, 118, 'who-' + i, () => this.choose(i), { quiet: true });
      this.cards.push(on);
    });
    // The marks to draw with.
    const list = order.map === 0 ? [1] : kindsOf(l).slice(1), tools = [...list, ...(l.marks.some((m) => m) ? [0] : [])], tw = Math.min(150, 700 / tools.length - 8);
    this.brush = list[0];
    tools.forEach((m, i) => {
      const x = (i - (tools.length - 1) / 2) * (tw + 8), off = s.plate('tool', x, -352, tw, 112, L.panel), on = s.plate('toolOn', x, -352, tw, 112, L.panel), pic = m ? s.pic('c' + m, x, -350, L.panelText, 0.86) : s.pic('knife', x, -350, L.panelText, 1.2);
      s.press([off, on, pic], tw, 112, 'tool-' + m, () => { this.brush = m; this.dress(); }, { quiet: true });
      this.tools.push({ mark: m, plates: [off, on] });
    });
    // Below: undo, start again, what was learnt later, go.
    const low: [string, string, () => void][] = [['undo', 'undo', () => this.undo()], ['again', 'again', () => this.clean()]];
    if (order.map < 0 || order.map >= ALL) if (n > 1) low.push(['all', 'all', () => { this.everybody = !this.everybody; this.refresh(); }]);
    if (order.map < 0 || order.map >= DRAFT) low.push(['draft', 'draft', () => this.swap()]);
    low.forEach(([icon, tag, go], i) => s.button(-308 + i * 98, -582, 88, 90, '', L.panel, tag, go, { icon: icon }));
    const gw = 704 - low.length * 98, go = s.button(352 - gw / 2, -582, gw, 92, this.say('go'), L.panel, 'go', () => this.go(), { look: 'primary', size: 38 });
    this.goLabel = go[1];
    // Cells for the frame of keys and gamepad.
    for (let c = 0; c < 25; c++) { const p = cellAt(c), a = s.box(p.x, p.y, 124, 124, '#ffffff', L.glow); a.alpha = 0; s.press([a], 120, 120, 'cell-' + c, () => this.touch(c), { keys: true, first: c === 12 }); ctx.world.spawn({ x: p.x, y: p.y, tags: ['cell', 'cell-' + c] }); }
    this.glove = s.pic('glove', 0, 0, L.who + 3, 0.8);
    l.walkers.forEach((p) => { this.people.push(s.pic('who' + p.who, 0, 0, L.who, 0.84)); this.looks.push(s.pic('look', 0, 0, L.who + 2, 0.9)); });
    let held = 1;
    this.carry = carrying(ctx, s, (x, y) => { const i = Math.abs(y + 352) < 58 && this.phase === 'plan' ? tools.findIndex((_m, k) => Math.abs(x - (k - (tools.length - 1) / 2) * (tw + 8)) < tw / 2) : -1; if (i < 0) return null; held = tools[i]; return held ? ['c' + held, 0.98] : ['knife', 1.4]; },
      (x, y) => { this.brush = held; this.dress(); const c = cellUnder(x, y); if (c < 0) { if (y > -290) this.speak(-1, this.say('onMap')); } else if (this.marks[c] !== held) this.touch(c); });
    ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => this.tick(dt) });
    for (let c = 0; c < 25; c++) this.put(c, false);
    this.stand();
    this.refresh();
    this.greet();
    ctx.audio.music('map', { volume: 0.3, fade: 1 });
    ctx.platform.event('level_start', { level: order.id });
  }
  private say(key: string, ...v: (string | number)[]): string { return say(W[key], this.s.lang, ...v); }
  private keep(): void { this.ctx.save.set('at-' + this.order.id, { marks: this.marks, other: this.other, fails: this.fails, tips: this.tips, map: encode(this.level) } as Kept); }

  // ───────── The screen ─────────

  /** The mark of one cell, as a line drawing. */
  private put(c: number, fresh: boolean): void {
    this.marksOn[c]?.kill(); this.marksOn[c] = null;
    const m = this.marks[c];
    if (!m) return;
    const p = cellAt(c), a = this.marksOn[c] = this.s.pic('m' + m, p.x, p.y + 2, L.mark, 0.98);
    // What was on the map before is a little paler than what the player has drawn.
    if (m === this.level.marks[c]) a.alpha = 0.72;
    if (fresh) void this.s.run(0.22, (k) => { if (a.alive) { a.scaleX = a.scaleY = 0.6 + 0.4 * easeOut(k); } });
  }
  private place(i: number, cell: number, face: number): void {
    const p = cellAt(cell), a = this.people[i], b = this.looks[i], w = this.level.walkers, k = w.filter((o, j) => j < i && o.at === cell && this.phase === 'plan').length;
    a.x = p.x + k * 22; a.y = p.y - 2; a.alpha = 1; a.visible = true; a.scaleX = (face === 3 ? -1 : 1) * Math.abs(a.scaleY);
    this.point(b, a.x, a.y, face);
  }
  private point(b: Actor, x: number, y: number, face: number): void { b.x = x + [0, 60, 0, -60][face]; b.y = y + [66, 0, -62, 0][face]; b.angle = -90 * face; b.visible = true; }
  private stand(): void {
    this.level.walkers.forEach((w, i) => { this.people[i].scaleY = 0.84; this.people[i].layer = L.who + i * 0.1; this.place(i, w.at, w.face); });
    for (const a of this.cups) a.visible = false;
  }
  private dress(): void { for (const t of this.tools) { t.plates[0].visible = t.mark !== this.brush; t.plates[1].visible = t.mark === this.brush; } }
  private refresh(): void {
    const used = spent(this.level, this.marks), pot = this.drops.length;
    this.drops.forEach((d, i) => { d.alpha = i < pot - used ? 1 : 0.18; });
    this.cards.forEach((c, i) => { c.visible = this.everybody || i === this.chosen; });
    this.dress();
    this.dots();
  }
  /** The dotted line: only as far as the first turn, later the second; after three wrong tries the whole way. */
  private dots(): void {
    for (const a of this.line) a.kill();
    this.line = [];
    this.glove.visible = false;
    if (this.phase !== 'plan') return;
    const s = this.s, keep = s.sheet.actors.length, legs = this.fails >= 3 ? 99 : this.order.map < 0 || this.order.map >= FAR ? 2 : 1;
    this.level.walkers.forEach((w, i) => {
      if (!this.everybody && i !== this.chosen) return;
      const way = walk(w, this.marks), n = this.level.walkers.length, off = this.everybody ? (i - (n - 1) / 2) * 12 : 0;
      let turns = 0, face = w.face;
      const seen = new Set<number>();
      for (let k = 0; k < way.faces.length; k++) {
        const f = way.faces[k], c = way.cells[k], p = cellAt(c), key = c * 4 + f;
        if (seen.has(key)) break;
        seen.add(key);
        const turn = (f - face + 4) % 4;
        if (turn) {
          turns++;
          const t = s.pic(['', 'right', 'about', 'left'][turn], p.x + off + [40, 0, -40, 0][face] * (k ? 1 : 0), p.y + off + (k ? [0, -40, 0, 40][face] : 0) + (k ? 0 : 44), L.tag, 0.78);
          t.angle = -90 * face;
        }
        face = f;
        const last = turns >= legs, next = step(c, f), dx = [0, 1, 0, -1][f], dy = [1, 0, -1, 0][f], far = last ? 0.72 : next < 0 ? 0.55 : 1;
        for (let d = k ? 0.12 : 0.44; d < far; d += 0.2) { const a = s.pic('dash' + w.who, p.x + dx * CELL * d + (dy ? off : 0), p.y + dy * CELL * d + (dx ? off : 0), L.dash, 1); a.angle = dy ? 90 : 0; if (last) a.alpha = 1 - (d / far) * 0.6; }
        if (last || way.cells[k + 1] === w.to) break;
      }
    });
    this.line = s.sheet.actors.slice(keep);
    // The golden glove shows where right is.
    const w = this.level.walkers[this.chosen], a = this.people[this.chosen], g = this.glove;
    g.visible = true; g.x = a.x + [48, 0, -48, 0][w.face]; g.y = a.y + [0, -50, 0, 50][w.face];
  }

  private speak(who: number, text: string): void {
    const s = this.s;
    for (const a of this.speech) a.kill();
    const keep = s.sheet.actors.length;
    s.plate('say', 0, -470, 704, 106, L.panel);
    if (who >= 0) s.pic('who' + who, -300, -462, L.panelText, 0.72);
    s.text(who >= 0 ? 44 : 0, -469, text, 28, INK, L.panelText, { width: who >= 0 ? 580 : 670, max: 2 });
    this.speech = s.sheet.actors.slice(keep);
    void s.fade(this.speech.slice(1), 0.2);
  }
  private greet(): void {
    const m = this.order.map, h = W['h' + m], l = this.level;
    if (h && !this.fails) { const who = ({ 2: 1, 12: 2, 18: 3, 21: 4 } as Record<number, number>)[m]; this.speak(who ?? (m < 2 ? 0 : -1), say(h, this.s.lang)); return; }
    const w = l.walkers[(Math.max(m, 0) + this.fails) % l.walkers.length].who;
    this.speak(w, say(TALK[w][(Math.max(m, 0) * 2 + this.fails) % 5], this.s.lang));
  }

  // ───────── Drawing ─────────

  private choose(i: number): void { if (this.phase !== 'plan') return; this.chosen = i; this.everybody = false; hear(this.ctx, 'tap', { volume: 0.4 }); this.refresh(); }
  private touch(c: number): void {
    if (this.phase !== 'plan' || c < 0) return;
    this.idle = 0;
    this.finger?.kill(); this.finger = null;
    const here = this.level.walkers.findIndex((w) => w.at === c);
    if (this.no[c]) { hear(this.ctx, 'nope', { volume: 0.5 }); this.speak(-1, this.say(this.level.stains.includes(c) ? 'tea' : 'home')); return; }
    const was = this.marks[c], had = this.level.marks[c], to = was === this.brush ? (was === had ? was : had) : this.brush;
    if (to === was) { if (here >= 0) this.choose(here); return; }
    const next = this.marks.slice(); next[c] = to;
    if (spent(this.level, next) > this.drops.length) { hear(this.ctx, 'nope', { volume: 0.5 }); this.speak(-1, this.say('dry')); return; }
    this.past.push(this.marks);
    this.marks = next;
    hear(this.ctx, to === 0 || to === had ? 'scratch' : 'scribble', { volume: 0.7 });
    this.tipRing?.kill(); this.tipRing = null;
    this.put(c, true);
    this.refresh();
    this.keep();
    if (this.order.map === 0 && walk(this.level.walkers[0], next).end === 'home') this.speak(0, this.say('h0go'));
  }
  private setAll(marks: number[]): void { const old = this.marks; this.marks = marks; for (let c = 0; c < 25; c++) if (old[c] !== marks[c]) this.put(c, true); this.refresh(); this.keep(); }
  private undo(): void { if (this.phase !== 'plan') return; const p = this.past.pop(); if (!p) { hear(this.ctx, 'nope', { volume: 0.3 }); return; } hear(this.ctx, 'scratch', { volume: 0.4 }); this.setAll(p); }
  private clean(): void { if (this.phase !== 'plan' || !spent(this.level, this.marks)) return; this.past.push(this.marks); hear(this.ctx, 'page', { volume: 0.5 }); this.setAll(this.level.marks.slice()); }
  private swap(): void { if (this.phase !== 'plan') return; const o = this.other ?? this.level.marks.slice(); this.other = this.marks; this.past = []; hear(this.ctx, 'page', { volume: 0.6 }); this.setAll(o); }

  // ───────── Walking ─────────

  private go(): void {
    if (this.phase === 'walk') { this.pace = 4; return; }
    if (this.phase !== 'plan') return;
    if (!spent(this.level, this.marks) && this.level.ink > 0) { hear(this.ctx, 'nope', { volume: 0.5 }); this.speak(-1, this.say('same')); return; }
    this.phase = 'walk'; this.pace = 1;
    this.finger?.kill(); this.finger = null; this.tipRing?.kill(); this.tipRing = null;
    this.goLabel.setText(this.say('faster'));
    this.dots();
    void this.march();
  }
  private wait(t: number): Promise<void> { return this.s.run(t / this.pace, () => undefined); }
  private async march(): Promise<void> {
    const { s, level } = this, ways = level.walkers.map((w) => walk(w, this.marks));
    for (let i = 0; i < ways.length; i++) {
      this.cards.forEach((c, j) => { c.visible = j === i; });
      const way = ways[i], w = level.walkers[i], a = this.people[i], look = this.looks[i], done = new Set<number>();
      a.layer = L.who + 4;
      let face = w.face;
      for (let k = 0; k < way.faces.length; k++) {
        const c = way.cells[k], f = way.faces[k], p = cellAt(c), turn = (f - face + 4) % 4;
        if (done.has(c * 4 + f)) break;
        done.add(c * 4 + f);
        if (turn) { this.bloom(c, w.who); await this.wait(0.34); const t = s.pic(['', 'right', 'about', 'left'][turn], p.x, p.y + 92, L.tag + 2, 1); t.angle = -90 * face; this.point(look, a.x, a.y, f); a.scaleX = (f === 3 ? -1 : 1) * Math.abs(a.scaleY); void this.wait(0.45).then(() => t.kill()); await this.wait(0.2); }
        face = f;
        this.wash(c, w.who);
        const next = way.cells[k + 1], q = next === undefined ? { x: p.x + [0, 1, 0, -1][f] * 96, y: p.y + [1, 0, -1, 0][f] * 96 } : cellAt(next), x0 = a.x, y0 = a.y, home = next === w.to;
        stride(this.ctx, w.who, k);
        await s.run((this.level.walkers.length > 2 ? 0.27 : 0.33) / this.pace, (t) => {
          const e = easeBoth(t), hop = Math.abs(Math.sin(t * Math.PI * (w.who === 1 ? 1 : 2))) * 7;
          a.x = x0 + (q.x - x0) * e; a.y = y0 + (q.y - 2 - y0) * e + hop;
          if (next === undefined) a.alpha = 1 - t * 0.9;
          if (home && t > 0.5) { const z = 0.84 - (t - 0.5) * 0.4; a.scaleY = z; a.scaleX = Math.sign(a.scaleX) * z; }
          this.point(look, a.x, a.y - hop, f);
        });
      }
      look.visible = false;
      a.layer = L.who + i * 0.1;
      if (way.end === 'home') {
        const p = cellAt(w.to); a.x = p.x + 26; a.y = p.y - 16;
        hear(this.ctx, 'home', { volume: 0.6, rate: 1 + i * 0.12 });
        s.fx.burst('confetti', p.x, p.y + 30, { scale: 0.5, amount: 0.5, color: [HUE[w.who], CREAM, GOLD], glow: false });
        this.wash(w.to, w.who);
      } else { a.visible = false; this.cups[i].visible = true; hear(this.ctx, 'pour', { volume: 0.5 }); }
      await this.wait(0.35);
    }
    if (ways.every((w) => w.end === 'home')) { this.finish(); return; }
    await this.wait(0.7);
    this.failed(ways);
  }
  private wash(c: number, who: number): void {
    const p = cellAt(c), a = this.s.pic('wash' + who, p.x, p.y, L.wash + this.colour.length * 0.001, 1);
    a.alpha = 0; a.angle = (c * 73) % 360;
    this.colour.push(a);
    void this.s.run(0.4, (k) => { if (a.alive) a.alpha = k * 0.62; });
  }
  /** The land gives in: the drawing becomes the thing. */
  private bloom(c: number, _who: number): void {
    const p = cellAt(c), old = this.marksOn[c];
    if (!old || !old.visible) { hear(this.ctx, 'nod', { volume: 0.3 }); return; }
    old.visible = false;
    const a = this.s.pic('c' + this.marks[c], p.x, p.y + 2, L.mark + 1, 0.98);
    this.colour.push(a);
    hear(this.ctx, 'rise', { volume: 0.6, rate: [1, 0.85, 1.05, 1.15, 0.95][this.marks[c]] });
    void this.s.run(0.34, (k) => { if (!a.alive) return; const e = easeOut(k); a.scaleY = 0.25 + 0.75 * e; a.scaleX = 1.18 - 0.18 * e; a.y = p.y + 2 - 42 * (1 - e); });
    this.s.fx.burst('dust', p.x, p.y - 40, { scale: 0.5, amount: 0.5, color: [CREAM, PALE], glow: false });
  }
  private failed(ways: Walk[]): void {
    this.fails++;
    this.phase = 'plan';
    this.goLabel.setText(this.say('go'));
    const old = this.colour; this.colour = [];
    void this.s.run(0.5, (k) => { for (const a of old) if (a.alive) a.alpha = Math.min(a.alpha, 1 - k); }).then(() => { for (const a of old) a.kill(); });
    for (const a of this.marksOn) if (a) a.visible = true;
    const out = this.level.walkers.map((w, i) => ({ w: w, i: i })).filter(({ i }) => ways[i].end !== 'home');
    this.stand();
    this.chosen = out[0].i; this.everybody = false;
    this.refresh();
    this.keep();
    const names = out.map(({ w }) => say(PEOPLE[w.who], this.s.lang)), l = this.s.lang, who = l === 0 ? names.map((n, i) => (i ? n.replace('The', 'the') : n)).join(names.length > 2 ? ', ' : ' and ') : names.join(l === 1 ? 'と' : '、');
    if (this.fails === 3) this.speak(-1, this.say('full'));
    else if (this.fails >= 8 && this.tips < 2 && this.tip()) this.speak(out[0].w.who, this.say('tip'));
    else this.speak(out[0].w.who, `${who}${l === 0 ? ' ' : l === 1 ? 'は' : ''}${this.say(out.length > 1 ? 'lost2' : 'lost1')}`);
    this.ctx.platform.event('fail', { level: this.order.id, tries: this.fails });
  }
  /** Shows one cell of a map that works. */
  private tip(): boolean {
    const a = solve(this.level, 5, 2e6);
    if (!a) return false;
    const c = a.marks.findIndex((m, i) => m !== this.level.marks[i] && this.marks[i] !== m);
    if (c < 0) return false;
    this.tips++;
    const p = cellAt(c);
    this.tipRing = this.s.box(p.x, p.y, 122, 122, GOLD, L.sheet + 2, 20); this.tipRing.alpha = 0.5;
    this.keep();
    return true;
  }

  // ───────── The end ─────────

  private finish(): void {
    this.phase = 'end';
    const { ctx, s, order, level } = this, used = spent(level, this.marks), got = used <= level.ink ? 2 : 1, all = best(ctx), m = order.map, before = m >= 0 ? doneIn(ctx, Math.floor(m / 3)) : 0;
    let extra = '';
    if (order.id === 'own') { const day = Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000); if (level.ink >= 3 && ctx.save.get('bonusDay', 0) !== day) { ctx.save.set('bonusDay', day); ctx.save.set('bonus', ctx.save.get('bonus', 0) + 1); extra = this.say('bonus'); } }
    else { all[order.id] = Math.max(all[order.id] ?? 0, got); ctx.save.set('best', all); }
    ctx.save.set('at-' + order.id, null);
    const secret = m >= 0 && before < 3 && doneIn(ctx, Math.floor(m / 3)) === 3 ? Math.floor(m / 3) : -1;
    ctx.platform.event('level_end', { level: order.id, won: true, ink: used, tries: this.fails + 1 });
    ctx.platform.rank.submit(Object.values(all).reduce((n, x) => n + x, 0));
    // Everything nobody has walked over takes colour as well, one after the other.
    this.marksOn.forEach((a, c) => { if (a?.visible) void s.run(0.01, () => undefined, 0.1 + c * 0.03).then(() => { if (a.alive && a.visible) this.bloom(c, 0); }); });
    hear(ctx, 'win', { volume: 0.7 });
    void s.run(0.01, () => undefined, 1.2).then(() => s.open(() => {
      // The finished map stays in sight; the letter comes up from below.
      const T = L.overText, all0 = s.sheet.actors.length;
      s.plate(undefined, 0, -416, 712, secret >= 0 ? 700 : 500, L.over);
      const top = secret >= 0 ? -66 : -166;
      s.print(40, top - 66, this.say('done'), 42, INK, T, 540);
      const sealed = s.pic('seal', 268, top - 164, T, 0.86); sealed.angle = -14;
      s.text(-60, top - 128, used <= level.ink ? this.say(used === 1 ? 'least1' : 'least', used) : this.say('more', used, level.ink), 27, INK, T, { width: 460, max: 2 });
      s.text(-60, top - 192, extra || this.say(level.ways === 1 ? 'way1' : 'ways', level.ways), 26, '#47688a', T, { width: 460, max: 2 });
      if (secret >= 0) { s.box(-206, -362, 230, 146, '#1f5a94', T, 16); s.pic('secret' + secret, -206, -362, T + 1, 0.98); s.text(126, -362, m === 35 ? this.say('end') : this.say('hidden', say(PLACES[secret], s.lang)), 27, INK, T, { width: 390, max: 4 }); hear(ctx, 'star', { volume: 0.6 }); }
      for (let i = 0; i < 2; i++) s.pic(i < got ? 'stamp' : 'nostamp', -308 + i * 54, top - 64, T, 1.1);
      const y = -500, next = m >= 0 && m < 35 ? m + 1 : -1;
      if (next > 0) s.button(0, y, 430, 98, this.say('next'), T, 'next', () => { void ctx.platform.ads.break().then(() => ctx.goto('play', orderOf(ctx, next))); }, { look: 'primary', size: 40, first: true });
      else s.button(0, y, 430, 98, this.say(m === 35 ? 'toCountry' : 'back'), T, 'next', () => ctx.goto(order.back), { look: 'primary', size: 38, first: true, back: true });
      s.button(next > 0 ? -166 : 0, -598, 300, 72, this.say('again'), T, 'again2', () => ctx.goto('play', order), { size: 26 });
      if (next > 0) s.button(166, -598, 300, 72, this.say('toCountry'), T, 'country', () => ctx.goto(order.back), { size: 26, back: true });
      const mine = s.sheet.actors.slice(all0), ys = mine.map((a) => a.y);
      void s.run(0.35, (k) => mine.forEach((a, i) => { if (a.alive) a.y = ys[i] - 300 * (1 - easeOut(k)); }));
      const z = sealed.scaleX; void s.run(0.25, (k) => { if (sealed.alive) sealed.scaleX = sealed.scaleY = z * (1.6 - 0.6 * easeOut(k)); }, 0.35).then(() => hear(ctx, 'stamp', { volume: 0.7 }));
    }));
  }

  private pause(): void {
    if (this.phase === 'end') return;
    const { s, ctx, order } = this;
    ctx.platform.mayLeave(true);
    s.open((close) => {
      const T = L.overText;
      s.plate('veil', 0, 0, WIDE + 60, H + 200, L.veil);
      s.pic('tea', 0, 250, T, 2);
      s.print(0, 130, this.say('pause'), 48, CREAM, T, 600);
      s.button(0, 10, 440, 98, this.say('resume'), T, 'resume', close, { look: 'primary', size: 36, first: true, back: true });
      s.button(0, -106, 440, 86, this.say('reset'), T, 'reset', () => { ctx.save.set('at-' + order.id, null); ctx.goto('play', order); }, { size: 30 });
      s.button(0, -212, 440, 86, this.say(order.map >= 0 ? 'toCountry' : 'back'), T, 'country', () => ctx.goto(order.back), { size: 30 });
    }, () => ctx.platform.mayLeave(false));
  }

  // ───────── Every frame ─────────

  /** On the first map a finger shows the one cell, at most three times. */
  private showOnce(): void {
    const c = cellAt(9), a = this.finger = this.s.pic('glove', c.x + 34, c.y - 60, L.tag + 4, 1.5);
    this.shown++;
    a.alpha = 0;
    void this.s.run(1.9, (k) => { if (!a.alive) return; const press = k > 0.45 && k < 0.65 ? 1 : 0; a.alpha = Math.min(1, k * 6, (1 - k) * 6); a.y = c.y - 60 + 26 * easeBoth(clamp(k / 0.4, 0, 1)); a.scaleX = a.scaleY = 1.0 * (press ? 0.88 : 1); }).then(() => { if (a.alive) a.kill(); if (this.finger === a) this.finger = null; });
  }
  private tick(dt: number): void {
    const { s, ctx } = this, { input } = ctx, p = input.pointer;
    if (s.depth > 0) return;
    if (input.pressed('go')) { this.go(); return; }
    this.carry();
    if (this.phase !== 'plan') return;
    this.idle += dt;
    if (this.order.map === 0 && !this.finger && this.shown < 3 && !spent(this.level, this.marks) && this.idle > (this.shown ? 5 : 0.8)) { this.showOnce(); this.idle = 0; }
    if (input.pressed('undo')) this.undo();
    if (input.pressed('person')) this.choose((this.chosen + 1) % this.level.walkers.length);
    for (let m = 0; m < 5; m++) if (input.pressed('mark' + m) && this.tools.some((t) => t.mark === m)) { this.brush = m; this.dress(); if (s.marked && s.marked.layer === L.glow) this.touch(cellUnder(s.marked.x, s.marked.y)); }
    if (p.pressed && s.calm <= 0) this.touch(cellUnder(p.x, p.y));
  }
}
/** How many of the three maps of a province are done. */
export function doneIn(ctx: Ctx, province: number): number { const b = best(ctx); return [0, 1, 2].filter((i) => b['m' + (province * 3 + i)]).length; }

export function playScene(ctx: Ctx, data?: unknown): void {
  for (const n of ['title', 'country']) forget(ctx, n);
  new Play(ctx, (data as Order | undefined) ?? orderOf(ctx, 0));
}
