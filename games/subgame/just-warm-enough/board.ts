// Just Warm Enough, the table as it is seen: mats, cups, water, and how one cup is poured into the next.

import type { Actor } from '../../../engine/api/core';
import { clamp, easeInOut, easeOut, L, mix, type Stage } from './kit';
import { warmth } from './art';
import { after, canPour, ONE, pour, say, type Cup, type Table } from './rules';
import { hear } from './sounds';

interface Face { i: number; cup: Cup; body: Actor; share: Actor; water: Actor; text: Actor; steam: Actor[]; x: number; y: number; k: number; up: number }

export class Board {
  t: Table;
  readonly size: number;
  readonly w: number;
  readonly h: number;
  busy = false;
  private s: Stage;
  private y: number;
  private fixed: Actor[] = [];
  private faces: (Face | null)[] = [];
  private aims: Actor[] = [];
  private notes: Actor[] = [];
  private turn = 0;

  constructor(s: Stage, t: Table, y: number) {
    this.s = s; this.t = t; this.y = y;
    const pitch = Math.max(t.cols, t.rows) >= 3 ? 210 : 280;
    this.size = pitch; this.w = t.cols * pitch + 24; this.h = t.rows * pitch + 24;
    this.fixed.push(s.ctx.world.spawn({ x: 0, y: y, image: s.art.tray(this.w, this.h), layer: L.table }));
    t.tiles.forEach((k, i) => { const [x, v] = this.at(i), m = s.pic(k > 0 ? 'mat-stove' : k < 0 ? 'mat-ice' : 'mat', x, v, L.mat, pitch / 214); this.fixed.push(m); if (k > 0) s.each(() => { if (m.alive) m.alpha = 0.9 + 0.1 * Math.sin(s.ctx.time.now * 2.1 + i); }); });
    t.cups.forEach((_c, i) => { const [x, v] = this.at(i), a = s.pic('aim', x, v, L.mat + 1, pitch / 206); a.visible = false; this.aims.push(a); });
    this.show(t);
    s.each((dt) => this.tick(dt));
  }
  at(i: number): [number, number] { const { cols, rows } = this.t; return [(i % cols - (cols - 1) / 2) * this.size, this.y - ((i / cols | 0) - (rows - 1) / 2) * this.size]; }
  /** The place under a point, or -1. */
  over(x: number, y: number, reach = 0.5): number { for (let i = 0; i < this.t.cups.length; i++) { const [u, v] = this.at(i); if (Math.max(Math.abs(x - u), Math.abs(y - v)) < this.size * reach) return i; } return -1; }
  kill(): void { this.clear(); for (const a of [...this.fixed, ...this.aims, ...this.notes]) a.kill(); this.fixed = []; }

