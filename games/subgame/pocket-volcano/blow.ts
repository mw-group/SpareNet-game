// Holding and letting go: the two slopes to press, the gauge of forty breaths, the number that climbs while a finger rests, the line of words below.

import type { Actor } from '../../../engine/api/core';
import { pic, tag } from './art';
import { CREAM, DEEP, INK, lengthOf, MAIN, PAPER, type Stage, Z } from './kit';
import { CAP, kindOf, type Side } from './rules';
import { hear } from './sounds';
import type { View } from './view';

export interface Orders { air: () => number; open: () => boolean; show: (q: Side, p: number) => void; go: (q: Side, p: number) => void; tap: (x: number, y: number) => boolean; rest: () => void }
const ZONES = ['#ffe2a6', '#ffb347', '#f0643a'], X = 508, Y = -302, PW = 236, PH = 104;
/** How many breaths after so many seconds: the first few come slowly, so that a small number can be hit. */
const climb = (t: number): number => (t < 1.9 ? 1 + t * 4 : t < 4.2 ? 8.6 + (t - 1.9) * 7 : 24.7 + (t - 4.2) * 9);

export class Bellows {
  held: { q: Side; t: number; n: number; key: boolean; x: number; y: number; fine: number } | null = null; aim: Side | null = null; private lookT = 0; private tapT = -9; private tapQ: Side = 1; private cells: Actor[] = []; private plates: { q: Side; all: Actor[]; y: number[] }[] = []; private words: Actor[] = []; private said = ''; private big: Actor; private bigBack: Actor; private num: Actor; private pushed = false;
  constructor(readonly s: Stage, readonly v: View, readonly sides: Side[], readonly o: Orders) {
    const { ctx } = s, w = 15; s.panel(0, -260, CAP * w + 26, 40, Z.hud, DEEP); for (let i = 0; i < CAP; i++) this.cells.push(s.box((i - (CAP - 1) / 2) * w, -260, w - 3, 22, ZONES[kindOf(i + 1) - 1], Z.hud + 2, 3)); s.panel(0, -319, 728, 70, Z.hud, PAPER);
    for (const q of sides) { const x = q ? X : -X, a = pic(ctx, tag(PW, PH, MAIN, true), x, Y, Z.hud), t = s.say(q ? 'right' : 'left'), z = Math.min(32, 150 / lengthOf(t, 1)), b = s.text(x + (q ? -22 : 22), Y + 3, t, z, INK, Z.hud + 2), c = pic(ctx, 'arrow', x + (q ? 84 : -84), Y + 3, Z.hud + 2, 1); c.scaleX = q ? 1 : -1; this.plates.push({ q: q, all: [a, b, c], y: [a.y, b.y, c.y] }); ctx.world.spawn({ x: x, y: Y, tags: ['button', 'slope' + q] }); }
    this.num = s.text(v.cx, 0, '40', 34, CREAM, Z.head + 1, { room: 90 }); this.bigBack = pic(ctx, tag(150, 92, PAPER), v.cx, 0, Z.effect + 3); this.big = s.text(v.cx, 0, '40', 64, INK, Z.effect + 5, { room: 140 }); this.big.visible = this.bigBack.visible = false; s.busy = true;
    s.onGround = (x, y) => this.press(x, y); s.each((dt) => this.tick(dt));
  }
  /** The one line at the bottom. */
  say(t: string): void { if (t === this.said) return; this.said = t; for (const a of this.words) a.kill(); const one = lengthOf(t, 30); this.words = [one <= 690 ? this.s.text(0, -318, t, 30, INK, Z.hud + 2) : this.s.text(0, -318, t, Math.min(25, 25 * (1330 / Math.max(1330, lengthOf(t, 25)))), INK, Z.hud + 2, { width: 696 })]; }
  private sideAt(x: number, y: number): Side | null { for (const p of this.plates) if (Math.abs(x - (p.q ? X : -X)) < PW / 2 + 14 && Math.abs(y - Y) < PH / 2 + 14) return p.q; const c = this.v.cellAt(x); return c && y > this.v.base - 10 && y < 262 && this.sides.includes(c.q) ? c.q : null; }
  private press(x: number, y: number): void { if (!this.o.open()) return; const q = this.sideAt(x, y); if (q === null) { this.o.tap(x, y); return; } this.start(q, false, x, y); }
  private start(q: Side, key: boolean, x = 0, y = 0): void { if (this.o.air() < 1) { hear(this.s.ctx, 'nope', { volume: 0.5 }); this.o.go(q, 0); return; } this.held = { q: q, t: 0, n: 0, key: key, x: x, y: y, fine: -1 }; this.aim = q; }
  cancel(): boolean { if (!this.held) return false; this.held = null; this.o.show(1, 0); this.big.visible = this.bigBack.visible = false; hear(this.s.ctx, 'sigh', { volume: 0.25, rate: 1.3 }); this.v.rest(this.o.air()); this.o.rest(); return true; }
  private look(q: Side): void { this.aim = q; this.lookT = 5; this.o.show(q, this.o.air()); }
  private tick(dt: number): void {
    const { s, v } = this, { input } = s.ctx, air = this.o.air(), p = input.pointer, now = s.ctx.time.now, st = input.stick('walk'), fresh = Math.hypot(st.x, st.y) > 0.6 && !this.pushed; this.pushed = Math.hypot(st.x, st.y) > 0.6; const free = this.o.open() && s.deep === 0;
    this.num.setText(String(air)); this.num.x = v.cx; this.num.y = v.y(v.crater) - 24; const h = this.held;
    if (free && !h && s.busy && !s.at) { const side = input.pressed('sideL') ? 0 : input.pressed('sideR') ? 1 : fresh && Math.abs(st.x) > 0.6 ? (st.x > 0 ? 1 : 0) : -1; if (side >= 0 && this.sides.includes(side as Side)) { hear(s.ctx, 'move', { volume: 0.4 }); this.look(side as Side); } if (input.pressed('blow')) this.start(this.aim ?? 1, true); }
    if (this.held) {
      const c = this.held; if (!free) { this.cancel(); return; }
      if (!c.key && p.down && Math.abs(p.y - c.y) > 120) { this.cancel(); return; }
      const on = c.key ? input.down('blow') : p.down;
      if (on) {
        // Sliding sideways, or an arrow key, stops the climbing and sets the number one by one.
        if (c.n > 0 && c.fine < 0 && !c.key && Math.abs(p.x - c.x) > 26) { c.fine = c.n; c.x = p.x; } if (c.n > 0 && c.key && fresh && st.x) c.fine = Math.max(1, Math.min(air, c.n + (st.x > 0 ? 1 : -1)));
        c.t += dt; const n = c.fine >= 0 ? Math.max(1, Math.min(air, c.key ? c.fine : c.fine + Math.round((p.x - c.x) / 18))) : c.t < 0.16 ? 0 : Math.min(air, Math.floor(climb(c.t - 0.16))); if (n !== c.n) { c.n = n; this.o.show(c.q, n); hear(s.ctx, 'tick', { volume: 0.3, rate: 0.7 + n * 0.03 }); v.face(n >= 25 ? 'full' : n >= 9 ? 'red' : 'puff'); if (n === 9 || n === 25) hear(s.ctx, 'zone', { volume: 0.45, rate: n === 9 ? 1 : 1.3 }); } }
      else { const n = c.n; this.held = null; this.big.visible = this.bigBack.visible = false; this.o.show(c.q, 0);
        if (n > 0) this.o.go(c.q, n); else if (now - this.tapT < 0.45 && this.tapQ === c.q) { this.tapT = -9; this.lookT = 0; this.o.go(c.q, air); } else { this.tapT = now; this.tapQ = c.q; if (c.key || !this.o.tap(c.x, c.y)) this.look(c.q); } }
    } else if (this.lookT > 0) { this.lookT -= dt; if (this.lookT <= 0 || !free) { this.lookT = 0; this.o.show(1, 0); } }
    const n = this.held?.n ?? 0; this.big.visible = this.bigBack.visible = n > 0; if (n > 0) { const y = Math.min(300, v.head.y + 118); this.big.setText(String(n)); this.big.x = this.bigBack.x = v.cx; this.big.y = this.bigBack.y = y; }
    this.cells.forEach((a, i) => { a.alpha = i < air ? 1 : 0.2; a.scaleY = n > 0 && i < n ? 1.35 : 1; a.scaleX = n > 0 && i < n ? 1.2 : 1; });
    for (const b of this.plates) { const down = this.held?.q === b.q ? -6 : 0; b.all.forEach((a, i) => { a.y += (b.y[i] + down - a.y) * Math.min(1, dt * 20); a.alpha = air < 1 ? 0.6 : 1; }); }
  }
  get looking(): boolean { return this.lookT > 0; }
}
