// Clothesline Yard: the lines that go round, and one washing day on them.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, SOCK, need } from './art';
import { FOLK, LANES, RING, begin, best, firstDay, flip, gusty, pairsOf, pull, turned, type Day, type Lane, type Wave, type Who } from './yard';
import { LAYER, Notes, sk, store, write, type Store } from './ui';
import { T, TALK, langOf, say, type Lang } from './words';

const COL = 92, BACK = 0.62;
const mod = (v: number, n: number): number => ((v % n) + n) % n;

/** One line: ten pegs on a ring, five in front, five coming back behind. */
export class Row {
  kinds: number[]; wet: boolean[]; look: number[] = Array<number>(RING).fill(0); gone: boolean[] = Array<boolean>(RING).fill(false); grow: number[] = Array<number>(RING).fill(1);
  /** How far the line stands from its pegs' places, in pegs, and where it wants to be. */
  off = 0; goal = 0; quick = 16; y: number; lift = 0;
  private all: { a: Actor; p: Actor; im: string; wet: boolean }[] = []; private wheels: Actor[] = []; private tilt = 0; private clock: number; private size: number; private ctx: Ctx;
  constructor(ctx: Ctx, y: number, size: number, kinds: number[], wet: boolean[]) {
    this.ctx = ctx; this.y = y; this.size = size; this.kinds = [...kinds]; this.wet = [...wet]; this.clock = y;
    need(ctx, ['rope', 'rope-back', 'pulley', 'peg', 'peg-wet', ...[0, 1, 2, 3, 4, 5, 6, 7, 8].flatMap((n) => [`sock-${n}`, `sock-${n}-up`, `sock-${n}-down`])]);
    ctx.world.spawn({ x: 0, y: y + 26, image: 'rope-back', size: { width: 500, height: 10 }, layer: LAYER.behind }); ctx.world.spawn({ x: 0, y, image: 'rope', size: { width: 520, height: 14 }, layer: LAYER.rope });
    for (const s of [-1, 1]) this.wheels.push(ctx.world.spawn({ x: s * 252, y: y + 12, image: 'pulley', size: { width: 44, height: 44 }, layer: LAYER.rope + 1 }));
    for (let i = 0; i < RING; i++) this.all.push({ a: ctx.world.spawn({ x: 0, y, image: 'sock-1', size: SOCK, layer: LAYER.front }), p: ctx.world.spawn({ x: 0, y, image: 'peg', size: { width: 20, height: 34 }, layer: LAYER.front + 1 }), im: 'sock-1', wet: false });
    this.update(0);
  }
  /** Where the peg at s stands: x, height over the front rope, size, and whether it is in front. */
  private place(s: number): { x: number; up: number; k: number; front: boolean } {
    s = mod(s, RING);
    if (s <= 4) return { x: (s - 2) * COL, up: 0, k: 1, front: true };
    if (s < 5) { const t = s - 4; return { x: 184 - 46 * t + Math.sin(Math.PI * t) * 52, up: 26 * t, k: 1 - (1 - BACK) * t, front: t < 0.5 }; }
    if (s <= 9) return { x: 138 - (s - 5) * COL, up: 26, k: BACK, front: false };
    const t = s - 9; return { x: -230 + 46 * t - Math.sin(Math.PI * t) * 14, up: 26 * (1 - t), k: BACK + (1 - BACK) * t, front: t > 0.5 };
  }
  cell(c: number): { x: number; y: number } { return { x: (c - 2) * COL, y: this.y - 40 * this.size }; }
  shift(k: number): void { this.kinds = turned(this.kinds, k); this.wet = turned(this.wet, k); this.look = turned(this.look, k); this.grow = turned(this.grow, k); this.off -= k; }
  update(dt: number): void {
    this.clock += dt; const was = this.off;
    this.off += (this.goal - this.off) * (1 - Math.exp(-dt * this.quick)); if (Math.abs(this.goal - this.off) < 0.004) this.off = this.goal;
    const v = dt ? (this.off - was) / dt : 0; this.tilt += (Math.max(-16, Math.min(16, v * 2.4)) - this.tilt) * Math.min(1, dt * 7);
    this.wheels.forEach((w) => { w.y = this.y + 12 + this.lift; w.angle = -this.off * 90; });
    this.all.forEach((q, i) => {
      const o = this.place(i + this.off), k = o.k * this.size; if (this.grow[i] < 1) this.grow[i] = Math.min(1, this.grow[i] + dt * 6);
      const im = `sock-${this.kinds[i]}${this.look[i] > 0 ? '-down' : this.look[i] < 0 ? '-up' : ''}`; if (im !== q.im) { q.a.setImage(im); q.im = im; }
      if (this.wet[i] !== q.wet) { q.wet = this.wet[i]; q.p.setImage(q.wet ? 'peg-wet' : 'peg'); }
      const a = q.a, g = this.gone[i] ? 0 : this.grow[i] * (2 - this.grow[i]), sway = Math.sin(this.clock * 1.1 + i * 1.7) * 1.3 + this.tilt, r = (sway * Math.PI) / 180, y = this.y + o.up + this.lift, h = 40 * k;
      a.x = o.x + Math.sin(r) * h + 6 * k; a.y = y - Math.cos(r) * h + 2; a.angle = sway; a.scaleX = a.scaleY = k * Math.max(0.01, g); a.visible = !this.gone[i]; a.alpha = o.front ? 1 : 0.8; a.layer = o.front ? LAYER.front : LAYER.behind + 1;
      q.p.x = o.x; q.p.y = y - 1; q.p.scaleX = q.p.scaleY = k; q.p.alpha = o.front ? 1 : 0.8; q.p.layer = o.front ? LAYER.front + 1 : LAYER.behind + 2;
    });
  }
}

