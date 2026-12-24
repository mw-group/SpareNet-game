// You Cut, I Choose, the cake on the table: the knife in the hand of the player, pieces that part, slide and are eaten.
import type { Actor } from '../../../engine/api/core';
import { type Stage, clamp, easeBack, easeInOut, INKED, L, mix } from './kit';
import { pieces } from './cake';

import { blocked, inside, net, piece, thin, type Cake, type Cut } from './rules';
import { hear } from './sounds';

export const CY = -42;
interface Part { img: Actor; bits: { a: Actor; dx: number; dy: number; i: number }[]; x: number; y: number; k: number; mx: number; my: number }
export interface Knife { /** What stands on the pieces; an empty text: nothing. */ label?: (cuts: Cut[]) => string[]; ghost?: Cut; bend?: boolean; /** The piece that somebody would probably take. */ guess?: (cuts: Cut[]) => number; words?: (key: string) => void }

export class Board {
  cake: Cake | null = null; cuts: Cut[] = []; parts: Part[] = []; private s: Stage; private busy: Actor[] = []; private tick: ((dt: number) => void) | null = null;
  /** While a tool is in the hand the knife rests. */
  rest = false; private stop: (() => void) | null = null; private again: (() => void) | null = null;
  constructor(s: Stage) { this.s = s; s.each((dt) => this.tick?.(dt)); }
  private place(p: Part): void { p.img.x = p.x; p.img.y = p.y; p.img.scaleX = p.img.scaleY = p.k; for (const b of p.bits) { b.a.x = p.x + b.dx * p.k; b.a.y = p.y + b.dy * p.k; b.a.scaleX = b.a.scaleY = p.k * (this.cake!.bits[b.i].house ? 0.92 : 0.94); } }
  private build(): void {
    for (const p of this.parts) { p.img.kill(); for (const b of p.bits) b.a.kill(); } const c = this.cake!, names = pieces(this.s.art, c, this.cuts), sum = names.map(() => [0, 0, 0]); for (const [x, y] of net(c)) { const q = sum[piece(this.cuts, x, y)]; q[0] += x; q[1] += y; q[2]++; }
    this.parts = names.map((n, i) => ({ img: this.s.ctx.world.spawn({ x: 0, y: CY, image: n, layer: L.cake }), bits: c.bits.map((b, j) => ({ b: b, j: j })).filter((q) => piece(this.cuts, q.b.x, q.b.y) === i).map(({ b, j }) => ({ a: this.s.pic(b.house ? 'house' : 'bit-' + b.k, 0, 0, L.bits + (300 - b.y) / 1000), dx: b.x, dy: b.y, i: j })), x: 0, y: CY, k: 1, mx: sum[i][0] / Math.max(1, sum[i][2]), my: sum[i][1] / Math.max(1, sum[i][2]) })); this.parts.forEach((p) => this.place(p));
  }
  async show(c: Cake): Promise<void> { this.cake = c; this.cuts = []; this.build(); const p = this.parts[0]; hear(this.s.ctx, 'plop'); await this.s.run(0.45, (k) => { p.k = 0.75 + 0.25 * easeBack(k); p.y = CY + 60 * (1 - k); this.place(p); }); }
  /** Something was added or two things changed places. */
  renew(): void { const at = this.parts.map((p) => [p.x, p.y]); this.build(); this.parts.forEach((p, i) => { if (at[i]) { p.x = at[i][0]; p.y = at[i][1]; this.place(p); } }); this.again?.(); }
  clear(): void { for (const p of this.parts) { p.img.kill(); for (const b of p.bits) b.a.kill(); } this.parts = []; for (const a of this.busy) if (a.alive) a.kill(); this.busy = []; this.tick = null; }