  // ── Cups ──
  private make(i: number, cup: Cup): Face {
    const { s } = this, [x, y] = this.at(i), k = this.size / 214, f: Face = {
      i: i, cup: cup, x: x, y: y, k: k, up: 0, body: s.pic(cup.thick ? 'cup-thick' : 'cup', x, y, L.cup), share: s.ctx.world.spawn({ x: x, y: y, image: s.art.share(i, cup.brew), layer: L.cup + 1 }),
      water: s.ctx.world.spawn({ x: x, y: y, image: s.art.water(cup.brew.t / ONE), layer: L.cup + 2 }), text: s.num(x, y, say(cup.brew.t), 60, L.cup + 5), steam: [],
    };
    this.warm(f);
    return f;
  }
  private warm(f: Face): void {
    for (const a of f.steam) a.kill();
    const d = f.cup.brew.t / ONE, n = d >= 84 ? 3 : d >= 64 ? 2 : d >= 48 ? 1 : 0;
    f.steam = Array.from({ length: n }, () => { const a = this.s.pic('steam', f.x, f.y, L.cup + 4, 0.9); a.alpha = 0; return a; });
  }
  private clear(): void { this.faces.forEach((f) => { if (f) for (const a of [f.body, f.share, f.water, f.text, ...f.steam]) a.kill(); }); this.faces = []; }
  show(t: Table): void { this.clear(); this.t = t; this.faces = t.cups.map((c, i) => c ? this.make(i, c) : null); this.turn++; }
  /** The cups are set down one after the other. */
  async lay(): Promise<void> {
    this.busy = true;
    await Promise.all(this.faces.map((f, i) => { if (!f) return null; f.k = 0; f.up = 60; return this.s.run(0.3, (k) => { if (!f.body.alive) return; f.k = this.size / 214 * clamp(k * 3, 0, 1); f.up = 70 * (1 - easeOut(k)); if (k === 1) hear(this.s.ctx, 'put', { volume: 0.7 }); }, 0.08 + i * 0.07); }));
    this.busy = false;
  }
  private tick(_dt: number): void {
    const now = this.s.ctx.time.now;
    for (const f of this.faces) {
      if (!f || !f.body.alive) continue;
      const high = f.up > 1, base = high ? L.held : L.cup, k = f.k * (1 + f.up / 700);
      [f.body, f.share, f.water, f.text].forEach((a, n) => { a.x = f.x; a.y = f.y + f.up; a.layer = base + (n === 3 ? 5 : n); a.scaleX = a.scaleY = k; });
      f.text.y += 2; f.text.scaleX = f.text.scaleY = k * (say(f.cup.brew.t).length > 3 ? 0.82 : 1);
      f.steam.forEach((a, n) => { const u = (now * 0.32 + n / f.steam.length + f.i * 0.37) % 1; a.layer = base + 4; a.x = f.x + (n - (f.steam.length - 1) / 2) * 34 * k + 5 * Math.sin(now + n * 2); a.y = f.y + f.up + (24 + 74 * u) * k; a.alpha = 0.5 * Math.sin(u * Math.PI); a.scaleY = k * (0.8 + 0.4 * u); });
    }
  }
  /** Moves a cup with the hand. */
  hold(i: number, x: number, y: number): void { const f = this.faces[i]; if (f) { f.x = x; f.y = y; f.up = Math.max(f.up, 14); } }
  lift(i: number, on: boolean): void { const f = this.faces[i]; if (f) f.up = on ? 16 : 0; }
  async home(i: number): Promise<void> { const f = this.faces[i], [x, y] = this.at(i); if (!f) return; const a = f.x, b = f.y, u = f.up; await this.s.run(0.18, (k) => { if (!f.body.alive) return; const e = easeOut(k); f.x = mix(a, x, e); f.y = mix(b, y, e); f.up = u * (1 - e); }); }

  /** Rings round places: every place of `list` is a way to pour, `best` the one under the hand. */
  aim(list: number[], best = -1): void { this.aims.forEach((a, i) => { a.visible = list.includes(i) || i === best; a.alpha = i === best ? 1 : 0.45; a.layer = i === best ? L.cup + 6 : L.mat + 1; }); }
  /** Small numbers beside cups: what they would become. */
  tell(list: [place: number, text: string][]): void {
    for (const a of this.notes) a.kill();
    this.notes = list.flatMap(([i, text]) => { const [x, y] = this.at(i), v = y - this.size * 0.34; return [this.s.sheet(x, v, 104, 46, L.cup + 7, '#1c1636'), this.s.num(x, v + 1, text, 32, L.cup + 8, '#ffe9a0')]; });
  }

