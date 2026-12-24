// The Moon for a Clock: under the sky. One look after another: turn the hand, pull the sign or the moon, then see how it is.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, moonName, need } from './art';
import { BARE, BEFORE, LETTERS, apart, hour, nightSlack, nightStop, place, rng, stops, type Kind, type Stop, type Tool } from './sky';
import { LESSON, T, langOf, phase, say, type Line } from './words';
import { LAYER, Notes, sk, store, write, type Store } from './ui';

export type Mode = { kind: 'letter'; n: number; bare?: boolean } | { kind: 'first' } | { kind: 'last' } | { kind: 'night' } | { kind: 'sit' };
export interface End { errs: number[]; ok: boolean; hits: number; gold: boolean }
/** The path of the moon: a round arc, the same length for every degree. */
const R = 205, CY = 62, TURN = (1.43 * Math.PI) / 180, SEA = -70, DX = -104, DY = -300, DR = 132, FLAT = 2.7;
export const hhmm = (h: number): string => { const m = Math.round((((h % 24) + 24) % 24) * 60) % 1440; return `${Math.floor(m / 60)}:${String(m % 60).padStart(2, '0')}`; };
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Play {
  readonly mode: Mode; private ctx: Ctx; private s: Store; private on: { pause: () => void; end: (e: End) => void; card: () => void }; private notes: Notes; private sx: number;
  private list: Stop[] = []; private i = -1; private left: Actor[] = []; private marks: Actor[] = []; private phase: 'lesson' | 'ask' | 'show' | 'walk' | 'choose' | 'over' = 'ask'; private t = 0;
  private said = 0; private touched = false; private needle: Actor | null = null; private moon: Actor | null = null; private sign: Actor[] = []; private read: Actor | null = null; private grab: { id: number; what: 'hand' | 'sign' | 'moon' | 'fists' } | null = null; private go: Actor[] = [];
  private errs: number[] = []; private hits = 0; private booked = false; private hero: Actor; private steps = 0; private cloud: Actor | null = null; private hint: Actor | null = null; private free: Kind[] = []; private random = rng(Date.now() % 1e6); private lives = 3; private tops: Actor[] = []; private light = 180; private wobble: number[] = []; private open = false; private next: (() => void) | null = null;

  constructor(ctx: Ctx, s: Store, mode: Mode, on: { pause: () => void; end: (e: End) => void; card: () => void }) {
    this.ctx = ctx; this.s = s; this.mode = mode; this.on = on; this.sx = s.down ? -1 : 1; this.notes = new Notes(ctx); const put = this.put.bind(this); need(ctx, ['b-pause', 'dial', 'needle', 'needle-true', 'fist', 'dot', 'tick', 'ghost', 'walk-0', 'walk-1', 'finger', 't-card']);
    put('night', 0, 0, 760, 1000, LAYER.back); put('land', 0, -112, 760, 130, LAYER.back + 6); this.hero = put('walk-0', -190, -118, 58, 80, LAYER.back + 8); const b = put('b-pause', 228, 440, 62, 62, LAYER.hud + 2); b.onTap(() => { if (this.phase !== 'over') on.pause(); });
    if (mode.kind === 'letter') { this.list = stops(mode.n, s.tries[mode.n] ?? 0, mode.bare); if (LETTERS[mode.n].free) this.free = this.list.map((v) => v.kind); }
    else if (mode.kind === 'first' || mode.kind === 'last') this.list = BEFORE; if (mode.kind === 'sit') this.sit(); else this.step();
  }
  private put(image: string, x: number, y: number, w: number, h: number, layer: number): Actor { need(this.ctx, [image]); return this.ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer }); }
  private get lang(): ReturnType<typeof langOf> { return langOf(this.ctx); }
  private keep(a: Actor): Actor { this.left.push(a); return a; }
  private txt(x: number, y: number, t: string, size: number, color: string = C.pale, more: Parameters<typeof write>[7] = {}, layer: number = LAYER.card + 2): Actor { return this.keep(write(this.ctx, x, y, t, size, color, layer, more)); }
  private xy(off: number): [number, number] { const a = off * TURN; return [Math.sin(a) * R * this.sx, CY + Math.cos(a) * R]; }
  /** How much the disc is turned: the lit side looks along the path. */
  private tilt(off: number): number { return -off * 0.62 * this.sx; }
  private get stop(): Stop { return this.list[this.i]; }
  private get truth(): number { return hour(this.stop.light, this.stop.off); }
  get slack(): number { const m = this.mode; return m.kind === 'letter' ? (m.bare ? BARE.slack : LETTERS[m.n].slack) : m.kind === 'night' ? nightSlack(this.hits) : 60; }
  has(t: Tool): boolean { const m = this.mode; return m.kind !== 'first' && m.kind !== 'last' && !(m.kind === 'letter' && m.bare) && this.s.own.includes(t); }
  private disc(light: number, x: number, y: number, turn: number, layer: number = LAYER.moon, size = 162): Actor { const a = this.put(moonName(light), x, y, size, size, layer); a.angle = turn; if (this.sx < 0) a.scaleX = -1; return a; }
  private clear(): void { for (const a of [...this.left, ...this.marks, ...this.go]) a.kill(); this.left = []; this.marks = []; this.go = []; this.needle = this.moon = this.read = this.hint = null; this.sign = []; this.cloud = null; this.grab = null; }
  private top(): void {
    for (const a of this.tops) a.kill(); const m = this.mode, l = this.lang, put = (a: Actor): void => { this.tops.push(a); }; if (m.kind === 'sit') return;
    if (m.kind === 'night') { put(sk.panel({ x: -150, y: 440, width: 210, height: 54, style: 'dark', layer: LAYER.hud })); put(write(this.ctx, -176, 440, say(T.nightGot, l, this.hits), 21, C.pale, LAYER.hud + 1, { room: 150 })); for (let k = 0; k < 3; k++) { const a = this.put('stamp', 10 + k * 40, 440, 32, 37, LAYER.hud + 1); a.alpha = k < this.lives ? 1 : 0.2; put(a); } return; }
    for (let k = 0; k < 3; k++) { const a = this.put('foot', -236 + k * 40, 440, 38, 38, LAYER.hud + 1); a.alpha = k < this.i ? 1 : k === this.i ? 0.75 : 0.25; put(a); if (k < this.errs.length && m.kind === 'letter') { const ok = Math.abs(this.errs[k]) <= this.slack; a.alpha = ok ? 1 : 0.3; } }
    if (m.kind === 'letter') { put(sk.panel({ x: 40, y: 440, width: 290, height: 50, style: 'dark', layer: LAYER.hud })); put(write(this.ctx, 40, 440, say(T.slack, l, this.slack), 19, C.soft, LAYER.hud + 1, { room: 270 })); }
  }

  // ───────── From look to look ─────────
  private step(): void {
    this.clear(); this.i++; this.t = 0; const m = this.mode; if (m.kind === 'night') this.list[this.i] = nightStop(this.random); if (this.i >= this.list.length) { this.finish(); return; }
    if (this.free.length > 1) { this.choose(); return; } if (this.free.length) this.pickKind(this.free[0]); this.ready();
  }
  private pickKind(k: Kind): void { const j = this.list.findIndex((v, n) => n >= this.i && v.kind === k); [this.list[this.i], this.list[j]] = [this.list[j], this.list[this.i]]; this.free = this.free.filter((v) => v !== k); }
  private choose(): void {
    this.phase = 'choose'; this.top(); const l = this.lang, name: Record<Kind, Line> = { clock: T.kClock, south: T.kSouth, moon: T.kMoon }; this.keep(sk.panel({ x: 0, y: -290, width: 500, height: 300, style: 'page', layer: LAYER.card })); this.txt(0, -178, say(T.choose, l), 28); this.free.forEach((k, n) => this.button(0, -240 - n * 70, 380, 60, say(name[k], l), () => { this.pickKind(k); this.clear(); this.ready(); }, n ? 'side' : 'main')); this.next = () => { this.pickKind(this.free[0]); this.clear(); this.ready(); };
  }
  private button(x: number, y: number, w: number, h: number, text: string, fn: () => void, style = 'main'): Actor[] { const a = sk.panel({ x, y, width: w, height: h, style, layer: LAYER.card + 1 }), b = write(this.ctx, x, y + 1, text, 25, style === 'main' ? C.ink : C.pale, LAYER.card + 3, { room: w - 24 }); this.left.push(a, b); a.onTap(() => { if (this.open && this.t > 0.2) { this.ctx.audio.play('tap', { volume: 0.6 }); fn(); } }); return [a, b]; }
  private ready(): void {
    const { stop, mode } = this, l = this.lang; this.t = 0; this.touched = false; this.wobble = Array.from({ length: 10 }, () => 0.86 + this.random() * 0.3); this.top(); this.scene();
    const k = mode.kind === 'letter' && !mode.bare ? LESSON.findIndex((v) => v.at[0] === mode.n && v.at[1] === this.i) : -1;
    if (k >= 0 && !(this.s.tries[(mode as { n: number }).n] ?? 0)) { if (!this.s.learnt.includes(k)) { this.s.learnt.push(k); store(this.ctx, this.s); } this.phase = 'lesson'; this.keep(sk.panel({ x: 0, y: -300, width: 520, height: 330, style: 'page', layer: LAYER.card })); this.keep(this.put('who-old', -180, -236, 116, 146, LAYER.card + 2)); this.txt(62, -230, say(LESSON[k].text, l), 25, C.pale, { width: 340 }); const go = (): void => { this.clear(); this.scene(); this.ask(); }; this.button(0, -414, 280, 66, say(T.learnt, l), go); this.next = go; return; }
    void stop; this.ask();
  }
  /** Sky, path, moon. */
  private scene(): void {
    const { stop, mode } = this; if (stop.kind === 'south') { this.moon = this.keep(this.disc(stop.light, 0, 196, this.tilt(stop.off))); for (let d = -80; d <= 80; d += 10) this.keep(this.put(d % 10 ? 'dot' : 'tick', d * FLAT, SEA + 14, 14, 14, LAYER.path)).alpha = 0.8; return; }
    this.keep(this.put('tower', 0, SEA + 34, 58, 108, LAYER.back + 5)); for (let d = -90; d <= 90; d += 5) { const [x, y] = this.xy(d), big = d % 10 === 0; if (!big && !this.has('fists')) continue; if (y < SEA - 4) continue; const a = this.keep(this.put(d === 0 ? 'tick' : 'dot', x, y, d === 0 ? 22 : big ? 13 : 8, d === 0 ? 22 : big ? 13 : 8, LAYER.path)); a.alpha = this.has('fists') ? 1 : 0.85; }
    if (stop.kind === 'clock') { const [x, y] = this.xy(stop.off); this.moon = this.keep(this.disc(stop.light, x, y, this.tilt(stop.off))); } if (mode.kind === 'letter' && LETTERS[mode.n].cloud && !mode.bare && stop.kind !== 'moon') this.cloud = this.keep(this.put('cloud', -520, this.moon!.y, 470, 208, LAYER.moon + 3));
  }
  private plate(text: string): void { const a = this.txt(0, 372, text, 27, C.pale, { font: 'title', width: 480 }, LAYER.hud + 1); this.keep(sk.panel({ x: 0, y: 372, width: Math.min(520, a.width + 44), height: a.height + 24, style: 'dark', layer: LAYER.hud })); }
  private ask(): void {
    this.phase = 'ask'; this.t = 0; const { stop, mode } = this, l = this.lang; this.next = null;
    if (stop.kind === 'clock') { this.plate(say(T.clock, l)); this.said = mode.kind === 'letter' && mode.n === 0 && this.i === 0 ? 22 : [21, 23, 1, 3][Math.floor(this.random() * 4)]; if (Math.abs(apart(this.said, this.truth)) < 60) this.said = (this.said + 2) % 24; this.dial(); }
    else if (stop.kind === 'south') { this.plate(say(T.south, l, hhmm(this.truth))); this.said = 0; this.sign = [this.keep(this.put('post', 0, SEA + 60, 116, 180, LAYER.moon - 1)), this.txt(0, SEA + 106, say({ en: '{S}', ja: '{S}', zh: '{S}' }, l).toUpperCase(), l === 'en' ? 20 : 30, C.ink, { font: 'title', room: 66 }, LAYER.moon)]; this.panel(); }
    else { this.plate(say(T.moon, l, hhmm(this.truth))); this.said = 0; const [x, y] = this.xy(0); this.moon = this.keep(this.disc(stop.light, x, y, 0)); this.panel(); }
    const easy = say(stop.kind === 'clock' ? T.drag : stop.kind === 'south' ? T.dragSign : T.dragMoon, l); this.txt(stop.kind === 'clock' ? 146 : 0, stop.kind === 'clock' ? -216 : -206, easy, 19, C.soft, { room: 200 }); this.confirm(); this.lay(); if (this.has('card') || this.has('fine')) { const a = this.keep(this.put(this.has('fine') ? 't-fine' : 't-card', stop.kind === 'clock' ? 146 : -212, stop.kind === 'clock' ? -432 : -400, 84, 84, LAYER.card + 3)); a.onTap(() => { if (this.open) this.on.card(); }); }
    if ((mode.kind === 'letter' && mode.n < 1) || mode.kind === 'first' || (this.s.at < 10 && stop.kind !== 'clock')) this.hint = this.keep(this.put('finger', 0, 0, 72, 82, LAYER.fly)); if (mode.kind === 'letter' && mode.n === 0 && this.i === 1) this.notes.say(say(T.stretch, l), 6);
  }
  private confirm(): void { this.go = this.button(this.stop.kind === 'clock' ? 146 : 0, this.stop.kind === 'clock' ? -330 : -400, this.stop.kind === 'clock' ? 212 : 300, 76, say(T.answer, this.lang), () => this.answer()); for (const a of this.go) a.alpha = this.touched ? 1 : 0.35; }
  private dial(): void { this.keep(this.put('dial', DX, DY, 300, 300, LAYER.card)); for (let k = 1; k <= 12; k++) { const a = k * 30 * (Math.PI / 180); this.txt(DX + Math.sin(a) * 88, DY + Math.cos(a) * 88, String(k), k % 3 ? 25 : 34, C.ink, { font: 'num' }, LAYER.card + 1); } this.needle = this.keep(this.put('needle', DX, DY, 44, 280, LAYER.card + 3)); this.read = this.txt(146, -258, '', 44, C.moon, { font: 'num' }); this.showTime(); }
  private panel(): void { this.read = this.txt(0, -262, '', 34, C.moon, { room: 480 }); this.showPlace(); }
  /** 0 to 24 from the face: evening hours above six, morning hours below. */
  private night(h: number): number { return h < 6 || h >= 18 ? h : (h + 12) % 24; }
  private showTime(): void { if (this.needle) this.needle.angle = -(((this.said % 12) + 12) % 12) * 30; this.read?.setText(hhmm(this.said)); }
  private fists(d: number): string { const f = Math.round(Math.abs(d) / 5) / 2, l = this.lang; return f === 1 ? say(T.fist1, l) : say(T.fist, l, f); }
  private showPlace(): void {
    const o = this.said, l = this.lang, S = this.stop.kind === 'south'; if (S) { const x = -o * FLAT * this.sx; this.sign[0].x = x; this.sign[1].x = x; } else { const [x, y] = this.xy(o); this.moon!.x = x; this.moon!.y = y; this.moon!.angle = this.tilt(o); }
    this.read?.setText(Math.abs(o) < 2 ? say(T.up0, l) : say(o < 0 ? T.upL : T.upR, l, this.fists(o)));
  }
  private touch(): void { if (this.touched) return; this.touched = true; this.hint?.kill(); this.hint = null; for (const a of this.go) a.alpha = 1; }
  /** Fists from the middle to `to`; by hand they are never quite the same size. */
  private lay(to = 0): void { for (const a of this.marks) a.kill(); this.marks = []; if (!to) return; const s = Math.sign(to), exact = this.has('fists'); let at = 0; for (let n = 0; n < 9; n++) { const w = 10 * (exact ? 1 : this.wobble[n]); if (at + w * 0.5 > Math.abs(to)) break; const [x, y] = this.xy(s * (at + w / 2)); const a = this.put('fist', x, y, 48, 48, LAYER.moon + 1); a.angle = this.tilt(s * at); this.marks.push(a); at += w; } if (this.marks.length) { const [x, y] = this.xy(0); this.marks.push(write(this.ctx, x, y - 52, String(this.marks.length), 34, C.moon, LAYER.moon + 2, { font: 'num', outline: { color: C.ink, width: 6 } })); } }

  // ───────── The answer ─────────
  private error(): number { return this.stop.kind === 'clock' ? apart(this.said, this.truth) : (this.said - this.stop.off) * 4; }
  private answer(): void {
    if (this.phase !== 'ask' || !this.touched) return; const e = Math.round(this.error()), l = this.lang, { stop, mode } = this, ok = Math.abs(e) <= this.slack; if (!ok && !this.booked && mode.kind === 'letter' && this.has('book')) { this.booked = true; this.notes.say(say(stop.kind === 'clock' ? (e < 0 ? T.book0 : T.book1) : (stop.kind === 'moon') === e < 0 ? T.book3 : T.book2, l), 5); this.ctx.audio.play('page', { volume: 0.5 }); return; }
    this.phase = 'show'; this.t = 0; this.errs.push(e); if (ok) this.hits++; else this.lives--; this.top(); this.notes.clear(); if (mode.kind === 'first' || mode.kind === 'last') { this.ctx.audio.play('tap', { volume: 0.5 }); this.walk(); return; }
    this.ctx.audio.play(Math.abs(e) <= 10 ? 'spot' : ok ? 'yes' : 'no', { volume: 0.55 }); for (const a of this.go) a.kill(); this.go = []; this.lay(); if (this.cloud) { this.cloud.kill(); this.cloud = null; }
    // Where the moon would have to be, and where it is.
    const [x, y] = this.xy(stop.off); if (stop.kind === 'clock') { const o = place(stop.light, this.night(this.said)); if (Math.abs(o) <= 95 && Math.abs(e) > 10) { const [gx, gy] = this.xy(o), g = this.keep(this.put('ghost', gx, gy, 138, 138, LAYER.moon + 2)), m = this.keep(this.disc(stop.light, gx, gy, this.tilt(o), LAYER.moon - 1)); m.alpha = 0.4; void g; } const n = this.keep(this.put('needle-true', DX, DY, 44, 280, LAYER.card + 2)); n.angle = this.needle!.angle; void n.tween({ angle: -((this.truth % 12) * 30) + (Math.abs(-((this.truth % 12) * 30) - this.needle!.angle) > 180 ? Math.sign(this.needle!.angle + (this.truth % 12) * 30) * 360 : 0) }, 0.8, 'in-out'); if (this.needle) this.needle.alpha = 0.55; }
    else if (stop.kind === 'moon') { if (Math.abs(e) > 10) this.keep(this.put('ghost', this.moon!.x, this.moon!.y, 138, 138, LAYER.moon + 2)); void this.moon!.tween({ x, y, angle: this.tilt(stop.off) }, 0.9, 'in-out'); }
    else { const tx = -stop.off * FLAT * this.sx; if (Math.abs(e) > 10) { const g = this.keep(this.put('post', this.sign[0].x, SEA + 60, 116, 180, LAYER.moon - 2)); g.alpha = 0.35; } for (const a of this.sign) void a.tween({ x: tx }, 0.9, 'in-out'); }
    this.ctx.time.after(0.5, () => this.reason(e, ok));
  }
  /** The whole way of thinking, in three short lines. */
  private reason(e: number, ok: boolean): void {
    if (this.phase !== 'show') return; const l = this.lang, { stop } = this, big = Math.abs(e) <= 10, clock = stop.kind === 'clock'; this.keep(sk.panel({ x: 0, y: -310, width: 520, height: 316, style: 'page', layer: LAYER.fly + 1 })); const T2 = LAYER.fly + 3;
    this.txt(0, -186, big ? say(T.spot, l) : clock ? say(e < 0 ? T.early : T.late, l, Math.abs(e)) : say(T.off, l, Math.round(Math.abs(e) / 4) / 10), 34, ok ? C.moon : C.coral, { font: 'title', room: 470 }, T2);
    const a = [say(T.why, l, say(phase(stop.light), l), hhmm(hour(stop.light, 0))), stop.off ? say(stop.off < 0 ? T.whyL : T.whyR, l, this.fists(stop.off), Math.abs(stop.off) * 4) : say(T.why0, l), say(T.so, l, hhmm(this.truth))]; a.forEach((t, k) => this.txt(0, -240 - k * 42, t, 22, k === 2 ? C.moon : C.pale, { room: 490 }, T2));
    const p = sk.panel({ x: 0, y: -418, width: 300, height: 66, style: 'main', layer: T2 }); this.left.push(p); this.txt(0, -417, say(T.go, l), 26, C.ink, { room: 270 }, T2 + 1); const go = (): void => { if (this.phase === 'show') this.walk(); }; p.onTap(() => { if (this.open) { this.ctx.audio.play('tap', { volume: 0.6 }); go(); } }); this.next = go; this.t = 0;
  }
  private walk(): void { this.next = null; this.phase = 'walk'; this.t = 0; this.steps = 0; this.clear(); if (this.mode.kind === 'night' && this.lives <= 0) { this.finish(); return; } }
  private finish(): void { this.phase = 'over'; this.on.end({ errs: this.errs, ok: this.hits >= 2, hits: this.hits, gold: this.errs.length === 3 && this.errs.every((e) => Math.abs(e) <= 10) }); }

  // ───────── A whole night ─────────
  private sit(): void {
    this.phase = 'ask'; this.touched = true; this.clear(); const l = this.lang; this.list = [{ kind: 'moon', light: this.light, off: 0 }]; this.i = 0; this.keep(this.put('tower', 0, SEA + 34, 58, 108, LAYER.back + 5)); for (let d = -90; d <= 90; d += 10) { const [x, y] = this.xy(d); if (y > SEA) this.keep(this.put(d ? 'dot' : 'tick', x, y, d ? 13 : 22, d ? 13 : 22, LAYER.path)).alpha = 0.85; } this.moon = this.keep(this.disc(this.light, 0, 0, 0)); this.dial(); this.showSit(); this.txt(146, -200, say(T.dragMoon, l), 19, C.soft, { room: 200 });
    [45, 90, 135, 180, 225, 270, 315].forEach((v, k) => { const a = this.keep(this.disc(v, -232 + k * 63, 432, 0, LAYER.hud, 80)); if (v === this.light) this.keep(this.put('ghost', -232 + k * 63, 432, 68, 68, LAYER.hud + 1)); a.onTap(() => { if (this.open && v !== this.light) { this.light = v; this.ctx.audio.play('tap', { volume: 0.5 }); this.sit(); } }); }); this.tops.forEach((a) => a.kill()); this.tops = [this.txt(146, -330, say(phase(this.light), l), 21, C.pale, { width: 210 })];
  }
  private showSit(): void { const [x, y] = this.xy(this.said); if (this.moon) { this.moon.x = x; this.moon.y = y; this.moon.angle = this.tilt(this.said); this.moon.visible = y > SEA - 40; } const h = hour(this.light, this.said); if (this.needle) this.needle.angle = -((h % 12) * 30); this.read?.setText(hhmm(h)); }

  // ───────── Hands ─────────
  private arc(x: number, y: number): number { return clamp((Math.atan2(x * this.sx, y - CY) / TURN), -88, 88); }
  private fingers(): void {
    const sit = this.mode.kind === 'sit', k = this.stop?.kind; for (const f of this.ctx.input.pointers) {
      if (f.pressed && !this.grab) { const [mx, my] = this.moon ? [this.moon.x, this.moon.y] : [999, 999]; if (!sit && k === 'clock' && Math.hypot(f.x - DX, f.y - DY) < DR + 26) this.grab = { id: f.id, what: 'hand' }; else if (sit && Math.hypot(f.x - DX, f.y - DY) < DR + 20) this.grab = { id: f.id, what: 'hand' }; else if (k === 'south' && f.y < 80 && f.y > -180) this.grab = { id: f.id, what: 'sign' }; else if (k === 'moon' && (Math.hypot(f.x - mx, f.y - my) < 92 || Math.abs(Math.hypot(f.x, f.y - CY) - R) < 60) && f.y > SEA - 60 && f.y < 340) this.grab = { id: f.id, what: 'moon' }; else if (k === 'clock' && f.y > SEA - 20 && Math.abs(Math.hypot(f.x, f.y - CY) - R) < 80 && f.y < 340) this.grab = { id: f.id, what: 'fists' }; }
      const g = this.grab; if (!g || g.id !== f.id) continue; if (!f.down) { this.grab = null; continue; }
      if (g.what === 'hand') { if (Math.hypot(f.x - DX, f.y - DY) < 22) continue; const h = ((Math.atan2(f.x - DX, f.y - DY) / Math.PI) * 6 + 12) % 12; if (sit) { let o = place(this.light, h); const p = place(this.light, h + 12); if (Math.abs(p) < Math.abs(o)) o = p; this.said = clamp(o, -90, 90); this.showSit(); } else this.turn(this.night(Math.round(h * 12) / 12)); }
      else if (g.what === 'sign') this.move(clamp((-f.x * this.sx) / FLAT, -88, 88)); else if (g.what === 'moon') { if (sit) { this.said = this.arc(f.x, f.y); this.showSit(); } else this.move(this.arc(f.x, f.y)); } else { this.lay(this.arc(f.x, f.y)); if (this.mode.kind === 'letter' && this.mode.n === 0) this.notes.clear(); }
    }
  }
  private turn(h: number): void { if (Math.floor(h) !== Math.floor(this.said)) this.ctx.audio.play('tick', { volume: 0.4 }); this.said = (h + 24) % 24; this.touch(); this.showTime(); }
  private move(o: number): void { if (Math.floor(o / 10) !== Math.floor(this.said / 10)) this.ctx.audio.play('tick', { volume: 0.25 }); this.said = o; this.touch(); this.showPlace(); }
  private keys(dt: number): void {
    const { input } = this.ctx, v = input.stick('move'); if (input.pressed('pause')) { this.on.pause(); return; } const ok = input.pressed('ok'); if (ok && this.next && this.t > 0.25) { this.ctx.audio.play('tap', { volume: 0.5 }); const n = this.next; n(); return; } if (this.phase !== 'ask') return;
    const x = Math.abs(v.x) > 0.3 ? v.x : 0, slow = input.down('fine') ? 0.2 : 1; if (this.mode.kind === 'sit') { if (x) { this.said = clamp(this.said + x * this.sx * dt * 34 * slow, -90, 90); this.showSit(); } return; }
    if (x) { if (this.stop.kind === 'clock') this.turn(this.night(this.said + x * dt * 1.7 * slow)); else this.move(clamp(this.said + x * dt * 32 * slow * this.sx * (this.stop.kind === 'south' ? -1 : 1), -88, 88)); }
    if (ok) this.answer(); if (input.pressed('card') && (this.has('card') || this.has('fine'))) this.on.card(); if (Math.abs(v.y) > 0.5 && this.stop.kind === 'clock' && !this.marks.length) this.lay(this.stop.off);
  }
  update(dt: number, open: boolean): void {
    this.open = open; if (!open) return; this.t += dt; this.notes.update(dt); if (this.phase === 'ask') this.fingers(); this.keys(dt);
    if (this.hint && !this.touched) { const u = (this.t % 2.4) / 1.6, e = u > 1 ? 1 : u * u * (3 - 2 * u), k = this.stop.kind; this.hint.alpha = u > 1 ? Math.max(0, 1 - (u - 1) * 3) : Math.min(1, u * 5); if (k === 'clock') { const a = ((((this.said % 12) * 30 + e * 50) * Math.PI) / 180); this.hint.x = DX + Math.sin(a) * 104 + 8; this.hint.y = DY + Math.cos(a) * 104 - 34; } else if (k === 'south') { this.hint.x = 10 - e * 90; this.hint.y = -30; } else { const [x, y] = this.xy(e * 32); this.hint.x = x + 8; this.hint.y = y - 40; } }
    if (this.cloud) { const c = (this.t % 11) / 11; this.cloud.x = -520 + c * 1040 + (this.moon?.x ?? 0); }
    if (this.phase === 'walk') { const n = Math.max(1, this.mode.kind === 'night' ? 6 : this.list.length), to = -190 + (((this.i % n) + 1) / n) * 360, from = -190 + ((this.i % n) / n) * 360, u = Math.min(1, this.t / 1.1); this.hero.x = from + (to - from) * u; const s = Math.floor(this.t / 0.16); if (s !== this.steps) { this.steps = s; this.hero.setImage('walk-' + (s % 2)); if (s % 2) this.ctx.audio.play('step', { volume: 0.3 }); } if (u >= 1) { this.hero.setImage('walk-0'); if (this.mode.kind === 'night' && this.i % n === n - 1) this.hero.x = -190; this.step(); } }
  }
}
