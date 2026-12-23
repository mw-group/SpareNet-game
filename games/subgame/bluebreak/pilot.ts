// Bluebreak, a pilot made of rules: check-stages.mjs lets it fly every stage. It looks a little ahead and goes where
// the fewest bullets will be. `slowness` is how long it takes to think again (and how badly it knows where it is), `shake` how
// often it steers wrongly.

import type { Hand, Sim } from './sim';
import { FH, FW, HEART } from './sim';

const WAYS: [number, number, boolean][] = [[0, 0, false]];
for (let i = 0; i < 8; i++) for (const slow of [false, true]) WAYS.push([Math.cos((i * Math.PI) / 4), Math.sin((i * Math.PI) / 4), slow]);

export class Pilot {
  private wait = 0;
  private way: [number, number, boolean] = WAYS[0];
  private slowness: number; private shake: number; private bottles: boolean; private random: () => number;
  constructor(slowness: number, shake: number, bottles: boolean, random: () => number) { this.slowness = slowness; this.shake = shake; this.bottles = bottles; this.random = random; }

  hand(s: Sim, i: number): Hand {
    const p = s.planes[i];
    if (!p.up) return { x: 0, y: 0, dx: 0, dy: 0, slow: false, bomb: false };
    this.wait -= 1 / 60;
    let bomb = false;
    if (this.wait <= 0) {
      this.wait = 0.05 + this.slowness;
      const ex = (this.random() - 0.5) * this.slowness * 90, ey = (this.random() - 0.5) * this.slowness * 90;
      const b = s.bullets, near: number[] = [];
      for (let k = 0; k < b.top; k++) if (b.on[k] && Math.abs(b.x[k] - p.x) < 260 && Math.abs(b.y[k] - p.y) < 300) near.push(k);
      let tx = 0, ty = -400;
      // Under the machine that is easiest to reach, and after gifts that are close.
      let far = 1e9;
      for (const f of s.foes) { if (f.y < p.y + 60) continue; const d = Math.abs(f.x - p.x) + (FH - f.y) * -0.1; if (d < far) { far = d; tx = f.x; } }
      for (const it of s.items) if (it.what !== 'sun' && it.y < 60 && it.y > -600) { tx = it.x; ty = Math.min(-60, it.y); }
      let best = 1e9, danger = 0;
      for (const w of WAYS) {
        const v = w[2] ? 210 : 430;
        let cost = 0, hurt = 0;
        for (let t = 0.05; t < 0.62; t += 0.055) {
          const x = Math.max(-FW + 26, Math.min(FW - 26, p.x + w[0] * v * t)), y = Math.max(-FH + 60, Math.min(FH - 110, p.y + w[1] * v * t));
          for (const k of near) {
            const dx = b.x[k] + b.vx[k] * t - x - ex, dy = b.y[k] + b.vy[k] * t - y - ey, r = b.reach(k) + HEART + 9;
            const d = dx * dx + dy * dy;
            if (d < r * r) hurt += 9 * (0.75 - t); else if (d < (r + 16) * (r + 16)) cost += 0.7 * (0.75 - t);
          }
          for (const f of s.foes) if ((f.x - x) ** 2 + (f.y - y) ** 2 < (f.r * 0.62 + 40) ** 2) hurt += 6 * (0.75 - t);
        }
        const x = p.x + w[0] * v * 0.3, y = p.y + w[1] * v * 0.3;
        cost += hurt * 10 + Math.abs(x - tx) * 0.006 + Math.abs(y - ty) * 0.006 + (Math.abs(x) > FW - 70 ? 0.6 : 0);
        if (cost < best) { best = cost; this.way = w; danger = hurt; }
      }
      if (this.bottles && danger > 14 && p.safe <= 0) bomb = true;
      if (this.shake && this.random() < this.shake) this.way = WAYS[Math.floor(this.random() * WAYS.length)];
    }
    return { x: this.way[0], y: this.way[1], dx: 0, dy: 0, slow: this.way[2], bomb: bomb };
  }
}