export type Mode = { kind: 'lane'; n: number } | { kind: 'day'; day: string } | { kind: 'slow' };
export interface Asks { pause(): void; end(d: Day): void }
const DAYLANE: Lane = { lines: 5, kinds: 8, goal: 0, fine: 0 }, SLOW: Lane = { lines: 3, kinds: 6, goal: 0, fine: 0 };

export class Play {
  readonly ctx: Ctx; readonly s: Store; readonly mode: Mode; readonly lane: Lane; readonly day: Day; readonly who: Who;
  private rows: Row[] = []; private notes: Notes; private lang: Lang; private ask: Asks; private pitch: number;
  private busy = false; private over = false; private t = 0; private sel = 0; private byKeys = false; private steps = 0; private held = 0;
  private drag: { id: number; line: number; x: number; k: number; tap: boolean } | null = null;
  private tool: '' | 'lock' | 'twoway' = ''; private lock = -1; private col = 2;
  private zones: { x: number; y: number; w: number; h: number; fn: () => void }[] = [];
  private tag: Actor[] = []; private basket: Actor; private count: Actor; private goalText: Actor | null = null; private pulls: Actor | null = null; private avg: Actor | null = null; private face: Actor; private talk: Actor | null = null;
  private band: Actor; private hand: Actor; private lesson = 0; private hint: { line: number; k: number } | null = null; private clips: Actor[] = []; private arrows: Actor[] = []; private nexts: Actor[] = []; private frame: Actor; private marks: Record<string, { a: Actor; n: Actor | null }> = {};
  private shown = 0; private bump = 0;

