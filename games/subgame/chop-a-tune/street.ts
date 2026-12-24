// The pages of the street: the guests, the tools, the shelf with the crooked pans.
import type { Actor, Ctx } from '../../../engine/api/core';
import { FACES, PAL, food, forget, once, pic, type Veg } from './art';
import { BOWL, TOOLS, heard, type Tool } from './rules';
import { load, store, type Dish } from './state';
import { Singer, panSinger } from './sounds';
import { TUNES } from './tunes';
import { Page } from './ui';
import { GUESTS, T, langOf, say, type Line } from './words';
import { sing, seat } from './play';

export type Go = (scene: string, data?: unknown) => void;
/** Faces are painted one per frame, so that the page opens at once. */
export class Painter { private jobs: (() => void)[] = []; add(fn: () => void): void { this.jobs.push(fn); } clear(): void { this.jobs = []; } update(): void { this.jobs.shift()?.(); } }

const onions = (p: Page, ctx: Ctx, x: number, y: number, n: number, k: number, gap: number): void => { for (let i = 0; i < 3; i++) p.image(x + (i - 1) * gap, y, pic(ctx, i < n ? 'onion' : 'onion0'), k); };
export function purse(p: Page, ctx: Ctx, coins: number): void { p.panel(396, 236, 132, 40, 'dark'); p.image(352, 236, pic(ctx, 'coin'), 0.86); p.text(372, 237, String(coins), 22, PAL.cream, { align: 'left' }); }

export function guests(ctx: Ctx, jobs: Painter, at: { part: number; pick: number; carrot: boolean }, go: Go, turn: (what: 'guests' | 'shop' | 'jars', first?: number) => void): Page {
  const p = new Page(ctx, 20), lang = langOf(ctx), k = load(ctx); jobs.clear();
  p.text(-448, 236, say(T.guests, lang), 34, PAL.cream, { font: 'title', align: 'left', shadow: { color: '#1a0a18', dy: -3, blur: 3 } }); purse(p, ctx, k.coins);
  const parts = 5, open = Math.min(45, k.at), part = at.part;
  for (let i = 0; i < parts; i++) { const free = i * 9 + 1 <= open; p.button(-150 + i * 62, 236, 54, 40, free ? String(i + 1) : '·', () => { if (free) { at.part = i; at.pick = Math.min(open, i * 9 + 1); at.carrot = false; turn('guests', i); } }, i === part ? 'on' : free ? 'side' : 'dull', 20); }
  for (let i = 0; i < 9; i++) {
    const no = part * 9 + i + 1, x = -392 + i * 98, y = 118, met = no <= open, t = TUNES[no - 1];
    if (no === at.pick) p.panel(x, y - 6, 96, 140, 'on', -2);
    if (met) { const a = p.image(x, y + 6, pic(ctx, 'coin'), 0.01); jobs.add(() => { if (!a.alive) return; a.setImage(pic(ctx, 'p.' + t.who)); a.scaleX = a.scaleY = 0.52; a.alpha = 0; void a.tween({ alpha: 1 }, 0.18); }); onions(p, ctx, x, y - 54, k.stars[(at.carrot ? 'c' : '') + no] ?? 0, 0.52, 24); p.spot(x, y - 6, 92, 134, () => { at.pick = no; turn('guests', 5 + i); }, p.panel(x, y - 6, 92, 134, 'pickless', -1)); }
    else { p.panel(x, y - 6, 72, 90, 'dull', -2); p.text(x, y - 4, String(no), 24, '#8a7684'); }
  }
  const no = at.pick, g = GUESTS[no - 1];
  p.panel(0, -78, 900, 178, 'card');
  p.text(-420, -26, `${say(T.guest, lang, no)}   ${say(g[0], lang)}`, 23, '#8a2e24', { align: 'left', room: 560 });
  p.text(-130, -78, say(g[1], lang), 21, PAL.ink, { wrap: 570 }); onions(p, ctx, -350, -134, k.stars[(at.carrot ? 'c' : '') + no] ?? 0, 0.9, 42);
  p.button(320, -72, 210, 60, say(no === open && !k.stars[no] ? T.goOn : T.start, lang), () => go('play', { no, mode: at.carrot ? 'carrot' : 'guest' }), 'main', 24);
  if (k.ended && part === 0) p.button(320, -138, 210, 42, say(T.carrot, lang), () => { at.carrot = !at.carrot; turn('guests', 0); }, at.carrot ? 'on' : 'side', 18);
  const later = k.at > 9, bar = (x: number, label: Line, fn: () => void, open9 = true): void => { p.button(x, -222, 212, 52, open9 ? say(label, lang) : say(T.locked, lang, 9), () => { if (open9) fn(); }, open9 ? 'side' : 'dull', open9 ? 21 : 16); };
  bar(-340, T.shop, () => turn('shop')); bar(-114, T.jars, () => turn('jars'), later); bar(112, T.free, () => go('play', { no: 0, mode: 'free' }), later); bar(338, T.back, () => go('title'));
  p.back = () => go('title');
  return p;
}

