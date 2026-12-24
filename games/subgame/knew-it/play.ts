// A sitting: two or three games against one person. Every round one writes and one sets; what is written lies on the table
// before the other may choose, in the picture and in the program.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, type Mood } from './art';
import { Heap, L, Scene, TOOL_LIST, type Mode, type Note } from './common';
import { passer, PEOPLE } from './people';
import { empty, full, learn, mind, pair, put, ranked, sets, writes, type Board, type Person, type Side } from './rules';
import { hear } from './sounds';
import { ease, easeBack, easeOut } from './stage';
import { ALL, PASSER, TOOLS, VOICES, type Line } from './words';

interface Piece { stone: Actor; at: number; k: number }
export const personOf = (mode: Mode, n: number): Person => mode === 'pass' ? passer(n) : PEOPLE[n];

class Table {
  private readonly ctx: Ctx; private readonly who: Person; private readonly duo: boolean; private readonly face: number; private b: Board; private cell: number; private portrait: Actor | null = null;
  private pieces: Piece[] = []; private holes = new Heap(); private marks = new Heap(); private under = new Heap(); private bubble = new Heap(); private bar = new Heap(); private pile: Actor[] = []; private sheet: Heap | null = null; private open = false; private turn = 0; private said = { hit: 0, caught: 0, miss: 0 };
  /** What a press on a place does now. */
  private take: ((at: number) => void) | null = null; private done: (() => void) | null = null; private tool: (() => void) | null = null;

  constructor(readonly s: Scene) {
    const { ctx, art, kept } = s, g = kept.game!; this.ctx = ctx; this.duo = g.mode === 'duo'; this.who = personOf(g.mode, g.n); this.face = g.mode === 'pass' ? 100 + g.n : this.duo ? 14 : g.n; const t = this.who.table; this.b = g.board ?? empty(t, g.first); this.cell = Math.min(148, 688 / t.w, 594 / t.h);
    s.pic(art.get(g.n % 2 ? 'hall' : 'room'), 0, 0, L.sky, { width: 720, height: 1280 }); this.portrait = s.pic(art.get(`f${this.face}-calm`), -186, 408, L.floor, { width: 300, height: 340 }); s.box(0, 160, 720, 156, C.coral, L.floor + 1); if (kept.set >= 0) s.pic(art.get('set-' + kept.set), 306, 284, L.floor + 2, { width: 84, height: 98 });
    for (let i = 0; i < t.w * t.h; i++) { if (t.holes.includes(i)) continue; const [x, y] = this.spot(i); s.pic(art.get((i + Math.floor(i / t.w)) % 2 && (t.w % 2 === 0) || t.w % 2 && i % 2 ? 'cell-b' : 'cell'), x, y, L.mark, { width: this.cell, height: this.cell }); }
    ctx.platform.mayLeave(false); s.onBack = () => this.pause(); s.each(() => { if (s.deep || !this.open) return; if (ctx.input.pressed('book')) this.book(); else if (ctx.input.pressed('tool')) this.tool?.(); }); s.warm(['boom', 'cross', 'pick', `f${this.face}-glad`, `f${this.face}-sour`, 'gone', 'book', ...TOOL_LIST]); this.top(); void this.evening();
  }
  private get g() { return this.s.kept.game!; }
  private spot(i: number): [number, number] { const { w, h } = this.who.table; return [(i % w - (w - 1) / 2) * this.cell, -72 + ((h - 1) / 2 - Math.floor(i / w)) * this.cell]; }
  private mood(m: Mood): void { if (!this.duo) this.portrait?.setImage(this.s.art.get(`f${this.face}-${m}`)); }
  private name(): string { return this.duo ? this.s.word('duo') : this.g.mode === 'pass' ? this.s.word('passers') : this.s.line(VOICES[this.g.n].name); }
  private top(): void {
    const { s, bar, g } = this, { art } = s; bar.clear(); bar.add(s.button({ x: -308, y: 590, w: 80, h: 76, icon: art.get('bars'), iconSize: 42, layer: L.hud, tag: 'pause', go: () => this.pause() })); bar.add(s.sign(130, 590, this.name(), 44, C.dark, L.hud, { line: C.paper, width: 9 }));
    [0, 1].forEach((side) => { for (let i = 0; i < 2; i++) { const on = g.score[side] > i, x = (side ? 172 : 88) + (side ? i : -i) * 58; bar.add(s.pic(art.get(on ? side ? 'they' : 'you' : side ? 'pip-they' : 'pip-you'), x, 520, L.hud, { width: 56, height: 56 })); } });
  }
  private speak(t: string): void { const { s, bubble } = this; bubble.clear(); if (!t) return; const w = s.wrapped(t, 28, 330), h = w.split('\n').length * 38 + 34; bubble.add(s.plate('bubble', 160, 408, 384, h, L.hud - 2)); bubble.add(s.text(160, 408, w, 28, C.ink, L.hud - 1)); }
  private tell(t: string): void { this.under.clear(); if (t) for (const a of this.s.tag(0, -432, t, 28, L.hud)) this.under.add(a); }
  private pick(list: Line[], k: 'hit' | 'caught' | 'miss'): string { return this.s.line(list[this.said[k]++ % list.length]); }

