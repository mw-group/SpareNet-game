// A program at the wheel, for trying the evenings: `eye` 0 to 1 is how far it looks ahead and how well it avoids people,
// `lead` whether it knows that people follow the ice.
import { brushOf, H, inside, Rink, tankOf, W } from './rink';

export class Driver {
  private r: Rink; private eye: number; private lead: boolean; private rnd: () => number; private tx = 10; private ty = 6; private wait = 0; private home = false;
  constructor(r: Rink, eye: number, lead: boolean, rnd: () => number) { this.r = r; this.eye = eye; this.lead = lead; this.rnd = rnd; }
  private pick(): void {
    const { r } = this, z = r.zone(), b = brushOf(r.gear) / 2, n = Math.round(10 + 50 * this.eye); let best = -1e9; for (let i = 0; i < n; i++) {
      const x = 1 + this.rnd() * (W - 2), y = 1 + this.rnd() * (H - 2), d = Math.hypot(x - r.x, y - r.y); if (d < 1.5) continue; let need = 0, near = 0; const m = Math.max(3, Math.round(d)); for (let k = 1; k <= m; k++) { const px = r.x + ((x - r.x) * k) / m, py = r.y + ((y - r.y) * k) / m, sx = (-(y - r.y) / d) * b * 0.6, sy = ((x - r.x) / d) * b * 0.6; let q = 2 - r.smooth(px + sx, py + sy) - r.smooth(px - sx, py - sy); if (r.isDark(px)) q *= 0.2; if (r.wet(px)) q = 0; if (this.lead && z) { const into = inside(z, px, py); q *= z.call === 'blue' ? (into ? 2.2 : -0.1) : into ? -1.6 : 1.5; } need += q; for (const p of r.people) if (Math.hypot(p.x - px, p.y - py) < 1.1) near++; }
      const v = (need / (m + 2)) * 4 - near * (0.5 + 1.1 * this.eye) * 0.45 - d * 0.03; if (v > best) { best = v; this.tx = x; this.ty = y; }
    } this.wait = 0.5 + (1 - this.eye) * 1.4;
  }
  step(dt: number): [number, number] | null { const { r } = this; this.wait -= dt; if (r.water < tankOf(r.gear) * 0.08) this.home = true; if (this.home) { if (r.water >= tankOf(r.gear) * 0.99) { this.home = false; this.pick(); } else if (r.homeZone) return null; else return [1.3 - r.x, H / 2 - r.y]; } if (Math.hypot(this.tx - r.x, this.ty - r.y) < 0.9 || this.wait < -3) this.pick(); if (this.eye > 0.4 && r.bell <= 0) { const c = Math.cos(r.angle), s = Math.sin(r.angle); if (r.people.some((p) => { const a = (p.x - r.x) * c + (p.y - r.y) * s, b = -(p.x - r.x) * s + (p.y - r.y) * c; return a > 0.4 && a < 2.4 && Math.abs(b) < 0.9; })) r.ring(); } return this.clear([this.tx - r.x, this.ty - r.y]); }
  /** Turns a little when somebody stands in the way. */
  private clear(d: [number, number]): [number, number] { const { r } = this, a0 = Math.atan2(d[1], d[0]), l = Math.hypot(...d), look = 1.2 + 1.6 * this.eye; let best = d, cost = 1e9; for (const t of [0, 0.35, -0.35, 0.75, -0.75, 1.2, -1.2]) { const a = a0 + t, c = Math.cos(a), s = Math.sin(a); let v = Math.abs(t) * 0.8; for (const p of r.people) { const x = p.x + p.vx * 0.25 - r.x, y = p.y + p.vy * 0.25 - r.y, f = x * c + y * s, g = -x * s + y * c; if (f > 0 && f < Math.min(look, l + 0.6) && Math.abs(g) < 1.05) v += 2.2 - f / look; } if (v < cost) { cost = v; best = [c * l, s * l]; } } return this.rnd() < 0.25 + 0.75 * this.eye ? best : d; }
}