export function shop(ctx: Ctx, back: () => void, again: (first: number) => void): Page {
  const p = new Page(ctx, 20), lang = langOf(ctx), k = load(ctx);
  p.text(-448, 236, say(T.shop, lang), 34, PAL.cream, { font: 'title', align: 'left', shadow: { color: '#1a0a18', dy: -3, blur: 3 } }); purse(p, ctx, k.coins);
  const list: [Tool, Line, Line, () => Actor][] = [
    ['knife', T.knife, T.knifeD, () => { const a = p.image(-392, 0, pic(ctx, 'knife'), 0.5); a.angle = 60; return a; }], ['board', T.board, T.boardD, () => p.image(-392, 0, pic(ctx, 'board'), 0.1)],
    ['long', T.long, T.longD, () => p.image(-392, 0, pic(ctx, 'root'), 0.62)], ['spoon', T.spoon, T.spoonD, () => { const a = p.image(-392, 0, pic(ctx, 'spoon'), 0.62); a.angle = -50; return a; }],
  ];
  list.forEach(([id, name, what, icon], i) => {
    const y = 168 - i * 78, lv = k.tools[id], price = TOOLS[id][lv]; p.panel(0, y, 900, 70, 'card', -1); icon().y = y;
    p.text(-330, y + 12, say(name, lang), 22, '#8a2e24', { align: 'left', room: 420 }); p.text(-330, y - 14, say(what, lang), 19, '#6a4636', { align: 'left', room: 540 });
    for (let q = 0; q < 2; q++) p.keep(ctx.world.spawn({ x: 238 + q * 20, y, shape: { kind: 'circle', radius: 6.5, color: q < lv ? '#e2624c' : '#d5b486' }, layer: 24 }));
    const can = price !== undefined && k.coins >= price;
    p.button(356, y, 150, 48, price === undefined ? say(T.full2, lang) : String(price), () => { if (!can) return; k.coins -= price; k.tools[id]++; store(ctx, k); ctx.audio.play('buy', { volume: 0.8 }); ctx.platform.event('buy', { tool: id, level: k.tools[id] }); again(i); }, can ? 'main' : 'dull', 22);
    if (price !== undefined) p.image(308, y + 1, pic(ctx, 'coin'), 0.66, 5);
  });
  p.panel(0, -148, 900, 76, 'card', -1); p.text(-420, -138, say(T.bowls, lang), 22, '#8a2e24', { align: 'left', room: 110 }); p.image(-404, -164, pic(ctx, 'coin'), 0.5); p.text(-390, -164, String(BOWL), 17, '#6a4636', { align: 'left' });
  for (let i = 0; i < 7; i++) {
    const x = -260 + i * 100, own = k.bowls.includes(i); if (k.bowl === i) p.panel(x, -148, 82, 68, 'on', 0); const a = p.image(x, -146, pic(ctx, 'bowl' + i), 0.8); a.alpha = own ? 1 : 0.42;
    p.spot(x, -148, 80, 66, () => { if (!own) { if (k.coins < BOWL) return; k.coins -= BOWL; k.bowls.push(i); ctx.audio.play('buy', { volume: 0.8 }); } k.bowl = i; store(ctx, k); again(4 + i); }, a);
  }
  p.button(0, -226, 220, 52, say(T.back, lang), back, 'main'); p.back = back;
  return p;
}