  // ───────── the evening ─────────

  private async evening(): Promise<void> {
    const { s, ctx } = this; if (!this.g.begun) { if (!this.duo && (this.g.n > 0 || this.g.mode === 'pass')) await this.hello(); this.g.begun = true; s.save(); ctx.platform.event('level_start', { level: this.g.n + 1, mode: this.g.mode }); }
    if (!this.duo) this.speak(this.g.mode === 'pass' ? s.line(PASSER.hello[this.g.n % PASSER.hello.length]) : s.line(VOICES[this.g.n].hello));
    for (;;) {
      const g = this.g; this.b = g.board ?? empty(this.who.table, g.first); g.board = this.b; this.draw(); s.save(); this.top();
      while (!this.b.won && !full(this.b)) { if (this.duo) await this.both(); else if (this.b.turn === 1) await this.mine(); else await this.theirs(); g.board = this.b; s.save(); }
      await this.finish(); if (g.score[0] > 1 || g.score[1] > 1) { void this.over(); return; }
    }
  }
  private draw(): void { for (const p of this.pieces) p.stone.kill(); this.pieces = []; this.holes.clear(); this.b.c.forEach((c, i) => { if (c === 1 || c === 2) this.stone(i, c); if (c === 3) this.hole(i); }); for (const l of this.b.log) if (l.by === 2 && !this.duo && this.b.c[l.at] !== 3) this.rank(l.at, l.rank); }
  private hole(i: number): void { const [x, y] = this.spot(i); this.holes.add(this.s.pic(this.s.art.get('gone'), x, y, L.mark + 1, { width: this.cell, height: this.cell })); }
  private stone(i: number, side: Side): Piece { const [x, y] = this.spot(i), z = this.cell * 0.86, a = this.s.pic(this.s.art.get(side === 1 ? 'you' : 'they'), x, y, L.body, { width: z, height: z }), p = { stone: a, at: i, k: 1 }; this.pieces.push(p); return p; }
  /** His stones keep the number of the place he took: that is what one reads him by. */
  private rank(i: number, n: number): void { if (n > 9) return; const [x, y] = this.spot(i), d = this.cell * 0.32; this.holes.add(this.s.dot(x + d, y - d, 17, C.ink, L.body + 1)); this.holes.add(this.s.text(x + d, y - d, String(n), 25, C.paper, L.body + 2)); }
  private numbers(side: Side): void { ranked(this.b, side).slice(0, 3).forEach((p, i) => { const [x, y] = this.spot(p); this.marks.add(this.s.sign(x, y, String(i + 1), this.cell * 0.46, side === 1 ? '#c98a00' : C.blue, L.mark + 2)); }); }

