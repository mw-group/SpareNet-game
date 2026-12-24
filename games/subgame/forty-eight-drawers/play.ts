// Forty-Eight Drawers: the wall, and what happens in front of it: stocktaking, morning, customers, night.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, CELL, need } from './art';
import { GOODS, type Who } from './goods';
import { CELLS, COLS, GOALS, ROWS, STOCK, VISITS, coins, labels, patience, rng, slip, visits, type Visit } from './shop';
import { NAME, T, langOf, say } from './words';
import { LAYER, Notes, sk, store, write, type Store } from './ui';

export type Mode = { kind: 'day'; n: number } | { kind: 'old'; n: number } | { kind: 'friend' } | { kind: 'night' };
export interface End { got: number; goal: number; ok: boolean; clean: boolean; once: number; all: number; opened: number }
const X0 = -112, Y0 = 208, GX = 78, GY = 79.5, PX = -282, LX = -328;
const cx = (i: number): number => X0 + (i % COLS) * GX, cy = (i: number): number => Y0 - Math.floor(i / COLS) * GY;
const cellAt = (x: number, y: number): number => { const c = Math.round((x - X0) / GX), r = Math.round((Y0 - y) / GY); return c >= 0 && c < COLS && r >= 0 && r < ROWS && Math.abs(x - X0 - c * GX) < GX / 2 && Math.abs(y - Y0 + r * GY) < GY / 2 ? r * COLS + c : -1; };

/** Breaks a line that is too long at a comma, a space or, failing that, in the middle. */
export function fold(text: string, size: number, width: number): string {
  const wide = [...text].reduce((n, c) => n + (c > '\u2e7f' ? 1 : 0.52), 0) * size; if (wide <= width) return text; const n = Math.ceil(wide / width); if (n > 2) return text;
  let at = -1, best = 1e9; for (let i = 2; i < text.length - 1; i++) { const c = text[i - 1], ok = '、，。,…'.includes(c) || c === ' ', d = Math.abs(i - text.length / 2) + (ok ? 0 : c === '的' ? 38 : 40) + ('ゃゅょっーをはがにで、。，'.includes(text[i]) ? 9 : 0); if (d < best) { best = d; at = i; } }
  return text.slice(0, at).trimEnd() + '\n' + text.slice(at).trimStart();
}
/** The wall of drawers. */
class Wall {
  readonly face: Actor[] = []; private tags: (Actor[] | null)[] = []; private open: ({ a: Actor[]; t: number } | null)[] = []; private ctx: Ctx;
  constructor(ctx: Ctx) { this.ctx = ctx; need(ctx, ['hole', 'lip', 'label', 'glow', ...Array.from({ length: CELLS }, (_, i) => 'face-' + i)]); for (let i = 0; i < CELLS; i++) { this.face.push(ctx.world.spawn({ x: cx(i), y: cy(i), image: 'face-' + i, size: { width: CELL.w + 4, height: CELL.h + 4 }, layer: LAYER.wall })); this.tags.push(null); this.open.push(null); } }
  private put(image: string, x: number, y: number, w: number, h: number, layer: number): Actor { need(this.ctx, [image]); return this.ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer }); }
  tag(i: number, item: number): void { for (const a of this.tags[i] ?? []) a.kill(); this.tags[i] = item < 0 ? null : [this.put('label', cx(i) - 13, cy(i) + 14, 46, 46, LAYER.wall + 1), this.put('it-' + GOODS[item].id, cx(i) - 13, cy(i) + 14, 38, 38, LAYER.wall + 2)]; }
  /** Pulls a drawer out for a while; `t` 0 keeps it open. */
  pull(i: number, item: number, t: number, right = false): void { this.shut(i); const a = [this.put('hole', cx(i), cy(i), CELL.w + 4, CELL.h + 4, LAYER.wall + 3), this.put('lip', cx(i), cy(i) - 36, CELL.w + 6, 27, LAYER.wall + 6)]; if (right) { const g = this.put('glow', cx(i), cy(i), 110, 110, LAYER.wall + 4); a.push(g); } if (item >= 0) { const v = this.put('it-' + GOODS[item].id, cx(i), cy(i) - 6, 66, 66, LAYER.wall + 5); void v.tween({ y: cy(i) + 6 }, 0.16, 'out'); a.push(v); } this.open[i] = { a, t }; }
  /** In the morning the empty ones stand half open: the front stays in sight, a thing lies above it. */
  half(i: number, item: number): void { this.shut(i); const a = [this.put('hole', cx(i), cy(i), CELL.w + 4, CELL.h + 4, LAYER.wall + 3), this.put('face-' + i, cx(i), cy(i) - 19, CELL.w + 6, 44, LAYER.wall + 5)]; if (item >= 0) a.push(this.put('it-' + GOODS[item].id, cx(i), cy(i) + 17, 52, 52, LAYER.wall + 6)); this.open[i] = { a, t: 0 }; }
  shut(i: number): void { const o = this.open[i]; if (!o) return; for (const a of o.a) a.kill(); this.open[i] = null; }
  /** The picture inside an open drawer. */
  inside(i: number): Actor | null { const o = this.open[i]; return o ? o.a[o.a.length - 1] : null; }
  isOpen(i: number): boolean { return !!this.open[i]; }
  all(): void { for (let i = 0; i < CELLS; i++) this.shut(i); }
  update(dt: number): boolean { let any = false; this.open.forEach((o, i) => { if (o && o.t > 0) { o.t -= dt; if (o.t <= 0) { this.shut(i); any = true; } } }); return any; }
}