  /** The pieces move a finger apart. */
  private async part(): Promise<void> {
    this.build(); const go = this.parts.map((p) => { const m = Math.hypot(p.mx, p.my) || 1; return [p.mx / m * 17, p.my / m * 17]; }); hear(this.s.ctx, 'cut'); this.s.fx.burst({ look: 'dot', color: '#fff3dd', count: 14, speed: [40, 170], life: [0.3, 0.6], size: [12, 3], gravity: -240 }, 0, CY);
    await this.s.run(0.3, (k) => this.parts.forEach((p, i) => { p.x = go[i][0] * easeInOut(k); p.y = CY + go[i][1] * easeInOut(k); this.place(p); }));
  }
  private path(q: Cut): (t: number) => [number, number] { const co = Math.cos(q.a), si = Math.sin(q.a); return (t) => { const d = q.d + (q.bow ? q.bow * (1 - (t / 290) ** 2) : 0); return [co * d - si * t, si * d + co * t]; }; }
  /** Dots along a cut, only over the piece that it divides. */
  private dotted(all: Actor[], q: Cut): void { const at = this.path(q); all.forEach((a, i) => { const t = -330 + i * 22, [x, y] = at(t); a.visible = inside(this.cake!.shape, x, y, -12) && piece(this.cuts, x, y) === q.of; a.x = x; a.y = y + CY; }); }
  labelAt(i: number): [number, number] { const p = this.parts[i], m = Math.hypot(p.mx, p.my); if (m < 4) return [0, CY]; const k = Math.min(270 / Math.abs(p.mx || 0.01), 268 / Math.abs(p.my || 0.01), 290 / m); return [p.mx * k, clamp(CY + p.my * k, -318, 186)]; }