  /** Lets the player choose `n` places; the second press on the same place, or the button, settles it. */
  private choose(n: number, how: 'put' | 'slip', side: Side, o: { ask?: number[]; more?: boolean } = {}): Promise<number[]> {
    const { s } = this, { art } = s; let got: number[] = [], ghosts = new Heap(), bar = new Heap(); n = Math.min(n, this.b.c.filter((c) => !c).length); this.open = true; const turn = ++this.turn; this.b.c.forEach((c, i) => { if (c) return; const [x, y] = this.spot(i); s.spot({ x: x, y: y, w: this.cell, h: this.cell, layer: L.mark, tag: 'c' + i, alive: () => this.open && this.turn === turn, go: () => this.take?.(i) }); });
    return new Promise((ok) => {
      const settle = (): void => { if (got.length < n) return; this.open = false; this.take = this.done = this.tool = null; ghosts.clear(); bar.clear(); this.marks.clear(); hear(this.ctx, how === 'put' ? 'put' : 'write', { volume: 0.5 }); ok(got); };
      const show = (): void => {
        ghosts.clear(); for (const p of got) { const [x, y] = this.spot(p), z = this.cell; ghosts.add(s.pic(art.get('pick'), x, y, L.air, { width: z, height: z })); const a = ghosts.add(s.pic(art.get(how === 'put' ? side === 1 ? 'you' : 'they' : 'mine'), x, y, L.air - 1, how === 'put' ? { width: z * 0.86, height: z * 0.86 } : { width: z * 0.94, height: z * 0.75 })); a.alpha = how === 'put' ? 0.8 : 1; void s.run(0.16, (k) => { if (a.alive) a.scaleX = a.scaleY = 0.7 + 0.3 * easeBack(k); }); }
        bar.clear(); if (!this.duo && this.g.log.length) bar.add(s.button({ x: -298, y: -568, w: 104, h: 104, icon: art.get('book'), iconSize: 80, layer: L.hud, tag: 'book', go: () => this.book() }));
        if (got.length) bar.add(s.button({ x: 4, y: -568, w: 450, h: 104, kind: got.length < n ? 'blue' : 'main', label: got.length < n ? s.word('left', n - got.length) : s.word(how === 'put' ? 'putYes' : 'writeYes'), size: 36, layer: L.hud, tag: 'sure', go: settle }));
        const g = this.g, free = !g.used && !this.duo; this.tool = null; if (free && g.tool === 'ask' && o.ask) this.tool = () => { if (!got.length) { this.tell(s.word('askQ')); return; } g.used = true; const yes = o.ask!.includes(got[0]); this.speak(s.word(yes ? 'yes' : 'no')); hear(this.ctx, yes ? 'caught' : 'talk', { volume: 0.45 }); s.save(); show(); }; if (free && g.tool === 'more' && o.more) this.tool = () => { g.used = true; n = Math.min(n + 2, this.b.c.filter((c) => !c).length); hear(this.ctx, 'page', { volume: 0.5 }); s.save(); show(); };
        if (this.tool) bar.add(s.button({ x: 298, y: -568, w: 104, h: 104, icon: art.get(g.tool), iconSize: 80, layer: L.hud, tag: 'tool', go: () => this.tool?.() }));
      };
      this.take = (at) => { if (got.includes(at)) { if (n === 1) { settle(); return; } got = got.filter((p) => p !== at); } else { got.push(at); if (got.length > n) got.shift(); } hear(this.ctx, 'tap', { volume: 0.5 }); show(); }; this.done = settle; show(); s.lead('c' + ranked(this.b, side)[0]);
    });
  }

  private async mine(): Promise<void> {
    const { s, b, g } = this, { kept } = s, dice = (): number => this.ctx.random.next(), m = g.mind, twice = m.mine.length > 1 && m.mine[m.mine.length - 1] === m.mine[m.mine.length - 2]; if (twice) this.speak(s.line(ALL.again));
    const slips = writes(b, this.who, m, dice); await this.lay(slips.length, 'slip'); const first = !kept.told.includes('t1'), losses = g.mode === 'pass' ? kept.lossP[g.n] ?? 0 : kept.loss[g.n] ?? 0;
    this.tell(s.word(first ? 't1' : !kept.told.includes('t3') ? 't3' : losses > 2 ? 'marks' : 'put')); let hand: Actor | null = null; const near = ranked(b, 1)[0];
    if (first) { const [x, y] = this.spot(near); hand = s.pic(s.art.get('finger'), x + 26, y - 50, L.tip, { width: 81, height: 99 }); let t = 0; s.each((dt) => { t += dt; hand!.y = y - 52 - 14 * Math.abs(Math.sin(t * 2)); }, () => !!hand?.alive); s.tell('t1'); this.ctx.platform.event('tutorial_begin'); } else { this.numbers(1); s.tell('t3'); }
    if (losses > 2) for (const p of pair(b, slips, dice)) { const [x, y] = this.spot(p); this.marks.add(s.pic(s.art.get('pick'), x, y, L.mark + 1, { width: this.cell * 0.94, height: this.cell * 0.94 })).alpha = 0.6; }
    const [at] = await this.choose(1, 'put', 1, { ask: slips }); hand?.kill(); this.tell(''); await this.settle(at, slips, 1);
  }
  private async theirs(): Promise<void> {
    const { s, b, g } = this, { kept } = s, k = this.who.table.slips, first = !kept.told.includes('t2'), next: [string, string] | null = k === 2 && !kept.told.includes('t5') ? ['t5', 't5'] : k === 3 && !kept.told.includes('t6') ? ['t6', 't6'] : !first && !kept.told.includes('t4') ? ['t4', 't4'] : null;
    this.tell(s.word(first ? 't2' : next ? next[0] as 't4' : 'write')); s.tell(first ? 't2' : next ? next[1] : 't2'); this.numbers(2); this.mood('calm');
    const a = sets(b, this.who, g.mind, () => this.ctx.random.next()), slips = await this.choose(k, 'slip', 2, { more: true }); this.tell(s.word('they')); await this.lay(slips.length, 'mine', slips); await s.wait(0.45); hear(this.ctx, 'put', { volume: 0.55, rate: 0.85 }); this.tell(''); await this.settle(a.at, slips, 2);
  }
  /** Two people at one screen: whoever has set a stone writes the next slip, and then hands the thing over once. */
  private async both(): Promise<void> {
    const { s, b, g } = this, side = b.turn, other = (3 - side) as Side; if (!g.wait.length) { await this.cloth(other); this.tell(s.word('write2')); g.wait = await this.choose(this.who.table.slips, 'slip', side); this.tell(''); s.save(); }
    await this.cloth(side); await this.lay(g.wait.length, 'slip'); this.tell(s.word('put2')); const [at] = await this.choose(1, 'put', side); this.tell(''); await this.settle(at, g.wait, side); g.wait = []; if (this.b.won || full(this.b)) return;
    this.tell(s.word('write2')); g.wait = await this.choose(this.who.table.slips, 'slip', other); this.tell('');
  }
  private cloth(side: Side): Promise<void> {
    const { s } = this, h = new Heap(); s.deep = 2; h.add(s.pic(s.art.get('cloth'), 0, 0, L.top, { width: 760, height: 1320 })); h.add(s.pic(s.art.get(side === 1 ? 'you' : 'they'), 0, 250, L.top + 1, { width: 240, height: 240 })); h.add(s.sign(0, 60, s.word('pass'), 66, C.sun, L.top + 1, { line: C.dark, width: 12 })); for (const a of s.tag(0, -90, s.word('passIs', s.word(side === 1 ? 'round' : 'square')), 31, L.top + 1, 'paper', 640)) h.add(a);
    return new Promise((ok) => { h.add(s.button({ x: 0, y: -360, w: 440, h: 132, label: s.word('lift'), size: 44, kind: 'main', layer: L.top + 1, tag: 'lift', go: () => { hear(this.ctx, 'page', { volume: 0.5 }); h.clear(); s.deep = 0; ok(); } })); s.lead('lift'); });
  }