/** The shelf: the most crooked dish of each guest; up to nine of them fried in one go. */
export class Jars {
  private p: Page; private painted: string[] = []; private cues: { t: number; fn: () => void }[] = []; private clock = 0; private fire: Actor | null = null; private singers: Singer[] = [];
  private from = 0;
  constructor(private ctx: Ctx, private jobs: Painter, private back: () => void) { this.p = this.build(); }
  private build(first = 0): Page {
    this.stop(); this.p?.kill(); this.jobs.clear(); const { ctx } = this, p = new Page(ctx, 20), lang = langOf(ctx), k = load(ctx), all = Object.keys(k.worst).map(Number).sort((a, b) => a - b);
    k.chain = k.chain.filter((n) => all.includes(n)); this.p = p;
    p.text(-448, 236, say(T.jarName, lang), 30, PAL.cream, { font: 'title', align: 'left', room: 700, shadow: { color: '#1a0a18', dy: -3, blur: 3 } });
    p.panel(0, 80, 900, 236, 'card', -1); p.text(0, 172, say(all.length ? T.jarHelp : T.jarNone, lang), 20, '#6a4636', { room: 850 });
    const page = all.slice(this.from, this.from + 16);
    page.forEach((no, i) => {
      const x = -368 + (i % 8) * 98, y = 118 - Math.floor(i / 8) * 88, on = k.chain.includes(no); if (on) p.panel(x, y - 2, 92, 84, 'on', 0);
      const a = p.image(x, y + 4, pic(ctx, 'jar'), 0.01); this.jobs.add(() => { if (!a.alive) return; a.setImage(pic(ctx, 'p.' + TUNES[no - 1].who)); a.scaleX = a.scaleY = 0.44; });
      p.text(x + 34, y - 32, String(no), 16, '#6a4636'); const hit = p.panel(x, y - 2, 88, 80, 'pickless', -1);
      p.spot(x, y - 2, 88, 80, () => { k.chain = on ? k.chain.filter((q) => q !== no) : k.chain.length < 9 ? [...k.chain, no] : k.chain; store(ctx, k); this.build(i); }, hit);
    });
    if (all.length > 16) p.button(424, 74, 40, 90, '›', () => { this.from = this.from + 16 >= all.length ? 0 : this.from + 16; this.build(0); }, 'side', 30);
    const pan = p.image(0, -112, pic(ctx, 'pan')); pan.scaleX = 0.98; this.pieces(k.chain.map((n) => ({ no: n, dish: k.worst[n] })));
    p.button(-250, -226, 210, 48, say(T.jarClear, lang), () => { k.chain = []; store(ctx, k); this.build(0); }); p.button(0, -226, 260, 54, say(T.jarPlay, lang), () => this.play(), k.chain.length ? 'main' : 'dull', 23); p.button(250, -226, 210, 48, say(T.back, lang), this.back);
    p.back = this.back; p.first(first); if (ctx.input.device !== 'touch' && first) p.point();
    return p;
  }
  private line: { no: number; dish: Dish; bits: { a: Actor; from: number; len: number; kind: Veg; row: number }[]; span: number }[] = [];
  private pieces(list: { no: number; dish: Dish }[]): void {
    this.line = []; const sums = list.map((d) => Math.max(...d.dish.rows.map((r) => r.lens.reduce((a, b) => a + b, 0)))), whole = sums.reduce((a, b) => a + b, 0) || 1, k = Math.min(16, 850 / whole); let x0 = (-whole * k) / 2;
    list.forEach((d, i) => {
      const bits: (typeof this.line)[number]['bits'] = [];
      d.dish.rows.forEach((r, row) => { let u = 0; const two = d.dish.rows.length > 1, m = sums[i] / r.lens.reduce((a, b) => a + b, 0); r.lens.forEach((l0, j) => { const l = l0 * m, w = Math.max(5, l * k - 1.5), id = once(this.ctx, food(r.kinds[j], w, two ? 14 : 22, two ? 14 : 22, j === 0, false)); this.painted.push(id); const a = this.p.keep(this.ctx.world.spawn({ x: x0 + (u + l / 2) * k, y: -114 + (two ? (row ? -18 : 18) : 0), image: id, layer: 26 })); bits.push({ a, from: u, len: l, kind: r.kinds[j], row }); u += l; }); });
      const t = this.p.text(x0 + (sums[i] * k) / 2, -166, String(d.no), 13, PAL.cream); void t;
      this.line.push({ ...d, bits, span: sums[i] }); x0 += sums[i] * k;
    });
  }
  private play(): void {
    this.stop(); if (!this.line.length) return; let t0 = 0; this.cues = []; this.ctx.audio.play('pour', { volume: 0.6 });
    for (const d of this.line) {
      const tune = TUNES[d.no - 1], q = tune.beat / 4; const count = [0, 0], tones = new Map<string, Singer>();
      const singer = (k: Veg, row: number): Singer => { const id = k + row; let s = tones.get(id); if (!s) { s = panSinger(this.ctx, k, row); tones.set(id, s); this.singers.push(s); } return s; };
      for (const b of d.bits) for (const s of heard([b.len], [b.kind]).map((h, i, l) => ({ ...h, at: b.from + (l.length > 1 ? i * h.len : 0) }))) {
        if (!s.loud) continue; const row = b.row, pitch = tune.pitch[row], deg = pitch[Math.min(count[row]++, pitch.length - 1)], sg = singer(b.kind, row), y = b.a.y;
        this.cues.push({ t: t0 + s.at * q, fn: () => { for (const [id, o] of tones) if (id.endsWith(String(row))) o.off(0.02); sg.on(deg); this.ctx.audio.play('pop-' + b.kind, { volume: 0.7 }); void b.a.tween({ y: y + 16 }, 0.07, 'out').then(() => b.a.tween({ y }, 0.14, 'in')); } }, { t: t0 + (s.at + s.len) * q - 0.05, fn: () => sg.off() });
      }
      t0 += d.span * q;
    }
    this.cues.sort((a, b) => a.t - b.t); this.clock = -0.4;
    this.ctx.platform.event('leftovers', { pans: this.line.length });
  }
  stop(): void { this.cues = []; for (const s of this.singers) s.off(); this.singers = []; this.fire?.kill(); this.fire = null; }
  update(dt: number): void { this.p.update(dt); if (!this.cues.length) return; this.clock += dt; while (this.cues.length && this.cues[0].t <= this.clock + dt / 2) this.cues.shift()!.fn(); }
  kill(): void { this.stop(); this.p.kill(); for (const id of this.painted) forget(this.ctx, id); this.painted = []; }
}