  /** The player cuts `n` times, one after the other. */
  async cut(n: number, how: Knife): Promise<Cut[]> { for (let i = 0; i < n; i++) { this.cuts = [...this.cuts, await this.one(i, how)]; await this.part(); if (i < n - 1) how.words?.('more'); } return this.cuts; }
  private one(no: number, how: Knife): Promise<Cut> {
    const s = this.s, { input } = s.ctx, c = this.cake!; let q: Cut | null = null, from: [number, number] | null = null, grab = 0, moved = 0, touched = false;
    const dots = Array.from({ length: 31 }, () => s.pic('dot', 0, 0, L.line, 1.15)), knobs = [0, 1, 2].map(() => s.pic('knob', 0, 0, L.line + 1, 0.86)), tags: Actor[] = [], ghost = how.ghost ? Array.from({ length: 31 }, () => s.pic('dot', 0, 0, L.line - 1, 0.8)) : [], hand = s.pic('hand', 0, 0, L.line + 3, 0.95);
    this.busy = [...dots, ...knobs, ...ghost, hand]; hand.visible = false; knobs.forEach((k) => { k.visible = false; }); dots.forEach((k) => { k.visible = false; }); if (how.ghost) { this.dotted(ghost, how.ghost); ghost.forEach((g) => { g.alpha = 0.6; }); }
    const wrong = (): string => !q ? 'drag' : blocked(c, q, this.cuts) ? 'whole' : thin(c, [...this.cuts, q]) ? 'crumbs' : '';
    return new Promise((done) => {
      const finish = (): void => { if (!q || wrong()) { hear(s.ctx, 'nope'); how.words?.(wrong()); return; } this.tick = this.again = null; const r = q; for (const a of [...this.busy, ...tags, ...button]) if (a.alive) a.kill(); this.busy = []; void this.stroke(r).then(() => done(r)); };
      const button = s.button(0, -640, 330, 100, s.say('cut'), 'red', L.hud, 'cut', finish); s.first = 'cut'; const face = button[0];
      const refresh = (): void => {
        for (const a of tags) a.kill(); tags.length = 0; if (!q) return; const bad = wrong(); this.dotted(dots, q); dots.forEach((d) => { d.alpha = bad ? 0.4 : 1; }); const at = this.path(q); [-300, 300, 0].forEach((t, i) => { const [x, y] = at(t); knobs[i].visible = i < 2 || !!how.bend; knobs[i].x = clamp(x, -322, 322); knobs[i].y = clamp(y + CY, -350, 262); });
        face.alpha = bad ? 0.55 : 1; if (bad) return; const all = [...this.cuts, q], words = how.label?.(all) ?? [], sums = words.map(() => [0, 0, 0]); for (const [x, y] of net(c)) { const u = sums[piece(all, x, y)]; if (u) { u[0] += x; u[1] += y; u[2]++; } } const g = how.guess?.(all) ?? -1;
        words.forEach((w, i) => { const x = sums[i][0] / sums[i][2], y = sums[i][1] / sums[i][2], m = Math.hypot(x, y) || 1, k = 262 / m, px = clamp(x * k, -296, 296), py = clamp(CY + y * k, -318, 194); tags.push(s.sheet(px, py, 104, 60, L.line + 2, '#fffaf0'), s.sign(px, py + 2, w, 44, INKED, L.line + 3)); if (g === i) tags.push(s.pic('fork', px + 58, py + 26, L.line + 4, 0.8)); });
      };
      this.again = refresh;
      const set = (a: [number, number], b: [number, number]): void => { const dx = b[0] - a[0], dy = b[1] - a[1], m = Math.hypot(dx, dy); if (m < 40) return; const n: [number, number] = [-dy / m, dx / m], mid: [number, number] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; q = { a: Math.atan2(n[1], n[0]), d: a[0] * n[0] + a[1] * n[1], of: no ? this.under(mid) : 0, bow: q?.bow }; refresh(); };
      this.tick = (dt) => {
        if (s.covered || this.rest) { from = null; return; } const p = input.pointer, x = p.x, y = p.y - CY;
        if (p.pressed && y < 330 && y > -330) { grab = 0; if (q) knobs.forEach((k, i) => { if (k.visible && Math.hypot(k.x - p.x, k.y - p.y) < 74) grab = i + 1; }); from = grab && q ? this.path(q)(grab === 1 ? 300 : -300) : [x, y]; moved = 0; }
        if (from && p.down) { moved++; if (grab === 3 && q) { const f = x * Math.cos(q.a) + y * Math.sin(q.a) - q.d; q = { ...q, bow: clamp(f, -70, 70) }; refresh(); } else if (grab !== 3 && Math.hypot(x - from[0], y - from[1]) > 50) { if (!touched) hear(s.ctx, 'line', { volume: 0.5 }); touched = true; set(from, [x, y]); } }
        if (!p.down) from = null;
        const v = input.stick('move'); if (Math.abs(v.x) > 0.2 || Math.abs(v.y) > 0.2) { touched = true; const z: Cut = q ?? { a: no ? Math.PI / 2 : 0.4, d: 0, of: 0 }, a = z.a + v.x * dt * 1.5, d = clamp(z.d + v.y * dt * 190, -230, 230); q = { ...z, a: a, d: d, of: no ? this.under([Math.cos(a) * d, Math.sin(a) * d]) : 0 }; refresh(); }
        if (input.pressed('ok') && q) finish();
        // The hand shows once how to do it.
        hand.visible = !touched && no === 0 && !!how.ghost && input.device !== 'keys'; if (hand.visible && how.ghost) { const [hx, hy] = this.path(how.ghost)(-290 + 580 * Math.min(1, (s.ctx.time.now % 2.2) / 1.6)); hand.x = hx + 8; hand.y = hy + CY - 52; }
      };
    });
  }
  private under(p: [number, number]): number { return piece(this.cuts, p[0], p[1]); }
  /** The knife goes through. */
  private async stroke(q: Cut): Promise<void> { const at = this.path(q), knife = this.s.pic('knife', 0, 0, L.line + 5, 0.9), on: number[] = []; for (let t = -330; t <= 330; t += 10) { const [x, y] = at(t); if (inside(this.cake!.shape, x, y, -6) && piece(this.cuts, x, y) === q.of) on.push(t); } let a = on[0] ?? -200, b = on[on.length - 1] ?? 200; if (at(a)[1] < at(b)[1]) [a, b] = [b, a]; await this.s.run(0.42, (k) => { const [x, y] = at(mix(a, b, easeInOut(k))); knife.x = x + 42; knife.y = y + CY - 168; knife.angle = 12 + Math.sin(k * 25) * 2.5; }); knife.kill(); }
  /** Somebody else cuts. */
  async watch(cuts: Cut[]): Promise<void> { for (const q of cuts) { await this.stroke(q); this.cuts = [...this.cuts, q]; await this.part(); await this.s.wait(0.25); } }