  // ───────── the slip ─────────

  /** The written slips lie face down at the edge of the table. */
  private async lay(n: number, kind: 'slip' | 'mine', from?: number[]): Promise<void> {
    const { s } = this; for (const p of this.pile) p.kill(); this.pile = []; if (kind === 'slip') hear(this.ctx, 'write', { volume: 0.5 });
    for (let i = 0; i < n; i++) { const [x, y] = from ? this.spot(from[i]) : [-120, 330], a = s.pic(s.art.get('slip'), x, y, L.air, { width: 78, height: 62 }), tx = i * 58, ty = 262; this.pile.push(a); void s.run(0.3, (k) => { const q = easeOut(k); a.x = x + (tx - x) * q; a.y = y + (ty - y) * q; a.angle = (1 - q) * 40 + i * 3 - 3; }); } await s.wait(0.34);
  }
  /** A stone is down: the slip flies to its place, one breath, and then it is clear whose stone it is. */
  private async settle(at: number, slips: number[], by: Side): Promise<void> {
    const { s, g, ctx } = this, { art } = s, was = this.b, all = ranked(was, by), n = put(was, at, slips), me = n.log[n.log.length - 1], p = this.stone(at, by), pile = this.pile; this.pile = []; await s.run(0.2, (k) => { p.stone.scaleX = p.stone.scaleY = 1.5 - 0.5 * easeOut(k); }); await s.wait(0.25); hear(ctx, 'page', { volume: 0.5 });
    await Promise.all(slips.map((q, i) => { const a = pile[i], x = a.x, y = a.y, [u, v] = this.spot(q), z = this.cell / 104; return s.run(0.42, (k) => { const e = ease(k); a.x = x + (u - x) * e; a.y = y + (v - y) * e + 70 * Math.sin(k * Math.PI); a.angle = (1 - e) * a.angle; a.scaleX = (1 + (z * 1.2 - 1) * e) * Math.max(0.05, Math.abs(Math.cos(k * Math.PI))); a.scaleY = 1 + (z * 1.2 - 1) * e; if (k > 0.5) a.setImage(art.get('mine')); }, i * 0.08); }));
    await s.wait(0.5); const foe = this.duo ? null : by === 1; g.log.push({ by: by, rank: me.rank, hit: me.hit, slips: slips.map((q) => all.indexOf(q) + 1) }); if (g.log.length > 80) g.log.shift(); if (by === 2) { g.stat[1]++; if (me.hit) g.stat[0]++; } learn(g.mind, me); if (g.mind.burnt.length < 9) g.mind.burnt.push(0);
    if (me.hit) {
      const [x, y] = this.spot(at), boom = s.pic(art.get('boom'), x, y, L.body - 1, { width: this.cell * 1.7, height: this.cell * 1.7 }); void s.run(0.7, (k) => { boom.scaleX = boom.scaleY = 0.3 + 0.7 * easeOut(Math.min(1, k * 2)); boom.alpha = k < 0.6 ? 1 : 1 - (k - 0.6) / 0.4; }).then(() => boom.kill()); hear(ctx, foe === true ? 'caught' : 'knew', { volume: 0.6 });
      for (const a of pile) a.kill(); void s.run(0.36, (k) => { p.stone.scaleX = Math.max(0.04, Math.abs(Math.cos(k * Math.PI))) * (1 + 0.25 * Math.sin(k * Math.PI)); if (k > 0.5) p.stone.setImage(art.get(3 - by === 1 ? 'you' : 'they')); });
      if (!this.duo) { const v = g.mode === 'house' ? VOICES[g.n] : null; if (by === 1) { this.mood('glad'); this.speak(n.won === 2 ? s.line(ALL.thanks) : v && this.said.hit++ % 3 === 0 ? s.line(v.hit) : this.pick(ALL.hit, 'hit')); hear(ctx, 'laugh', { volume: 0.4 }); } else { this.mood('sour'); this.speak(v && this.said.caught++ % 3 === 0 ? s.line(v.caught) : this.pick(ALL.caught, 'caught')); } this.tell(s.word(by === 1 ? 'caught' : 'got')); }
    } else {
      const cross = slips.map((q) => { const [x, y] = this.spot(q); return s.pic(art.get('cross'), x, y, L.air + 1, { width: this.cell * 0.7, height: this.cell * 0.7 }); }); hear(ctx, 'miss', { volume: 0.4 }); if (!this.duo) { this.mood('calm'); if (by === 1) this.speak(this.pick(ALL.miss, 'miss')); this.tell(s.word(by === 1 ? 'slipped' : 'missed')); } void s.run(0.4, (k) => { for (const a of [...pile, ...cross]) a.alpha = 1 - k; }, 0.55).then(() => { for (const a of [...pile, ...cross]) a.kill(); });
    }
    this.b = n; if (by === 2 && !this.duo) this.rank(at, me.rank); await s.wait(me.hit ? 1.15 : 0.85);
    if (me.hit && by === 1 && g.tool === 'rubber' && !g.used && !this.duo && await this.ask()) { g.used = true; const c = [...n.c]; c[at] = 3; this.b = { ...n, c: c, won: 0, line: [] }; hear(ctx, 'rub', { volume: 0.5 }); await s.run(0.4, (k) => { p.stone.alpha = 1 - k; }); this.hole(at); }
  }
  /** The rubber is only offered in the moment it is good for. */
  private ask(): Promise<boolean> { const { s } = this, h = new Heap(); this.tell(s.word('rubQ')); return new Promise((ok) => { const end = (v: boolean) => (): void => { h.clear(); this.tell(''); ok(v); }; h.add(s.button({ x: -104, y: -568, w: 440, h: 104, kind: 'main', icon: s.art.get('rubber'), label: s.word('rubber'), size: 36, layer: L.hud, tag: 'rub', go: end(true) })); h.add(s.button({ x: 232, y: -568, w: 200, h: 104, label: s.word('let'), size: 32, layer: L.hud, tag: 'let', go: end(false) })); s.lead('rub'); }); }

