// One guest at one pot: scoop, look at the two columns, answer, and then the whole pot is poured out.
import type { Actor, Ctx } from '../../../engine/api/core';
import { KIND, PAL, live, mouth, pic, wall } from './art';
import { MARKED, NET, POND, POTS, SPOONS, cook, few, half, pay, right, scoop, tolOf, unlucky, type Pot } from './rules';
import { load, store, type Kept } from './state';
import { Page, sk, write } from './ui';
import { POT, SPOON, T, langOf, say, type Lang, type Line } from './words';

const PY = -405, TY = 212, RX = -92, RW = 430, RY = -34;
interface Grain { a: Actor; kind: number }
/** Points → "62%", 「6.2割」, "6.2 成": every language in its own way. */
export const tenths = (points: number, lang: Lang): string => lang === 0 ? Math.round(points) + '%' : say(T.tenth, lang, (Math.round(points) / 10).toFixed(1).replace(/\.0$/, ''));

export class Cook {
  private lang: Lang; private k: Kept; private pot!: Pot; private vessel: Actor; private front: Actor; private spoon: Actor; private grains: Grain[] = []; private seen = [0, 0]; private used = 0; private cost = 0; private tries = 0;
  private page!: Page; private hints: { kill(): void }[] = []; private gauge: Actor[] = []; private lead: Actor; private guest: Actor; private bubble: { kill(): void }[] = []; private coins: Actor; private count: Actor; private stone: Actor | null = null; private bar: Actor | null = null; private mid: Actor | null = null; private marks: Actor[] = []; private reach = '';
  private state: 'ready' | 'dip' | 'rise' | 'pour' | 'done' | 'mark' = 'ready'; private depth = 0; private x = 0; private from: [number, number] | null = null; private stir = 0; private angle: number | null = null; private mode: '' | 'dip' | 'stir' | 'scrape' | 'stone' | 'flick' = ''; private walls = [0, 0]; private hour = 1; private hoursLit: Actor[] = []; private value = 50; private age = 0; private auto = 0; private marked = 0; private hand: Actor | null = null; private toldBar = false; private keyDip = false; private was = false; private sheet: Page | null = null; private pips: Actor[] = [];
  constructor(private ctx: Ctx, readonly no: number, private ask: 0 | 1, private done: () => void) {
    this.lang = langOf(ctx); this.k = load(ctx); const { lang } = this;
    ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'bg.' + no), layer: -60 }); this.guest = ctx.world.spawn({ x: -238, y: 470, image: pic(ctx, `g.${no}.0`), layer: -5 }); this.guest.scaleX = this.guest.scaleY = 0.92;
    const tray = ctx.world.spawn({ x: 0, y: TY, image: pic(ctx, 'tray'), layer: 0 }); void tray; this.lead = ctx.world.spawn({ x: 0, y: 0, layer: 1, shape: { kind: 'rect', width: 14, height: 10, color: PAL.ink, radius: 5 } }); this.lead.visible = false;
    this.vessel = ctx.world.spawn({ x: 0, y: PY, image: pic(ctx, 'pot.' + no), layer: 10 }); this.spoon = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, no === POND ? 'net' : 'spoon.' + this.k.spoon), layer: 11 }); this.spoon.visible = false; this.front = ctx.world.spawn({ x: 0, y: PY, image: pic(ctx, 'front.' + no), layer: 12 });
    const c = ctx.world.spawn({ x: -322, y: 606, image: pic(ctx, 'coin'), layer: 20 }); c.scaleX = c.scaleY = 0.8; this.coins = write(ctx, -294, 606, String(this.k.coins), 32, no === 11 ? '#ffffff' : PAL.ink, 20, { align: 'left' }); this.count = write(ctx, 0, 0, '', 24, PAL.ink, 20); this.count.visible = false;
    write(ctx, 60, 606, say(POT[no].name, lang), 30, no === 11 ? '#ffffff' : PAL.ink, 20, { font: 'title', room: 400 }); this.open();
  }
  private get many(): number { return this.no === POND ? NET : SPOONS[this.k.spoon].size; }
  private get total(): number { return this.seen[0] + this.seen[1]; }

  // ───────── A guest asks ─────────
  private open(): void {
    const { ctx, no, ask, lang } = this; this.pot = cook(no, ask, () => ctx.random.next()); if (no === 0 && ask === 0 && this.k.done < 1) this.pot.share = 0.8; for (const g of this.grains) g.a.kill(); this.grains = []; this.seen = [0, 0]; this.used = this.cost = 0; this.value = 50; this.walls = [0, 0]; this.stir = 0; this.hour = 1; this.state = no === POND ? 'mark' : 'ready'; this.marked = 0; this.lead.visible = false; this.vessel.angle = this.front.angle = 0; this.vessel.x = this.front.x = 0; this.vessel.y = this.front.y = PY; this.vessel.visible = this.front.visible = true;
    this.guest.setImage(pic(ctx, `g.${no}.0`)); const W = POT[no], q = no === POND ? say(ask ? T.fish1 : T.fish0, lang) : ask ? say(T.share, lang, say(W.a, lang)) : say(T.which, lang, say(W.a, lang), say(W.b, lang)); this.speak(this.tries ? W.no : W.ask[ask], q);
    this.controls(); this.tell(no === POND ? say(T.net, lang, MARKED) : no === 0 && ask === 0 ? say(T.hold, lang) : this.intro()); if (no === 0 && ask === 0 && !this.k.done) { this.hand?.kill(); this.hand = ctx.world.spawn({ x: 60, y: -300, image: pic(ctx, 'hand'), layer: 50 }); }
  }
  private intro(): string { const { no, lang, ask } = this, t = POTS[no].trick; if (t === 'sink') return say(T.stirHow, lang); if (t === 'stick') return say(T.scrapeHow, lang); if (t === 'both') return say(T.bothHow, lang); if (t === 'time') return say(T.hours, lang); return ask && no < 3 ? say(T.stone, lang) : ''; }
  private speak(line: Line, question = ''): void {
    for (const a of this.bubble) a.kill(); const { ctx, lang } = this, small = write(ctx, 108, 0, even(say(line, lang), 17, lang), 25, '#4b5a80', 6, { wrap: 446 }), big = question ? write(ctx, 108, 0, even(question, 12, lang), 34, PAL.ink, 6, { wrap: 430, font: 'title' }) : null, h = small.height + (big ? big.height + 10 : 0) + 34, y = 486; small.y = y + h / 2 - 17 - small.height / 2; if (big) big.y = y - h / 2 + 17 + big.height / 2;
    this.bubble = [sk.panel({ x: 108, y, width: 468, height: Math.max(h, 96), style: 'talk', layer: 4 }), small, ...(big ? [big] : [])];
  }
  private tell(text: string, seconds = 0): void { for (const a of this.hints) a.kill(); this.hints = []; if (!text) return; const { ctx } = this, t = write(ctx, 0, 0, even(text, 22, this.lang), 27, PAL.ink, 41, { wrap: 610 }), y = -596 + t.height / 2; t.y = y; const l = [sk.panel({ x: 0, y, width: t.width + 48, height: t.height + 26, style: 'hint', layer: 40 }), t]; this.hints = l; if (seconds) ctx.time.after(seconds, () => { if (this.hints === l) { for (const a of l) a.kill(); this.hints = []; } }); }
  private controls(): void {
    const { ctx, no, ask, lang } = this, W = POT[no], tr = POTS[no].trick; this.page?.kill(); for (const a of [...this.gauge, ...this.marks, ...this.hoursLit, ...this.pips]) a.kill(); this.gauge = []; this.marks = []; this.hoursLit = []; this.pips = []; this.stone = this.bar = this.mid = null; const p = (this.page = new Page(ctx, 14).awake());
    if (this.state === 'mark') return; const ready = this.total > 0;
    if (ask === 0) for (const i of [0, 1]) {
      const x = i ? 170 : -170, name = no === POND ? say(i ? T.more : T.less, lang) : say(i ? W.b : W.a, lang), b = p.panel(x, -28, 326, 96, ready ? 'paper' : 'dull', 1); if (no !== POND) { p.image(x - 116, -26, pic(ctx, `b.${no}.${i}`), 1.45, 5); p.keep(ctx.world.spawn({ x, y: -66, layer: 16, shape: { kind: 'rect', width: 270, height: 10, color: KIND[no][i], radius: 5 } })); } p.text(no === POND ? x : x + 32, -24, name, 34, PAL.ink, { font: 'title', room: no === POND ? 290 : 210 }); p.spot(x, -28, 326, 96, () => this.answer(i), b);
    } else {
      p.panel(-82, -32, 540, 128, 'paper', 0); const { ctx: c } = this, at = (v: number): number => this.at(v), fishy = no === POND, a = fishy ? 100 : 0, b = fishy ? 400 : 100, step = fishy ? 50 : 10;
      this.bar = c.world.spawn({ x: 0, y: RY - 4, layer: 15.2, shape: { kind: 'rect', width: 10, height: 34, color: PAL.pink, radius: 6 } }); this.mid = c.world.spawn({ x: 0, y: RY - 4, layer: 15.3, shape: { kind: 'rect', width: 5, height: 34, color: '#d9476a', radius: 2 } }); this.gauge.push(this.bar, this.mid); this.gauge.push(c.world.spawn({ x: RX, y: RY - 21, layer: 15.4, shape: { kind: 'rect', width: RW + 6, height: 5, color: PAL.ink, radius: 2 } }));
      for (let v = a; v <= b; v += step) { const big = fishy ? v % 100 === 0 : v % 50 === 0; this.gauge.push(c.world.spawn({ x: at(v), y: RY - 16, layer: 15.4, shape: { kind: 'rect', width: 3.4, height: big ? 16 : 10, color: PAL.ink } })); if (fishy ? v % 100 === 0 : v % 20 === 0) this.gauge.push(write(c, at(v), RY - 42, String(fishy || !lang ? v : v / 10), 25, PAL.ink, 16)); }
      for (const s of [0, 1]) { void s; this.marks.push(c.world.spawn({ x: 0, y: RY + 2, layer: 15.6, shape: { kind: 'rect', width: 6, height: 50, color: '#1f9f6a', radius: 3 } })); }
      this.stone = c.world.spawn({ x: at(fishy ? 250 : 50), y: RY + 28, image: pic(c, 'stone'), layer: 17 }); this.gauge.push(this.stone); if (fishy) this.value = 250; if (ready) this.value = this.guess(); const e = p.panel(274, -32, 152, 116, ready ? 'main' : 'dull', 1); p.text(274, -30, say(T.enough, lang), lang === 1 ? 25 : 30, PAL.ink, { font: 'title', wrap: 136 }); p.spot(274, -32, 152, 116, () => this.answer(this.value), e); this.ruler();
    }
    // What is left of the spoons, as spoon marks.
    const R = POTS[no], y = -132, tools: ('stir' | 'scrape')[] = tr === 'sink' ? ['stir'] : tr === 'stick' ? ['scrape'] : tr === 'both' ? ['stir', 'scrape'] : [];
    if (tr === 'time') { [0, 1, 2].forEach((i) => { const x = 46 + i * 120, a = c0(ctx, x, y, 'h' + i, 0.72); this.hoursLit.push(a); if (i === this.hour) this.hoursLit.push(sk.panel({ x, y, width: 112, height: 86, style: 'pick', layer: 18 })); p.spot(x, y, 112, 84, () => { this.hour = i; this.controls(); }, a); }); }
    tools.forEach((t, i) => { const fresh = t === 'stir' ? this.pot.sunk : this.pot.stuck, x = 262 - (tools.length - 1 - i) * 172, w = 160; const b = p.panel(x, y, w, 66, fresh ? 'side' : 'dull', 1); p.image(x - 54, y, pic(ctx, t), 0.62, 5); p.text(x + 22, y + 1, say(t === 'stir' ? T.stir : T.scrape, lang), 26, PAL.ink, { room: 96 }); p.spot(x, y, w, 66, () => (t === 'stir' ? this.mix() : this.clean()), b); });
    const many = R.max, x0 = -326; for (let i = 0; i < many; i++) this.pips.push(ctx.world.spawn({ x: x0 + 9 + i * 25, y, layer: 16, shape: { kind: 'circle', radius: 8.5, color: i < this.used ? '#ffffff' : PAL.ink } })); this.pips.push(sk.panel({ x: x0 + 9 + ((many - 1) * 25) / 2, y, width: many * 25 + 18, height: 40, style: 'pips', layer: 15 }));
  }

  // ───────── The ruler ─────────
  private at(v: number): number { const [a, b] = this.no === POND ? [100, 400] : [0, 100]; return RX - RW / 2 + (RW * (Math.max(a, Math.min(b, v)) - a)) / (b - a); }
  private guess(): number { const s = this.seen[0] / Math.max(1, this.total); return this.no === POND ? Math.max(100, Math.min(400, MARKED / Math.max(0.02, s))) : s * 100; }
  private ruler(): void {
    if (!this.bar || !this.mid || !this.stone) return; const n = this.total, s = this.seen[0] / Math.max(1, n), h = half(n) / 100, pond = this.no === POND; let a: number, b: number, l: number, r: number; const g = this.guess();
    if (!n) { a = pond ? 100 : 0; b = pond ? 400 : 100; } else if (pond) { a = MARKED / Math.min(1, s + h * 0.92); b = MARKED / Math.max(0.05, s - h * 0.92); } else { a = (s - h) * 100; b = (s + h) * 100; } const tol = pond ? g * 0.3 : tolOf(this.no); l = g - tol; r = g + tol;
    const xa = this.at(a), xb = this.at(b); this.bar.x = (xa + xb) / 2; this.bar.scaleX = Math.max(0.6, (xb - xa) / 10); this.mid.visible = n > 0; this.mid.x = this.at(g); this.marks.forEach((m, i) => { m.visible = n > 0; m.x = this.at(i ? r : l); }); this.stone.x = this.at(this.value);
    if (this.ask && n && this.no === 1 && !this.toldBar) { this.toldBar = true; this.tell(say(T.bar, this.lang)); } else if (this.ask && n && this.no === 2 && !this.toldBar) { this.toldBar = true; this.tell(say(T.want, this.lang)); }
  }

  // ───────── The spoon ─────────
  private get rim(): { rx: number; ry: number; y: number } { const m = mouth(this.no); return { rx: m.rx, ry: m.ry, y: PY + m.y }; }
  private dip(x: number): void { if (this.state !== 'ready' && this.state !== 'mark') return; if (this.state === 'mark' && this.grains.length) { this.tell(say(T.throwBack, this.lang)); return; } if (this.state === 'ready' && this.used >= POTS[this.no].max) { this.tell(say(T.full, this.lang), 3); this.ctx.audio.play('dull', { volume: 0.6 }); return; } this.state = 'dip'; this.depth = 0; this.x = x; this.spoon.visible = true; this.ctx.audio.play('dip', { volume: 0.7 }); this.hand?.kill(); this.hand = null; }
  private lift(): void {
    if (this.state !== 'dip') return; const { ctx, no, pot } = this, mark = no === POND && this.marked < 2, d = Math.max(0.12, this.depth), r = this.rim; this.state = 'rise'; const got = mark ? Array<number>(NET).fill(1) : scoop(pot, this.many, d, this.x / r.rx, this.hour, () => ctx.random.next()); if (no === 0 && this.ask === 0 && this.k.done < 1 && !this.used && !this.tries) got.splice(0, 8, 0, 0, 1, 0, 0, 1, 0, 0);
    ctx.audio.play('lift', { volume: 0.7 }); if (!mark) { this.used++; this.spend(POTS[no].cost); } const y = r.y + 215; void this.spoon.tween({ y: y + 90 }, 0.24, 'out').then(() => { if (this.spoon.alive) this.land(got, mark); });
  }
  private spend(n: number): void { this.cost += n; this.k.coins = Math.max(0, this.k.coins - n); store(this.ctx, this.k); this.coins.setText(String(this.k.coins)); }
  private land(got: number[], mark: boolean): void {
    const { ctx, no } = this, sx = this.spoon.x, sy = this.spoon.y - 150; got.forEach((kind) => { const a = ctx.world.spawn({ x: sx + ctx.random.range(-26, 26), y: sy + ctx.random.range(-10, 24), image: pic(ctx, `b.${no}.${kind}`), layer: 22 }); a.angle = ctx.random.range(0, 360); this.grains.push({ a, kind }); this.seen[kind]++; });
    this.layout(true, got.length); ctx.time.after(0.4, () => { if (this.state !== 'dip') this.spoon.visible = false; });
    ctx.time.after(0.55 + got.length * 0.012, () => { if (mark) { this.state = 'mark'; this.tell(say(T.throwBack, this.lang)); this.hand = ctx.world.spawn({ x: 60, y: 120, image: pic(ctx, 'hand'), layer: 50 }); return; } this.state = 'ready'; const fresh = this.used === 1 || !this.stone; if (this.stone) { this.value = this.guess(); this.controls(); } else if (fresh) this.controls(); if (no === 0 && this.ask === 0) this.tell(say(this.used === 1 ? T.answer : T.again, this.lang)); else if (this.hints.length && this.used > 1 && !this.toldBar) this.tell(''); if (no === POND && this.ask) this.tell(say(T.pond, this.lang, tenths((this.seen[0] / this.total) * 100, this.lang))); });
  }
  /** Two columns, side by side, filled from below. The more there are, the smaller they are laid. */
  private layout(fly: boolean, fresh = 0): void {
    const { ctx } = this, most = Math.max(this.seen[0], this.seen[1], 4); let s = 44; while (Math.floor(296 / s) * Math.floor(306 / s) < most) s *= 0.95; const cols = Math.floor(296 / s), n = [0, 0], z = s / 36, first = this.grains.length - fresh;
    this.grains.forEach((g, i) => { const j = n[g.kind]++, c = j % cols, r = Math.floor(j / cols), dir = g.kind ? 1 : -1, x = dir * (20 + (c + 0.5) * s), y = TY - 156 + (r + 0.5) * s, wait = i >= first ? 0.02 + (i - first) * 0.012 : 0; const turn = this.no >= 9 ? 0 : g.a.angle; if (!fly) { g.a.x = x; g.a.y = y; g.a.scaleX = g.a.scaleY = z; return; }
      if (i < first) { void g.a.tween({ x, y, scaleX: z, scaleY: z }, 0.3, 'in-out'); return; } ctx.time.after(wait, () => { if (!g.a.alive) return; void g.a.tween({ x, y, scaleX: z, scaleY: z, angle: turn }, 0.34, 'out'); }); if ((i - first) % 2 === 0) ctx.time.after(wait + 0.3, () => ctx.audio.play(g.kind ? 'bean1' : 'bean0', { volume: 0.4 })); });
    const rows = [Math.ceil(this.seen[0] / cols), Math.ceil(this.seen[1] / cols)], d = Math.abs(rows[0] - rows[1]); this.lead.visible = d > 0; if (d > 0) { const lo = Math.min(...rows) * s, hi = Math.max(...rows) * s; this.lead.y = TY - 156 + (lo + hi) / 2; this.lead.scaleY = (hi - lo - 4) / 10; this.lead.x = 0; }
  }
  private mix(): void { if (this.state !== 'ready' || !this.pot.sunk) return; this.pot.sunk = false; this.spend(POTS[this.no].cost); this.swirl(T.stirred, 'stir'); }
  private clean(): void { if (this.state !== 'ready' || !this.pot.stuck) return; this.pot.stuck = false; this.spend(POTS[this.no].cost); this.swirl(T.scraped, 'scrape'); }
  private swirl(text: Line, sound: string): void { this.state = 'rise'; this.auto = 0.9; this.spoon.visible = true; this.ctx.audio.play(sound); this.reach = sound; this.ctx.time.after(0.9, () => { this.spoon.visible = false; this.auto = 0; this.state = 'ready'; this.stir = 0; this.walls = [0, 0]; this.controls(); this.tell(say(text, this.lang), 2.2); }); }
  private throwBack(): void {
    if (this.state !== 'mark' || !this.grains.length) return; const { ctx } = this, r = this.rim; this.state = 'rise'; this.hand?.kill(); this.hand = null; ctx.audio.play('lift'); this.grains.forEach((g, i) => { g.a.setImage(pic(ctx, `b.${this.no}.0`)); g.a.layer = 22; void g.a.tween({ y: g.a.y + 40 }, 0.22, 'out').then(() => { if (g.a.alive) void g.a.tween({ x: ctx.random.range(-200, 200), y: r.y + ctx.random.range(-60, 60) }, 0.32 + (i % 7) * 0.03, 'in').then(() => g.a.kill()); }); }); ctx.time.after(0.55, () => ctx.audio.play('dip'));
    this.grains = []; this.seen = [0, 0]; this.lead.visible = false; this.marked++; ctx.time.after(0.8, () => { this.state = this.marked < 2 ? 'mark' : 'ready'; this.controls(); this.tell(this.marked < 2 ? say(T.net, this.lang, MARKED) : say(T.hold, this.lang)); });
  }

  // ───────── The answer, and the whole pot ─────────
  private answer(v: number): void {
    if (this.state !== 'ready') return; const { ctx, lang, no, ask, pot, k } = this; if (!this.total) { this.tell(say(T.first, lang), 2); ctx.audio.play('dull', { volume: 0.6 }); return; }
    this.state = 'pour'; const ok = right(pot, ask, v), W = POT[no], n = this.total, est = this.seen[0] / n; this.tell(''); this.page.kill(); for (const a of [...this.gauge, ...this.marks, ...this.hoursLit, ...this.pips]) a.kill(); this.gauge = []; this.marks = []; this.stone = this.bar = this.mid = null; this.lead.visible = false; this.hand?.kill(); this.hand = null;
    // Own spoonfuls shrink to one strip; the pot tips and everything lies down under it, sorted.
    const strip = (share: number, y: number, h: number): Actor[] => [ctx.world.spawn({ x: -320 + 320 * share, y, layer: 3, shape: { kind: 'rect', width: 640 * share, height: h, color: KIND[no][0] } }), ctx.world.spawn({ x: 320 - 320 * (1 - share), y, layer: 3, shape: { kind: 'rect', width: 640 * (1 - share), height: h, color: KIND[no][1] } })], all: { kill(): void }[] = [];
    this.grains.forEach((g, i) => { void g.a.tween({ y: TY + 152, x: -310 + (620 * (g.kind ? this.seen[0] + (i % Math.max(1, this.seen[1])) : i % Math.max(1, this.seen[0]))) / n, scaleX: 0.3, scaleY: 0.3 }, 0.4, 'in-out').then(() => g.a.kill()); }); this.grains = [];
    ctx.time.after(0.4, () => { all.push(...strip(est, TY + 150, 34), write(ctx, 0, TY + 151, say(T.mine, lang, n), 25, PAL.ink, 5, { outline: { color: '#ffffff', width: 6 } })); });
    const w = ctx.world.spawn({ x: 0, y: TY - 22, image: live(ctx, 'art.wall', wall(no, pot.share, Math.min(3000, pot.total))), layer: 2 }); w.scaleY = 296 / 330; w.visible = false; const cover = ctx.world.spawn({ x: 0, y: TY - 22, layer: 2.5, shape: { kind: 'rect', width: 644, height: 300, color: PAL.paper } }); cover.visible = false; all.push(w, cover);
    void this.vessel.tween({ y: PY + 120 }, 0.35, 'out'); void this.front.tween({ y: PY + 120 }, 0.35, 'out'); ctx.time.after(0.35, () => { void this.vessel.tween({ angle: -14 }, 0.4, 'in-out'); void this.front.tween({ angle: -14 }, 0.4, 'in-out'); });
    ctx.time.after(0.6, () => {
      w.visible = cover.visible = true; ctx.audio.play('pour'); const T0 = 2; void cover.tween({ scaleY: 0.001, y: TY + 128 }, T0, 'in');
      for (let i = 0; i < 90; i++) ctx.time.after((i / 90) * T0 * 0.94, () => { const kind = ctx.random.next() < pot.share ? 0 : 1, x = kind ? 320 - ctx.random.next() * 640 * (1 - pot.share) : -320 + ctx.random.next() * 640 * pot.share, a = ctx.world.spawn({ x: 260 - 100 * ctx.random.next(), y: -190, image: pic(ctx, `b.${no}.${kind}`), layer: 21 }); a.scaleX = a.scaleY = 0.8; void a.tween({ x: (x + 260) / 2, y: TY + 170 }, 0.3, 'out').then(() => { if (a.alive) void a.tween({ x, y: TY - 166 + 296 * Math.pow(i / 90, 2) }, 0.26, 'in').then(() => a.kill()); }); });
    });
    ctx.time.after(3.1, () => {
      this.state = 'done'; const first = this.tries === 0, stars = ok ? pay(no, this.tries, k.row) : 0, base = first ? POTS[no].pay : Math.round(POTS[no].pay / 4); let stamp = false; this.guest.setImage(pic(ctx, `g.${no}.${ok ? 1 : 2}`)); void this.guest.tween({ y: 492 }, 0.12, 'out').then(() => this.guest.tween({ y: 470 }, 0.2, 'back')); this.speak(ok ? W.ok : W.no);
      if (ok) { k.coins += stars; if (first) { k.row++; k.run[no] = this.used <= few(no) ? (k.run[no] ?? 0) + 1 : 0; if (k.run[no] >= 3 && !k.stamps.includes(no)) { k.stamps.push(no); stamp = true; } } } else { k.row = 0; k.run[no] = 0; } const truth = no === POND ? say(T.fishes, lang, pot.fish) : tenths(pot.share * 100, lang), mine = ask ? (no === POND ? say(T.fishes, lang, Math.round(v)) : tenths(v, lang)) : no === POND ? say(v ? T.more : T.less, lang) : say(v ? W.b : W.a, lang);
      if (ok && ask) k.notes[no] = [n, Math.round(v), no === POND ? pot.fish : Math.round(pot.share * 100)]; store(ctx, k); this.coins.setText(String(k.coins)); ctx.platform.event('level_end', { pot: no + 1, ask, ok, spoons: this.used }); ctx.audio.play(ok ? 'yes' : 'no'); if (ok) this.confetti();
      const p = (this.sheet = new Page(ctx, 60)), text = ok ? '' : this.why(n, ask); p.panel(0, -352, 684, 520, 'paper'); p.text(0, -140, say(ok ? T.yes : T.no, lang), 52, ok ? '#1f9f6a' : PAL.tomato, { font: 'title' }); p.text(0, -204, `${say(T.truth, lang)}　${no === POND ? '' : say(W.a, lang) + ' '}${truth}`, 30, PAL.ink, { room: 640 });
      if (ok) { p.image(-70, -290, pic(ctx, 'coin'), 1.4, 5); p.text(-24, -289, '+' + stars, 46, PAL.ink, { align: 'left', font: 'title' }); const more = stars - base; p.text(0, -358, first ? (more > 0 ? `${say(T.tip, lang)} +${more}` : '') : say(T.quarter, lang), 26, '#4b5a80', { room: 620 }); if (stamp) { const s = p.image(238, -280, pic(ctx, 'stamp'), 2, 6); s.angle = -12; void s.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'in').then(() => ctx.audio.play('stamp')); p.text(0, -412, say(T.got, lang), 28, PAL.tomato, { room: 620 }); } else if (ask) p.text(0, -412, say(T.note, lang, n, mine, truth), 26, '#4b5a80', { room: 640 }); }
      else { p.text(ok ? 0 : 84, -318, text, 28, PAL.ink, { wrap: 440 }); this.slice(p, -232, -322); }
      p.button(0, -536, 400, 96, say(ok ? (ask ? T.done : T.next) : T.retry, lang), () => { p.kill(); this.sheet = null; for (const a of all) a.kill(); if (ok) this.done(); else { this.tries++; this.open(); } }, 'main', 34); if (ctx.input.device !== 'touch') p.point();
    });
  }
  private why(n: number, ask: 0 | 1): string { const { pot, lang } = this, one = Math.round(1 / Math.max(0.01, unlucky(pot, ask, n))); if (pot.sunk) return say(T.unstirred, lang); if (pot.stuck) return say(T.unscraped, lang); if (pot.hours.length && this.used % 3) return say(T.oneHour, lang); if (one <= 4) return say(T.short, lang, n); if (ask && Math.abs((this.seen[0] / n - pot.share) * 100) <= tolOf(this.no) && this.no !== POND) return say(T.off, lang); return say(T.lucky, lang, Math.min(99, one)); }
  /** The pot cut open: where the two kinds were while the spoon was in it. */
  private slice(p: Page, x: number, y: number): void {
    const { ctx, pot, no } = this, r = (dx: number, dy: number, w: number, h: number, kind: number): void => { p.keep(ctx.world.spawn({ x: x + dx, y: y + dy, layer: 65, shape: { kind: 'rect', width: w, height: h, color: KIND[no][kind] } })); }; p.keep(ctx.world.spawn({ x, y: y - 2, layer: 64, shape: { kind: 'rect', width: 172, height: 156, color: PAL.ink, radius: 16 } })); const s = pot.share, w = 156, h = 138;
    if (pot.sunk) { r(0, h / 2 - (h * (1 - s)) / 2, w, h * (1 - s), 1); r(0, -h / 2 + (h * s) / 2, w, h * s, 0); if (pot.stuck) { r(-w / 2 + 11, 0, 22, h, 0); r(w / 2 - 11, 0, 22, h, 0); } } else if (pot.stuck) { r(0, 0, w, h, 1); r(-w / 2 + (w * s) / 4, 0, (w * s) / 2, h, 0); r(w / 2 - (w * s) / 4, 0, (w * s) / 2, h, 0); }
    else if (pot.hours.length) for (let i = 0; i < 3; i++) { const q = Math.max(0.05, Math.min(0.95, s + pot.hours[i])), cx = (i - 1) * 53; r(cx, h / 2 - (h * (1 - q)) / 2, 50, h * (1 - q), 1); r(cx, -h / 2 + (h * q) / 2, 50, h * q, 0); } else { r(-w / 2 + (w * s) / 2, 0, w * s, h, 0); r(w / 2 - (w * (1 - s)) / 2, 0, w * (1 - s), h, 1); }
  }
  private confetti(): void { const { ctx } = this; for (let i = 0; i < 34; i++) { const a = ctx.world.spawn({ x: -238, y: 520, image: pic(ctx, 'bit.' + (i % 5)), layer: 70 }), t = 0.7 + ctx.random.next() * 0.7; a.angle = ctx.random.range(0, 360); void a.tween({ x: -238 + ctx.random.range(-160, 560), angle: a.angle + 400 }, t); void a.tween({ y: 560 + ctx.random.range(0, 60) }, t * 0.3, 'out').then(() => { if (a.alive) void a.tween({ y: 300 + ctx.random.range(-160, 60), alpha: 0 }, t * 0.7, 'in').then(() => a.kill()); }); } }

  // ───────── Every frame ─────────
  update(dt: number): void {
    this.age += dt; const { ctx } = this, { input } = ctx, r = this.rim; if (this.sheet) { this.sheet.update(dt); return; }
    if (this.hand) { const up = this.state === 'mark' && this.grains.length > 0, t = (this.age * 0.9) % 1.6; this.hand.y = up ? 60 + Math.min(1, t) * 150 : -290 - (t < 0.8 ? 26 : 0); this.hand.scaleX = this.hand.scaleY = !up && t < 0.8 ? 0.92 : 1; }
    if (this.auto > 0) { const t = this.age * 13; if (this.reach === 'stir') { this.spoon.x = Math.cos(t) * r.rx * 0.6; this.spoon.y = r.y + 60 + Math.sin(t) * 16; this.spoon.angle = Math.cos(t) * -9; } else { this.spoon.x = (Math.floor(this.age * 2.2) % 2 ? 1 : -1) * r.rx * 0.84; this.spoon.y = r.y + 60 + Math.abs(Math.sin(t * 0.5)) * 70; this.spoon.angle = 0; } this.vessel.x = this.front.x = Math.sin(t) * 2.5; return; }
    this.vessel.x = this.front.x = 0; const q = input.pointer;
    if (this.state === 'dip') { this.depth = Math.min(1, this.depth + dt / 0.85); const y = r.y + 215 - 30 - 260 * this.depth; this.spoon.x = Math.max(-r.rx * 0.86, Math.min(r.rx * 0.86, this.x)); this.spoon.y = y; this.spoon.angle = 0; }
    // Pointer: press on the pot dips, circles stir, pulling down a wall scrapes, the stone is dragged, fish are flicked back.
    if (q.pressed) { this.from = [q.x, q.y]; this.angle = null; if (this.state === 'mark' && this.grains.length && q.y > -100) this.mode = 'flick'; else if (this.stone && Math.abs(q.y - RY) < 74 && q.x > RX - RW / 2 - 50 && q.x < RX + RW / 2 + 46 && this.state === 'ready') this.mode = 'stone'; else if (q.y < -176 && Math.abs(q.x) < 356) { this.mode = 'dip'; this.dip(q.x); } else this.mode = ''; }
    if (q.down && this.from) {
      if (this.mode === 'stone') { const [a, b] = this.no === POND ? [100, 400] : [0, 100]; this.value = Math.max(a, Math.min(b, a + ((q.x - RX + RW / 2) / RW) * (b - a))); this.ruler(); }
      else if (this.mode === 'dip' && this.state === 'dip') { const dx = q.x - this.from[0], dy = q.y - this.from[1], far = Math.abs(this.from[0]) > r.rx * 0.6; this.x = q.x; if (this.pot.stuck && far && Math.abs(dy) > 60 && Math.abs(dx) < 70) { this.mode = 'scrape'; this.state = 'ready'; this.depth = 0; } else if (Math.hypot(dx, dy) > 70 && this.pot.sunk) { this.mode = 'stir'; this.state = 'ready'; } }
      if (this.mode === 'stir') { this.spoon.visible = true; this.spoon.x = Math.max(-r.rx * 0.8, Math.min(r.rx * 0.8, q.x)); this.spoon.y = r.y + 60 + Math.max(-20, Math.min(20, (q.y - r.y) * 0.12)); const cx = this.from[0] * 0.5, a = Math.atan2(q.y - (this.from[1] - 40), q.x - cx); if (this.angle !== null) { let d = a - this.angle; if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; this.stir += Math.abs(d); } this.angle = a; if (this.stir > 4 * Math.PI) { this.mode = ''; this.mix(); } }
      if (this.mode === 'scrape') { const s = q.x > 0 ? 1 : 0, len = this.from[1] - q.y; this.spoon.visible = true; this.spoon.x = (s ? 1 : -1) * r.rx * 0.84; this.spoon.y = r.y + 130 - Math.max(0, Math.min(150, len)); if (Math.abs(len) > 120 && !this.walls[s]) { this.walls[s] = 1; this.ctx.audio.play('scrape', { volume: 0.7 }); if (this.walls[0] && this.walls[1]) { this.mode = ''; this.clean(); } } }
    }
    if (!q.down && this.was) { if (this.mode === 'flick') this.throwBack(); else if (this.state === 'dip' && !this.keyDip) this.lift(); else if (this.mode === 'stir' || this.mode === 'scrape') this.spoon.visible = false; this.mode = ''; this.from = null; } this.was = q.down || q.pressed;
    // Keys and gamepad.
    if (this.state === 'mark' && this.grains.length && (input.pressed('scoop') || input.pressed('ok'))) { this.throwBack(); return; }
    if (input.pressed('scoop')) { this.keyDip = true; this.dip(0); } if (this.keyDip && !input.down('scoop')) { this.keyDip = false; this.lift(); } if (this.state !== 'ready') return;
    if (input.pressed('stir')) { if (this.pot.sunk) this.mix(); else if (this.pot.stuck) this.clean(); } if (input.pressed('scrape')) { if (this.pot.stuck) this.clean(); else if (this.pot.sunk) this.mix(); }
    if (this.pot.hours.length) { for (let i = 0; i < 3; i++) if (input.pressed('t' + i)) { this.hour = i; this.controls(); } if (input.pressed('turn')) { this.hour = (this.hour + 1) % 3; this.controls(); } }
    if (this.ask === 0) { if (input.pressed('left')) this.answer(0); else if (input.pressed('right')) this.answer(1); } else { const v = input.stick('move'); if (Math.abs(v.x) > 0.3) { const [a, b] = this.no === POND ? [100, 400] : [0, 100]; this.value = Math.max(a, Math.min(b, this.value + v.x * dt * (b - a) * 0.4)); this.ruler(); } if (input.pressed('ok')) this.answer(this.value); }
  }
  dispose(): void { this.page.kill(); this.sheet?.kill(); }
}
/** Japanese and Chinese lines too long for one row break after the mark nearest to the middle, never inside a word. */
const even = (text: string, most: number, lang: Lang): string => {
  if (lang === 0 || text.length <= most) return text;
  let at = -1; for (let i = 0; i < text.length - 2; i++) if ('、。，？！：'.includes(text[i]) && Math.abs(i + 1 - text.length / 2) < Math.abs(at + 1 - text.length / 2)) at = i;
  return at + 1 < text.length * 0.3 ? text : text.slice(0, at + 1) + '\n' + text.slice(at + 1).trimStart();
};
const c0 = (ctx: Ctx, x: number, y: number, image: string, s: number): Actor => { const a = ctx.world.spawn({ x, y, image: pic(ctx, image), layer: 16 }); a.scaleX = a.scaleY = s; return a; };
export const biggerSpoon = (k: Kept): number => (k.spoon < 5 && k.coins >= SPOONS[k.spoon + 1].price ? k.spoon + 1 : 0);
export const spoonName = (i: number, lang: Lang): string => say(SPOON[i], lang);