export class Play {
  readonly mode: Mode; private ctx: Ctx; private s: Store; private on: { pause: () => void; end: (e: End) => void; done: () => void }; readonly day: number; private wall: Wall; private notes: Notes;
  private phase: 'count' | 'morning' | 'roll' | 'day' | 'gone' | 'show' | 'night' | 'over' = 'morning'; private t = 0; private left: Actor[] = []; private cur = 0; private mark: Actor | null = null; private held = true; private keysOn = false;
  private hand: number[] = []; private pick = 0; private drag: { a: Actor; id: number; item: number; moved: boolean; x: number; y: number } | null = null; private hint: Actor | null = null; private fresh: number[] = [];
  private list: Visit[] = []; private v = -1; private got = 0; private tries = 0; private found: boolean[] = []; private wait = 0; private most = 1; private stick: Actor[] = []; private person: Actor | null = null; private bubble: Actor[] = []; private lent = new Map<number, number>(); private miss: number[] = []; private once = 0; private opened = 0; private clean = true; private sky: Actor; private coin: Actor[] = []; private heel = 0; private open = false;
  private asked: number[] = []; private rolled = 0; private sel = -1; private swapping = -1;

  constructor(ctx: Ctx, s: Store, mode: Mode, on: { pause: () => void; end: (e: End) => void; done: () => void }) {
    this.ctx = ctx; this.s = s; this.mode = mode; this.on = on; this.day = mode.kind === 'day' || mode.kind === 'old' ? mode.n : s.day; need(ctx, ['shop', 'window', 'b-pause', 'coin', 'talk', 'stick', 'burn', 'hand', ...[0, 1, 2, 3, 4, 5].map((i) => 'sky-' + i)]);
    const put = (image: string, x: number, y: number, w: number, h: number, layer: number): Actor => { need(ctx, [image]); return ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer }); };
    put('shop', 0, 0, 1280, 600, LAYER.back); this.sky = put(mode.kind === 'night' ? 'sky-5' : 'sky-0', -424, 34, 108, 83, LAYER.back + 1); if (this.day % 5 === 3 && mode.kind !== 'friend') put('rain', -424, 34, 108, 83, LAYER.back + 2); put('window', -424, 34, 120, 94, LAYER.back + 3);
    if (s.decor.includes(0)) put('decor-0', LX, 242, 300, 60, LAYER.back + 2); if (s.decor.includes(1)) put('decor-1', -190, 214, 80, 98, LAYER.back + 2); if (s.decor.includes(2)) put('decor-2', -414, -62, 118, 38, LAYER.back + 2);
    this.wall = new Wall(ctx); this.notes = new Notes(ctx); const b = put('b-pause', -446, -230, 60, 60, LAYER.hud); b.onTap(() => { if (this.phase !== 'over') on.pause(); });
    for (const i of s.tags) if (s.slots[i] >= 0) this.wall.tag(i, s.slots[i]);
    if (mode.kind === 'night') this.night(); else if (mode.kind === 'friend') this.friend(); else if (mode.kind === 'old') this.begin(); else if (s.count.length) this.count(); else this.morning();
  }
  private get lang(): ReturnType<typeof langOf> { return langOf(this.ctx); }
  private img(image: string, x: number, y: number, w: number, h: number, layer: number = LAYER.card + 1): Actor { need(this.ctx, [image]); const a = this.ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer }); this.left.push(a); return a; }
  private txt(x: number, y: number, text: string, size: number, more: Parameters<typeof write>[7] = {}, color: string = C.ink): Actor { const a = write(this.ctx, x, y, text, size, color, LAYER.card + 2, more); this.left.push(a); return a; }
  private wipe(): void { for (const a of this.left) a.kill(); this.left = []; }
  private button(x: number, y: number, w: number, h: number, text: string, fn: () => void, style = 'main'): void { const a = sk.panel({ x, y, width: w, height: h, style, layer: LAYER.card + 1 }); this.left.push(a); this.txt(x, y + 1, text, 24, { room: w - 20 }, style === 'main' ? C.cream : C.ink); a.onTap(() => { if (this.t > 0.15 && this.open) { this.ctx.audio.play('tap', { volume: 0.6 }); fn(); } }); }
  private whereIs(item: number): number { return this.s.slots.indexOf(item); }
  /** The big card with a thing on it. */
  private card(item: number, top: string | null, lines: boolean): void {
    this.left.push(sk.panel({ x: LX, y: 74, width: 296, height: 348, style: 'paper', layer: LAYER.card })); if (item < 0) { this.txt(LX, 90, say(T.empty, this.lang), 24, { width: 250 }, C.soft); return; } const g = GOODS[item], l = g.say[this.lang];
    if (top) this.txt(LX, 212, fold(top, 22, 266), 22, { width: 276 }, C.red); const y = top ? 106 : 172; this.img('it-' + g.id, LX, y, lines ? 122 : 150, lines ? 122 : 150); this.txt(LX, y - (lines ? 82 : 100), l[0], 34, { font: 'title', room: 270 }); if (!lines) return;
    const a = this.txt(LX, y - 124, fold(l[1], 24, 268), 24, { width: 276 }); a.y = y - 110 - a.height / 2; const b = this.txt(LX, y - 180, fold(l[3], 24, 268), 24, { width: 276 }, C.blue); b.y = a.y - a.height / 2 - 14 - b.height / 2;
  }

  // ───────── Stocktaking after a night or two ─────────
  private count(): void { this.phase = 'count'; this.t = 0; this.wipe(); const item = this.s.count[0]; if (item === undefined) { this.morning(); return; } this.card(item, say(T.count, this.lang), false); this.txt(LX, -80, `${this.s.count.length}`, 24, {}, C.soft); this.button(-296, -190, 220, 62, say(T.skip, this.lang), () => { this.s.count = []; store(this.ctx, this.s); this.wall.all(); this.morning(); }, 'side'); }
  private counted(i: number): void {
    const item = this.s.count[0], home = this.whereIs(item), ok = i === home; if (this.t < 0.2 || this.phase !== 'count' || item === undefined) return; this.wall.pull(i, this.s.slots[i], 1.2, ok); if (!ok) this.wall.pull(home, item, 1.7, true); this.ctx.audio.play(ok ? 'yes' : 'open' + Math.floor(i / COLS), { volume: 0.5 }); this.notes.say(say(ok ? T.knew : T.wasThere, this.lang), 1.4);
    this.s.count.shift(); this.s.last[item] = this.s.day; store(this.ctx, this.s); this.phase = 'over'; this.ctx.time.after(ok ? 0.9 : 1.6, () => this.count());
  }

  // ───────── Morning ─────────
  private morning(): void {
    this.phase = 'morning'; this.t = 0; const from = this.day ? STOCK[this.day - 1] : 0; this.hand = []; this.fresh = []; for (let i = from; i < STOCK[this.day]; i++) if (this.whereIs(i) < 0) this.hand.push(i); else this.fresh.push(i); if (this.s.labelNote && labels(this.s.own)) { this.s.labelNote = false; this.notes.say(say(T.labelHow, this.lang), 4); }
    for (let i = 0; i < STOCK[this.day]; i++) if (i < from && this.whereIs(i) < 0) this.hand.unshift(i); this.gaps(); this.tray(); if (!this.day && !this.fresh.length) { this.notes.say(say(T.any, this.lang), 7); this.hint = this.ctx.world.spawn({ x: 0, y: 0, image: 'hand', size: { width: 66, height: 76 }, layer: LAYER.fly + 2 }); }
  }
  /** Empty drawers stand open in the morning. */
  private gaps(): void { for (let i = 0; i < CELLS; i++) { const it = this.s.slots[i]; if (it < 0) this.wall.half(i, -1); else if (this.fresh.includes(it)) this.wall.half(i, it); else this.wall.shut(i); } }
  private tray(): void {
    this.wipe(); if (!this.hand.length) { this.left.push(sk.panel({ x: LX, y: 74, width: 296, height: 200, style: 'paper', layer: LAYER.card })); this.txt(LX, 126, say(T.day, this.lang, this.day + 1), 38, { font: 'title', room: 260 }); this.txt(LX, 74, say(T.plan, this.lang, VISITS[this.day], this.goal), 21, { room: 270 }); this.txt(LX, 20, fold(say(T.take, this.lang), 19, 264), 19, { width: 270 }, C.soft); this.button(-296, -180, 226, 76, say(T.start, this.lang), () => this.roll()); return; }
    this.pick = Math.min(this.pick, this.hand.length - 1); this.card(this.hand[this.pick], null, true);
    this.hand.forEach((it, k) => { const x = -384 + (k % 4) * 62, y = -156 - Math.floor(k / 4) * 66, on = k === this.pick; this.left.push(sk.panel({ x, y, width: 60, height: 60, style: on ? 'side' : 'quiet', layer: LAYER.card })); this.img('it-' + GOODS[it].id, x, y, 50, 50); });
  }
  private place(i: number, item: number): void {
    const { s } = this, was = s.slots[i]; if (was >= 0) { if (this.fresh.includes(was)) { s.slots[i] = -1; this.fresh = this.fresh.filter((v) => v !== was); this.hand.splice(this.pick, 0, was); this.wall.half(i, -1); this.wall.tag(i, -1); s.tags = s.tags.filter((v) => v !== i); this.ctx.audio.play('open' + Math.floor(i / COLS), { volume: 0.35 }); store(this.ctx, s); this.tray(); } else { this.ctx.audio.play('no', { volume: 0.4 }); this.notes.say(say(T.full, this.lang), 1.8); } return; }
    if (item < 0) return; s.slots[i] = item; s.last[item] = this.day; this.fresh.push(item); this.hand = this.hand.filter((v) => v !== item); this.wall.half(i, item); this.hint?.kill(); this.hint = null; this.ctx.audio.play('put', { volume: 0.5 }); store(this.ctx, s); this.tray();
  }
  /** Once through the new ones, in the order they were put away, then the door opens. */
  private roll(): void { this.phase = 'roll'; this.t = 0; this.rolled = 0; this.wipe(); this.notes.clear(); this.wall.all(); }
  private begin(): void {
    this.list = this.mode.kind === 'friend' ? this.list : visits(this.day, this.s.moves); for (const v of this.list) if (v.back) { const i = this.whereIs(v.want[0]); if (i >= 0) { this.lent.set(v.want[0], i); this.s.slots[i] = -1; this.wall.tag(i, -1); } }
    const l = this.list.filter((v) => v.back); if (l.length) this.notes.say(l.map((v) => say(T.lent, this.lang, say(NAME[v.who], this.lang), GOODS[v.want[0]].say[this.lang][0])).join('\n'), 4.5); this.phase = 'gone'; this.t = l.length ? -2 : 0.2; this.v = -1; this.money();
  }
  private get goal(): number { return this.mode.kind === 'friend' ? 0 : GOALS[this.day]; }
  private money(): void { for (const a of this.coin) a.kill(); const put = (a: Actor): void => { this.coin.push(a); }; const p = sk.panel({ x: -300, y: -230, width: 230, height: 56, style: 'dark', layer: LAYER.card }); put(p); need(this.ctx, ['coin']); if (this.goal) { put(this.ctx.world.spawn({ x: -390, y: -230, image: 'coin', size: { width: 42, height: 42 }, layer: LAYER.hud })); put(write(this.ctx, -284, -230, `${this.got} / ${this.goal}`, 30, this.got >= this.goal ? C.lamp : C.cream, LAYER.hud, { font: 'num', room: 160 })); } else put(write(this.ctx, -300, -230, `${Math.max(0, this.v)} / ${this.list.length}`, 30, C.cream, LAYER.hud, { font: 'num' })); }

  // ───────── The customers ─────────
  private friend(): void { const r = rng(Math.floor(Math.random() * 1e9)), have = this.s.slots.filter((v) => v >= 0); for (let i = have.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [have[i], have[j]] = [have[j], have[i]]; } this.list = have.slice(0, 10).map((v) => ({ who: GOODS[v].who, want: [v], kind: [0] })); for (let i = 0; i < CELLS; i++) this.wall.tag(i, -1); this.begin(); }
  private come(): void {
    this.v++; const n = this.list.length; if (this.v >= n) { this.closing(); return; } const v = this.list[this.v], st = Math.min(4, Math.floor((this.v / n) * 5)); this.sky.setImage('sky-' + st); this.phase = 'day'; this.t = 0; this.tries = 0; this.found = v.want.map(() => false); this.most = this.wait = this.mode.kind === 'friend' ? 1e9 : patience(v, this.s.own); this.heel = 0; this.ctx.audio.play('door', { volume: 0.35 });
    const im = 'who-' + v.who; need(this.ctx, [im, im + '-glad']); this.person = this.ctx.world.spawn({ x: PX - 90, y: -36, image: im, size: { width: 156, height: 197 }, layer: LAYER.back + 5 }); this.person.alpha = 0; void this.person.tween({ x: PX, alpha: 1 }, 0.35, 'out'); this.speak(v); this.stickDraw(); this.money(); if (!this.v && !this.day && this.mode.kind === 'day') this.notes.say(say(T.where, this.lang), 3);
  }
  private speak(v: Visit): void {
    for (const a of this.bubble) a.kill(); this.bubble = []; const two = v.want.length > 1, H = two ? 190 : 140, y = two ? 165 : 190, put = (a: Actor): Actor => { this.bubble.push(a); return a; }; put(this.ctx.world.spawn({ x: LX, y, image: 'talk', size: { width: 326, height: H }, layer: LAYER.card })); const w = (x: number, yy: number, t: string, size: number, color: string, more: Parameters<typeof write>[7]): Actor => put(write(this.ctx, x, yy, t, size, color, LAYER.card + 2, more));
    if (v.back) { need(this.ctx, ['it-' + GOODS[v.want[0]].id]); put(this.ctx.world.spawn({ x: LX - 110, y: y + 10, image: 'it-' + GOODS[v.want[0]].id, size: { width: 78, height: 78 }, layer: LAYER.card + 2 })); w(LX + 44, y + 10, fold(say(T.back, this.lang), 23, 200), 23, C.ink, { width: 200 }); return; }
    v.want.forEach((it, i) => { const yy = two ? y + 45 - i * 68 : y + 10, q = v.kind[i] === 0, z = q ? 38 : two ? 25 : this.lang === 'en' ? 26 : 28, t = q ? GOODS[it].say[this.lang][0] : fold(GOODS[it].say[this.lang][v.kind[i]], z, 284); w(LX + (this.found[i] ? 14 : 0), yy, t, z, this.found[i] ? '#b9a68a' : C.ink, { width: 296, ...(q ? { font: 'title' } : {}) }); }); if (two) put(sk.panel({ x: LX, y: y + 11, width: 270, height: 2, style: 'rule', layer: LAYER.card + 1 }));
  }
  private stickDraw(): void { for (const a of this.stick) a.kill(); this.stick = []; if (this.mode.kind === 'friend') return; this.stick = [this.ctx.world.spawn({ x: LX, y: -164, image: 'stick', size: { width: 260, height: 14 }, layer: LAYER.card }), this.ctx.world.spawn({ x: 0, y: -164, image: 'burn', size: { width: 34, height: 34 }, layer: LAYER.card + 1 })]; this.burn(); }
  private burn(): void { if (!this.stick.length) return; const k = Math.max(0, Math.min(1, this.wait / this.most)); this.stick[0].scaleX = Math.max(0.01, k); this.stick[0].x = LX - 130 + 130 * k; this.stick[1].x = LX - 130 + 260 * k; }
  private try(i: number): void {
    if (this.phase !== 'day' || this.wall.isOpen(i)) return; const v = this.list[this.v], it = this.s.slots[i], { audio } = this.ctx; this.opened++;
    if (v.back) {
      const item = v.want[0], home = this.lent.get(item) ?? -1; if (it >= 0) { this.wrong(i, it); return; } const right = i === home; this.s.slots[i] = item; if (right && this.s.tags.includes(i)) this.wall.tag(i, item); if (!right) this.s.tags = this.s.tags.filter((k) => k !== home); this.lent.delete(item); this.found[0] = true; this.wall.pull(i, item, 1.1, right); if (!right) this.clean = false; else if (!this.tries) this.once++; this.earn(i, right ? this.tries + 1 : 3); return;
    }
    const k = v.want.findIndex((w, j) => w === it && !this.found[j]); if (k < 0) { this.wrong(i, it); return; }
    this.found[k] = true; this.wall.pull(i, it, 1.1, true); const a = this.ctx.world.spawn({ x: cx(i), y: cy(i), image: 'it-' + GOODS[it].id, size: { width: 80, height: 80 }, layer: LAYER.fly }); void a.tween({ x: PX, y: -60 }, 0.45, 'in-out'); this.ctx.time.after(0.75, () => a.kill()); if (!this.tries) this.once++; else this.miss.push(it); this.s.last[it] = this.s.day; audio.play('yes', { volume: 0.55 }); this.earn(i, this.tries + 1);
  }
  private wrong(i: number, it: number): void { this.tries++; this.clean = false; if (this.mode.kind !== 'friend') this.wait -= slip(this.s.own); this.wall.pull(i, it, this.s.own.includes('wax') ? 0.95 : 1.1); this.ctx.audio.play('open' + Math.floor(i / COLS), { volume: 0.55 - (i % COLS) * 0.03 }); this.ctx.time.after(0.9, () => this.ctx.audio.play('shut', { volume: 0.3 })); }
  private earn(i: number, tries: number): void {
    if (this.goal) { const c = coins(tries, this.s.own); this.got += c; const t = write(this.ctx, cx(i), cy(i) + 46, '+' + c, 34, C.lamp, LAYER.fly + 1, { font: 'num', outline: { color: C.ink, width: 8 } }); void t.tween({ y: cy(i) + 84 }, 0.8); this.ctx.time.after(0.9, () => t.kill()); this.ctx.audio.play('coin', { volume: 0.35 }); } this.tries = 0; this.money();
    const v = this.list[this.v]; if (!this.found.every((x) => x)) { this.speak(v); return; } this.person!.setImage('who-' + v.who + '-glad'); this.leave(say(T.thanks, this.lang));
  }
  private leave(word: string): void { this.phase = 'gone'; this.t = 0; for (const a of this.bubble) a.kill(); this.bubble = [this.ctx.world.spawn({ x: LX, y: 190, image: 'talk', size: { width: 326, height: 116 }, layer: LAYER.card }), write(this.ctx, LX, 199, word, 27, C.ink, LAYER.card + 2, { font: 'title', room: 280 })]; const p = this.person!; this.ctx.time.after(0.55, () => { void p.tween({ x: PX - 90, alpha: 0 }, 0.35, 'in'); }); this.ctx.time.after(0.95, () => p.kill()); }
  private giveUp(): void { const v = this.list[this.v]; this.clean = false; v.want.forEach((it, i) => { if (!this.found[i]) this.miss.push(it); }); if (v.back) { const it = v.want[0], i = this.lent.get(it); if (i !== undefined) { this.s.slots[i] = it; if (this.s.tags.includes(i)) this.wall.tag(i, it); this.lent.delete(it); } } this.ctx.audio.play('shut', { volume: 0.4 }); this.leave(say(T.no, this.lang)); }
  /** Before the shop closes, the things that were hard to find show where they are. */
  private closing(): void { for (const a of [...this.bubble, ...this.stick]) a.kill(); this.bubble = []; this.stick = []; this.phase = 'show'; this.t = 0; this.rolled = 0; this.miss = [...new Set(this.miss)].slice(0, 6); if (this.mode.kind !== 'friend') { this.sky.setImage('sky-5'); store(this.ctx, this.s); } }
  private finish(): void { this.phase = 'over'; this.on.end({ got: this.got, goal: this.goal, ok: this.got >= this.goal, clean: this.clean, once: this.once, all: this.list.reduce((n, v) => n + v.want.length, 0), opened: this.opened }); }
  /** Puts lent things home when the day is left in the middle. */
  home(): void { for (const [it, i] of this.lent) this.s.slots[i] = it; this.lent.clear(); store(this.ctx, this.s); }

  // ───────── Night ─────────
  private night(): void { this.phase = 'night'; this.nightCard(); }
  private nightCard(): void {
    this.wipe(); const { s } = this, l = this.lang, i = this.sel, it = i >= 0 ? s.slots[i] : -1, most = labels(s.own), used = s.tags.length; if (i < 0) { this.left.push(sk.panel({ x: LX, y: 74, width: 296, height: 348, style: 'paper', layer: LAYER.card })); this.txt(LX, 176, say(T.night, l), 34, { font: 'title', room: 260 }); this.txt(LX, 96, say(T.nightHow, l), 23, { width: 250 }); if (most) this.txt(LX, 0, say(T.labelsLeft, l, most - used), 22, {}, C.soft); } else this.card(it, this.swapping >= 0 ? say(T.swapTo, l) : null, this.swapping < 0);
    if (i >= 0 && it >= 0 && this.swapping < 0) { const on = s.tags.includes(i); if (most && (on || used < most)) this.button(-396, -154, 142, 60, say(on ? T.peel : T.stick, l), () => { s.tags = on ? s.tags.filter((v) => v !== i) : [...s.tags, i]; this.wall.tag(i, on ? -1 : it); store(this.ctx, s); this.ctx.audio.play('put', { volume: 0.5 }); this.nightCard(); }, 'side'); if (s.day >= 8 && s.swaps > 0) this.button(-246, -154, 142, 60, say(T.swap, l, s.swaps), () => { this.swapping = i; this.nightCard(); }, 'side'); }
    this.button(-306, -228, 218, 62, say(T.morning, l), () => this.on.done());
  }
  private look(i: number): void {
    const { s } = this; if (this.swapping >= 0 && i !== this.swapping) { const a = this.swapping, p = s.slots[a], q = s.slots[i]; s.slots[a] = q; s.slots[i] = p; const ta = s.tags.includes(a), ti = s.tags.includes(i); s.tags = s.tags.filter((v) => v !== a && v !== i); if (ta) s.tags.push(i); if (ti) s.tags.push(a); for (const v of [a, i]) this.wall.tag(v, s.tags.includes(v) ? s.slots[v] : -1); s.swaps--; this.swapping = -1; store(this.ctx, s); this.wall.pull(a, q, 1.6); this.ctx.audio.play('put', { volume: 0.6 }); } else this.swapping = -1;
    if (this.sel >= 0 && this.sel !== i) this.wall.shut(this.sel); this.sel = i; this.wall.pull(i, s.slots[i], 0); this.ctx.audio.play('open' + Math.floor(i / COLS), { volume: 0.4 }); this.nightCard();
  }

  // ───────── Hands ─────────
  private touch(i: number): void { if (this.phase === 'day') this.try(i); else if (this.phase === 'count') this.counted(i); else if (this.phase === 'night') this.look(i); else if (this.phase === 'morning') this.place(i, this.hand[this.pick] ?? -1); }
  private fingers(): void {
    for (const f of this.ctx.input.pointers) {
      const cell = cellAt(f.x, f.y); if (f.pressed) { this.keysOn = false; this.mark?.kill(); this.mark = null; }
      if (this.phase === 'morning' && this.hand.length) {
        if (f.pressed && !this.drag) { let k = -1; if (Math.abs(f.x - LX) < 148 && f.y > -100 && f.y < 250) k = this.pick; else this.hand.forEach((_, j) => { if (Math.abs(f.x + 384 - (j % 4) * 62) < 31 && Math.abs(f.y + 156 + Math.floor(j / 4) * 66) < 33) k = j; }); if (k >= 0) { if (k !== this.pick) { this.pick = k; this.ctx.audio.play('tap', { volume: 0.4 }); this.tray(); } const it = this.hand[k], a = this.ctx.world.spawn({ x: f.x, y: f.y, image: 'it-' + GOODS[it].id, size: { width: 104, height: 104 }, layer: LAYER.fly }); a.visible = false; this.drag = { a, id: f.id, item: it, moved: false, x: f.x, y: f.y }; continue; } }
        if (this.drag && f.id === this.drag.id) { const d = this.drag; if (Math.hypot(f.x - d.x, f.y - d.y) > 14) d.moved = true; d.a.visible = d.moved; d.a.x = f.x; d.a.y = f.y + 24; if (!f.down) { d.a.kill(); this.drag = null; if (d.moved && cell >= 0 && this.s.slots[cell] < 0) this.place(cell, d.item); else if (d.moved && cell >= 0) this.ctx.audio.play('no', { volume: 0.4 }); } continue; }
      }
      if (f.pressed && cell >= 0) this.touch(cell);
      if (f.pressed && this.phase === 'show') this.rolled = 99;
    }
  }
  private keys(): void {
    const { input } = this.ctx, v = input.stick('move'); if (input.pressed('pause')) { this.on.pause(); return; } if (Math.hypot(v.x, v.y) < 0.4) this.held = false; else if (!this.held) { this.held = true; if (this.keysOn) { const x = Math.abs(v.x) > Math.abs(v.y) ? Math.sign(v.x) : 0, y = x ? 0 : -Math.sign(v.y); this.cur = ((this.cur % COLS) + x + COLS) % COLS + ((Math.floor(this.cur / COLS) + y + ROWS) % ROWS) * COLS; } this.keysOn = true; this.aim(); }
    if (input.pressed('next') && this.phase === 'morning' && this.hand.length) { this.pick = (this.pick + 1) % this.hand.length; this.tray(); }
    if (input.pressed('ok')) { if (this.phase === 'show') this.rolled = 99; else if (this.phase === 'morning' && !this.hand.length) this.roll(); else if (this.keysOn) this.touch(this.cur); else { this.keysOn = true; this.aim(); } }
    if (this.phase === 'night') { if (input.pressed('undo')) this.on.done(); if (input.pressed('next') && this.sel >= 0 && this.s.slots[this.sel] >= 0) { const on = this.s.tags.includes(this.sel), n = labels(this.s.own); if (on || this.s.tags.length < n) { this.s.tags = on ? this.s.tags.filter((k) => k !== this.sel) : [...this.s.tags, this.sel]; this.wall.tag(this.sel, on ? -1 : this.s.slots[this.sel]); store(this.ctx, this.s); this.nightCard(); } } if (input.pressed('swap') && this.sel >= 0 && this.s.day >= 8 && this.s.swaps > 0 && this.s.slots[this.sel] >= 0) { this.swapping = this.sel; this.nightCard(); } }
    if (this.phase === 'count' && input.pressed('undo')) { this.s.count = []; store(this.ctx, this.s); this.wall.all(); this.morning(); }
  }
  private aim(): void { this.mark?.kill(); this.mark = sk.panel({ x: cx(this.cur), y: cy(this.cur), width: 82, height: 84, style: 'pick', layer: LAYER.wall + 8 }); }

  update(dt: number, open: boolean): void {
    this.open = open; if (!open) return; this.t += dt; this.notes.update(dt); if (this.phase !== 'over' || this.mode.kind !== 'night') this.wall.update(dt); this.fingers(); this.keys(); if (this.ctx.input.device === 'touch' && this.mark) { this.mark.kill(); this.mark = null; }
    if (this.hint) { const m = (this.t % 2.6) / 1.5, k = Math.min(1, m), e = k * k * (3 - 2 * k); this.hint.x = LX + 20 + (cx(18) - LX) * e; this.hint.y = 110 + (cy(18) - 130) * e; this.hint.alpha = m > 1 ? Math.max(0, 1 - (m - 1) * 3) : Math.min(1, m * 6); this.hint.visible = !this.drag; }
    if (this.phase === 'roll') { const n = Math.floor(this.t / 0.26); while (this.rolled < n && this.rolled < this.fresh.length) { const i = this.whereIs(this.fresh[this.rolled]), a = this.wall.face[i]; void a.tween({ scaleX: 1.1, scaleY: 1.1 }, 0.1).then(() => a.tween({ scaleX: 1, scaleY: 1 }, 0.14)); this.ctx.audio.play('open' + Math.floor(i / COLS), { volume: 0.3 }); this.rolled++; } if (this.t > this.fresh.length * 0.26 + 0.5) { this.wipe(); this.begin(); } }
    else if (this.phase === 'gone') { if (this.t > 1.05) this.come(); }
    else if (this.phase === 'day') { if (this.t > 0.6 && this.mode.kind !== 'friend') { this.wait -= dt; this.burn(); if (this.wait < 4 && this.wait > 0) { this.heel += dt; if (this.heel > 0.9) { this.heel = 0; this.ctx.audio.play('heel', { volume: 0.4 }); } } if (this.wait <= 0) this.giveUp(); } }
    else if (this.phase === 'show') { const n = this.mode.kind === 'friend' ? 0 : this.miss.length; if (this.rolled < n && this.t > this.rolled * 0.75 + 0.3) { const it = this.miss[this.rolled++], i = this.whereIs(it); if (i >= 0) { this.wall.pull(i, it, 1.4, true); this.ctx.audio.play('open' + Math.floor(i / COLS), { volume: 0.35 }); } } else if (this.rolled >= n && this.t > n * 0.75 + (n && this.rolled < 99 ? 0.9 : 0.1)) this.finish(); }
  }
}
export type { Who };