  async pour(a: number, b: number): Promise<void> {
    if (this.busy || !canPour(this.t, a, b)) return;
    this.busy = true;
    const from = this.faces[a]!, to = this.faces[b]!, { s } = this, t = pour(this.t, a, b), [tx, ty] = this.at(b), k0 = this.size / 214, turn = this.turn;
    const sx = from.x, sy = from.y, up = from.up, dx = Math.sign(this.at(a)[0] - tx), far = 78 * k0;
    this.aim([]); this.tell([]);
    await s.run(0.16, (k) => { const e = easeInOut(k); from.x = mix(sx, tx + (dx || 0.8) * far, e); from.y = mix(sy, ty + far * 0.9, e); from.up = mix(up, 20, e); });
    if (turn !== this.turn) return;
    const heat = (this.t.cups[a]!.brew.t + this.t.cups[b]!.brew.t) / 2 / ONE;
    hear(s.ctx, 'pour', { rate: 1.16 - heat / 340 });
    const swirl = s.pic('swirl', to.x, to.y, L.cup + 3, k0 * 0.9), color = warmth(from.cup.brew.t / ONE);
    s.fx.burst({ look: 'drop', count: 12, life: [0.2, 0.36], speed: [60, 190], angle: 90, spread: 130, gravity: 700, size: [18, 8], color: [color, '#ffffff'], alpha: [0.95, 0] }, tx, ty + 10);
    let changed = false;
    await s.run(0.5, (k) => {
      if (!to.body.alive) return;
      const tilt = Math.sin(Math.min(1, k * 1.4) * Math.PI);
      from.body.angle = from.share.angle = (dx || 0.8) * 38 * tilt; from.water.alpha = 1 - k; from.text.alpha = 1 - k * 1.6;
      swirl.angle = -430 * easeOut(k); swirl.alpha = 0.85 * Math.sin(k * Math.PI); swirl.scaleX = swirl.scaleY = k0 * (0.55 + 0.4 * k);
      if (k > 0.42 && !changed) {
        changed = true;
        to.cup = t.cups[b]!; to.water.setImage(s.art.water(to.cup.brew.t / ONE)); s.art.share(b, to.cup.brew); to.text.setText(say(to.cup.brew.t));
        for (const a of from.steam) a.visible = false;
        const tile = this.t.tiles[b];
        if (tile) { hear(s.ctx, tile > 0 ? 'stove' : 'ice'); s.fx.burst({ look: tile > 0 ? 'smoke' : 'star', count: tile > 0 ? 7 : 10, life: [0.5, 1], speed: [30, 110], angle: 90, spread: tile > 0 ? 70 : 300, size: tile > 0 ? [24, 60] : [22, 4], color: tile > 0 ? ['#ffe3c0', '#ffb071'] : ['#ffffff', '#bfe8ff'], alpha: [0.5, 0], area: 50 }, tx, ty); }
      }
      to.k = k0 * (1 + 0.07 * Math.sin(k * Math.PI));
    });
    swirl.kill();
    if (turn !== this.turn) return;
    to.k = k0; this.warm(to);
    // The empty cup goes away.
    void s.run(0.2, (k) => { if (from.body.alive) { from.k = k0 * (1 - k); from.y -= 3; } }).then(() => { for (const q of [from.body, from.share, from.water, from.text, ...from.steam]) if (q.alive) q.kill(); });
    this.faces[a] = null; this.t = t;
    this.busy = false;
  }
  /** Carries a cup somewhere, for the guests. */
  async carry(i: number, x: number, y: number, k: number, span: number): Promise<void> { const f = this.faces[i]; if (!f) return; const a = f.x, b = f.y, k0 = f.k; await this.s.run(span, (u) => { if (!f.body.alive) return; const e = easeInOut(u); f.x = mix(a, x, e); f.y = mix(b, y, e); f.k = mix(k0, k, e); f.up = Math.max(2, 60 * Math.sin(u * Math.PI)); }); }
  drink(i: number): void { const f = this.faces[i]; if (!f) return; f.text.visible = false; void this.s.run(0.4, (k) => { if (f.water.alive) f.water.alpha = 1 - k; }); f.steam.forEach((a) => { a.visible = false; }); f.share.visible = false; }
  results(a: number): [number, string][] { return this.t.cups.map((_c, i) => i).filter((i) => canPour(this.t, a, i)).map((i) => [i, say(after(this.t, a, i))]); }
}