  private async finish(): Promise<void> {
    const { s, g, b, ctx } = this, w = b.won; if (w) { for (const i of b.line) { const [x, y] = this.spot(i), a = this.marks.add(s.pic(s.art.get('pick'), x, y, L.body + 3, { width: this.cell, height: this.cell })); a.alpha = 0; void s.run(0.2, (k) => { if (a.alive) a.alpha = k; }, b.line.indexOf(i) * 0.12); const p = this.pieces.find((q) => q.at === i); if (p) void s.run(0.4, (k) => { p.stone.scaleX = p.stone.scaleY = 1 + 0.2 * Math.sin(k * Math.PI); }, 0.2 + b.line.indexOf(i) * 0.12); } hear(ctx, w === 1 || this.duo ? 'row' : 'lostrow', { volume: 0.5 }); g.score[w - 1]++; this.mood(w === 1 ? 'sour' : 'glad'); this.top(); await s.wait(1.1); }
    g.board = null; g.first = (3 - g.first) as Side; g.used = false; g.wait = []; s.save(); if (g.score[0] > 1 || g.score[1] > 1) return;
    this.tell(this.duo && w ? s.word('wins2', s.word(w === 1 ? 'round' : 'square')) : s.word(w === 1 ? 'gameYou' : w === 2 ? 'gameThey' : 'full')); const h = new Heap(); await new Promise<void>((ok) => { h.add(s.button({ x: 0, y: -568, w: 440, h: 104, kind: 'main', label: s.word('next'), size: 40, layer: L.hud, tag: 'next', go: ok })); s.lead('next'); }); h.clear(); this.tell(''); this.marks.clear();
  }

  // ───────── sheets ─────────

