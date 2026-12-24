// One More in the Air: one show. The seven rows are the next seven beats; everything comes down one row a beat.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, need } from './art';
import { BEAT, BEATS, DROPS, NAMES, PLACES as DATA, REACH, ROWS, Show, waves, type Kind } from './juggle';
import { LAYER, Notes, sk, write, type Store } from './ui';
import { PLACES, T, langOf, say, type Lang } from './words';

export type Mode = { kind: 'place'; n: number } | { kind: 'own'; bag: Kind[] };
export interface End { show: Show; hold: number[] }
const X = 22, TOP = 326, STEP = 74, HAND = -190, ME = -262, TRAY = -426;
export const rowY = (h: number): number => (h > 0 ? TOP - (ROWS - h) * STEP : HAND);
interface Flying { kind: Kind; row: number; a: Actor; id: number }

export class Play {
  readonly mode: Mode; readonly show: Show; private ctx: Ctx; private lang: Lang; private on: { pause: () => void; end: (e: End) => void }; private notes: Notes;
  private rows: Actor[] = []; private nums: Actor[] = []; private aim: Actor; private mark = 3; private lit: boolean[] = []; private up: Flying[] = []; private inHand: Flying | null = null; private hats: { t: number; a: Actor }[] = []; private me: Actor; private pose = ''; private bulbs: Actor[] = []; private slips: Actor[] = []; private bar: Actor; private count: Actor; private tray: { k: Kind; all: Actor[]; n: Actor }[] = []; private next: Kind | -1 = -1; private fans: Actor[] = []; private glad = 0; private cat: Actor | null = null;
  private t = 0; private thrown = false; private wait = 1.1; private over = false; private lesson: number; private finger: Actor | null = null; private hold = [0, 0, 0, 0, 0, 0, 0, 0]; private said = 3; private held = false; private ten = 0; private full: number; private met = false; private crowd: number[];
  constructor(ctx: Ctx, s: Store, mode: Mode, on: Play['on']) {
    this.ctx = ctx; this.mode = mode; this.on = on; this.lang = langOf(ctx); const place = mode.kind === 'place' ? mode.n : 13, bag = mode.kind === 'place' ? DATA[place].bag : mode.bag; this.full = mode.kind === 'place' ? DATA[place].full : 0; this.show = new Show(bag, mode.kind === 'place' ? waves(place) : waves(20, 0.07)); this.lesson = s.taught ? 0 : 1;
    const wall = 'wall-' + (mode.kind === 'own' ? 3 : Math.min(3, Math.floor(place / 4))), kinds = [...new Set(bag)]; need(ctx, [wall, 'rung', 'rung-on', 'rung-aim', 'hat', 'bulb', 'bulb-on', 'slip', 'slip-on', 'b-pause', 'finger', 'sign-' + place, 'fan-5', ...kinds.map((k) => NAMES[k]), ...['hold', 'toss', 'wave', 'oops', 'bow', 'wait'].map((p) => 'me-' + p)]);
    ctx.world.spawn({ x: 0, y: 0, image: wall, size: { width: 700, height: 1000 }, layer: LAYER.back }); this.notes = new Notes(ctx);
    for (let h = 1; h <= ROWS; h++) { const y = rowY(h); this.rows.push(ctx.world.spawn({ x: X, y, image: 'rung', size: { width: 420, height: 90 }, layer: LAYER.rows })); this.nums.push(write(ctx, -218, y, String(h), 36, C.white, LAYER.rows + 1, { font: 'num' })); this.lit.push(false); }
    this.aim = ctx.world.spawn({ x: X, y: rowY(3), image: 'rung-aim', size: { width: 440, height: 100 }, layer: LAYER.rows + 2 });
    this.show.hats.forEach((h, t) => { if (h) { const a = ctx.world.spawn({ x: X, y: rowY(1), image: 'hat', size: { width: 90, height: 70 }, layer: LAYER.thing }); a.alpha = 0; this.hats.push({ t, a }); } });
    // Those who watch: more of them at every place.
    const n = 4 + Math.min(4, Math.floor(place / 3)); this.crowd = Array.from({ length: n }, (_, i) => (i < 2 ? [1, 2][i] : [0, 3, 4, 6, 7, 8, 9, 10, 11, 14][(i * 3 + place) % 10])); if (mode.kind === 'place' && mode.n === 7) this.crowd[2] = 5; need(ctx, this.crowd.flatMap((f) => ['fan-' + f, 'glad-' + f])); this.crowd.forEach((f, i) => { const side = i % 2 ? 1 : -1, back = i >> 1; this.fans.push(ctx.world.spawn({ x: side * (232 - (back % 2) * 74 + (back > 1 ? -36 : 0)), y: -322 + back * 13, image: 'fan-' + f, size: { width: 110, height: 144 }, layer: LAYER.fans - back })); });
    this.me = ctx.world.spawn({ x: X - 61, y: ME, image: 'me-wait', size: { width: 260, height: 260 }, layer: LAYER.me }); sk.panel({ x: 0, y: -440, width: 570, height: 128, style: 'floor', layer: LAYER.hud - 4 });
    sk.panel({ x: 0, y: 432, width: 570, height: 116, style: 'floor', layer: LAYER.hud - 4 }); const pause = ctx.world.spawn({ x: -224, y: 432, image: 'b-pause', size: { width: 72, height: 72 }, layer: LAYER.hud }); pause.onTap(() => { if (!this.over) this.on.pause(); });
    if (this.full) for (let i = 0; i < 10; i++) this.bulbs.push(ctx.world.spawn({ x: -158 + i * 29, y: 436, image: 'bulb', size: { width: 34, height: 34 }, layer: LAYER.hud })); ctx.world.spawn({ x: 0, y: 392, shape: { kind: 'rect', width: 500, height: 7, color: '#33205c' }, layer: LAYER.hud }); this.bar = ctx.world.spawn({ x: 0, y: 392, shape: { kind: 'rect', width: 500, height: 7, color: C.pink }, layer: LAYER.hud + 1 });
    for (let i = 0; i < DROPS; i++) this.slips.push(ctx.world.spawn({ x: 164 + i * 36, y: 414, image: 'slip', size: { width: 38, height: 38 }, layer: LAYER.hud })); this.count = write(ctx, 200, 450, '×0', 38, C.gold, LAYER.hud, { font: 'num' });
    kinds.forEach((k, i) => { const x = (i - (kinds.length - 1) / 2) * 116, p = sk.panel({ x, y: TRAY, width: 106, height: 84, style: 'tray', layer: LAYER.hud }), a = ctx.world.spawn({ x: x - 16, y: TRAY, image: NAMES[k], size: { width: 72, height: 72 }, layer: LAYER.hud + 1 }), c = write(ctx, x + 34, TRAY - 14, '0', 26, C.white, LAYER.hud + 1, { font: 'num' }); this.tray.push({ k, all: [p, a, c], n: c }); }); this.next = bag[0];
    if (mode.kind === 'place' && (s.shows[place] ?? 0) >= 4) { this.cat = ctx.world.spawn({ x: 226, y: rowY(4), image: 'fan-5', size: { width: 66, height: 86 }, layer: LAYER.thing + 2 }); this.cat.alpha = 0; } if (mode.kind === 'place') this.notes.say(say(PLACES[place], this.lang), 1.4); this.paint();
  }
  private set(p: string): void { if (this.pose !== p) { this.pose = p; this.me.setImage('me-' + p); } }
  /** Lights the rows that would take what is in the hand, or what would be taken up next. */
  private paint(): void {
    const s = this.show, free = !s.wave && s.t >= 0 && !this.over, k = s.hand >= 0 ? s.hand : !this.thrown && free ? this.nextKind() : -1;
    this.rows.forEach((a, i) => { const on = free && s.can(i + 1, k as Kind); if (on !== this.lit[i]) { this.lit[i] = on; a.setImage(on ? 'rung-on' : 'rung'); } a.alpha = on && s.hand < 0 ? 0.62 : 1; this.nums[i].alpha = on ? 1 : 0.42; });
    const left = (q: Kind): number => s.ground.filter((g) => g === q).length; for (const t of this.tray) { const n = left(t.k); t.n.setText(String(n)); for (const a of t.all) a.alpha = n ? (this.nextKind() === t.k ? 1 : 0.6) : 0.22; } this.slips.forEach((a, i) => a.setImage(i < s.drops ? 'slip-on' : 'slip')); this.count.setText('×' + s.up);
    if (this.full) { const ten = Math.min(10, Math.floor((s.score / this.full) * 10)); while (this.ten < ten) { const b = this.bulbs[this.ten++]; b.setImage('bulb-on'); b.scaleX = b.scaleY = 1.7; void b.tween({ scaleX: 1, scaleY: 1 }, 0.3, 'out'); } }
  }
  private nextKind(): Kind | -1 { const g = this.show.ground; return this.next >= 0 && g.includes(this.next as Kind) ? this.next : (g[0] ?? -1); }
  /** A row was chosen by finger, key or pad. */
  choose(h: number): void {
    const s = this.show; if (this.over || s.t < 0) return; if (this.thrown || s.wave || (s.hand < 0 && !s.ground.length)) { this.aimAt(h); return; }
    const k = s.hand >= 0 ? s.hand : this.nextKind(); if (!s.can(h, k as Kind)) { this.aimAt(h); this.ctx.audio.play('no', { volume: 0.25 }); return; } if (s.hand < 0) this.take(k as Kind); this.aimAt(h); this.throwTo(h);
  }
  private aimAt(h: number): void { this.mark = h; this.aim.y = rowY(h); }
  private take(k: Kind): void { if (!this.show.pick(k)) return; const t = this.tray.find((x) => x.k === k), a = this.ctx.world.spawn({ x: t ? t.all[1].x : 0, y: TRAY, image: NAMES[k], size: { width: 96, height: 96 }, layer: LAYER.thing + 1 }); this.inHand = { kind: k, row: 0, a, id: this.show.thrown }; }
  private throwTo(h: number): void {
    const s = this.show, f = this.inHand; if (!f) return; const ok = s.toss(h); this.thrown = true; this.inHand = null; this.finger?.kill(); this.finger = null;
    if (ok) { f.row = h; this.up.push(f); const side = f.id % 2 ? 1 : -1, y = rowY(h); void f.a.tween({ x: X + side * 78, y: (y + HAND) / 2 + 40, angle: side * 90 }, 0.12, 'linear').then(() => { if (f.row > 0) void f.a.tween({ x: X, y: rowY(f.row), angle: 0 }, 0.14, 'out'); }); this.set('toss'); this.ctx.audio.play(NAMES[f.kind], { volume: 0.5, rate: 0.9 + h * 0.05 }); const n = s.up; if (n >= 4) this.ctx.audio.play(n >= 6 ? 'high6' : n === 5 ? 'high5' : 'high4', { volume: 0.3 });
      if (n > this.said) { this.said = n; if (n < 7) { this.notes.say(say([T.four, T.five, T.six][n - 4], this.lang), 1.2); this.cheer(); this.ctx.audio.play('ooh', { volume: 0.4 }); } } if (this.lesson) this.teach(h); }
    else { this.set('oops'); this.ctx.audio.play('drop', { volume: 0.55 }); this.ctx.audio.play('aww', { volume: 0.35 }); this.notes.say(say(T.drop, this.lang, s.drops), 1.5); void f.a.tween({ x: X + 120, y: -350, angle: 160 }, 0.4, 'in').then(() => void f.a.tween({ alpha: 0, y: -330 }, 0.3, 'out').then(() => f.a.kill())); }
    this.paint(); if (s.drops >= DROPS) this.finish();
  }
  private cheer(): void { this.glad = 1.3; this.fans.forEach((a, i) => a.setImage('glad-' + this.crowd[i])); }
  /** The first throws wait for the finger. */
  private teach(h: number): void { this.lesson++; if (this.lesson === 2) this.notes.say(say(T.later, this.lang, h), 2.6); if (this.lesson === 3) this.notes.say(say(T.empty, this.lang), 3); if (this.lesson > 6) { this.lesson = 0; this.notes.say(say(T.clock, this.lang), 1.8); } }
  private point(): void { const h = 3; if (!this.show.can(h, this.show.hand >= 0 ? this.show.hand : this.nextKind()) || this.finger) return; this.finger = this.ctx.world.spawn({ x: X + 120, y: rowY(h) - 70, image: 'finger', size: { width: 90, height: 110 }, layer: LAYER.note + 3 }); void this.finger.tween({ y: rowY(h) - 38 }, 0.5, 'out'); if (this.lesson === 1) this.notes.say(say(T.here, this.lang), 30); }
  private step(): void {
    const s = this.show; if (this.inHand && !this.thrown) { this.throwTo(this.mark); if (this.over) return; } s.next(); this.t = 0; this.thrown = false; this.ctx.audio.play(s.t % 4 ? 'beat' : 'bass', { volume: s.t % 4 ? 0.2 : 0.34 }); if (s.t >= BEATS) { this.finish(); return; } this.hold[s.up + (s.hand >= 0 ? 1 : 0)]++;
    for (const f of this.up) { f.row--; void f.a.tween({ x: X, y: rowY(f.row), angle: 0 }, 0.15, 'in-out'); } const got = this.up.findIndex((f) => f.row === 0); if (got >= 0) { this.inHand = this.up.splice(got, 1)[0]; this.inHand.id = s.thrown; this.ctx.audio.play('catch', { volume: 0.25 }); }
    for (const h of this.hats) { const r = h.t - s.t; if (r <= ROWS && r >= 0) { h.a.alpha = r ? 1 : 0; void h.a.tween({ y: rowY(r) }, r === ROWS ? 0.01 : 0.15, 'in-out'); if (r === ROWS - 1 && !this.met) { this.met = true; if (this.mode.kind === 'place' && this.mode.n < 5) this.notes.say(say(T.hat, this.lang), 2.6); } } else h.a.alpha = 0; }
    if (this.cat) { const h = this.hats.find((x) => x.t > s.t && x.t <= s.t + ROWS); this.cat.alpha = h ? 1 : 0; if (h) void this.cat.tween({ y: rowY(h.t - s.t) + 6 }, 0.15, 'in-out'); }
    if (s.wave) { this.set('wave'); this.ctx.audio.play('wave', { volume: 0.3 }); } else this.set(s.hand >= 0 ? 'hold' : 'wait'); this.bar.scaleX = 1 - s.t / BEATS; this.bar.x = -250 * (s.t / BEATS); this.paint();
  }
  private finish(): void { this.over = true; this.aim.alpha = 0; this.finger?.kill(); this.set(this.show.drops >= DROPS ? 'oops' : 'bow'); this.paint(); this.notes.say(say(this.show.drops >= DROPS ? T.out : T.end, this.lang), 3); this.cheer(); this.glad = 9; this.ctx.audio.play('clap', { volume: 0.5 }); this.up.forEach((f, i) => void f.a.tween({ x: X - 140 + i * 56, y: -170 - (i % 2) * 20, alpha: 0 }, 0.9, 'in')); this.ctx.time.after(1.7, () => this.on.end({ show: this.show, hold: this.hold })); }
  /** Another thing from the tray for the next free hand. */
  private swap(d: number): void { const l = this.tray.filter((t) => this.show.ground.includes(t.k)).map((t) => t.k); if (!l.length) return; this.next = l[(l.indexOf(this.nextKind() as Kind) + d + l.length) % l.length]; this.ctx.audio.play('tap', { volume: 0.4 }); this.paint(); }
  update(dt: number, open: boolean): void {
    if (!open) return; const { input } = this.ctx; this.notes.update(dt); if (this.glad > 0) { this.glad -= dt; if (this.glad <= 0) this.fans.forEach((a, i) => a.setImage('fan-' + this.crowd[i])); } if (this.over) return; if (input.pressed('pause')) { this.on.pause(); return; }
    if (this.wait > 0) { this.wait -= dt; if (this.wait <= 0) this.step(); return; }
    for (const p of input.pointers) if (p.pressed) { if (p.y > -152 && p.y < 366 && Math.abs(p.x) < 262) this.choose(Math.max(1, Math.min(ROWS, Math.round(ROWS - (TOP - p.y) / STEP)))); else if (p.y < -376) { const t = this.tray.find((q) => Math.abs(p.x - q.all[0].x) < 58 && this.show.ground.includes(q.k)); if (t) { this.next = t.k; this.ctx.audio.play('tap', { volume: 0.4 }); this.paint(); } } }
    for (let h = 1; h <= ROWS; h++) if (input.pressed('r' + h)) this.choose(h); const v = input.stick('move'); if (Math.hypot(v.x, v.y) < 0.4) this.held = false; else if (!this.held) { this.held = true; if (Math.abs(v.y) >= Math.abs(v.x)) this.aimAt(Math.max(1, Math.min(ROWS, this.mark + Math.sign(v.y)))); else this.swap(Math.sign(v.x)); } if (input.pressed('ok')) this.choose(this.mark); if (input.pressed('swap')) this.swap(1);
    const s = this.show; if (this.lesson && !this.thrown && !s.wave && (s.hand >= 0 || s.ground.length)) { this.point(); return; } this.t += dt; if (this.t >= BEAT) this.step();
  }
}
export { REACH };
