// The front of one street: the house wall, a window for everybody, how deep they still sleep, and the noise going next door.

import type { Actor } from '../../../engine/api/core';
import { pic, ready } from './art';
import { INK, Z, type Stage } from './kit';
import type { Morning, Street } from './rules';

interface Cell { x: number; y: number; win: Actor; glow: Actor; who: Actor; tag: Actor | null; num: Actor | null; chime: Actor | null; shown: number; mood: string; swing: number }
interface Wave { a: Actor; from: number; to: number; dx: number; dy: number; x: number; y: number; t: number }
const SNOOZE = 0.62;

export class Front {
  cells: Cell[] = []; z: number; top: number; private waves: Wave[] = []; private all: Actor[] = []; private zed: Actor[] = [];
  /** `cx` middle, `low` the lower edge of the wall; `w`, `h` the room there is. */
  constructor(private s: Stage, readonly street: Street, readonly folk: number[], cx: number, low: number, w: number, h: number, look: number, readonly base = Z.thing) {
    const { r, c } = street, cw = Math.min(w / c, 214), ch = Math.min(h / r, 230), ctx = s.ctx; this.z = Math.min(cw / 130, ch / 141); this.top = low + ch * r;
    const wall = this.add(pic(ctx, 'wall' + look, cx, low + (ch * r) / 2, base - 3)); wall.scaleX = (cw * c + 44) / 1080; wall.scaleY = (ch * r + 14) / 560; const roof = this.add(pic(ctx, 'roof' + look, cx, this.top + 30, base - 2)); roof.scaleX = (cw * c + 120) / 1160;
    street.t.forEach((t, i) => {
      const x = cx + ((i % c) - (c - 1) / 2) * cw, y = this.top - (Math.floor(i / c) + 0.5) * ch, z = this.z, cell: Cell = { x: x, y: y, win: this.add(pic(ctx, t === '_' ? 'win-x' : 'win-n', x, y, base, z)), glow: this.add(s.box(x, y, 100 * z, 96 * z, t === 'B' ? '#f0553f' : '#e79a35', base + 1, 4)), who: this.add(pic(ctx, 'sleep' + Math.min(10, folk[i]), x, y + 3 * z, base + 2, 0.72 * z)), tag: null, num: null, chime: null, shown: -1, mood: 'sleep', swing: 0 };
      cell.glow.visible = false; if (t === '_') cell.who.visible = false; if (t === 'D') this.add(pic(ctx, 'drape', x, y, base + 3, z)); if (t === 'L') this.add(pic(ctx, 'flowers', x, y - 64 * z, base + 4, 0.86 * z)); if (t === 'B') cell.chime = this.add(pic(ctx, 'chime', x + 36 * z, y + 34 * z, base + 5, 0.86 * z));
      if (t === '.' || t === 'D' || t === 'L') { const ty = y - 46 * z; cell.tag = this.add(pic(ctx, t === 'D' ? 'tag-big' : 'tag', x, ty, base + 9, z)); cell.num = this.add(s.text(x, ty + 1, '', 31 * z, INK, base + 9.5)); } this.cells.push(cell);
    });
  }
  private add<T extends Actor>(a: T): T { this.all.push(a); return a; }
  /** The window under a point, or -1. */
  hit(x: number, y: number): number { const h = 68 * this.z; return this.cells.findIndex((q) => Math.abs(q.x - x) < h * 0.97 && Math.abs(q.y - y) < h * 1.03); }
  /** Shows a morning as it stands; `quiet` leaves out the noise. */
  show(m: Morning, dt: number, now: number, quiet = false): void {
    const { t, k } = m.s, z = this.z;
    this.cells.forEach((q, i) => {
      if (t[i] === '_') return; const full = Math.min(1, m.v[i] / k[i]), mood = m.awake[i] ? 'up' : full > SNOOZE ? 'stir' : 'sleep';
      if (mood !== q.mood) { q.mood = mood; q.who.setImage(ready(this.s.ctx, mood + this.folk[i])); const up = mood === 'up'; q.who.scaleX = q.who.scaleY = up ? 1.08 : 1; q.who.y = q.y + (up ? 6.5 : 3) * z; q.win.setImage(ready(this.s.ctx, up ? 'win-d' : 'win-n')); if (q.tag) q.tag.visible = !up; if (q.num) q.num.visible = !up; }
      q.glow.visible = !m.awake[i] && full > 0.02; if (q.glow.visible) { q.glow.scaleY = full; q.glow.y = q.y + (-40 + 48 * full) * z; }
      if (q.num) { const left = Math.max(1, Math.ceil(k[i] - m.v[i])); if (left !== q.shown) { q.shown = left; q.num.setText(String(left)); } }
      if (m.awake[i] && t[i] !== 'B') q.who.scaleY = 1.08 + 0.025 * Math.sin(now * 11.3 + (i % 2) * Math.PI);
      if (q.chime) { q.swing += ((full > 0.03 ? 4 + 16 * full : 1.5) - q.swing) * Math.min(1, dt * 4); q.chime.angle = Math.sin(now * 5) * q.swing; }
    });
    if (quiet) return;
    m.awake.forEach((a, i) => { if (!a) return; for (const j of m.near[i]) if (!m.awake[j] && t[j] !== '_' && !this.waves.some((w) => w.from === i && w.to === j)) { const p = this.cells[i], q = this.cells[j], dx = Math.sign(Math.round(q.x - p.x)), dy = Math.sign(Math.round(q.y - p.y)), loud = t[i] === 'L', w = pic(this.s.ctx, loud ? 'wave-l' : 'wave', 0, 0, this.base + 8, z * (loud ? 0.9 : 0.85)); w.angle = dx ? (dx > 0 ? 0 : 180) : dy > 0 ? 90 : -90; w.alpha = 0; this.waves.push({ a: w, from: i, to: j, dx: dx, dy: dy, x: (p.x + q.x) / 2, y: (p.y + q.y) / 2, t: ((i * 7 + j) % 5) / 5 }); } });
    this.waves = this.waves.filter((w) => { if (m.awake[w.to] || !m.awake[w.from]) { w.a.kill(); return false; } w.t = (w.t + dt / 1.1) % 1; const u = (w.t - 0.5) * 26 * z; w.a.x = w.x + w.dx * u; w.a.y = w.y + w.dy * u; w.a.alpha = Math.sin(w.t * Math.PI) * 0.95; return true; });
  }
  /** Small letters rising from sleepers before the first knock. */
  snore(now: number): void { if (!this.zed.length) this.cells.forEach((q, i) => { if (this.street.t[i] === '_') return; const a = this.add(pic(this.s.ctx, 'zed', q.x, q.y, this.base + 5, 0.5 * this.z)); a.state.i = i; this.zed.push(a); }); for (const a of this.zed) { const i = a.state.i as number, q = this.cells[i], u = (now * 0.3 + i * 0.37) % 1, z = this.z; a.x = q.x + (26 + u * 12) * z; a.y = q.y + (14 + u * 32) * z; a.alpha = this.street.t[i] === 'B' ? 0 : Math.sin(u * Math.PI) * 0.9; } }
  hush(): void { for (const a of this.zed) a.kill(); this.zed = []; }
  clear(): void { for (const w of this.waves) w.a.kill(); this.waves = []; this.hush(); for (const a of this.all) if (a.alive) a.kill(); this.all = []; this.cells = []; }
}
