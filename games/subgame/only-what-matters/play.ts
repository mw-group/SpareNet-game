// One queue at the door: look, ask by lifting a cloth, open, and see what everybody was hiding.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, pic } from './art';
import { Door, FROWNS, keeps, row, state, type Guest, type Rnd, type Seen, type Sign } from './rules';
import { even, fill, sk, write } from './ui';
import { SIGNS, T, langOf, say, type Lang, type Line } from './words';

export interface Job { parts: { sign: Sign; n: number; text: string; oops: Line }[]; faces: number[]; like: Seen | null; teach: boolean; random: Rnd }
export type End = 'home' | 'oops' | 'left';
interface Plate { base: Actor; icon: Actor; cross: Actor | null; cloth: Actor | null; mark: Actor | null; y: number }
interface One { g: number; body: Actor; plates: Plate[]; x: number; tx: number; y: number; hop: number; tick: Actor | null; tea: Actor | null; gone: boolean; first: Seen }
export const HOLD = 0.3;
const TUNES = [[0, 2, 4, 2, 5, 4, 2, 0], [4, 2, 0, 2, 4, 5, 4, 7], [0, 4, 2, 5, 4, 7, 5, 7], [7, 5, 4, 5, 2, 4, 2, 0]];

/** The picture on a sign. It decides, the words only help. */
export function drawSign(ctx: Ctx, sign: Sign, x: number, y: number, z: number, layer: number, keep: (a: Actor) => void): { x: number; i: number }[] {
  const [a, b, c] = sign.on, L: [string, number, number?][] = { if: [[a, 80, 0], ['arrow', 76], [b, 80, 1]], only: [[b, 80, 1], ['arrow', 76], [a, 80, 0]], unless: [['!' + a, 80, 0], ['arrow', 76], [b, 80, 1]], nand: [['ban', 84], [a, 80, 0], ['plus', 40], [b, 80, 1]], iff: [[a, 80, 0], ['arrowb', 100], [b, 80, 1]], and: [[a, 80, 0], ['plus', 40], [b, 80, 1], ['arrow', 76], [c, 80, 2]], or: [[a, 80, 0], ['or', 32], [b, 80, 1], ['arrow', 76], [c, 80, 2]], both: [[a, 80, 0], ['arrow', 76], [c, 80, 2], ['', 44], [b, 80, 1], ['arrow', 76], [c, 80, 2]], chain: [[a, 80, 0], ['arrow', 76], [b, 80, 1], ['arrow', 76], [c, 80, 2]] }[sign.kind] as [string, number, number?][];
  const all = L.reduce((n, l) => n + l[1] + 8, -8), out: { x: number; i: number }[] = []; let at = x - (all * z) / 2;
  for (const [n, w, i] of L) { const cx = at + (w * z) / 2; at += (w + 8) * z; if (!n) continue; const not = n[0] === '!', name = i === undefined ? n : 'i.' + (not ? n.slice(1) : n), s = ctx.world.spawn({ x: cx, y, image: pic(ctx, name), layer }); s.scaleX = s.scaleY = z; keep(s); if (not) { const o = ctx.world.spawn({ x: cx, y, image: pic(ctx, 'no'), layer: layer + 0.1 }); o.scaleX = o.scaleY = z; keep(o); } if (i !== undefined) out.push({ x: cx, i }); } return out;
}

export class Queue {
  door!: Door; part = 0; frowns = 0; asked = 0; lucky = 0; ended: End | null = null; opening = false; failed: { seen: Seen; text: string } | null = null;
  private lang: Lang; private ones: One[] = []; private sign: Actor[] = []; private keep: Actor[] = []; private faces: Actor[] = []; private notes: { a: Actor[]; t: number; on: () => [number, number] | null }[] = []; private naps: { t: number; go: () => void }[] = []; private bits: { a: Actor; vx: number; vy: number; t: number }[] = [];
  private at: [number, number] = [0, 0]; private frame: Actor | null = null; private held = false; private press: { g: number; i: number; t: number; key: boolean } | null = null; private bar: Actor; private time = 0; private hint: Actor[] = []; private hand: Actor | null = null; private taught = 0; private lamp: Actor; private swing = 0; private fast = false; private tune: number[]; private knob: Actor; private cat: Actor | null = null; private dead = false; /** Few guests stand larger. */ private z = 1; private feet = -22;