  constructor(ctx: Ctx, s: Store, mode: Mode, ask: Asks) {
    this.ctx = ctx; this.s = s; this.mode = mode; this.ask = ask; this.lang = langOf(ctx); this.notes = new Notes(ctx, (mode.kind === 'lane' ? LANES[mode.n].lines : mode.kind === 'day' ? 5 : 3) > 3);
    const n = mode.kind === 'lane' ? mode.n : -1; this.lane = n >= 0 ? LANES[n] : mode.kind === 'day' ? DAYLANE : SLOW;
    const seed = mode.kind === 'day' ? [...mode.day].reduce((v, c) => (v * 31 + c.charCodeAt(0)) >>> 0, 11) : Math.floor(Math.random() * 4294967296);
    this.day = s.day && s.day.key === this.key ? (JSON.parse(JSON.stringify(s.day.day)) as Day) : n === 0 && !s.seen.first ? firstDay(s.own) : begin(this.lane, seed, mode.kind === 'day' ? ['hanky'] : mode.kind === 'slow' ? s.own.filter((g) => g === 'hanky' || g === 'soap') : s.own);
    if (mode.kind === 'slow') this.day.left = 1e6;
    this.who = n >= 0 ? FOLK[Math.floor(n / 2)] : FOLK[Math.floor(Math.random() * 10)]; this.shown = this.day.pairs;
    const hour = n >= 0 ? Math.floor(n / 4) : mode.kind === 'day' ? 2 : 4; need(ctx, ['yard-' + hour, 'basket', 'basket-in', 'band', 'hand', 'b-pause', 'pop', 'spark', 'drop', 'gust', 'clip', 'lock', 'twoway', 'flower', 'who-' + this.who, `who-${this.who}-glad`]);
    ctx.world.spawn({ x: 0, y: 0, image: 'yard-' + hour, size: { width: 600, height: 1000 }, layer: LAYER.back });
    const L = this.lane.lines; this.pitch = [0, 0, 236, 212, 164, 133][L]; const size = L < 4 ? 1.18 : L === 4 ? 1.06 : 0.98;
    this.band = ctx.world.spawn({ x: 0, y: 0, image: 'band', size: { width: 540, height: 120 }, layer: LAYER.band }); this.band.scaleY = (this.pitch - 6) / 120; this.band.visible = false;
    this.frame = sk.panel({ x: 0, y: 0, width: 88, height: Math.min(130, this.pitch - 8), style: 'pick', layer: LAYER.say }); this.frame.visible = false;
    for (let i = 0; i < L; i++) this.rows.push(new Row(ctx, ((L - 1) / 2 - i) * this.pitch + 48, size, this.day.rings[i], this.day.wet[i]));
    this.hand = ctx.world.spawn({ x: 0, y: 0, image: 'hand', size: { width: 92, height: 105 }, layer: LAYER.fly }); this.hand.visible = false;
    // The person at the window and what they say.
    this.face = ctx.world.spawn({ x: -206, y: 418, image: 'who-' + this.who, size: { width: 112, height: 112 }, layer: LAYER.hud });
    sk.panel({ x: 26, y: 422, width: 336, height: 86, style: 'quiet', layer: LAYER.hud - 1 }); this.speak(mode.kind === 'slow' ? say(T.slowHow, this.lang) : say(TALK[this.who][0], this.lang));
    ctx.world.spawn({ x: 236, y: 430, image: 'b-pause', size: { width: 72, height: 72 }, layer: LAYER.hud }); this.zones.push({ x: 236, y: 430, w: 72, h: 80, fn: () => { ctx.audio.play('tap'); ask.pause(); } });
    // Basket, pulls, helpers.
    ctx.world.spawn({ x: 0, y: -376, image: 'basket-in', size: { width: 210, height: 60 }, layer: LAYER.hud }); this.basket = ctx.world.spawn({ x: 0, y: -418, image: 'basket', size: { width: 210, height: 120 }, layer: LAYER.fly + 1 });
    sk.panel({ x: 0, y: -422, width: 150, height: 54, style: 'quiet', layer: LAYER.fly + 2 }); this.count = write(ctx, 0, -420, '', 30, C.ink, LAYER.fly + 3);
    if (mode.kind !== 'slow') { sk.panel({ x: -208, y: -420, width: 98, height: 92, style: 'side', layer: LAYER.hud }); this.pulls = write(ctx, -208, -406, '', 42, C.ink, LAYER.hud + 1, { font: 'title' }); write(ctx, -208, -446, say(T.pulls, this.lang), 19, C.ink, LAYER.hud + 1); }
    if (this.lane.fine) { ctx.world.spawn({ x: 150, y: 366, image: 'flower', size: { width: 30, height: 30 }, layer: LAYER.hud + 1 }); this.avg = write(ctx, 212, 366, '', 18, C.ink, LAYER.hud + 1, { outline: { color: '#fff8e8', width: 5 } }); }
    const tools = (['lock', 'twoway'] as const).filter((g) => mode.kind === 'lane' && s.own.includes(g));
    tools.forEach((g, i) => { const x = 228 - (tools.length - 1 - i) * 82, a = sk.panel({ x, y: -420, width: 74, height: 74, style: 'quiet', layer: LAYER.hud }); ctx.world.spawn({ x, y: -416, image: g, size: { width: 60, height: 60 }, layer: LAYER.hud + 1 }); this.marks[g] = { a, n: write(ctx, x + 26, -450, '', 22, C.ink, LAYER.hud + 2, { outline: { color: '#ffffff', width: 5 } }) }; this.zones.push({ x, y: -420, w: 80, h: 84, fn: () => this.useTool(g) }); });
    this.hud(); this.idle();
    ctx.audio.music('morning', { volume: 0.32 });
    ctx.platform.event('level_start', { kind: mode.kind, lane: n + 1 });
    if (n === 0 && !s.seen.first && this.day.pulled < 3) { this.lesson = 1; this.teach(); }
    else { const once: [string, boolean, keyof typeof T][] = [['third', this.lane.lines > 2, 'third'], ['more', n === 3, 'more'], ['hanky', this.day.hanky > 0 && n >= 0, 'hanky'], ['dew', !!this.lane.dew, 'dew'], ['wind', !!this.lane.wind, 'wind']]; const o = once.find(([k, on]) => on && !s.seen[k]); if (o) { s.seen[o[0]] = true; store(ctx, s); this.notes.say(say(T[o[2]], this.lang), 6); } }
  }
  get key(): string { const m = this.mode; return m.kind === 'lane' ? 'l' + m.n : m.kind === 'day' ? 'd' + m.day : 'slow'; }
  private speak(t: string): void { this.talk?.kill(); this.talk = write(this.ctx, 26, 424, t, 21, C.ink, LAYER.hud, { width: 312 }); }
  private hud(): void {
    const d = this.day, g = this.lane.goal; this.count.setText(g ? `${this.shown} / ${g}` : String(this.shown)); const k = Math.min(1, 132 / (this.count.width || 1)); this.count.scaleX = this.count.scaleY = k;
    this.pulls?.setText(String(d.left)); if (this.avg) this.avg.setText(`${d.pulled ? Math.round(d.score / d.pulled) : 0} / ${this.lane.fine}`);
    this.marks.lock?.n?.setText(String(d.locks)); this.marks.twoway?.n?.setText(String(d.flips)); for (const g2 of ['lock', 'twoway']) if (this.marks[g2]) this.marks[g2].a.alpha = (g2 === 'lock' ? d.locks : d.flips) ? 1 : 0.5;
  }
  /** Shows who fits as the lines stand, the arrows of the wind, and what comes next. */
  private idle(): void {
    this.eyes(this.day.rings); for (const a of [...this.arrows, ...this.nexts, ...this.clips]) a.kill(); this.arrows = []; this.nexts = []; this.clips = [];
    if (gusty(this.day)) { for (const l of this.day.wind) { const y = this.rows[l].y + 30; this.arrows.push(this.ctx.world.spawn({ x: 0, y, image: 'gust', size: { width: 74, height: 44 }, layer: LAYER.say })); } if (!this.s.seen.gust) { this.s.seen.gust = true; this.notes.say(say(T.gust, this.lang), 4); } }
    if (this.s.own.includes('basket') && this.mode.kind === 'lane') this.rows.forEach((r, l) => { const y = r.y - 56; this.nexts.push(sk.panel({ x: 248, y, width: 42, height: 58, style: 'blue', layer: LAYER.say })); const a = this.ctx.world.spawn({ x: 250, y: y - 1, image: 'sock-' + this.day.next[l], size: { width: 41, height: 50 }, layer: LAYER.say + 1 }); this.nexts.push(a); });
    if (this.lock >= 0) for (const x of [-138, 138]) this.clips.push(this.ctx.world.spawn({ x, y: this.rows[this.lock].y, image: 'clip', size: { width: 60, height: 60 }, layer: LAYER.say }));
  }
  /** Socks that would come together look at each other. `line` stands k pegs further. */
  private eyes(rings: number[][], line = -1, k = 0): number {
    const p = pairsOf(rings, this.lock); for (const r of this.rows) r.look.fill(0);
    for (const q of p) { this.rows[q.line].look[mod(q.col - (q.line === line ? k : 0), RING)] = 1; this.rows[q.line + 1].look[mod(q.col - (q.line + 1 === line ? k : 0), RING)] = -1; }
    return p.length;
  }
  private label(line: number, n: number, x: number): void {
    for (const a of this.tag) a.kill(); this.tag = []; if (!n) return;
    const y = this.rows[line].y + 62, t = write(this.ctx, x, y, n === 1 ? say(T.pair, this.lang) : say(T.pairs, this.lang, n), 27, '#ffffff', LAYER.fly + 6); this.tag = [t, sk.panel({ x, y, width: t.width + 34, height: 46, style: 'main', layer: LAYER.fly + 5 })];
  }
  private teach(): void {
    if (this.lesson > 3) { this.hint = null; this.hand.visible = false; this.band.visible = false; this.s.seen.first = true; store(this.ctx, this.s); this.notes.say(say(T.back, this.lang), 5); return; }
    this.hint = best(this.day, 1, Math.random, false); this.notes.say(say([T.first, T.first2, T.first3][this.lesson - 1], this.lang), 90);
  }

