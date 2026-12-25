// Twelve places in one neighbourhood: a sky, a row of house fronts, a street, things standing about, and what is special there.

import type { Actor } from '../../../engine/api/core';
import { pic, PICS, sized } from './art';
import { Z, type Stage } from './kit';

/** Where the feet are. */
export const FLOOR = -128;
interface Place { sky: number; ground: string; houses: string[]; from: number; props: [string, number, number, number?][]; line?: boolean; bulbs?: boolean; rain?: boolean; drip?: boolean; lamps?: number; crowd?: boolean; steps?: boolean }
export const PLACES: Place[] = [
  { sky: 0, ground: 'g-dry', houses: ['h-pipe-c', 'h-low', 'h-home-a', 'h-shop-b', 'h-pipe-e', 'h-home-d'], from: -830, props: [['pots', 250, 24], ['crate', -330, 22]] },
  { sky: 0, ground: 'g-dry', houses: ['h-home-b', 'h-pipe-a', 'h-home-e', 'h-low', 'h-home-c', 'h-pipe-b'], from: -860, props: [['pots', -300, 20], ['barrel', 330, 24]], line: true },
  { sky: 0, ground: 'g-dry', houses: ['h-shop-d', 'h-pipe-a', 'h-garage-e', 'h-home-b', 'h-low', 'h-pipe-c'], from: -850, props: [['bikes', 340, 26], ['crate', -320, 22]] },
  { sky: 0, ground: 'g-dry', houses: ['h-home-c', 'h-low', 'h-home-e', 'h-low', 'h-pipe-b', 'h-home-a'], from: -860, props: [['pots', -90, 18], ['barrel', 330, 24]] },
  { sky: 0, ground: 'g-dry', houses: ['h-pipe-b', 'h-home-a', 'h-shop-a', 'h-shop-d', 'h-home-c', 'h-low'], from: -900, props: [['barrel', -300, 24], ['barrel', -236, 20, 0.9], ['crate', 330, 22]] },
  { sky: 1, ground: 'g-dusk', houses: ['h-pipe-d', 'h-home-e', 'h-stage-d', 'h-pipe-a', 'h-low', 'h-home-b'], from: -800, props: [['crate', 340, 22]], bulbs: true },
  { sky: 3, ground: 'g-wet', houses: ['h-home-e', 'h-pipe-c', 'h-home-c', 'h-home-e', 'h-pipe-a', 'h-low'], from: -830, props: [['pots', 60, 18], ['barrel', -320, 24], ['barrel', 340, 24]], drip: true },
  { sky: 0, ground: 'g-dry', houses: ['h-low', 'h-home-d', 'h-low', 'h-pipe-e', 'h-low', 'h-home-a'], from: -880, props: [['pots', -320, 18]], steps: true },
  { sky: 3, ground: 'g-wet', houses: ['h-pipe-c', 'h-water', 'h-river', 'h-water', 'h-home-e'], from: -850, props: [['barrel', 330, 24], ['crate', -330, 22]], rain: true },
  { sky: 0, ground: 'g-sand', houses: ['h-low', 'h-school-a', 'h-school-a', 'h-low', 'h-pipe-b'], from: -840, props: [['bikes', -330, 24], ['pots', 330, 18]] },
  { sky: 1, ground: 'g-dusk', houses: ['h-home-d', 'h-pipe-c', 'h-shop-b', 'h-home-c', 'h-pipe-d', 'h-home-b'], from: -860, props: [['crate', 340, 22]], lamps: 9 },
  { sky: 2, ground: 'g-dusk', houses: ['h-shop-b', 'h-home-d', 'h-temple-d', 'h-home-e', 'h-shop-d', 'h-low'], from: -860, props: [], bulbs: true, crowd: true },
];