  constructor(readonly ctx: Ctx, readonly job: Job) {
    this.lang = langOf(ctx); this.keep.push(ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'hall'), layer: -20 })); this.lamp = ctx.world.spawn({ x: 452, y: 128, image: pic(ctx, 'lampon'), layer: 1 }); this.keep.push(this.lamp); this.tune = TUNES[Math.floor(ctx.random.next() * 4)]; this.bar = ctx.world.spawn({ x: 0, y: 0, layer: 14, shape: { kind: 'rect', width: 10, height: 10, color: PAL.amber } }); this.bar.visible = false; this.keep.push(this.bar);
    const [x, y, w, h] = this.doorSpot; this.knob = sk.panel({ x, y, width: w, height: h, style: 'main', layer: 9 }); this.keep.push(this.knob, write(ctx, x, y, say(T.open, this.lang), 40, PAL.ink, 10, { font: 'title', room: w - 16 }));
    for (let i = 0; i <= FROWNS; i++) { const a = ctx.world.spawn({ x: -596 + i * 66, y: 306, image: pic(ctx, 'calm'), layer: 8 }); a.scaleX = a.scaleY = 0.86; this.faces.push(a); } this.begin(job.like); if (job.teach) this.tell(T.h0);
  }
  get doorSpot(): [number, number, number, number] { return [546, -118, 164, 116]; }
  private get kind(): Sign['kind'] { return this.job.parts[this.part].sign.kind; }
  private begin(like: Seen | null): void {
    const { ctx, job } = this, p = job.parts[this.part]; for (const a of this.sign) a.kill(); this.sign = []; const w = 780, x = 10, y = 266; this.sign.push(sk.panel({ x, y, width: w, height: 178, style: 'board', layer: 3 })); drawSign(ctx, p.sign, x, y + 34, 1, 5, (a) => this.sign.push(a)); const f = fill(p.text, 34, w - 50, 80); this.sign.push(write(ctx, x, y - 48, f.text, f.size, PAL.ink, 5, { room: w - 40 }));
    for (const a of this.sign) { const to = a.y; a.y = to + 220; void a.tween({ y: to }, 0.45, 'out'); }
    const r = job.random, g: Guest[] = row(p.sign.kind, p.n, job.faces, r, like); this.door = new Door(p.sign.kind, g); const n = g.length, big = n < 7 && p.sign.on.length < 3; this.z = big ? 1.25 : 1; this.feet = big ? -66 : -22; const gap = n > 6 ? 128 : n > 4 ? 170 : 210, x0 = -100 - ((n - 1) * gap) / 2; this.ones = g.map((q, i) => this.stand(q, i, x0 + i * gap, p.sign)); this.at = [0, Math.max(0, g[0].seen.indexOf(null))];
  }
  private stand(q: Guest, g: number, x: number, sign: Sign): One {
    const { ctx } = this, body = ctx.world.spawn({ x: x - 900, y: this.feet + 92 * this.z, image: pic(ctx, 'g.' + q.who), layer: 4 }), z = this.z, o: One = { g, body, plates: [], x: x - 900 - g * 60, tx: x, y: this.feet, hop: g * 0.7, tick: null, tea: null, gone: false, first: [...q.seen] };
    sign.on.forEach((n, i) => { const y = this.feet - 10 - 44 * z - i * 86 * z, known = q.seen[i] !== null, base = ctx.world.spawn({ x, y, image: pic(ctx, known ? 'plate' : 'off'), layer: 6 }), icon = ctx.world.spawn({ x, y, image: pic(ctx, (known ? 'i.' : 'j.') + n), layer: 7 }), cloth = known ? null : ctx.world.spawn({ x, y, image: pic(ctx, 'cloth'), layer: 8 }), mark = known ? null : ctx.world.spawn({ x: x + 26, y: y + 22, image: pic(ctx, 'ask'), layer: 9 }); if (cloth) { cloth.alpha = 0.42; mark!.scaleX = mark!.scaleY = 0.8 * z; } const cross = q.seen[i] === false ? ctx.world.spawn({ x, y, image: pic(ctx, 'no'), layer: 8 }) : null; for (const a of [base, icon, cross, cloth]) if (a) a.scaleX = a.scaleY = z; o.plates.push({ base, icon, cross, cloth, mark, y }); }); body.scaleX = body.scaleY = z; return o;
  }
  private nap(s: number): Promise<void> { return new Promise((go) => this.naps.push({ t: s, go })); }
  private tell(l: Line | null): void { for (const a of this.hint) a.kill(); this.hint = []; if (!l) return; const w = write(this.ctx, -100, -318, even(say(l, this.lang), 30, 900), 30, PAL.ink, 21, { room: 1000 }); this.hint = [w, sk.panel({ x: -100, y: -318, width: w.width * w.scaleX + 56, height: 60, style: 'hint', layer: 20 })]; }
  /** A few words over somebody's head. */
  private speak(o: One | null, s: string, time = 1.7, size = 28): void { const { ctx } = this, w = write(ctx, 0, 0, even(s, size, 420), size, PAL.ink, 26, { room: 470 }), p = sk.panel({ x: 0, y: 0, width: w.width * w.scaleX + 40, height: w.height * w.scaleY + 24, style: 'say', layer: 25 }), half = (w.width * w.scaleX) / 2 + 24; this.notes.push({ a: [w, p], t: time, on: () => [Math.max(-636 + half, Math.min(630 - half, o ? o.x : 60)), o ? Math.min(156, this.feet + 212 * this.z) : 110] }); }

  // ───────── Asking ─────────

  private plateAt(x: number, y: number): [number, number] | null { for (const o of this.ones) if (!o.gone) for (let i = 0; i < o.plates.length; i++) if (Math.abs(x - o.x) < 62 * this.z && Math.abs(y - o.plates[i].y) < 43 * this.z) return [o.g, i]; return null; }
  private guestAt(x: number, y: number): One | null { for (const o of this.ones) if (!o.gone && Math.abs(x - o.x) < 64 * this.z && y > this.feet - 4 && y < this.feet + 184 * this.z) return o; return null; }
  private uncover(o: One, i: number): void { const p = o.plates[i], { ctx } = this, name = this.job.parts[this.part].sign.on[i], has = this.door.guests[o.g].has[i]; if (!p.cloth) return; const c = p.cloth; p.cloth = null; p.mark?.kill(); p.mark = null; p.base.setImage(pic(ctx, 'plate')); p.icon.setImage(pic(ctx, 'i.' + name)); if (!has) p.cross = ctx.world.spawn({ x: o.x, y: p.y, image: pic(ctx, 'no'), layer: 8 }); if (p.cross) p.cross.scaleX = p.cross.scaleY = this.z; c.layer = 12; void c.tween({ y: c.y - 130, alpha: 0, angle: 24 }, 0.42).then(() => { if (c.alive) c.kill(); }); p.icon.scaleX = p.icon.scaleY = 1.35 * this.z; void p.icon.tween({ scaleX: this.z, scaleY: this.z }, 0.25); }
  ask(g: number, i: number): void {
    const { ctx } = this, o = this.ones[g]; if (this.opening || this.ended || !o || o.tea || !o.plates[i]?.cloth) return; const r = this.door.ask(g, i); this.asked++; this.uncover(o, i); ctx.audio.play('cloth', { volume: 0.7 });
    if (r.huh) { ctx.audio.play('huh', { volume: 0.8 }); this.speak(o, say(T.huh, this.lang)); const f = this.faces[this.frowns]; this.frowns++; if (f) { f.setImage(pic(ctx, 'frown')); f.scaleX = f.scaleY = 1.6; void f.tween({ scaleX: 0.86, scaleY: 0.86 }, 0.4); } o.body.angle = 5; void o.body.tween({ angle: 0 }, 0.5); if (this.frowns > FROWNS) { void this.leave(); return; } }
    if (r.bad) { o.tea = ctx.world.spawn({ x: o.x + 36, y: this.feet + 44, image: pic(ctx, 'tea'), layer: 5.5 }); o.tick?.kill(); o.tick = null; ctx.audio.play('tea', { volume: 0.7 }); this.speak(o, say(T.tea, this.lang), 1.3); }
    if (this.job.teach && this.taught++ === 0) this.tell(T.h1);
  }
  private mark(o: One): void { if (o.tea || this.opening) return; this.ctx.audio.play('tap', { volume: 0.5 }); if (o.tick) { o.tick.kill(); o.tick = null; } else o.tick = this.ctx.world.spawn({ x: o.x, y: this.feet + 190 * this.z, image: pic(this.ctx, 'tick'), layer: 7 }); }

  // ───────── The door ─────────

  private async leave(): Promise<void> { this.opening = true; this.tell(null); await this.nap(0.9); if (this.dead) return; this.speak(null, say(T.leave, this.lang), 3, 34); this.ctx.audio.play('lost', { volume: 0.7 }); for (const o of this.ones) o.tx = -900 - o.g * 40; await this.nap(1.7); this.failed = null; this.ended = 'left'; }
  async open(): Promise<void> {
    if (this.opening || this.ended) return; const { ctx, door } = this; this.opening = true; this.press = null; this.tell(null); ctx.audio.play('door', { volume: 0.8 }); this.frame?.kill(); this.frame = null; await this.nap(0.35); let step = 0, first = true;
    for (const o of [...this.ones].reverse()) {
      if (this.dead) return; const how = door.goes(o.g); if (how === 'chair') continue; const spot = 432; if (first) first = false; o.tick?.kill(); o.tick = null; for (const q of this.ones) if (!q.gone && q !== o && q.g < o.g && !q.tea) q.tx = Math.min(330, q.tx + 24);
      o.tx = spot; o.body.layer = 5; await this.till(o); if (this.dead) return; const cover = o.plates.some((p) => p.cloth); o.plates.forEach((_, i) => this.uncover(o, i)); ctx.audio.play(how === 'oops' ? 'sour' : 'n' + this.tune[step % 8], { volume: 0.8 }); step++; if (cover) { ctx.audio.play('cloth', { volume: 0.4 }); await this.nap(0.3); }
      if (how === 'oops') { await this.wrong(o); return; }
      if (how === 'lucky') { this.lucky++; this.swing = 1.4; if (this.lucky === 1) this.speak(o, say(T.lucky, this.lang), 1.8); await this.nap(this.lucky === 1 ? 1.4 : 0.6); }
      if (this.dead) return; o.tx = 548; o.gone = true; for (const p of o.plates) for (const a of [p.base, p.icon, p.cross]) if (a?.alive) void a.tween({ alpha: 0 }, 0.16); await this.nap(0.22); if (this.dead) return; if (o.body.alive) void o.body.tween({ alpha: 0 }, 0.2);
    }
    await this.nap(0.5); if (this.dead) return; if (this.part + 1 < this.job.parts.length) { await this.change(); return; } ctx.audio.play('home', { volume: 0.7 }); this.lights(); await this.nap(0.6); this.ended = 'home';
  }
  private lights(): void { for (let i = 0; i < 16; i++) { const a = this.ctx.world.spawn({ x: 546, y: 60, layer: 15, shape: { kind: 'rect', width: 12, height: 12, color: i % 3 ? PAL.amber : PAL.cream } }), v = (i / 16) * 6.283; this.bits.push({ a, vx: Math.cos(v) * 240 - 120, vy: Math.sin(v) * 200 + 160, t: 1.1 }); } }
  /** The one that should not have got in: the thing itself all over the place, and the cat brings him back. */
  private async wrong(o: One): Promise<void> {
    const { ctx } = this, p = this.job.parts[this.part], on = p.sign.on, has = this.door.guests[o.g].has, w = p.sign.kind === 'only' ? 1 : Math.max(0, has.indexOf(true)); o.tx = 548; o.body.layer = 5; for (const q of o.plates) for (const a of [q.base, q.icon, q.cross]) if (a) a.visible = false; await this.nap(0.3); if (this.dead) return; o.body.visible = false; ctx.audio.play('oops', { volume: 0.9 });
    for (let i = 0; i < 22; i++) { const a = ctx.world.spawn({ x: 546, y: 40, image: pic(ctx, 'i.' + on[w]), layer: 14 + i / 100 }), v = Math.PI * (0.35 + ctx.random.next() * 0.75), s = 260 + ctx.random.next() * 420; a.scaleX = a.scaleY = 0.5 + ctx.random.next() * 0.4; this.bits.push({ a, vx: Math.cos(v) * s, vy: Math.sin(v) * s, t: 1.7 }); } this.speak(null, say(p.oops, this.lang), 2.9, 32); await this.nap(1.5); if (this.dead) return;
    const c = (this.cat = ctx.world.spawn({ x: 548, y: this.feet + 46, image: pic(ctx, 'cat'), layer: 6 })); ctx.audio.play('cat', { volume: 0.6 }); o.body.visible = true; o.body.alpha = 1; o.x = 560; o.tx = 372; for (const q of this.ones) if (q !== o && !q.gone) q.tx = Math.min(q.tx, 210 - (this.ones.length - q.g) * 30); void c.tween({ x: 268 }, 0.9); await this.nap(0.95); if (this.dead) return; for (const q of o.plates) for (const a of [q.base, q.icon, q.cross]) if (a?.alive) { a.visible = true; a.alpha = 1; } o.body.angle = -8;
    this.failed = { seen: o.first, text: say(p.oops, this.lang) }; await this.nap(0.5); this.ended = 'oops';
  }
  private async change(): Promise<void> { const { ctx } = this, h = ctx.world.spawn({ x: 548, y: 20, image: pic(ctx, 'host'), layer: 6 }); ctx.audio.play('tock'); void h.tween({ x: 330 }, 0.6); await this.nap(0.6); if (this.dead) return; this.clear(); this.part++; this.begin(null); this.speak(null, say(T.h2, this.lang), 2.2, 34); await this.nap(1); if (this.dead) return; void h.tween({ x: 548, alpha: 0 }, 0.6).then(() => { if (h.alive) h.kill(); }); this.opening = false; }
  private clear(): void { for (const o of this.ones) for (const a of [o.body, o.tick, o.tea, ...o.plates.flatMap((p) => [p.base, p.icon, p.cross, p.cloth, p.mark])]) if (a?.alive) a.kill(); this.ones = []; }
  private async till(o: One): Promise<void> { for (let i = 0; i < 200 && !this.dead && Math.abs(o.x - o.tx) > 3; i++) await this.nap(0.01); }

  update(dt: number, act: boolean): void {
    const { ctx } = this, { input } = ctx; if (this.opening && act && (input.pointer.pressed || input.pressed('ok') || input.pressed('a'))) this.fast = true; if (!this.opening) this.fast = false; if (this.fast) dt *= 2.2; this.time += dt;
    for (const n of this.naps) n.t -= dt; const up = this.naps.filter((n) => n.t <= 0); this.naps = this.naps.filter((n) => n.t > 0); for (const n of up) n.go();
    if (act && !this.opening && !this.ended && this.time > 0.3) this.hands(dt); else this.press = null;
    // Everybody stands on the same boards; who walks, hops.
    for (const o of this.ones) { const d = o.tx - o.x, v = Math.min(Math.abs(d), 900 * dt); o.x += Math.sign(d) * v; const w = Math.abs(d) > 2; o.hop += dt * (w ? 13 : 2.2); const y = w ? Math.abs(Math.sin(o.hop)) * 13 : 0; o.body.x = o.x; o.body.y = this.feet + 92 * this.z + y; o.body.scaleY = this.z * (w ? 1 : 1 + Math.sin(o.hop) * 0.012); if (o.tick) { o.tick.x = o.x; } if (o.tea) { o.tea.x = o.x + 38; o.tea.y = this.feet + 44 * this.z + Math.sin(this.time * 2 + o.g) * 2; } o.plates.forEach((p, i) => { for (const a of [p.base, p.icon, p.cross, p.cloth]) if (a?.alive) a.x = o.x; if (p.mark) { p.mark.x = o.x + 27 * this.z; p.mark.y = p.y + 22 * this.z + Math.sin(this.time * 3 + o.g + i) * 3; } }); }
    this.notes = this.notes.filter((n) => { n.t -= dt; const q = n.on(); if (q) for (const a of n.a) { a.x = q[0]; a.y = q[1]; } if (n.t > 0) return true; for (const a of n.a) a.kill(); return false; });
    this.bits = this.bits.filter((b) => { b.t -= dt; b.vy -= 520 * dt; b.a.x += b.vx * dt; b.a.y += b.vy * dt; b.a.angle += b.vx * dt * 0.4; b.a.alpha = Math.min(1, b.t * 3); if (b.t > 0) return true; b.a.kill(); return false; }); this.swing = Math.max(0, this.swing - dt); this.lamp.angle = Math.sin(this.time * 7) * 14 * Math.min(1, this.swing);
    const pulse = this.job.teach && this.taught > 0 && !this.opening ? 1 + Math.sin(this.time * 5) * 0.04 : 1; this.knob.scaleX = this.knob.scaleY = pulse; this.lesson(dt);
  }
  private hands(dt: number): void {
    const { ctx } = this, { input } = ctx, v = input.stick('move'), n = this.ones.length;
    if (Math.hypot(v.x, v.y) < 0.4) this.held = false; else if (!this.held) { this.held = true; const [g, i] = this.at; if (this.frame) { if (Math.abs(v.x) > Math.abs(v.y)) this.at = [Math.max(0, Math.min(n - 1, g + Math.sign(v.x))), i]; else this.at = [g, Math.max(0, Math.min(this.ones[g].plates.length - 1, i - Math.sign(v.y)))]; } this.point(); }
    if (input.device === 'touch' && this.frame) { this.frame.kill(); this.frame = null; } if (this.frame) { const o = this.ones[this.at[0]]; this.frame.x = o.x; this.frame.y = o.plates[this.at[1]].y; }
    const [x, y, w, h] = this.doorSpot, p = input.pointer; if (input.pressed('y') || input.pressed('enter') || (p.pressed && Math.abs(p.x - x) < w / 2 + 6 && Math.abs(p.y - y) < h / 2 + 6)) { void this.open(); return; }
    if (input.pressed('x') && this.frame) this.mark(this.ones[this.at[0]]);
    if (p.pressed) { const q = this.plateAt(p.x, p.y); if (q) this.press = { g: q[0], i: q[1], t: 0, key: false }; else { const o = this.guestAt(p.x, p.y); if (o) this.mark(o); } }
    if (input.pressed('a') || input.pressed('ok')) { if (!this.frame) this.point(); else this.press = { g: this.at[0], i: this.at[1], t: 0, key: true }; }
    const r = this.press; this.bar.visible = false; if (!r) return; const o = this.ones[r.g], still = r.key ? input.down('a') || input.down('ok') : p.down && this.plateAt(p.x, p.y)?.join() === [r.g, r.i].join(); if (!still || !o.plates[r.i].cloth || o.tea) { this.press = null; return; } r.t += dt; const k = Math.min(1, r.t / HOLD); this.bar.visible = true; this.bar.scaleX = k * 8; this.bar.scaleY = 1.2; this.bar.x = o.x - 40 + k * 40; this.bar.y = o.plates[r.i].y - 46 * this.z; o.plates[r.i].cloth!.angle = Math.sin(this.time * 40) * 3 * k; if (r.t >= HOLD) { this.press = null; this.bar.visible = false; this.at = [r.g, r.i]; this.ask(r.g, r.i); }
  }
  private point(): void { const o = this.ones[this.at[0]]; this.at[1] = Math.min(this.at[1], o.plates.length - 1); this.frame?.kill(); this.frame = sk.panel({ x: o.x, y: o.plates[this.at[1]].y, width: 88 * this.z + 8, height: 88 * this.z + 6, style: 'pick', layer: 11 }); }
  /** First night only: a hand on the cloth of the one with the hair. */
  private lesson(dt: number): void { void dt; if (!this.job.teach || this.taught > 0 || this.opening || this.time < 1.6) { this.hand?.kill(); this.hand = null; return; } const o = this.ones.find((q) => q.first[0] === true) ?? this.ones.find((q) => state(this.kind, q.first) === 'open'); if (!o) return; const i = o.plates.findIndex((p) => p.cloth); if (i < 0) return; this.hand ??= this.ctx.world.spawn({ x: 0, y: 0, image: pic(this.ctx, 'hand'), layer: 13 }); const s = (this.time % 1.4) / 1.4; this.hand.x = o.x + 16; this.hand.y = o.plates[i].y - 34 + (s < 0.6 ? 0 : 10); this.hand.scaleX = this.hand.scaleY = s < 0.6 ? 0.92 : 1; }
  /** All known, for the one who tries to understand: whether everybody inside was right. */
  get sure(): boolean { return this.lucky === 0 && this.door.guests.every((g) => keeps(this.kind, g.has) || state(this.kind, g.seen) === 'bad'); }
  dispose(): void { this.dead = true; this.clear(); this.hand?.kill(); this.cat?.kill(); this.frame?.kill(); for (const a of [...this.keep, ...this.sign, ...this.faces, ...this.hint, ...this.bits.map((b) => b.a), ...this.notes.flatMap((n) => n.a)]) if (a.alive) a.kill(); for (const n of this.naps) n.go(); this.naps = []; }
}
export { SIGNS };