  // ───────── Hands ─────────
  update(dt: number, open: boolean): void {
    this.t += dt; for (const r of this.rows) r.update(dt);
    if (this.bump > 0) { this.bump = Math.max(0, this.bump - dt * 5); this.basket.scaleX = 1 + this.bump * 0.05; this.basket.scaleY = 1 - this.bump * 0.05; }
    for (const a of this.arrows) a.x = ((this.t * 60) % 120) - 60;
    if (!open) return;
    this.notes.update(dt);
    if (this.hint && !this.busy && !this.drag && !this.byKeys) {
      const u = (this.t % 2.4) / 2.4, m = Math.max(0, Math.min(1, (u - 0.2) / 0.5)), e = m * m * (3 - 2 * m), r = this.rows[this.hint.line], x = this.hint.k > 0 ? -92 : 92; this.hand.visible = true; this.hand.x = x + this.hint.k * COL * e + 12; this.hand.y = r.y - 100; this.hand.alpha = u > 0.86 ? (1 - u) / 0.14 : Math.min(1, u * 8); this.band.visible = true; this.band.y = r.y - 34;
    } else this.hand.visible = false;
    this.fingers(); this.keysAndPad(dt);
  }
  private rowAt(y: number): number { let b = 0; this.rows.forEach((r, i) => { if (Math.abs(y - (r.y - 34)) < Math.abs(y - (this.rows[b].y - 34))) b = i; }); return Math.abs(y - (this.rows[b].y - 34)) < this.pitch * 0.62 ? b : -1; }
  private fingers(): void {
    for (const f of this.ctx.input.pointers) {
      if (f.pressed && this.t > 0.25) {
        const z = this.zones.find((q) => Math.abs(f.x - q.x) < q.w / 2 && Math.abs(f.y - q.y) < q.h / 2); if (z) { z.fn(); return; }
        if (this.busy || this.over || this.drag) continue;
        const l = f.y < -352 ? -1 : this.rowAt(f.y); if (l < 0) continue;
        this.cancel(); this.byKeys = false; this.frame.visible = false; this.drag = { id: f.id, line: l, x: f.x, k: 0, tap: true }; this.sel = l;
        if (!this.tool) { this.rows[l].quick = 30; this.rows[l].lift = 6; this.band.visible = true; this.band.y = this.rows[l].y - 34; }
      }
      const d = this.drag; if (!d || f.id !== d.id) continue;
      if (this.tool) { if (!f.down) { this.drag = null; this.apply(d.line, Math.max(0, Math.min(4, Math.round(f.x / COL) + 2))); } continue; }
      const v = Math.max(-5.3, Math.min(5.3, (f.x - d.x) / COL)), r = this.rows[d.line]; r.goal = v;
      this.step(d.line, Math.max(-5, Math.min(5, Math.round(v))), f.x);
      if (!f.down) { this.drag = null; r.lift = 0; this.go(d.line, this.steps); }
    }
  }
  /** The line stands at another peg now. */
  private step(line: number, k: number, x = 0): void {
    if (k === this.steps) { if (this.tag.length) for (const a of this.tag) a.x = Math.max(-190, Math.min(190, x)); return; }
    this.steps = k; if (k) this.ctx.audio.play('click' + Math.abs(k), { volume: 0.6 }); else this.ctx.audio.play('click1', { volume: 0.4 });
    const n = this.eyes(this.day.rings.map((r, i) => (i === line ? turned(r, k) : r)), line, k); this.label(line, k ? n : 0, Math.max(-190, Math.min(190, x)));
  }
  private cancel(): void { this.rows.forEach((r) => { r.goal = 0; r.lift = 0; r.quick = 16; }); this.steps = 0; this.label(0, 0, 0); this.eyes(this.day.rings); }
  private go(line: number, k: number): void { this.label(0, 0, 0); this.steps = 0; if (!k) { this.cancel(); if (!this.byKeys) this.band.visible = false; return; } void this.commit(line, k); }
  private useTool(g: 'lock' | 'twoway'): void {
    if (this.busy || this.over) return; const left = g === 'lock' ? this.day.locks : this.day.flips;
    this.ctx.audio.play('tap'); this.cancel(); if (g === 'lock' && this.lock >= 0) { this.lock = -1; this.tool = ''; this.idle(); return; }
    if (this.tool === g) { this.tool = ''; this.notes.clear(); this.frame.visible = false; return; } if (!left) { this.notes.say(say(T.used, this.lang), 2); return; }
    this.tool = g; this.notes.say(say(T[g], this.lang), 20); if (this.byKeys) this.showSel();
  }
  private apply(line: number, col: number): void {
    const g = this.tool; this.tool = ''; this.frame.visible = false;
    if (g === 'lock') { this.lock = line; this.ctx.audio.play('clip', { volume: 0.7 }); this.notes.say(say(T.locked, this.lang), 3); this.idle(); }
    else { flip(this.day, line, col); const r = this.rows[line]; r.kinds = [...this.day.rings[line]]; r.grow[col] = r.grow[RING - 1 - col] = 0.2; this.ctx.audio.play('flip', { volume: 0.7 }); this.notes.clear(); this.idle(); this.hud(); this.keep(); }
  }
  private showSel(): void { const r = this.rows[this.sel]; this.band.visible = true; this.band.y = r.y - 34; this.frame.visible = this.tool === 'twoway'; this.frame.x = (this.col - 2) * COL; this.frame.y = r.y - 40; }
  private keysAndPad(dt: number): void {
    const { input } = this.ctx; if (input.pressed('pause')) { this.ask.pause(); return; }
    if (this.busy || this.over || this.drag) return;
    const v = input.stick('move'), far = Math.hypot(v.x, v.y) > 0.4;
    if (!far) this.held = 0; else if (this.held > 0) { this.held -= dt; if (this.held <= 0) this.held = -1; }
    if (far && this.held <= 0) {
      const again = this.held < 0; this.held = again ? 0.13 : 0.3; if (!this.byKeys) { this.byKeys = true; this.hand.visible = false; this.showSel(); }
      if (Math.abs(v.y) > Math.abs(v.x)) { const to = Math.max(0, Math.min(this.rows.length - 1, this.sel - Math.sign(v.y))); if (to !== this.sel) { this.cancel(); this.sel = to; this.ctx.audio.play('tap', { volume: 0.5 }); this.showSel(); } }
      else if (this.tool === 'twoway') { this.col = Math.max(0, Math.min(4, this.col + Math.sign(v.x))); this.showSel(); }
      else if (!this.tool) { const k = Math.max(-5, Math.min(5, this.steps + Math.sign(v.x))); this.rows[this.sel].goal = k; this.rows[this.sel].lift = 6; this.step(this.sel, k); }
    }
    if (input.pressed('undo')) { if (this.tool) { this.tool = ''; this.notes.clear(); this.frame.visible = false; } else this.cancel(); }
    if (input.pressed('one') && this.marks.lock) { this.byKeys = true; this.useTool('lock'); } if (input.pressed('two') && this.marks.twoway) { this.byKeys = true; this.useTool('twoway'); }
    if (input.pressed('ok')) { if (!this.byKeys) { this.byKeys = true; this.showSel(); } else if (this.tool) this.apply(this.sel, this.col); else if (this.steps) { this.rows[this.sel].lift = 0; this.go(this.sel, this.steps); } }
  }