  private shut(): void { this.sheet?.clear(); this.sheet = null; this.s.deep = 0; this.s.onBack = () => this.pause(); }
  private clues(h: Heap, y: number, layer: number): number { const { s, g } = this; if (g.mode !== 'house') return y; const n = Math.min(2, s.kept.loss[g.n] ?? 0); for (let i = 0; i < n; i++) { const t = s.wrapped(s.line(VOICES[g.n].clues[i]), 28, 540), k = t.split('\n').length * 38 + 26; h.add(s.plate('main', 0, y - k / 2, 610, k, layer)); h.add(s.text(0, y - k / 2, t, 28, C.ink, layer + 1)); y -= k + 18; } return y; }
  private hello(): Promise<void> {
    const { s, g } = this, { art, kept } = s, t = this.who.table, top = L.sheet, h = this.sheet = new Heap(); s.deep = 1; const small = !kept.own.length && !(g.mode === 'house' && kept.loss[g.n]), low = small ? -56 : -440; h.add(s.veil(0.7)); h.add(small ? s.plate('paper', 0, 210, 660, 700, top) : s.plate('paper', 0, 10, 660, 1080, top)); h.add(s.pic(art.get(`f${this.face}-calm`), -168, 372, top + 1, { width: 270, height: 306 })); { const name = s.lang === 'en' ? s.wrapped(this.name(), 50, 270) : this.name(); h.add(s.sign(150, 440, name, s.lang === 'en' ? 50 : Math.min(54, 300 / name.length), C.ink, top + 1)); } const say = g.mode === 'pass' ? PASSER.hello[g.n % PASSER.hello.length] : VOICES[g.n].hello; h.add(s.text(150, 312, s.wrapped(s.line(say), 28, 310), 28, C.ink, top + 1));
    h.add(s.box(0, 160, 580, 76, C.sky, top + 1, 12)); h.add(s.text(0, 160, [s.word('row', t.row), s.word('slips', t.slips), s.word('first2')].join(s.lang === 'en' ? ' · ' : '　'), s.lang === 'en' ? 25 : 27, C.ink, top + 2)); let y = this.clues(h, 100, top + 1);
    const tools = new Heap(), row = (): void => { tools.clear(); if (!kept.own.length) return; tools.add(s.text(0, y - 24, s.word('bring'), 28, C.ink, top + 1)); kept.own.forEach((v, i) => { const x = (i - (kept.own.length - 1) / 2) * 190, on = kept.tool === v; tools.add(s.button({ x: x, y: y - 120, w: 172, h: 136, kind: on ? 'main' : 'button', icon: art.get(v), iconSize: 108, layer: top + 1, tag: 'use-' + v, go: () => { kept.tool = v; row(); s.lead('go'); } })); }); tools.add(s.text(0, y - 222, s.wrapped(s.line(TOOLS[kept.tool].text), 26, 560), 26, C.ink, top + 1)); }; if (!kept.own.includes(kept.tool)) kept.tool = kept.own[0] ?? ''; row();
    return new Promise((ok) => { h.add(s.button({ x: 0, y: low, w: 420, h: 124, label: s.word('begin'), size: 46, kind: 'main', layer: top + 1, tag: 'go', go: () => { g.tool = kept.tool; tools.clear(); this.shut(); ok(); } })); s.lead('go'); s.onBack = () => s.ctx.goto(g.mode === 'pass' ? 'wall' : 'hall'); });
  }
  private book(): void {
    const { s, g } = this; if (s.deep) return; hear(this.ctx, 'page', { volume: 0.5 }); s.deep = 1; const h = this.sheet = new Heap(), top = L.sheet; h.add(s.veil(0.7)); h.add(s.plate('paper', 0, 10, 684, 1120, top)); h.add(s.sign(0, 500, s.word('book'), 56, C.ink, top + 1)); s.onBack = () => this.shut();
    const list = (y: number, name: string, all: { t: string; ring: boolean }[]): void => { h.add(s.text(-300, y, name, 29, C.ink, top + 1, { align: 'left' })); if (!all.length) h.add(s.text(-300, y - 56, s.word('nothing'), 27, C.blue, top + 1, { align: 'left' })); all.slice(-10).forEach((v, i, a) => { const x = -274 + i * 61; h.add(s.box(x, y - 60, 56, 56, i === a.length - 1 ? C.sun : C.sky, top + 1, 8)); if (v.ring) h.add(s.pic(s.art.get('pick'), x, y - 60, top + 2, { width: 66, height: 66 })); h.add(s.text(x, y - 60, v.t, v.t.length > 1 ? 24 : 32, C.ink, top + 3)); }); };
    const cut = (n: number): string => n > 9 ? '9+' : String(n); list(410, s.word('theyPut'), g.log.filter((l) => l.by === 2).map((l) => ({ t: cut(l.rank), ring: l.hit }))); const wrote: { t: string; ring: boolean }[] = []; for (const l of g.log) if (l.by === 1) for (const r of l.slips) wrote.push({ t: cut(r), ring: l.hit && r === l.rank }); list(270, s.word('theyWrote'), wrote);
    const is = s.wrapped(s.word('bookIs'), 26, 600); h.add(s.text(0, 138, is, 26, C.blue, top + 1)); let y = 84; if (g.mode === 'house' && (s.kept.loss[g.n] ?? 0) > 0) { h.add(s.text(-300, y - 6, s.word('clue'), 29, C.ink, top + 1, { align: 'left' })); y = this.clues(h, y - 38, top + 1); } h.add(s.text(0, Math.min(y - 90, -190), s.wrapped(s.word('common'), 26, 590), 26, C.ink, top + 1)); h.add(s.button({ x: 0, y: -466, w: 380, h: 108, label: s.word('back'), size: 38, kind: 'main', layer: top + 1, tag: 'close', go: () => this.shut() })); s.lead('close');
  }
  private pause(): void {
    const { s, g } = this; if (s.deep || this.sheet) return; s.deep = 1; const h = this.sheet = new Heap(), top = L.sheet; h.add(s.veil(0.7)); h.add(s.plate('paper', 0, 20, 560, 580, top)); h.add(s.sign(0, 214, s.word('pause'), 60, C.ink, top + 1)); s.ctx.platform.mayLeave(true); const close = (): void => { this.shut(); s.ctx.platform.mayLeave(false); }; s.onBack = close;
    h.add(s.button({ x: 0, y: 92, w: 440, h: 116, label: s.word('back'), size: 42, kind: 'main', layer: top + 1, tag: 'back', go: close })); h.add(s.button({ x: 0, y: -40, w: 440, h: 100, label: s.word('again'), size: 32, layer: top + 1, tag: 'again', go: () => sit(s, g.mode, g.n) })); h.add(s.button({ x: 0, y: -160, w: 440, h: 100, label: s.word('leave'), size: 32, layer: top + 1, tag: 'leave', go: () => s.ctx.goto('title') })); s.lead('back');
  }