/** After the last tune: everybody hums one bar, one after the other, and it is the porter's song. */
export class Ending {
  private t = -0.6; private cues: { t: number; fn: () => void }[] = []; private page: Page; private end = 0; private shown = 0;
  constructor(private ctx: Ctx, leave: () => void) {
    const lang = langOf(ctx), who = ['ding', 'cat', 'post', 'mother', 'choir', 'watch', 'rope', 'donkey', 'pianist', 'lotus', 'dancer', 'twins'].filter((w) => FACES[w]); this.page = new Page(ctx, 60);
    ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'bg'), layer: -50 });
    const song = [0, 2, 4, 4, 5, 4, 2, 0, 1, 2, 4, 2, 0, 2, 4, 5, 7, 7, 5, 4, 2, 4, 2, 1, 0], len = [3, 3, 2, 4, 6, 2, 4, 8, 3, 3, 2, 8, 3, 3, 2, 4, 4, 6, 2, 4, 4, 2, 2, 4, 12]; let t = 0;
    const seats = who.map((w, i) => { const row = i % 2, x = -400 + i * 73; return seat(ctx, w, x, row ? 20 : 126, 0.8, row ? 20 : 4); });
    song.forEach((d, i) => { const g = seats[Math.floor((i / song.length) * seats.length)], l = len[i] * 0.14; this.cues.push({ t, fn: () => sing(g, d) }, { t: t + l - 0.06, fn: () => sing(g, null) }); t += l; }); this.end = t;
    const lines = [T.end1, T.end2, T.end3]; const say1 = (i: number): void => { if (i >= 3) { this.page.button(0, -218, 260, 56, say(T.street, lang), leave, 'main', 23); this.page.back = leave; return; } const a = this.page.text(0, -96 - i * 36, say(lines[i], lang), i === 2 ? 21 : 24, PAL.cream, { room: 880 }); a.alpha = 0; void a.tween({ alpha: 1 }, 0.8); };
    this.step = () => { const want = this.t > this.end + 3.4 ? 4 : this.t > this.end + 2 ? 3 : this.t > this.end * 0.62 ? 2 : this.t > 1 ? 1 : 0; while (this.shown < want) say1(this.shown++); };
    ctx.platform.event('game_over', { won: true });
  }
  private step: () => void;
  update(dt: number): void { this.t += dt; while (this.cues.length && this.cues[0].t <= this.t + dt / 2) this.cues.shift()!.fn(); this.step(); this.page.update(dt); }
}