  /** The player takes one of the pieces: a tap on it or its label. */
  choose(free: number[], labels: string[]): Promise<number> {
    const s = this.s, c = this.cake!; s.menu = true; const made: Actor[] = [];
    return new Promise((done) => {
      const take = (i: number): void => { this.tick = this.stop = null; s.menu = false; for (const a of made) if (a.alive) a.kill(); done(i); };
      this.stop = () => take(-1); s.first = 'piece-' + free[0]; for (const i of free) { const [x, y] = this.labelAt(i), w = labels[i], face = s.sheet(x, y, 124, 76, L.line + 2, '#fffaf0'); made.push(...s.tappable([face, s.sign(x, y + 2, w, 50, INKED, L.line + 3)], 'piece-' + i, 124, 76, () => take(i))); }
      this.tick = () => { const p = s.ctx.input.pointer; if (s.covered || this.rest || !p.pressed || !inside(c.shape, p.x, p.y - CY)) return; const i = piece(this.cuts, p.x, p.y - CY); if (free.includes(i) && !made.some((a) => a.alive && Math.hypot(a.x - p.x, a.y - p.y) < 40)) { hear(s.ctx, 'tap'); take(i); } };
    });
  }
  /** Ends the choosing without a choice: a tool is in the hand. */
  drop(): void { this.stop?.(); }
  /** A place on the cake for a tool: a tap, or a ring that the arrows move. `ok` says whether it will do. */
  spot(ok: (x: number, y: number) => boolean, look: (x: number, y: number) => [number, number] = (x, y) => [x, y]): Promise<[number, number]> {
    const s = this.s, ring = s.pic('ring', 0, CY, L.held, 0.8); let x = 0, y = 0, old = this.tick, wait = 0.2;
    return new Promise((done) => { this.tick = (dt) => {
      wait -= dt; if (s.covered) return; const p = s.ctx.input.pointer, v = s.ctx.input.stick('move'), touch = s.ctx.input.device === 'touch'; if (p.down || p.pressed) { x = p.x; y = p.y - CY; } else { x = clamp(x + v.x * dt * 330, -290, 290); y = clamp(y + v.y * dt * 330, -290, 290); }
      const [u, w] = look(x, y), fine = ok(x, y); ring.x = u; ring.y = w + CY; ring.alpha = fine ? 1 : 0.35; ring.visible = !touch || p.down;
      if (wait < 0 && (p.pressed && Math.abs(y) < 330 || s.ctx.input.pressed('ok'))) { if (!fine) { hear(s.ctx, 'nope'); return; } ring.kill(); this.tick = old; done([x, y]); }
    }; });
  }
  /** Slides a piece to a plate; `k` how large it is there. */
  async send(i: number, x: number, y: number, k: number, span = 0.5): Promise<void> { const p = this.parts[i], x0 = p.x, y0 = p.y, k0 = p.k, tx = x - p.mx * k, ty = y - p.my * k; hear(this.s.ctx, 'slide', { volume: 0.6 }); p.img.layer = L.plate + 1; for (const b of p.bits) b.a.layer = L.plate + 2; await this.s.run(span, (t) => { const e = easeInOut(t); p.x = mix(x0, tx, e); p.y = mix(y0, ty, e) + Math.sin(t * Math.PI) * 24; p.k = mix(k0, k, e); this.place(p); }); }
  /** One thing goes from a plate into a mouth. */
  async bite(i: number, bit: number, x: number, y: number): Promise<void> { const b = this.parts[i].bits.find((q) => q.i === bit); if (!b) return; const x0 = b.a.x, y0 = b.a.y, k0 = b.a.scaleX; b.a.layer = L.guest + 5; await this.s.run(0.3, (t) => { b.a.x = mix(x0, x, t); b.a.y = mix(y0, y, easeInOut(t)) + Math.sin(t * Math.PI) * 30; b.a.scaleX = b.a.scaleY = k0 * (1 - 0.6 * t); }); b.a.visible = false; }
  /** The plain cake is eaten too; what is not liked stays. */
  async finish(i: number, leave: number[], x: number, y: number): Promise<void> { const p = this.parts[i], rest = p.bits.filter((b) => leave.includes(b.i)); p.bits.filter((b) => !leave.includes(b.i)).forEach((b) => { b.a.visible = false; }); const k0 = p.k, from = rest.map((b) => [b.a.x, b.a.y]); await this.s.run(0.35, (t) => { p.img.scaleX = p.img.scaleY = k0 * (1 - t); p.img.x = mix(p.x, x, t); p.img.y = mix(p.y, y, t); rest.forEach((b, n) => { b.a.x = mix(from[n][0], x + (n - (rest.length - 1) / 2) * 44, t); b.a.y = mix(from[n][1], y - 4, t); }); }); p.img.visible = false; }
}