  private async over(): Promise<void> {
    const { s, g } = this, { ctx, kept, art } = s, won = g.score[0] > 1, n = g.n, top = L.sheet; this.tell(''); this.marks.clear(); kept.game = null; let gain = 0, piece = false, clue: string = '';
    if (g.mode === 'house') { if (won) { gain = kept.won[n] ? 1 : 3; kept.won[n] = true; if (!g.score[1] && !kept.clean[n]) kept.clean[n] = piece = true; } else { const k = kept.loss[n] = (kept.loss[n] ?? 0) + 1; clue = k < 3 ? s.word('lineMore') + '\n' + s.line(VOICES[n].clues[k - 1]) : k === 3 ? s.word('third') : ''; } } if (g.mode === 'pass') { if (won) gain = 1; else kept.lossP[n] = (kept.lossP[n] ?? 0) + 1; } kept.cakes += gain; s.save(); ctx.platform.event('level_end', { level: n + 1, won: won, mode: g.mode }); if (!won && !this.duo) ctx.platform.event('game_over', { won: false });
    const v = s.veil(0); s.deep = 1; await s.run(0.4, (k) => { v.alpha = 0.72 * k; }); hear(ctx, won || this.duo ? 'won' : 'lost', { volume: 0.55 }); s.plate('paper', 0, 10, 670, 1130, top);
    if (this.duo) { this.duoOver(g.log, won); return; }
    const p = s.pic(art.get(`f${this.face}-${won ? 'sour' : 'glad'}`), 0, 330, top + 1, { width: 300, height: 340 }); void s.run(0.4, (k) => { p.y = 300 + 30 * easeBack(k); }); s.sign(0, 118, s.word(won ? 'won' : 'lost'), 76, won ? C.coral : C.blue, top + 2, { line: C.dark, width: 10 }); const say = g.mode === 'house' ? VOICES[n] : null, t = s.wrapped(s.line(say ? won ? say.bye : say.hit : won ? PASSER.bye[n % 2] : ALL.hit[0]), 30, 560); s.text(0, 24, t, 30, C.ink, top + 1); s.text(0, -72, s.word('statL', g.stat[0], g.stat[1]), 28, C.blue, top + 1);
    if (won) { s.pic(art.get('bun'), -50, -152, top + 1, { width: 84, height: 84 }); s.text(24, -152, '+' + gain, 44, C.ink, top + 1); if (piece) { s.pic(art.get('they'), -262, -250, top + 1, { width: 72, height: 72 }); s.text(24, -250, s.wrapped(s.word('piece'), 28, 470), 28, C.ink, top + 1); } } else if (clue) { const c = s.wrapped(clue, 29, 540), k = c.split('\n').length * 39 + 40; s.plate('main', 0, -200, 610, k, top + 1); s.text(0, -200, c, 29, C.ink, top + 2); }
    if (g.mode === 'pass') { const back = (): void => ctx.goto(won ? 'habits' : 'wall'); if (won) { kept.ask = n; s.save(); } s.button({ x: 0, y: -400, w: 460, h: 124, label: s.word(won ? 'back' : 'retry'), size: 46, kind: 'main', layer: top + 2, tag: 'next', go: () => won ? back() : sit(s, 'pass', n) }); if (!won) s.button({ x: 0, y: -506, w: 300, h: 84, label: s.word('leave'), size: 28, layer: top + 2, tag: 'home', go: back }); s.lead('next'); s.onBack = back; return; }
    const last = won && !kept.ended && kept.won.filter(Boolean).length === 15, more = won && n < 14; s.button({ x: 0, y: -386, w: 460, h: 124, label: s.word(last ? 'back' : more ? 'nextOne' : won ? 'hall' : 'retry'), size: 46, kind: 'main', layer: top + 2, tag: 'next', go: () => { if (last) ctx.goto('end'); else if (won && !more) ctx.goto('hall'); else sit(s, 'house', won ? n + 1 : n); } }); s.lead('next'); if (last) return; const buy = kept.cakes >= 4 && (kept.own.length < 3 || kept.sets.length < 4); s.button({ x: buy ? -128 : 0, y: -500, w: buy ? 240 : 300, h: 88, label: s.word('hall'), size: 28, layer: top + 2, tag: 'home', go: () => ctx.goto('hall') }); if (buy) s.button({ x: 128, y: -500, w: 240, h: 88, icon: art.get('bun'), label: s.word('shelf'), size: 28, layer: top + 2, tag: 'shelf', go: () => ctx.goto('shelf') }); s.onBack = () => ctx.goto('hall');
  }
  /** The lady of the house has watched two people, and says what each of them always does. */
  private duoOver(log: Note[], won: boolean): void {
    const { s } = this, { art, kept } = s, top = L.sheet; s.pic(art.get('f14-glad'), 0, 340, top + 1, { width: 280, height: 317 }); s.sign(0, 134, s.word('wins2', s.word(won ? 'round' : 'square')), 60, C.coral, top + 2, { line: C.dark, width: 10 });
    if (kept.ended) { const habit = (side: Side): string => { const all = log.filter((l) => l.by === side), name = s.word(side === 1 ? 'round' : 'square'), top1 = (a: number[]): [number, number] => { let best = 0, c = 0; for (const r of a) { const k = a.filter((q) => q === r).length; if (k > c) { c = k; best = r; } } return [best, a.length ? c / a.length : 0]; }, after = all.filter((_, i) => i > 0 && all[i - 1].hit).map((l) => l.rank), [r2, k2] = top1(after), [r1, k1] = top1(all.map((l) => l.rank)); return after.length > 2 && k2 >= 0.6 ? s.word('hab2', name, r2) : all.length > 3 && k1 >= 0.45 ? s.word('hab1', name, r1) : s.word('hab3', name); }; s.text(0, 50, s.word('says'), 28, C.blue, top + 1); ([1, 2] as Side[]).forEach((side, i) => { const y = -44 - i * 140; s.pic(art.get(side === 1 ? 'you' : 'they'), -264, y, top + 1, { width: 80, height: 80 }); s.text(42, y, s.wrapped(habit(side), 29, 470), 29, C.ink, top + 1); }); }
    s.button({ x: 0, y: -386, w: 460, h: 124, label: s.word('retry'), size: 46, kind: 'main', layer: top + 2, tag: 'next', go: () => sit(s, 'duo', this.g0) }); s.button({ x: 0, y: -500, w: 300, h: 88, label: s.word('leave'), size: 28, layer: top + 2, tag: 'home', go: () => s.ctx.goto('title') }); s.lead('next'); s.onBack = () => s.ctx.goto('title');
  }
  private get g0(): number { return Math.max(0, PEOPLE.indexOf(this.who)); }
}

/** Sits down with somebody new and goes there. */
export function sit(s: Scene, mode: Mode, n: number, go = true): void { s.kept.game = { mode: mode, n: n, score: [0, 0], first: 1, board: null, mind: mind(), tool: '', used: false, stat: [0, 0], log: [], wait: [], begun: false }; s.save(); if (go) s.ctx.goto('game'); }
export function game(ctx: Ctx): void { const s = new Scene(ctx, 'evening'); if (!s.kept.game) sit(s, 'house', Math.min(14, s.kept.won.filter(Boolean).length), false); new Table(s); }