  // ───────── A pull and all that follows ─────────
  private wait(s: number): Promise<void> { return new Promise((done) => { this.ctx.time.after(s, done); }); }
  private keep(): void { if (this.mode.kind !== 'slow') { this.s.day = this.day.left > 0 ? { key: this.key, day: JSON.parse(JSON.stringify(this.day)) as Day } : null; store(this.ctx, this.s); } }
  private async commit(line: number, k: number): Promise<void> {
    this.busy = true; this.hint = null; this.notes.clear(); if (!this.byKeys) this.band.visible = false;
    const before = this.day.pairs, waves = pull(this.day, line, k, this.lock), r = this.rows[line]; if (this.mode.kind === 'slow') this.day.left = 1e6;
    r.quick = 16; r.shift(k); r.goal = 0; this.lock = -1; for (const a of [...this.arrows, ...this.clips]) a.kill(); this.arrows = []; this.clips = []; this.keep(); this.hud();
    await this.wait(0.1); let n = 0;
    for (const w of waves) { if (w.wind.length) await this.blow(w.wind); n = await this.wave(w, n); }
    const all = this.day.pairs - before; for (const q of this.rows) q.look.fill(0);
    if (!all) { if (!waves.length) this.ctx.audio.play('air', { volume: 0.5 }); } else this.cheer(all);
    this.shown = this.day.pairs; this.idle(); this.hud(); this.busy = false; if (this.byKeys) this.showSel();
    if (this.lane.goal && before < this.lane.goal && this.day.pairs >= this.lane.goal && this.day.left) { this.notes.say(say(T.enough, this.lang), 3); }
    else if (this.lane.goal && this.day.left && this.day.left <= 5 && this.day.pairs < this.lane.goal) this.notes.say(say(T.need, this.lang, this.lane.goal - this.day.pairs), 3);
    if (this.day.left <= 0) { this.over = true; void this.finish(); return; }
    if (this.lesson && this.lesson < 4) { this.lesson++; this.teach(); }
  }
  /** Points for the whole pull, and the person at the window looks up when it was a big one. */
  private cheer(n: number): void {
    const { ctx } = this, big = n >= 3, a = ctx.world.spawn({ x: 0, y: -262, image: 'pop', size: { width: big ? 190 : 140, height: big ? 190 : 140 }, layer: LAYER.fly + 7 }), t = write(ctx, 0, -252, '+' + n * n * 10, big ? 42 : 32, C.ink, LAYER.fly + 8, { font: 'title' }), u = write(ctx, 0, -290, n === 1 ? say(T.pair, this.lang) : say(T.pairs, this.lang, n), 20, C.ink, LAYER.fly + 8);
    for (const q of [a, t, u]) { const k = q.scaleX; q.scaleX = q.scaleY = k * 0.3; void q.tween({ scaleX: k, scaleY: k }, 0.2, 'back'); ctx.time.after(big ? 1 : 0.7, () => { void q.tween({ alpha: 0, y: q.y - 30 }, 0.25).then(() => q.kill()); }); }
    if (n > this.s.most) this.s.most = n;
    if (big) { this.face.setImage(`who-${this.who}-glad`); ctx.time.after(1.6, () => { if (this.face.alive) this.face.setImage('who-' + this.who); }); if (n >= 4) this.speak(say(TALK[this.who][1], this.lang)); }
  }
  private async blow(lines: number[]): Promise<void> {
    this.ctx.audio.play('gust', { volume: 0.6 }); for (let i = 0; i < 5; i++) { const y = this.rows[lines[i % lines.length]].y + 40 - i * 26, a = this.ctx.world.spawn({ x: -330 - i * 40, y, image: 'gust', size: { width: 74, height: 44 }, layer: LAYER.say }); a.alpha = 0.8; void a.tween({ x: 340 }, 0.8, 'in-out').then(() => a.kill()); }
    await this.wait(0.2); for (const l of lines) { this.rows[l].quick = 9; this.rows[l].goal = 1; } await this.wait(0.45);
    for (const l of lines) { const r = this.rows[l]; r.shift(1); r.goal = 0; r.quick = 16; } await this.wait(0.08);
  }
  private async wave(w: Wave, n: number): Promise<number> {
    const { ctx } = this; if (!w.pairs.length && !w.drips.length) return n;
    for (const r of this.rows) r.look.fill(0); for (const p of [...w.pairs, ...w.drips]) { this.rows[p.line].look[p.col] = 1; this.rows[p.line + 1].look[p.col] = -1; }
    await this.wait(0.12);
    for (const p of w.drips) for (const l of [p.line, p.line + 1]) if (this.rows[l].wet[p.col]) { this.rows[l].wet[p.col] = false; const o = this.rows[l].cell(p.col), a = ctx.world.spawn({ x: o.x + 10, y: o.y + 30, image: 'drop', size: { width: 30, height: 40 }, layer: LAYER.fly }); void a.tween({ y: o.y - 120, alpha: 0.2 }, 0.5, 'in').then(() => a.kill()); ctx.audio.play('drip', { volume: 0.6 }); }
    w.pairs.forEach((p, i) => ctx.time.after(i * 0.07, () => {
      const at = n + i, up = this.rows[p.line], low = this.rows[p.line + 1], a = up.cell(p.col), b = low.cell(p.col), my = (a.y + b.y) / 2; up.gone[p.col] = low.gone[p.col] = true;
      const one = ctx.world.spawn({ x: a.x, y: a.y, image: `sock-${p.a}-down`, size: SOCK, layer: LAYER.fly }), two = ctx.world.spawn({ x: b.x, y: b.y, image: `sock-${p.b}-up`, size: SOCK, layer: LAYER.fly });
      void one.tween({ x: a.x - 14, y: my + 8, angle: 10 }, 0.13, 'in'); void two.tween({ x: a.x + 14, y: my - 4, angle: -10 }, 0.13, 'in').then(() => {
        ctx.audio.play('clap', { volume: 0.6 }); const s = ctx.world.spawn({ x: a.x, y: my, image: 'spark', size: { width: 70, height: 70 }, layer: LAYER.fly + 2 }); void s.tween({ scaleX: 1.6, scaleY: 1.6, alpha: 0 }, 0.25).then(() => s.kill());
        for (const [q, dx] of [[one, -12], [two, 12]] as [Actor, number][]) { void q.tween({ x: dx, angle: dx * 14, scaleX: 0.72, scaleY: 0.72 }, 0.34); void q.tween({ y: my + 34 }, 0.09, 'out').then(() => q.tween({ y: -404 }, 0.25, 'in')).then(() => { q.kill(); if (q === one) { this.shown++; this.hud(); this.bump = 1; ctx.audio.play('pair' + Math.min(11, at), { volume: 0.6 }); } }); }
      });
    }));
    if (!w.pairs.length) { await this.wait(0.4); return n; }
    await this.wait(0.3 + w.pairs.length * 0.07);
    for (const f of w.fill) { const r = this.rows[f.line]; r.kinds[f.col] = f.kind; r.gone[f.col] = false; r.look[f.col] = 0; r.grow[f.col] = 0.05; }
    for (const r of this.rows) r.look.fill(0);
    await this.wait(0.24); return n + w.pairs.length;
  }
  private async finish(): Promise<void> {
    await this.wait(0.9); this.band.visible = false; this.ctx.audio.play('gust', { volume: 0.4 }); for (const a of [...this.nexts, ...this.arrows]) a.kill();
    for (const [i, r] of this.rows.entries()) { r.quick = 2.6; r.goal = i % 2 ? -RING : RING; } for (let i = 0; i < 6; i++) this.ctx.time.after(i * 0.16, () => this.ctx.audio.play('click' + (1 + (i % 5)), { volume: 0.4 }));
    await this.wait(1.5); this.ask.end(this.day);
  }
}
