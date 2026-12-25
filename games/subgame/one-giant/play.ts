// One season: every morning both villages put out bowls unseen, then one of them leads the giant.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { comfort, guess, PARTS, prize, year, type Part } from './lands';
import { begin, dice, lacks, matAt, open, over, reach, sum, stroll, theirs, walk, Worth, type Mat, type Need, type Past, type State } from './rules';
import { bookSheet, endSheet, restSheet } from './sheets-ui';
import { hear } from './sounds';
import { cellX, NAMES, Stage } from './stage';
import { keep, memory, myRice, once, type Memory } from './store';
import { Panel } from './ui';
import { langOf, pick, TEXT, type Words } from './words';

export interface Setup { part: number; year?: number; duo?: boolean; run?: { s: State; past: Past[] } }
const ROW = -365, DUO = 24;
/** Bowls that wait beside a pot, one inside the other, exactly as many as there are. */
class Pile {
  private a: Actor[] = []; private ctx: Ctx; private side: 0 | 1;
  constructor(ctx: Ctx, side: 0 | 1) { this.ctx = ctx; this.side = side; }
  set(n: number): void { const s = this.side ? 1 : -1; while (this.a.length > n) this.a.pop()!.kill(); while (this.a.length < n) { const i = this.a.length, col = i % 3, row = Math.floor(i / 3); this.a.push(this.ctx.world.spawn({ x: s * (488 - col * 39), y: -322 + row * 7, image: `nest${this.side}`, size: { width: 40, height: 29 }, layer: 11 })); } }
}
export class Season {
  private ctx: Ctx; private w: Words; private mem: Memory; private set: Setup; private land: Part; private worth: Worth; private s: State; private past: Past[] = []; private snaps: { s: State; n: number }[] = [];
  private stage: Stage; private hud: Panel; private table: Panel | null = null; private piles: Pile[]; private pots: Actor[] = []; private slots: Actor[][] = [[], []]; private dayText: Actor | null = null; private pips: Actor[] = [];
  private phase: 'bid' | 'show' | 'lead' | 'walk' | 'hand' | 'end' = 'bid'; private rnd: () => number;
  /** What each side has put out; the other number is written before mine can be uncovered, and `log` keeps the proof. */
  private put: [number, number] = [0, 0]; private side: 0 | 1 = 0; readonly log: string[] = [];
  private row: Actor[] = []; private other: Actor[] = []; private cloth: Actor | null = null; private count: Actor | null = null; private go: Actor | null = null; private drag: 'pot' | 'row' | null = null; private from = 0; private stickOld = 0; private hold = 0;
  private cells: number[] = []; private sel = 3; private pull = false; private hint: Panel | null = null; private hintText = ''; private bubble: Panel | null = null; private bubbleLeft = 0; private over: Panel | null = null; private timers: { t: number; fn: () => void }[] = []; private hand: Actor | null = null; private handAt: { x0: number; y0: number; x1: number; y1: number; t: number } | null = null; private practice = false; private range = 0; private people: Actor[] = [];
  constructor(ctx: Ctx, set: Setup) {
    this.ctx = ctx; this.set = set; this.w = TEXT[langOf(ctx)]; const m = (this.mem = memory(ctx)); this.land = set.year ? year(m.yearSeed + set.year * 31, set.year - 1) : PARTS[set.part]; this.worth = new Worth(this.land); this.rnd = dice((Date.now() & 0xffffff) + set.part);
    const run = set.run; this.s = run ? run.s : begin(this.land, set.duo ? DUO : myRice(m), set.duo ? DUO : this.land.rice); this.past = run ? run.past : []; this.stage = new Stage(ctx, this.land, set.part, this.s.at); this.piles = [new Pile(ctx, 0), new Pile(ctx, 1)];
    const who = this.who(); prepare(ctx, ['pot0', 'pot1', 'nest0', 'nest1', 'bowl0', 'bowl1', 'cloth', 'man', who, 'hand', 'pause', 'book', 'up', 'downward', 'icon-wood', 'icon-clay', 'icon-stone']);
    this.people = [ctx.world.spawn({ x: -585, y: -132, image: 'man', size: { width: 122, height: 150 }, layer: 6 }), ctx.world.spawn({ x: 585, y: -132, image: who, size: { width: 122, height: 150 }, layer: 6 })]; this.pots = [-1, 1].map((q, i) => ctx.world.spawn({ x: q * 566, y: -284, image: `pot${i}`, size: { width: 140, height: 119 }, layer: 12 }));
    const h = (this.hud = new Panel(ctx, 20, 0.3)); this.boards(); h.plate(0, 314, 452, 80, 'board'); for (let i = 0; i < this.land.days; i++) this.pips.push(h.keep(ctx.world.spawn({ x: (i - (this.land.days - 1) / 2) * Math.min(20, 400 / this.land.days), y: 291, shape: { kind: 'circle', radius: 5, color: '#c5b693' }, layer: 24 })));
    const rest = (): void => { if (this.phase !== 'end' && !this.over) this.over = restSheet(ctx, () => { this.over = null; }, () => { m.run = null; keep(ctx); ctx.goto('season', { ...set, run: undefined }); }, () => ctx.goto('road', { duo: !!set.duo })); }; h.button(596, 314, 76, 76, 'side', rest); h.picture(596, 317, 'pause', 40); h.back = rest;
    if (!set.duo) { h.button(-596, 314, 76, 76, 'side', () => this.book()); h.picture(-596, 317, 'book', 46); }
    this.pages = set.year ? Math.min(2, m.pages) : m.pages; this.stage.giant.carry(this.s.load); this.progress(true); if (this.s.left <= this.land.snow) this.stage.snow(); ctx.audio.loop('morning', { volume: 0.6 }); ctx.platform.event('start', { part: set.part + 1, year: set.year ?? 0, duo: !!set.duo }); if (!run && !set.duo) this.say(1, this.w.parts[this.elder()].hello, 4.2); this.morning();
  }
  private pages = 0;
  private elder(): number { return this.set.year ? this.land.elder.habit - 1 : this.set.part; }
  private who(): string { return `e${this.elder() + 1}`; }
  private wait(t: number, fn: () => void): void { this.timers.push({ t, fn }); }
  private book(): void { if (this.over || this.phase === 'end') return; hear(this.ctx, 'tap', { volume: 0.5 }); this.over = bookSheet(this.ctx, this.past, this.pages, () => { this.over = null; }); }
  // ───── what is always to be seen ─────
  private boards(): void { ([this.land.mine, this.land.his] as Need[]).forEach((need, side) => { const n = sum(need), x = side ? 398 : -398, h = this.hud; h.plate(x, 314, 316, 80, 'board'); h.keep(this.ctx.world.spawn({ x, y: 283, shape: { kind: 'rect', width: 270, height: 7, color: side ? PAL.theirs : PAL.mine, radius: 3 }, layer: 22 })); let i = 0; need.forEach((k, m) => { for (let j = 0; j < k; j++, i++) { const X = x + (i - (n - 1) / 2) * 59; const back = h.plate(X, 319, 54, 54, 'slot', 1), a = h.picture(X, 319, `icon-${NAMES[m + 1]}`, 50, 50, 3); a.alpha = 0.5; this.slots[side].push(back, a); } }); }); }
  private progress(first = false): void { ([['mine', 0], ['his', 1]] as const).forEach(([key, side]) => { const need = this.land[key], left = this.s[key]; let i = 0; need.forEach((k, m) => { for (let j = 0; j < k; j++, i++) { const on = j < k - left[m], a = this.slots[side][i * 2 + 1]; if (on && a.alpha < 1) { a.alpha = 1; const b = this.hud.plate(a.x, 319, 54, 54, 'done', 2); if (!first) { b.scaleX = b.scaleY = 1.5; void b.tween({ scaleX: 1, scaleY: 1 }, 0.35, 'out'); } } } }); if (!first || sum(left) < sum(need)) this.stage.built(side, 1 - sum(left) / sum(need)); }); }
  private pots2(): void { this.piles[0].set(this.s.rice[0]); this.piles[1].set(this.s.rice[1]); for (const t of this.potText) t.kill(); this.potText = this.s.rice.map((n, i) => this.ctx.world.spawn({ x: i ? 566 : -566, y: -307, text: { text: `${n}`, size: 34, font: 'text', color: i ? '#fffaf0' : PAL.ink, align: 'center' }, layer: 14 })); }
  private potText: Actor[] = [];
  private tell(t: string): void { if (t === this.hintText && this.hint) return; this.hintText = t; this.hint?.close(); this.hint = null; if (!t) return; const p = (this.hint = new Panel(this.ctx, 30, 0)), a = p.text(0, -149, t, 29, { color: PAL.ink, fit: 820 }); p.plate(0, -150, a.width + 56, 54, 'slip', 1); }
  private say(side: 0 | 1, t: string, sec = 3.4): void { this.bubble?.close(); const p = (this.bubble = new Panel(this.ctx, 34, 0)), at = side ? 398 : -398, gx = this.stage.giant.x, x = Math.abs(gx - at) < 320 ? gx + (side ? -330 : 330) : at, a = p.text(x, 204, t, 27, { color: PAL.ink, width: 366 }); const high = Math.max(56, a.height + 30); p.plate(x, 204, Math.min(420, a.width + 50), high, 'slip', 1); this.bubbleLeft = sec; hear(this.ctx, 'talk', { volume: 0.7, rate: side ? 0.8 : 1.15 }); }
  private show(x0: number, y0: number, x1: number, y1: number): void { this.hand ??= this.ctx.world.spawn({ x: x0, y: y0, image: 'hand', size: { width: 66, height: 79 }, layer: 60 }); this.handAt = { x0, y0, x1, y1, t: 0 }; }
  private noHand(): void { this.hand?.kill(); this.hand = null; this.handAt = null; }
  // ───── the morning ─────
  private get max(): number { return this.s.rice[this.side]; }
  private get step(): number { return Math.min(46, 560 / Math.max(1, this.max)); }
  private morning(): void {
    const { s, w, land, set } = this; this.pots2(); this.stage.light([], -1); const end = over(s); if (end !== null) { this.finish(end); return; }
    const n = land.days - s.left + 1; this.dayText?.kill(); this.dayText = this.ctx.world.spawn({ x: 0, y: 325, text: { text: w.day(n), size: 32, font: 'text', color: PAL.ink, align: 'center' }, layer: 25 });
    this.pips.forEach((p, i) => { const day = i + 1, cold = land.days - i <= land.snow; p.kill(); this.pips[i] = this.ctx.world.spawn({ x: p.x, y: 291, shape: { kind: 'circle', radius: day === n ? 8 : 5, color: day < n ? '#8a7f6a' : day === n ? '#d8602c' : cold ? '#86a9c4' : '#d9c79c' }, layer: 24 }); });
    this.put = [0, 0]; this.side = 0; this.stage.giant.look('giant'); if (s.left === land.snow) { this.stage.snow(); hear(this.ctx, 'snow'); this.ctx.audio.loop('wind', { volume: 0.5 }); }
    if (set.duo) { this.hands(0); return; }
    this.snaps.push({ s: JSON.parse(JSON.stringify(s)) as State, n: this.past.length }); if (!this.practice) { this.mem.run = { part: set.part, year: set.year, s, past: this.past }; keep(this.ctx); }
    this.put[1] = theirs(land, this.worth, s, land.elder, this.past, this.rnd); this.log.push(`day ${n}: written ${this.put[1]}`); this.bid(); const first = set.part === 0 && !set.year;
    if (first && n === 1) this.show(-560, -290, ROW + 46 * 2.4, -306); if (first && this.past.length === 1 && this.past[0].led === 0 && once(this.ctx, 'ran')) this.say(0, w.ran, 5); else if (s.left === land.snow && once(this.ctx, 'snow')) this.say(0, w.snow, 5); else if (n === 1 && set.part === 1 && once(this.ctx, 'same')) this.wait(4.4, () => this.say(0, w.second)); else if (n === 1 && set.part === 3 && once(this.ctx, 'stone')) this.wait(4.4, () => this.say(0, w.stone)); else if (n === 2 && set.part === 1 && once(this.ctx, 'worth')) this.say(0, w.worthHow, 7);
    else if (sum(s.his) === 1 && s.load && lacks(s.his, s.load) && reach(land, s).includes(6)) this.say(0, w.lastTheirs); else if (sum(s.mine) === 1 && s.load && lacks(s.mine, s.load) && reach(land, s).includes(0)) this.say(0, w.last); else if (n > 3 && n % 6 === 4 && this.rnd() < 0.5) this.say(0, w.man[Math.floor(this.rnd() * w.man.length)]);
  }
  /** Two people at one table: the curtain falls between them. */
  private hands(side: 0 | 1): void { this.phase = 'hand'; prepare(this.ctx, ['curtain']); this.tell(''); this.clear(); const p = (this.over = new Panel(this.ctx, 70, 0.3)); p.picture(0, 0, 'curtain', 1680, 960, 0); p.picture(side ? 330 : -330, 20, side ? this.who() : 'man', 230, 283); p.plate(side ? -110 : 110, 90, 640, 170, 'sheet', 3); p.text(side ? -110 : 110, 92, this.w.handTo[side], 34, { color: PAL.ink, width: 560 }); p.button(side ? -110 : 110, -90, 320, 100, 'main', () => { p.close(); this.over = null; this.side = side; this.bid(); }, this.w.ready, 38); }
  private clear(): void { for (const a of [...this.row, ...this.other]) a.kill(); this.row = []; this.other = []; this.cloth?.kill(); this.cloth = null; this.count?.kill(); this.count = null; this.go?.kill(); this.go = null; this.table?.close(); this.table = null; }
  private bid(): void {
    this.phase = 'bid'; this.clear(); this.go = null; const { w, ctx } = this, p = (this.table = new Panel(ctx, 26, 0.25)); this.cloth = ctx.world.spawn({ x: 186, y: -216, image: 'cloth', size: { width: 380, height: 88 }, layer: 18 });
    p.button(-338, -214, 66, 62, 'side', () => this.setBid(this.put[this.side] - 1), '−', 40); p.button(-196, -214, 66, 62, 'side', () => this.setBid(this.put[this.side] + 1), '+', 40); const late = this.set.part > 1 || this.set.year || this.land.days - this.s.left > 0;
    if (!this.set.duo && this.set.part + (this.set.year ? 1 : 0) > 0 && late) { const price = this.worth.price(this.s), g = guess(this.pages), lo = Math.max(0, Math.round(price * (1 - 2 * g * this.range01()))), hi = Math.max(lo + 1, Math.round(lo + 2 * g * price)); const x0 = ROW + (Math.max(0, lo - 1)) * this.step, x1 = ROW + Math.min(this.max, hi) * this.step; if (this.max > 0 && x1 > x0) p.keep(ctx.world.spawn({ x: (x0 + x1) / 2, y: -303, shape: { kind: 'rect', width: x1 - x0 + 8, height: 74, color: '#f0c24fb0', radius: 16 }, layer: 9 })); const last = this.past[this.past.length - 1], up = this.pages >= 5 && last ? (price > last.price + 0.7 ? 'up' : price < last.price - 0.7 ? 'downward' : '') : ''; p.plate(-83, -214, 154, 58, 'slip', 1); p.text(up ? -99 : -83, -213, w.worth(lo, hi), 26, { color: PAL.ink, fit: up ? 108 : 138 }); if (up) p.picture(-25, -213, up, 28); }
    if (this.set.duo) this.tell(w.duoBid[this.side]); else if (this.land.days - this.s.left < 2 || this.set.part === 0) this.tell(pick(ctx, w.bowls)); else this.tell(''); this.setBid(0, true);
  }
  private range01(): number { this.range = this.rnd(); return this.range; }
  private setBid(n: number, quiet = false): void {
    if (this.phase !== 'bid') return; n = Math.max(0, Math.min(this.max, n)); const old = this.put[this.side]; if (n === old && !quiet) return; this.put[this.side] = n; if (!quiet) hear(this.ctx, n > old ? 'bowl' : 'back', { volume: 0.7, rate: 0.9 + Math.min(20, n) * 0.02 }); while (this.row.length > n) this.row.pop()!.kill();
    while (this.row.length < n) { const i = this.row.length, a = this.ctx.world.spawn({ x: ROW + (i + 0.5) * this.step, y: -306, image: `bowl${this.side}`, size: { width: 50, height: 50 }, layer: 15 + i * 0.01 }); a.y = -296; void a.tween({ y: -306 }, 0.12, 'out'); this.row.push(a); }
    this.count?.kill(); this.count = this.ctx.world.spawn({ x: -267, y: -214, text: { text: `${n}`, size: 46, font: 'text', color: '#fffaf0', align: 'center' }, layer: 30 }); const kind = n ? 'main' : 'tab', label = this.set.duo ? this.w.cover : n ? this.w.uncover : this.w.none; if (this.goKind !== kind + label || quiet) { this.goKind = kind + label; const p = this.table!; if (this.goButton) { const i = p.buttons.indexOf(this.goButton); if (i >= 0) { p.buttons.splice(i, 1); for (const a of this.goButton.parts) p.drop(a); } } this.goButton = p.button(302, -304, 184, 84, kind, () => this.done(), label, 34); }
    this.piles[this.side].set(this.s.rice[this.side] - n); if (!quiet && this.handAt && n) { this.noHand(); this.tell(''); }
  }
  private goKind = ''; private goButton: ReturnType<Panel['button']> | null = null;
  private done(): void { if (this.phase !== 'bid') return; this.noHand(); if (this.set.duo && this.side === 0) { this.hands(1); return; } if (this.set.duo) { const mine = this.put[0]; this.clear(); this.side = 0; for (let i = 0; i < mine; i++) this.row.push(this.ctx.world.spawn({ x: ROW + (i + 0.5) * this.step, y: -306, image: 'bowl0', size: { width: 50, height: 50 }, layer: 15 + i * 0.01 })); this.cloth = this.ctx.world.spawn({ x: 186, y: -216, image: 'cloth', size: { width: 380, height: 88 }, layer: 18 }); } this.uncover(); }
  // ───── both open ─────
  private uncover(): void {
    this.phase = 'show'; this.tell(''); this.table?.close(); this.table = null; this.goButton = null; const [mine, his] = this.put, { ctx, w } = this, step = Math.min(40, 330 / Math.max(1, his)); this.log.push(`uncovered ${mine} against ${his}`); hear(ctx, 'cloth');
    for (let i = 0; i < his; i++) this.other.push(ctx.world.spawn({ x: 352 - i * step, y: -218, image: 'bowl1', size: { width: 50, height: 50 }, layer: 16 - i * 0.01 })); const c = this.cloth!; void c.tween({ y: -120, alpha: 0 }, 0.45, 'out'); this.piles[1].set(this.s.rice[1] - his);
    const o = open(this.s, mine, his), price = this.worth.price(this.s); this.past.push({ mine, his, price, led: o.led }); const big = (x: number, y: number, n: number, on: boolean): void => { const a = ctx.world.spawn({ x, y, text: { text: `${n}`, size: 62, font: 'text', color: on ? '#fff3c4' : '#e6d6bd', align: 'center' }, layer: 30 }); a.scaleX = a.scaleY = 0.4; void a.tween({ scaleX: on ? 1.15 : 0.85, scaleY: on ? 1.15 : 0.85 }, 0.25, 'out'); this.wait(1.6, () => a.kill()); };
    this.count?.kill(); this.count = null; this.wait(0.35, () => { big(-267, -214, mine, o.led === 0); big(Math.max(-20, 352 - his * step - 34), -216, his, o.led === 1); if (mine === his && mine) this.tell(o.led ? w.tieTheirs : w.tieMine); hear(ctx, o.led === 0 || this.set.duo ? 'win' : o.led === 1 ? 'aw' : 'snore', { volume: 0.9 }); });
    this.wait(1.25, () => {
      // The winner's rice walks over the table to the other pot, the loser takes his bowls back.
      const side = o.led, move = (a: Actor[], x: number): void => a.forEach((q, i) => { void q.tween({ x: x + (i % 3) * 10 - 10, y: -262 }, 0.5 + Math.min(0.3, i * 0.02), 'in-out'); }); if (side >= 0) { move(this.row, side === 0 ? 540 : -540); move(this.other, side === 1 ? -540 : 540); if (this.put[side as 0 | 1]) hear(ctx, 'pour'); }
      this.wait(0.85, () => { this.clear(); this.s = { ...this.s, rice: o.rice }; this.pots2(); if (side < 0) { this.tell(w.nobody); this.go2(stroll(this.land, this.s), 2); return; } this.lead(side as 0 | 1); });
    });
  }
  // ───── leading him ─────
  private lead(side: 0 | 1): void {
    const { s, w } = this; this.stage.giant.look('giant-glad'); this.wait(0.7, () => { if (this.phase !== 'end') this.stage.giant.look('giant'); }); if (side === 1 && !this.set.duo) { this.tell(w.theyLead(w.parts[this.elder()].elder)); const like = this.land.elder.habit === 8 ? 4 : -1; this.wait(0.6, () => this.go2(this.worth.best(s, false, like), 1)); return; }
    this.phase = 'lead'; this.side = side; this.cells = reach(this.land, s); this.sel = this.set.duo ? s.at : this.worth.best(s, true); if (!this.set.duo && this.set.part > 0) this.sel = s.at; this.stage.light(this.cells, this.sel); this.stickOld = 0; this.pull = false; const first = this.set.part === 0 && !this.set.year && this.past.length < 4; this.tell(first && !s.load && this.past.length === 1 ? w.first : first ? w.carry : pick(this.ctx, w.lead)); if (first) this.show(cellX(s.at), -40, cellX(this.worth.best(s, true)), -40); else if (this.set.part < 3) this.wait(2.2, () => { if (this.phase === 'lead' && !this.pull) this.will(); });
  }
  /** Says what would happen at the chosen place. */
  private will(): void { const { s, w, sel } = this, need = this.side ? s.his : s.mine, m: Mat = s.load || matAt(this.land, sel), name = w.mats[m - 1]; const yard = sel === (this.side ? 6 : 0); this.tell(s.load ? (yard ? (lacks(need, m) ? w.bring(name) : w.spare(name)) : sel === s.at ? w.stand : w.rest) : m && lacks(need, m) ? w.take(name) : sel === s.at ? w.stand : w.rest); }
  private choose(c: number): void { if (c === this.sel || !this.cells.includes(c)) return; this.sel = c; this.stage.light(this.cells, c); hear(this.ctx, 'tap', { volume: 0.4, rate: 0.9 + c * 0.04 }); this.will(); }
  private go2(to: number, led: 0 | 1 | 2): void {
    this.phase = 'walk'; this.noHand(); this.stage.light([], -1); const { ctx } = this, far = Math.abs(to - this.s.at), g = this.stage.giant; if (led === 0 || this.set.duo) this.tell(''); if (!far && led === 2 && this.s.load) { g.look('giant-shut'); hear(ctx, 'snore'); } else hear(ctx, 'hum', { volume: 0.5 });
    g.walk(cellX(to), 0.55 + far * 0.42, () => { const r = walk(this.land, this.s, to, led); r.state.tie = led === 2 ? this.s.tie : led ? 0 : 1; this.s = r.state; if (r.took) { g.carry(r.took); hear(ctx, 'lift'); } if (r.gave) { g.carry(0); hear(ctx, 'drop'); if (r.spare) this.stage.spare(to ? 1 : 0, r.gave); else { this.progress(); hear(ctx, 'win', { volume: 0.6, rate: to && !this.set.duo ? 0.8 : 1 }); } } this.wait(r.took || r.gave ? 0.8 : 0.35, () => this.morning()); });
  }
  // ───── the end ─────
  private finish(end: number): void {
    this.phase = 'end'; this.tell(''); this.bubble?.close(); this.bubble = null; const { s, w, mem: m, set, ctx } = this, a = sum(s.mine), b = sum(s.his), built = !a || !b, win = end === 1, i = set.part; ctx.platform.event(win ? 'clear' : 'fail', { part: i + 1, year: set.year ?? 0, day: this.past.length }); if (!this.practice) m.run = null;
    const why = built ? undefined : set.duo ? undefined : a < b ? w.fewer : a > b ? w.more : end === 1 ? w.richer : end === 0 ? w.poorer : w.even, end1: Parameters<typeof endSheet>[1] = { win: win || !!set.duo, head: '', why, past: this.past, days: this.land.days, left: s.rice[0], keep: Math.ceil(myRice(m) / 2), sealed: false, grain: 0 }; const buttons: [string, string, () => void][] = [], out = (): void => ctx.goto('road', { duo: !!set.duo });
    if (set.duo) { end1.duo = true; end1.head = end === 0.5 ? w.even : w.duoWin[win ? 0 : 1]; buttons.push(['side', w.road, out], ['main', w.resume, () => ctx.goto('season', { part: i, duo: true })]); }
    else if (set.year) { end1.head = win ? w.yearNow(set.year) : w.lost[(set.year + 1) % 4]; if (!this.practice) { if (win) { m.streak = set.year; m.best = Math.max(m.best, set.year); end1.grain = 30; } else { m.streak = 0; m.yearSeed += 977; end1.grain = 10; } m.grain += end1.grain; } end1.note = w.yearBest(m.best); buttons.push(['side', w.road, out], ['main', w.year, () => ctx.goto('season', { part: Math.floor(Math.random() * 12), year: m.streak + 1 })]); }
    else { const again = m.done.includes(i); end1.head = win ? w.won[i % 4] : w.lost[this.past.length % 4]; end1.sealed = m.seals.includes(i); if (this.practice) end1.note = w.practice; else { end1.grain = win ? prize(i, again) : comfort(i); m.grain += end1.grain; if (win) { if (!again) m.done.push(i); if (s.rice[0] >= end1.keep && !end1.sealed) { m.seals.push(i); end1.sealed = true; } } } buttons.push(['side', w.road, out]); if (!win) { const at = this.past.reduce((q, d, k) => (d.price > this.past[q].price ? k : q), 0), snap = this.snaps.find((q) => q.n === at); if (snap) buttons.push(['side', w.from(at + 1), () => this.back(at)]); buttons.push(['main', w.start, () => ctx.goto('season', { part: i })]); } else if (i < 11) buttons.push(['main', w.next, () => ctx.goto('season', { part: i + 1 })]); else buttons.push(['main', w.stroll, () => ctx.goto('stroll')]); }
    keep(ctx); this.stage.giant.look(win || set.duo ? 'giant-glad' : 'giant-shut'); this.wait(0.5, () => hear(ctx, win || set.duo ? 'built' : 'over')); if (!set.duo) this.say(1, win ? w.parts[this.elder()].bye : w.giant[2], 9); this.people.forEach((p, k) => { if (win === !k && !set.duo) void p.tween({ y: p.y + 24 }, 0.3, 'out').then(() => p.tween({ y: p.y - 24 }, 0.3, 'in')); });
    this.wait(built ? 2.6 : 2, () => { this.bubble?.close(); this.bubble = null; if (end1.grain) hear(ctx, 'grain'); ctx.platform.mayLeave(true); this.over = endSheet(ctx, end1, buttons); });
  }
  /** Goes back to one morning of a lost season, only to try it another way. */
  private back(at: number): void { const snap = this.snaps.find((q) => q.n === at)!; this.over?.close(); this.over = null; this.ctx.platform.mayLeave(false); this.practice = true; this.s = JSON.parse(JSON.stringify(snap.s)) as State; this.past = this.past.slice(0, at); this.snaps = this.snaps.filter((q) => q.n < at); const g = this.stage.giant; g.x = cellX(this.s.at); g.look('giant'); g.carry(this.s.load); for (const p of [0, 1]) { this.slots[p].forEach((a, i) => { if (i % 2) a.alpha = 0.5; }); this.stage.built(p as 0 | 1, 0); } for (const a of this.hud.all.filter((q) => q.layer === 22 && Math.abs(q.width - 54) < 2)) a.visible = false; this.progress(true); this.say(0, this.w.practice); this.morning(); }
  // ───── hands ─────
  update(dt: number): void {
    this.stage.update(dt); for (const t of [...this.timers]) if ((t.t -= dt) <= 0) { this.timers.splice(this.timers.indexOf(t), 1); t.fn(); } if (this.bubble && (this.bubbleLeft -= dt) < 0) { this.bubble.close(); this.bubble = null; } if (this.over) { this.over.update(dt); return; }
    if (this.handAt && this.hand) { const h = this.handAt; h.t += dt; const u = h.t % 2.6, t = Math.min(1, Math.max(0, (u - 0.4) / 1.3)), e = t * t * (3 - 2 * t); this.hand.x = h.x0 + (h.x1 - h.x0) * e + 10; this.hand.y = h.y0 + (h.y1 - h.y0) * e - 26; this.hand.alpha = u < 0.3 ? u / 0.3 : u > 2.2 ? Math.max(0, (2.6 - u) / 0.4) : 1; }
    const { input } = this.ctx, p = input.pointer; this.hud.update0(dt); if (p.pressed && this.hud.press(p.x, p.y)) return; if (input.pressed('pause')) { this.hud.back?.(); return; } if (input.pressed('book') && !this.set.duo) { this.book(); return; } if (this.phase === 'bid') this.bidding(dt); else if (this.phase === 'lead') this.leading();
  }
  private bidding(dt: number): void {
    const { input } = this.ctx, p = input.pointer, t = this.table!, now = this.put[this.side], at = (x: number): number => (x < ROW - 14 ? 0 : Math.round((x - ROW) / this.step + 0.5)); t.update0(dt); if (p.pressed) { if (t.press(p.x, p.y)) return; if (Math.abs(p.x + 566) < 80 && Math.abs(p.y + 284) < 80) { this.drag = 'pot'; this.from = p.x; } else if (p.y < -252 && p.x > -520 && p.x < 205) { this.drag = 'row'; this.setBid(at(p.x)); } }
    if (this.drag) { if (p.down) { if (this.drag === 'pot' && p.x - this.from > 40) this.drag = 'row'; if (this.drag === 'row') this.setBid(at(Math.min(200, p.x))); } else { if (this.drag === 'pot') this.setBid(now + 1); this.drag = null; } return; }
    const x = input.stick('move').x, d = x > 0.5 ? 1 : x < -0.5 ? -1 : 0; if (d && d !== this.stickOld) { this.setBid(now + d); this.hold = 0.35; } else if (d && (this.hold -= dt) < 0) { this.setBid(now + d); this.hold = 0.08; } this.stickOld = d; if (input.pressed('ok') && t.open) { hear(this.ctx, 'tap', { volume: 0.6 }); this.done(); } else if (input.pressed('back')) this.setBid(0);
  }
  private leading(): void {
    const { input } = this.ctx, p = input.pointer, near = (x: number): number => this.cells.reduce((a, c) => (Math.abs(cellX(c) - x) < Math.abs(cellX(a) - x) ? c : a), this.cells[0]); if (p.pressed && p.y > -200 && p.y < 260) { this.pull = true; this.from = p.x; if (Math.abs(p.x - cellX(this.s.at)) > 90) this.choose(near(p.x)); this.noHand(); return; }
    if (this.pull) { if (p.down) { if (Math.abs(p.x - this.from) > 20) this.choose(near(p.x)); this.moved = Math.max(this.moved, Math.abs(p.x - this.from)); } else { this.pull = false; const stay = this.sel === this.s.at && this.moved < 20; this.moved = 0; if (stay && !this.sure) { this.sure = true; this.will(); return; } this.sure = false; this.go2(this.sel, this.side); } return; }
    const x = input.stick('move').x, d = x > 0.5 ? 1 : x < -0.5 ? -1 : 0; if (d && d !== this.stickOld) this.choose(this.sel + d); this.stickOld = d; if (input.pressed('ok')) this.go2(this.sel, this.side);
  }
  private moved = 0; private sure = false;
}
