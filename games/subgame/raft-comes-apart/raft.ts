// The raft on the screen: its logs in rows, who sits on which, and the ride from one landing to the next.
import type { Actor } from '../../../engine/api/core';
import { CELL } from './art';
import { easeBoth, easeOut, type Stage } from './kit';
import { WOODS, type Guest, type River, type State, type Trip, type Way, type Wood } from './rules';
import { hear } from './sounds';

const PICK: Record<Wood, string> = { pine: 'pine', oak: 'oak', bamboo: 'bamboo' };
export interface Log { wood: Wood | null; a: Actor; person: number }

export class Raft {
  logs: Log[] = [];
  folk: { guest: number; a: Actor }[] = [];
  constructor(readonly s: Stage, readonly r: River, readonly st: State, public x: number, public y: number, readonly layer: number, readonly k = 1) {
    // Oak goes in front, where the rocks are.
    const list: (Wood | null)[] = [];
    for (const w of ['oak', 'pine', 'bamboo'] as Wood[]) for (let i = 0; i < st[w]; i++) list.push(w);
    const people = [-1, ...st.aboard], n = Math.max(list.length, people.length);
    while (list.length < n) list.push(null);
    // Somebody sits on every log but as many as are left over; of those there is one of each kind if possible, so that it can be untied.
    const free = new Set<number>(); let left = n - people.length;
    for (const w of WOODS) if (left > 0 && st[w] > 0) { free.add(list.lastIndexOf(w)); left--; }
    for (let i = n - 1; i >= 0 && left > 0; i--) if (!free.has(i)) { free.add(i); left--; }
    let q = 0;
    list.forEach((w, i) => { this.logs.push({ wood: w, a: s.pic(w ? PICK[w] : 'gap', 0, 0, layer, k), person: free.has(i) ? -2 : people[q++] }); });
    for (const l of this.logs) if (l.person > -2) this.folk.push({ guest: l.person, a: s.pic(l.person < 0 ? 'azhou' : 'guest' + r.guests[l.person].who, 0, 0, layer + 2, 0.92 * k) });
    this.place(3);
  }
  spot(i: number, cols: number): { x: number; y: number } { const n = this.logs.length, c = Math.min(cols, n), rows = Math.ceil(n / c), row = Math.floor(i / c), inRow = row === rows - 1 ? n - row * c : c, q = CELL * this.k; return { x: this.x + (i % c - (inRow - 1) / 2) * q, y: this.y + ((rows - 1) / 2 - row) * q }; }
  private man(l: Log): Actor | undefined { return this.folk.find((f) => f.guest === l.person)?.a; }
  place(cols: number): void { this.logs.forEach((l, i) => { const p = this.spot(i, cols); l.a.x = p.x; l.a.y = p.y; const m = this.man(l); if (m) { m.x = p.x + 4 * this.k; m.y = p.y + 34 * this.k; m.layer = this.layer + 2 - p.y / 5000; } }); }
  /** Into so many columns. */
  shape(cols: number, span = 0.5): Promise<void> {
    const from = this.logs.map((l) => ({ x: l.a.x, y: l.a.y })), to = this.logs.map((_l, i) => this.spot(i, cols));
    return this.s.run(span, (t) => { const e = easeBoth(t); this.logs.forEach((l, i) => { l.a.x = from[i].x + (to[i].x - from[i].x) * e; l.a.y = from[i].y + (to[i].y - from[i].y) * e; const m = this.man(l); if (m) { m.x = l.a.x + 4 * this.k; m.y = l.a.y + 34 * this.k; m.layer = this.layer + 2 - l.a.y / 5000; } }); });
  }
  /** Logs that break leave the raft; the people on them move over. */
  lose(gone: Log[], cols: number): void {
    const { s } = this, homeless: number[] = [];
    for (const l of gone) {
      const a = l.a, x = a.x, y = a.y, d = x < this.x ? -1 : 1, turn = d * (1 + Math.abs(x % 7) / 7);
      if (l.person > -2) homeless.push(l.person);
      void s.run(1.3, (t) => { a.x = x + d * 330 * easeOut(t); a.y = y - 520 * t * t; a.angle = turn * t * 115; a.alpha = 1 - t * 0.8; }).then(() => a.kill());
    }
    this.logs = this.logs.filter((l) => !gone.includes(l));
    for (const g of homeless) { const l = this.logs.find((q) => q.person === -2); if (l) l.person = g; }
    void this.shape(cols, 0.4);
  }
  who(i: number): Guest | null { const g = this.logs[i].person; return g >= 0 ? this.r.guests[g] : null; }
}