export class Street {
  private lamps: Actor[] = []; private crowd: Actor[] = []; private sheet: Actor | null = null; private cat: Actor | null = null; readonly place: Place;
  constructor(private s: Stage, readonly n: number) {
    const { ctx } = s, p = (this.place = PLACES[n]), w = Math.max(1280, ctx.screen.full.width); sized(ctx, 'sky' + p.sky, 0, 190, w + 40, 400, Z.sky); pic(ctx, 'cloud', -260, 300, Z.sky + 1); pic(ctx, 'cloud', 470, 268, Z.sky + 1, 0.8);
    let x = p.from; p.houses.forEach((h, i) => { const hw = PICS[h].size[0] - 24; if (x < w / 2 + 30 && x + hw > -w / 2 - 30) pic(ctx, h, x + hw / 2, 204, Z.house + (i & 1)); x += hw + 2; });
    for (const q of [-1, 0, 1]) if (Math.abs(q) * 800 - 400 < w / 2) sized(ctx, p.ground, q * 800, -174, 802, 392, Z.ground);
    for (const [k, px, py, z] of p.props) pic(ctx, k, px, py, Z.prop, z ?? 1);
    if (p.line) pic(ctx, 'line', 40, 196, Z.prop + 1, 1.1); if (p.bulbs) { pic(ctx, 'bulbs', -350, 190, Z.prop + 2); pic(ctx, 'bulbs', 350, 190, Z.prop + 2); } if (p.steps) sized(ctx, 'steps', 0, FLOOR - 16, 760, 74, Z.shade - 1);
    if (p.lamps) for (let i = 0; i < p.lamps; i++) { const lx = -560 + i * 140, ly = 176 + (i % 2) * 22; const g = pic(ctx, 'glow', lx, ly, Z.prop + 1, 3); g.visible = false; const l = pic(ctx, 'lantern0', lx, ly, Z.prop + 2, 0.9); l.state.glow = g; this.lamps.push(l); }
    if (p.crowd) for (const q of [-1, 0, 1]) this.crowd.push(pic(ctx, 'crowd', q * 620, 6, Z.prop, 1));
    if (p.rain) for (let i = 0; i < 34; i++) { const d = pic(ctx, 'drop', (i * 397) % 1600 - 800, (i * 251) % 720 - 360, i % 3 ? Z.prop + 3 : Z.near, 1); d.angle = -8; s.each((dt) => { d.y -= 980 * dt; d.x -= 138 * dt; if (d.y < -380) { d.y = 390; d.x = ((i * 397 + ctx.time.now * 211) % 1700) - 820; } }); }
    if (p.rain || p.drip) for (const [px, py] of [[-420, -250], [160, -300], [520, -210]]) pic(ctx, 'puddle', px, py, Z.shade - 1);
  }
  /** Everybody watching nods with the beat; drops fall from the eaves on the half beats. */
  beat(b: number, dt: number): void {
    const k = Math.abs(Math.sin(b * Math.PI)); this.crowd.forEach((c, i) => { c.y = 6 + 7 * ((i & 1) ^ (Math.floor(b) & 1) ? k : 1 - k); });
    if (this.sheet) { this.sheet.angle = 1.6 * Math.sin(b * 0.8); this.sheet.y += (this.sheetY - this.sheet.y) * Math.min(1, dt * 6); }
  }
  private sheetY = 600;
  /** A sheet blows in front of the right half of the rope. */
  cover(on: boolean): void { this.sheet ??= pic(this.s.ctx, 'sheet', 250, 600, Z.near + 2, 1.15); this.sheetY = on ? 70 : 600; }
  /** The cat goes across while nobody turns; k from 0 to 1. */
  walk(k: number): void { this.cat ??= pic(this.s.ctx, 'cat', 900, 0, Z.near + 3, 1.25); this.cat.visible = k > 0 && k < 1; this.cat.x = 620 - k * 1240; this.cat.y = FLOOR - 34 + 4 * Math.abs(Math.sin(k * 30)); }
  light(n: number): void { this.lamps.forEach((l, i) => { if (i < n && l.state.on !== true) { l.state.on = true; (l.state.glow as Actor).visible = true; const a = pic(this.s.ctx, 'lantern', l.x, l.y, l.layer + 1, 0.9); a.alpha = 0; void this.s.run(0.5, (k) => { a.alpha = k; (l.state.glow as Actor).alpha = k; }); } }); }
}
