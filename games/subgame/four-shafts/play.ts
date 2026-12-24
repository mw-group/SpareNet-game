// The loom. Left: the sample and one's own cloth on the rod. Right: eight threads and eight rows, large, with the rows of
// little squares that belong to them. Whoever touches a square sees at once what it does to the whole cloth.
import type { Actor, Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { FOOT, H, PAL, prepare, W, yarnBall } from './art';
import { copy, dailySample, draftOf, face, floats, HOW_MANY, match, obeys, reversed, startOf, truths, up, type Draft, type Row, type Truth } from './cloth';
import { CHARTS, SAMPLES, type Sample } from './samples';
import { cutSheet, dyeSheet, endSheet, helpSheet } from './sheets-ui';
import { hear } from './sounds';
import { dayNumber, groups, has, keep, memory, nextCloth, type Item, type Memory } from './store';
import { Panel } from './ui';
import { TEXT, langOf, pick, type Words } from './words';
import { crossing, MILK, NIGHT, pairOf, weave, YARNS } from './yarn';

export type Setup = { sample: number } | { chart: number } | { day: true } | { free: true };
const X0 = -132, Y0 = 186, TX = 510, BX = 593, TY = 238, AY = 315, HX = [-511, -279], HANG = 214, LONG = 392;
const known = new Set<string>();
export class Loom {
  private ctx: Ctx;
  private w: Words;
  private mem: Memory;
  private setup: Setup;
  private d: Draft;
  private goal: number[][] | null = null;
  private s: Sample | null = null;
  private open: string;
  private dye: string[];
  private key: string;
  private n = 0;
  private at: { r: Row; i: number };
  private aim = false;
  private back: { d: Draft; dye: string[] }[] = [];
  private grid: { a: Actor; img: string }[] = [];
  private later: { at: number; i: number; img: string }[] = [];
  private boxes = new Map<string, Actor>();
  private frame: Actor | null = null;
  private marks: Actor[] = [];
  private loops: Actor[] = [];
  private hud: Panel;
  private over: Panel | null = null;
  private note: Panel | null = null;
  private noteUntil = 0;
  private mine!: Actor;
  private sample: Actor | null = null;
  private comparing = false;
  private lay = 0;
  private hold: { r: Row; i: number; last: number; t: number; moved: boolean } | null = null;
  private stick = { x: 0, y: 0 };
  private half = 0;
  private asked = -99;
  private talk = 0;
  private won = false;
  private facts: Actor | null = null;
  private hand: Actor | null = null;
  private hidden = false;
  private hx = -511;
  constructor(ctx: Ctx, setup: Setup) {
    this.ctx = ctx; this.setup = setup; const w = (this.w = TEXT[langOf(ctx)]), mem = (this.mem = memory(ctx)), n = 'sample' in setup ? setup.sample : -1; prepare(ctx, ['room', 'pause', 'undo', 'compare', 'pick-t', 'pick-p', 'wrong', 'loop', 'shuttle', 'cut', 'photo', 'half', 'paper', ...[0, 1, 2, 3].flatMap((i) => [`heald${i}`, `heald${i}-given`]), ...[0, 1, 2, 3, 4, 5].flatMap((i) => [`foot${i}`, `foot${i}-given`])]); ctx.world.spawn({ x: 0, y: 0, image: 'room', layer: -20 }); ctx.audio.loop('morning', { volume: 0.8 }); ctx.platform.mayLeave(false);
    this.s = n >= 0 ? SAMPLES[n] : 'chart' in setup ? CHARTS[setup.chart] : 'day' in setup ? dailySample(dayNumber()) : null; this.key = n >= 0 ? `s${n}` : 'chart' in setup ? `c${setup.chart}` : 'day' in setup ? `d${dayNumber()}` : 'free'; this.open = this.s?.open ?? 'tpab'; const left = mem.work[this.key]; this.dye = n >= 0 ? pairOf(n) : 'day' in setup ? pairOf(dayNumber() % 20) : 'chart' in setup ? [NIGHT, MILK] : (mem.free?.dye ?? [YARNS[mem.done[0] ?? 0], MILK, NIGHT, YARNS[mem.done[1] ?? 1]]);
    if (this.s) { this.d = left ? copy(left.d) : startOf(this.s, 'chart' in setup); this.n = left?.n ?? 0; if (!('chart' in setup)) this.goal = face(draftOf(this.s)); } else this.d = mem.free ? copy(mem.free.d) : { t: [0, 1, 2, 3, 0, 1, 2, 3], p: [0, 1, 2, 3, 0, 1, 2, 3], a: [0, 0, 0, 0, 0, 0, 0, 0], b: [1, 1, 1, 1, 1, 1, 1, 1] }; if (!('free' in setup)) ctx.platform.event('level_start', { level: this.key });
    this.at = { r: this.open.includes('t') ? 't' : this.open.includes('p') ? 'p' : 'a', i: 0 }; this.hidden = n >= 0 && n < 6 && mem.done.every((q) => q < 6); this.hud = new Panel(ctx, 40, 0.15); this.build(); this.show(true);
    if (n >= 0 && !mem.done.includes(n)) { if (n < 2 && !this.n) { this.say(`${w.lessons[0]}\n${pick(ctx, w.key)}`, 1e9); prepare(ctx, ['hand']); const h = (this.hand = ctx.world.spawn({ x: X0 + W * 5.8, y: TY - 58, image: 'hand', layer: 60 })), run = (): void => { if (h.alive) void h.tween({ y: TY - 46 }, 0.7, 'in-out').then(() => (h.alive ? h.tween({ y: TY - 62 }, 0.7, 'in-out') : undefined)).then(run); }; run(); } else this.say(w.lessons[Math.floor(n / 2)], 9); } else if ('chart' in setup) this.say(w.says[setup.chart].replace(/\n/g, w === TEXT.en ? ' ' : ''), 6);
  }
  private build(): void {
    const { ctx, hud: h, setup } = this, n = 'sample' in setup ? setup.sample : -1, given = (r: Row): boolean => !this.open.includes(r);
    for (let i = 0; i < 64; i++) this.grid.push({ a: ctx.world.spawn({ x: X0 + W * ((i % 8) + 0.5), y: Y0 - H * (Math.floor(i / 8) + 0.5), image: 'heald0', size: { width: W, height: H }, layer: 0 }), img: '' });
    for (let i = 0; i < 8; i++) { const x = X0 + W * (i + 0.5), y = Y0 - H * (i + 0.5); this.boxes.set(`t${i}`, ctx.world.spawn({ x, y: TY, image: 'heald0', layer: 6 })); this.boxes.set(`p${i}`, ctx.world.spawn({ x: TX, y, image: 'foot0', layer: 6 })); if (this.hidden) continue; h.plate(x, AY, W - 5, 62, given('a') ? 'given' : 'cell', -34); h.plate(BX, y, 62, H - 5, given('b') ? 'given' : 'cell', -34); this.boxes.set(`a${i}`, ctx.world.spawn({ x, y: AY, image: 'heald0', layer: 7 })); this.boxes.set(`b${i}`, ctx.world.spawn({ x: BX, y, image: 'heald0', layer: 7 })); }
    if (this.goal || 'chart' in setup) this.hx = HX[1]; else this.hx = -395; const name = (x: number, t: string): void => { const a = h.text(x, HANG - LONG - 30, t, 24, { color: PAL.ink, fit: 200 }); h.plate(x, a.y, a.width + 26, 36, 'tag', 2); };
    if (this.goal) { this.cloth('look-goal', draftOf(this.s!), 224, 4); this.sample = ctx.world.spawn({ x: HX[0], y: HANG - LONG / 2, image: 'look-goal', layer: 4 }); name(HX[0], this.w.sample); name(this.hx, this.w.mine); } else if ('chart' in setup) { h.picture(HX[0], HANG - LONG / 2 - 2, 'paper', 226, 396, -36); const a = h.text(HX[0], HANG - 128, this.w.says[setup.chart], 25, { color: '#4a3424', width: 208 }, -34); void a; name(this.hx, this.w.mine); }
    this.mine = ctx.world.spawn({ x: this.hx, y: HANG - LONG / 2, image: 'look-goal', layer: 5 });
    h.button(-582, 306, 84, 78, 'side', () => this.pause()); h.picture(-582, 309, 'pause', 40); h.button(-582, -306, 92, 80, 'side', () => this.undo()); h.picture(-582, -303, 'undo', 46); if (this.goal && (n !== 0 && n !== 1 || this.mem.done.length)) { h.button(-478, -306, 92, 80, 'side', () => this.compare()); h.picture(-478, -303, 'compare', 46); } if (this.s && 'chart' in setup === false && (n > 3 || n < 0 || this.mem.done.length > 1)) h.button(-300, -306, 236, 80, 'side', () => this.ask(), this.w.ask, 27);
    if ('free' in setup) { const four = has(this.mem, 'four'); h.button(-450, -306, 150, 80, 'side', () => this.dyes(), this.w.dye, 27); h.button(-268, -306, 190, 80, 'main', () => this.cut(), this.w.cut, 28); h.button(-478, 306, 92, 78, 'side', () => { void ctx.platform.photo({ name: 'draft' }); }); h.picture(-478, 309, 'photo', 46); if (has(this.mem, 'sixteen')) { h.button(-366, 306, 110, 78, 'side', () => this.sixteen(), '8 / 16', 27); h.button(-250, 306, 92, 78, 'side', () => this.flip()); h.picture(-250, 309, 'half', 44); } void four; }
  }
  private color(warp: boolean, v: number): string { return this.dye[warp || !('free' in this.setup) || !has(this.mem, 'four') ? v : 2 + v]; }
  /** One's own cloth as it hangs, seven repeats long. */
  private cloth(name: string, d: Draft, width: number, wide: number): void { const n = d.t.length, across = (wide * 8 * (n === 16 ? 1 : 1)) | 0; paint(this.ctx).write(name, weave(d, (q, v) => this.color(q, v), across, 56, 14, (x, y) => (y > 0.975 ? (Math.floor(x * across * 2) % 2 ? 1 : 0) : 1), 0.05), { width, height: LONG }); }
  private image(r: number, c: number): string { const { d } = this, n = d.t.length, m = d.p.length, over = up(d, r, c), before = over ? up(d, (r + m - 1) % m, c) : !up(d, r, (c + n - 1) % n), after = over ? up(d, (r + 1) % m, c) : !up(d, r, (c + 1) % n), col = this.color(over, over ? d.a[c] : d.b[r]), name = `x${col}${over ? 'v' : 'h'}${+before}${+after}`; if (!known.has(name)) { paint(this.ctx).write(name, crossing(col, over, before, after, W * 2, H * 2), { width: W, height: H }); known.add(name); } return name; }
  /** Puts everything on the screen that follows from the draft; what changes spreads from square `from`. */
  private show(now = false, from?: { r: Row; i: number }): void {
    const { d, ctx } = this, o = this.half; for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) { const i = r * 8 + c, img = this.image(r + o, c + o); if (img === this.grid[i].img) continue; this.grid[i].img = img; if (now || !from) this.grid[i].a.setImage(img); else this.later.push({ at: ctx.time.now + (from.r === 't' || from.r === 'a' ? r : c) * 0.045, i, img }); }
    for (let i = 0; i < 8; i++) { this.boxes.get(`t${i}`)!.setImage(`heald${d.t[i + o]}${this.open.includes('t') ? '' : '-given'}`); this.boxes.get(`p${i}`)!.setImage(`foot${d.p[i + o]}${this.open.includes('p') ? '' : '-given'}`); for (const r of ['a', 'b'] as Row[]) { const a = this.boxes.get(`${r}${i}`); if (a) { a.setImage(yarnBall(ctx, this.color(r === 'a', d[r][i + o]))); a.scaleX = a.scaleY = this.open.includes(r) ? 0.84 : 0.7; } } }
    this.cloth('look-mine', d, 224, 4); this.mine.setImage('look-mine'); for (const a of [...this.marks, ...this.loops]) a.kill(); this.marks = []; this.loops = []; const f = floats(d); if (!this.goal) { for (const [r, c] of f.loose.filter(([r, c]) => r >= o && r < o + 8 && c >= o && c < o + 8 && (r + c) % 3 === 0)) this.loops.push(ctx.world.spawn({ x: X0 + W * (c - o + 0.5), y: Y0 - H * (r - o + 0.4), image: 'loop', layer: 3 })); this.hud.drop(this.facts); const dark = face(d).flat().filter((v) => !v).length; this.facts = 'chart' in this.setup ? this.hud.text(HX[0], HANG - 318, `${this.w.float} ${Math.max(f.across, f.along)}\n${this.w.dark} ${dark}`, 24, { color: '#7a4b2a', width: 200 }, -33) : null; }
    if (this.goal && this.comparing) { const g = this.goal, m = match(face(d), g); for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) if (face(d)[r][c] !== g[(r + m.dy) % 8][(c + m.dx) % 8]) this.marks.push(ctx.world.spawn({ x: X0 + W * (c + 0.5), y: Y0 - H * (r + 0.5), image: 'wrong', layer: 4 })); }
  }
  private say(text: string, seconds = 5, mei = false): void { this.note?.close(); const p = (this.note = new Panel(this.ctx, 46, 0)), a = p.text(246, -312, pick(this.ctx, text), 26, { color: PAL.ink, width: 720 }); p.plate(246, -312, a.width + 44, a.height + 22, 'note'); if (mei) { prepare(this.ctx, ['mei']); p.picture(246 - a.width / 2 - 74, -300, 'mei', 104, 116); } this.noteUntil = this.ctx.time.now + seconds; }
  // ───── what a hand can do ─────
  private values(r: Row): number { return HOW_MANY[r]; }
  private set(r: Row, i: number, v: number, remember = true): void {
    if (this.won || !this.open.includes(r)) return; const k = i + this.half, was = this.d[r][k]; if (was === v) return; if (remember) this.keepBack(); this.d[r][k] = v; this.n++; this.asked++; const row = r; hear(this.ctx, r === 't' ? `shaft${v}` : r === 'p' ? `foot${v}` : 'dye', { volume: 0.9 }); const b = this.boxes.get(`${r}${i}`); this.show(false, { r: row, i }); if (b) { const s = b.scaleX; b.scaleX = b.scaleY = s * 1.14; void b.tween({ scaleX: s, scaleY: s }, 0.2, 'out'); } this.hand?.kill(); this.hand = null; this.save(); this.judge();
    const { w } = this; if (!this.mem.told.includes('drag') && this.n > 5 && 'sample' in this.setup && !this.won) { this.mem.told.push('drag'); this.say(w.drag, 7); } else if (this.noteUntil > 1e8 && this.n > 1 && this.note) this.noteUntil = this.ctx.time.now + 5;
  }
  private keepBack(): void { this.back.push({ d: copy(this.d), dye: [...this.dye] }); if (this.back.length > 50) this.back.shift(); }
  private save(): void { const { mem } = this; if ('free' in this.setup) mem.free = { d: copy(this.d), dye: [...this.dye], cut: 0 }; else mem.work[this.key] = { d: copy(this.d), n: this.n }; keep(this.ctx); }
  private undo(): void { if (this.won) return; const q = this.back.pop(); if (!q) { hear(this.ctx, 'tap', { rate: 0.6 }); return; } this.d = q.d; this.dye = q.dye; if (this.half >= this.d.t.length) this.half = 0; this.show(); this.save(); }
  private compare(): void { this.comparing = !this.comparing; this.show(true); if (this.comparing && this.goal) { const m = match(face(this.d), this.goal).wrong; this.say(reversed(face(this.d), this.goal) ? this.w.reversed : this.w.left(m), 1e6); } else this.noteUntil = 0; }
  private ask(): void { const { w, mem } = this; if (!this.s || this.won) return; if (this.asked >= 0 && this.asked < 3 && this.talk) { this.say(w.mei[this.talk % 3], 4, true); return; } if (this.n < 6 && !this.talk) { this.say(w.moreFirst, 4, true); return; } const list = truths(this.s, this.d); if (!list.length) return; const soft = list.filter((t) => 'same' in t && t.same), hard = list.filter((t) => !('same' in t)), t: Truth = this.talk % 3 === 2 || !soft.length ? (hard[0] ?? list[0]) : soft[this.talk % soft.length]; this.talk++; this.asked = 0; hear(this.ctx, 'hum'); this.say(w.truth(t), 14, true); this.at = { r: t.row, i: t.i }; this.aim = true; this.point(); void mem; }
  private judge(): void {
    if (this.won) return; if ('free' in this.setup) return; if ('chart' in this.setup) { if (obeys(this.setup.chart, this.d)) this.finish(); return; } const f = face(this.d); if (match(f, this.goal!).wrong === 0) this.finish(); else if (reversed(f, this.goal!)) this.say(this.w.reversed, 5); else if (this.comparing) this.say(this.w.left(match(f, this.goal!).wrong), 1e6);
  }
  private finish(): void {
    const { ctx, mem, setup } = this; this.won = true; this.comparing = false; for (const a of this.marks) a.kill(); this.marks = []; if (this.frame) this.frame.alpha = 0; this.note?.close(); this.note = null; const before = groups(mem), n = 'sample' in setup ? setup.sample : -1, first = n >= 0 && !mem.done.includes(n); if (first) mem.done.push(n); if ('chart' in setup && !mem.charts.includes(setup.chart)) mem.charts.push(setup.chart); if ('day' in setup && !mem.days.includes(dayNumber())) mem.days = [...mem.days, dayNumber()].slice(-60); delete mem.work[this.key]; keep(ctx); ctx.platform.event('level_clear', { level: this.key, moves: this.n }); ctx.platform.mayLeave(true); const g = groups(mem), opened = g > before ? ({ 2: 'free', 5: 'four', 8: 'sixteen', 10: 'charts' } as Record<number, 'free' | 'four' | 'sixteen' | 'charts'>)[g] : undefined;
    // The shuttle runs once through all eight rows, in the rhythm of this cloth's own treadles.
    const s = ctx.world.spawn({ x: X0 - 40, y: Y0 - H / 2, image: 'shuttle', layer: 20 }); let r = 0; const run = (): void => { if (!s.alive) return; if (r >= 8) { s.kill(); ctx.time.after(0.35, () => this.sheet(first ? n : -1, opened)); return; } const right = r % 2 === 0; s.y = Y0 - H * (r + 0.5); hear(ctx, `foot${this.d.p[r]}`); ctx.time.after(0.06, () => hear(ctx, 'shuttle', { volume: 0.7 })); const long = this.d.p[r] === this.d.p[(r + 7) % 8] ? 0.18 : 0.28; void s.tween({ x: right ? X0 + W * 8 + 40 : X0 - 40 }, long, 'in-out').then(() => { hear(ctx, 'beat', { volume: 0.6 }); r++; run(); }); }; ctx.time.after(0.3, run);
    if (this.sample) { void this.sample.tween({ x: -507 }, 1.8, 'in-out'); void this.mine.tween({ x: -283 }, 1.8, 'in-out'); }
  }
  private sheet(yarn: number, opened?: 'free' | 'four' | 'sixteen' | 'charts'): void { hear(this.ctx, 'done'); const { setup, mem, ctx } = this, n = 'sample' in setup ? setup.sample : -1; this.over = endSheet(ctx, { yarn, opened, n, chart: 'chart' in setup, next: n >= 0 ? nextCloth(mem, n) : -1, all: yarn >= 0 && mem.done.length === 20, again: () => { this.over?.close(); ctx.goto('loom', setup); } }); }
  private dyes(): void { const { ctx, mem } = this; this.over = dyeSheet(ctx, this.dye.slice(0, has(mem, 'four') ? 4 : 2), [NIGHT, MILK, ...mem.done.map((i) => YARNS[i])], (slot, c) => { this.keepBack(); this.dye[slot] = c; this.show(); this.save(); hear(ctx, 'dye'); }, () => { this.over = null; }); }
  private cut(): void { const { ctx, mem } = this, f = floats(this.d), item: Item = { d: copy(this.d), dye: [...this.dye], cut: 0 }; this.over = cutSheet(ctx, item, (a, v) => this.color(a, v), Math.max(f.across, f.along) > 4, mem.wall.length, () => { this.over = null; }); }
  private sixteen(): void { this.keepBack(); const { d } = this, two = d.t.length === 8; for (const r of ['t', 'p', 'a', 'b'] as Row[]) d[r] = two ? [...d[r], ...d[r]] : d[r].slice(0, 8); this.half = 0; this.show(); this.save(); }
  private flip(): void { if (this.d.t.length < 16) { hear(this.ctx, 'tap', { rate: 0.6 }); return; } this.half = this.half ? 0 : 8; this.show(true); this.say(this.half ? '9 – 16' : '1 – 8', 2); }
  private pause(): void {
    if (this.over || this.won) return; const { ctx, w, setup } = this, p = (this.over = new Panel(ctx, 80, 0.15)), close = (): void => { p.close(); this.over = null; ctx.platform.mayLeave(false); }; ctx.platform.mayLeave(true); hear(ctx, 'page'); p.veil('#2b314890'); p.plate(0, 0, 520, 610, 'sheet'); p.text(0, 248, w.pause, 46, { color: PAL.madder, font: 'title', fit: 440 });
    ([[w.resume, close, 'main'], [w.help, () => { p.open = false; this.over = helpSheet(ctx, () => { this.over = p; p.open = true; }); }, 'side'], [w.clear, () => { delete this.mem.work[this.key]; if ('free' in setup) this.mem.free = null; keep(ctx); ctx.goto('loom', setup); }, 'side'], ['chart' in setup ? w.charts : w.samples, () => ctx.goto('chart' in setup ? 'charts' : 'samples'), 'side'], [w.home, () => ctx.goto('title'), 'side']] as [string, () => void, string][]).forEach(([t, fn, k], i) => p.button(0, 154 - i * 94, 400, 76, k, fn, t, 30)); p.back = close;
  }
  private cell(x: number, y: number): { r: Row; i: number } | null { const c = Math.floor((x - X0) / W), q = Math.floor((Y0 - y) / H); if (c >= 0 && c < 8) { if (y > TY - 46 && y <= TY + 44) return { r: 't', i: c }; if (y > TY + 44 && y < 356 && !this.hidden) return { r: 'a', i: c }; } if (q >= 0 && q < 8) { if (x > X0 + W * 8 && x < TX + 45) return { r: 'p', i: q }; if (x >= TX + 45 && !this.hidden) return { r: 'b', i: q }; } return null; }
  private point(): void { const { at } = this, wide = at.r === 't' || at.r === 'a', x = wide ? X0 + W * (at.i + 0.5) : at.r === 'p' ? TX : BX, y = at.r === 't' ? TY : at.r === 'a' ? AY : Y0 - H * (at.i + 0.5); this.frame ??= this.ctx.world.spawn({ x, y, image: 'pick-t', layer: 12 }); this.frame.setImage(at.r === 't' || at.r === 'a' ? 'pick-t' : 'pick-p'); this.frame.x = x; this.frame.y = y; this.frame.scaleX = at.r === 'b' ? 0.78 : 1; this.frame.scaleY = at.r === 'a' ? 0.8 : 1; this.frame.alpha = 1; }
  private walk(dx: number, dy: number): void {
    const { at, open } = this; if (!this.aim) { this.aim = true; this.point(); return; } const wide = at.r === 't' || at.r === 'a', has = (r: Row): boolean => open.includes(r) && !(this.hidden && (r === 'a' || r === 'b')); let r = at.r, i = at.i;
    if (wide) { if (dx) { if (i + dx > 7) { if (has('p')) { r = 'p'; i = 0; } else if (has('b')) { r = 'b'; i = 0; } } else i = Math.max(0, i + dx); } else if (dy > 0) { if (r === 't' && has('a')) r = 'a'; } else if (r === 'a' && has('t')) r = 't'; else if (has('p')) { r = 'p'; i = 0; } else if (has('b')) { r = 'b'; i = 0; } }
    else if (dy) { if (i - dy < 0) { if (has('t')) { r = 't'; i = 7; } else if (has('a')) { r = 'a'; i = 7; } } else i = Math.min(7, i - dy); } else if (dx > 0) { if (r === 'p' && has('b')) r = 'b'; } else if (r === 'b' && has('p')) r = 'p'; else if (has('t')) { r = 't'; i = 7; } else if (has('a')) { r = 'a'; i = 7; }
    this.at = { r, i }; this.point(); hear(this.ctx, 'tap', { volume: 0.3 });
  }
  private turn(r: Row, i: number, by: number): void { const m = this.values(r); this.set(r, i, (this.d[r][i + this.half] + by + m) % m); }
  hands(dt: number): void {
    const { ctx } = this, { input } = ctx, p = input.pointer; if (input.pressed('pause') || input.pressed('back')) { this.pause(); return; }
    if (p.pressed) { if (this.hud.hit(p.x, p.y)) { this.hud.touch(dt); return; } this.hud.touch(dt); const c = this.cell(p.x, p.y); if (c && !this.won) { if (this.open.includes(c.r)) { this.hold = { ...c, last: c.i, t: 0, moved: false }; this.at = c; this.aim = false; this.point(); } else { const b = this.boxes.get(`${c.r}${c.i}`)!; void b.tween({ alpha: 0.4 }, 0.1).then(() => b.tween({ alpha: 1 }, 0.2)); } } } else this.hud.touch(dt);
    const h = this.hold; if (h) { h.t += dt; if (p.down) { const wide = h.r === 't' || h.r === 'a', i = Math.max(0, Math.min(7, wide ? Math.floor((p.x - X0) / W) : Math.floor((Y0 - p.y) / H))); if (i !== h.last) { if (!h.moved) { h.moved = true; this.keepBack(); } const s = i > h.last ? 1 : -1; while (h.last !== i) { h.last += s; const v0 = this.d[h.r][h.i + this.half], far = Math.abs(h.last - h.i), m = h.r === 'p' ? (v0 < 4 ? 4 : 2) : this.values(h.r), v = h.r === 'a' || h.r === 'b' ? v0 : h.r === 'p' && v0 > 3 ? 4 + ((v0 - 4 + far) % 2) : (v0 + far) % m; this.set(h.r, h.last, v, false); } this.at = { r: h.r, i }; this.point(); } } else { this.hold = null; if (!h.moved) this.turn(h.r, h.i, h.t > 0.45 ? -1 : 1); if (this.frame) void this.frame.tween({ alpha: 0 }, 0.3); } return; }
    const s = input.stick('move'), z = (v: number): number => (v > 0.5 ? 1 : v < -0.5 ? -1 : 0), dx = z(s.x) === z(this.stick.x) ? 0 : z(s.x), dy = z(s.y) === z(this.stick.y) ? 0 : z(s.y); this.stick = { x: s.x, y: s.y }; if (this.won) return; if (dx || dy) this.walk(dx, dy); if (input.pressed('ok')) { if (!this.aim) this.walk(0, 0); else this.turn(this.at.r, this.at.i, 1); } if (input.pressed('prev') && this.aim) this.turn(this.at.r, this.at.i, -1); if (input.pressed('undo')) this.undo(); if (input.pressed('compare') && this.goal) this.compare(); if (input.pressed('r1')) { if ('free' in this.setup) this.dyes(); else this.ask(); } if (input.pressed('r2') && 'free' in this.setup) this.cut(); if (input.pressed('l2') && 'free' in this.setup) this.flip();
    if (this.over) return; for (let v = 1; v <= 6; v++) if (input.pressed(`n${v}`)) { if (!this.aim) this.walk(0, 0); if (v <= this.values(this.at.r)) this.set(this.at.r, this.at.i, v - 1); }
  }
  update(dt: number): void {
    const { ctx } = this; for (const q of this.later) if (ctx.time.now >= q.at && this.grid[q.i].img === q.img) this.grid[q.i].a.setImage(q.img); this.later = this.later.filter((q) => ctx.time.now < q.at); if (this.note && ctx.time.now > this.noteUntil) { this.note.close(); this.note = null; }
    if (this.sample && !this.won) { this.lay += ((this.comparing ? 1 : 0) - this.lay) * Math.min(1, dt * 7); const m = this.lay; this.sample.x = HX[0] + (this.hx - HX[0]) * m; this.sample.layer = m > 0.02 ? 8 : 4; this.sample.alpha = 1 - 0.45 * m; } if (this.over) { this.over.update(dt); return; } this.hands(dt);
  }
}
void FOOT;