/** The way through the water, as it really looks. Ends when the raft reaches the next landing. A tap makes it faster. */
export async function ride(s: Stage, r: River, k: number, st: State, way: Way, trip: Trip): Promise<void> {
  const { ctx } = s, L = 50, Y = -150;
  s.pic('stream' + k, 0, 0, L);
  const banks: { a: Actor; side: number; hard: boolean }[] = [];
  for (const hard of [0, 1]) for (const side of [0, 1]) for (let i = 0; i < 4; i++) banks.push({ a: s.pic((hard ? 'cliff' : 'bank') + side + k, 0, i * 638 - 960, L + 2 + hard * 0.1), side: side, hard: !!hard });
  const lines: Actor[] = []; for (let i = 0; i < 12; i++) lines.push(s.pic('wave', ((i * 197) % 560) - 280, 640 - i * 118, L + 1, 0.6 + (i % 3) * 0.2));
  const raft = new Raft(s, r, st, 0, Y, L + 4, 1.1);
  let edge = 270, cliff = 470, want = 270, wantCliff = 470, speed = 330, fast = 1, t = 0;
  const drift: { a: Actor; v: number }[] = [];
  const water = ctx.audio.loop('river', { volume: 0 });
  s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => {
    if (ctx.input.pointer.pressed || ctx.input.pressed('try') || ctx.input.pressed('use')) fast = 3.4;
    const d = dt * fast; t += d;
    edge += (want - edge) * Math.min(1, d * 3.2); cliff += (wantCliff - cliff) * Math.min(1, d * 3.2);
    for (const b of banks) { b.a.y -= speed * d; if (b.a.y < -1280) b.a.y += 4 * 638; const e = b.hard ? cliff : edge; b.a.x = (b.side ? 1 : -1) * (e + 160); }
    for (const l of lines) { l.y -= speed * 0.72 * d; if (l.y < -680) l.y += 1400; }
    for (const q of drift) q.a.y -= speed * q.v * d;
    water.volume += (0.45 - water.volume) * Math.min(1, dt * 3);
  } }));
  const wait = async (n: number): Promise<void> => { let left = n; await new Promise<void>((done) => { const a = s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: (_q, dt) => { left -= dt * fast; if (left <= 0) { a.kill(); done(); } } })); }); };
  await wait(0.7);
  let i = 0;
  for (const w of way.water) {
    const lost = trip.broken.length ? trip.broken[i++] : { pine: 0, bamboo: 0 };
    if (w.kind === 'gorge') {
      want = 330; wantCliff = (w.w ?? 1) * CELL * 0.55 + 16; speed = 420;
      hear(ctx, 'creak', { volume: 0.5 }); await raft.shape(w.w ?? 1, 0.6 / fast); await wait(0.6); hear(ctx, 'rub', { volume: 0.5 }); await wait(1); wantCliff = 470; want = 270; speed = 330; await wait(0.4); await raft.shape(3, 0.5 / fast);
    } else if (w.kind === 'lake') {
      want = 480; speed = 210; hear(ctx, 'swell', { volume: 0.5 });
      for (let q = 0; q < 7; q++) { const a = s.pic('wave', (q % 3 - 1) * 210 + (q % 2) * 60, 700 + q * 90, L + 1.5, 1.7); drift.push({ a: a, v: 1.6 }); }
      // The waves lift the raft slowly, once or twice.
      const parts = [...raft.logs.map((l) => l.a), ...raft.folk.map((f) => f.a)]; let was = 0;
      await s.run(2.1 / fast, (e) => { const y = Math.sin(e * Math.PI * 2) * 16 * Math.sin(e * Math.PI); parts.forEach((a) => { if (a.alive) a.y += y - was; }); was = y; });
      want = 270; await wait(0.4);
    } else if (w.kind === 'shoal') {
      speed = 230; const a = s.pic('stones', 0, 900, L + 1.2); drift.push({ a: a, v: 1.25 }); await wait(2.6); hear(ctx, 'rub', { volume: 0.35 }); await wait(1.4); speed = 330;
    } else {
      speed = 270; const n = w.n, oaks = Math.min(n, st.oak), rocks: Actor[] = []; for (let q = 0; q < n; q++) rocks.push(s.pic('tooth', (q - (n - 1) / 2) * 116, 760, L + 5, 1));
      const front = Math.max(...raft.logs.map((l) => l.a.y)) + 74;
      await s.run(1.5 / fast, (e) => { rocks.forEach((a) => { a.y = 760 + (front - 760) * e; }); });
      const f = rocks.map((a) => s.pic('foam', a.x, a.y - 20, L + 6, 1.4)); void s.run(0.5, (e) => f.forEach((a) => { a.alpha = 1 - e; a.scaleX = a.scaleY = 1 + e; })).then(() => f.forEach((a) => a.kill()));
      if (oaks) hear(ctx, 'knock', { volume: 0.8 });
      if (lost.pine || lost.bamboo) { hear(ctx, 'crack', { volume: 0.8 }); raft.lose([...raft.logs.filter((l) => l.wood === 'pine').slice(-lost.pine || 99), ...raft.logs.filter((l) => l.wood === 'bamboo').slice(0, lost.bamboo)], 3); }
      const x = rocks.map((a) => a.x), y = front; await s.run(0.9 / fast, (e) => rocks.forEach((a, q) => { a.x = x[q] + (q < n / 2 ? -1 : 1) * 260 * easeOut(e); a.y = y - 700 * e * e; }));
      rocks.forEach((a) => a.kill()); speed = 330; await wait(0.5);
    }
  }
  await wait(0.5);
  water.stop(0.5);
}
