// Upstairs Billiards, what is seen: the room, the table, the balls and how they turn, the cue, the aiming line, the viewer.

import type { Ctx } from '../../../engine/api/core';
import { stage3d, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { clamp, prefsOf } from './kit';
import { CLOTHS, CUES } from './look';
import { LONG, POCKETS, R, RAILS, WIDE, type Ball, type Table } from './physics';

const RAD = Math.PI / 180, DEG = 180 / Math.PI;

/** Where a ball sent from x, y along dx, dy arrives: at another ball, or at a cushion. */
export interface Way { x: number; y: number; far: number; ball: Ball | null; /** Upright on the cushion. */ nx: number; ny: number }
export function way(t: Table, x: number, y: number, dx: number, dy: number, but: number): Way {
  let far = 9, ball: Ball | null = null, nx = 0, ny = 0;
  for (const b of t.balls) {
    if (!b.on || b.id === but) continue;
    const ox = b.x - x, oy = b.y - y, k = ox * dx + oy * dy, d2 = ox * ox + oy * oy - k * k;
    if (k <= 0 || d2 >= 4 * R * R) continue;
    const at = k - Math.sqrt(4 * R * R - d2);
    if (at < far) { far = Math.max(0, at); ball = b; }
  }
  for (const r of RAILS) {
    const lx = r.x1 - r.x0, ly = r.y1 - r.y0, l = Math.hypot(lx, ly);
    let ux = -ly / l, uy = lx / l;
    if (ux * r.x0 + uy * r.y0 > 0) { ux = -ux; uy = -uy; }
    const v = dx * ux + dy * uy;
    if (v >= 0) continue;
    const at = (R - (x - r.x0) * ux - (y - r.y0) * uy) / v, hx = x + dx * at - r.x0, hy = y + dy * at - r.y0, k = (hx * lx + hy * ly) / (l * l);
    if (at > 0 && at < far && k >= 0 && k <= 1) { far = at; ball = null; nx = ux; ny = uy; }
  }
  // Into a pocket: no cushion in the way.
  if (far === 9) for (const p of POCKETS) { const k = (p.x - x) * dx + (p.y - y) * dy; if (k > 0 && Math.hypot(x + dx * k - p.x, y + dy * k - p.y) < p.r) far = Math.min(far, k); }
  if (far === 9) far = 0;
  return { x: x + dx * far, y: y + dy * far, far: far, ball: ball, nx: nx, ny: ny };
}

interface Eye { x: number; y: number; z: number; yaw: number; pitch: number; dist: number }
interface Skin { ball: Thing; shade: Thing; shadow: Thing; q: [number, number, number, number]; /** Seconds since it fell. */ gone: number; fx: number; fy: number; fz: number; vx: number; vy: number; pocket: number }

export class Room3D {
  readonly stage: Stage3D;
  private balls = new Map<number, Skin>();
  private cue: Thing;
  private felt: Thing;
  private lamp: Thing;
  private lines: Thing[] = [];
  private ghost: Thing;
  private ring: Thing;
  private spotLine: Thing;
  private eye: Eye = { x: 0, y: 0, z: 0, yaw: 20, pitch: 24, dist: 2.6 };
  private goal: Eye = { ...this.eye };
  private speed = 3;
  private t = 0;
  isTop = false;

  constructor(ctx: Ctx) {
    this.stage = stage3d(ctx, { sky: { top: '#0b0806', horizon: '#0b0806', bottom: '#0b0806' } });
    const s = this.stage, p = prefsOf(ctx);
    s.add('room');
    s.add('table');
    this.felt = s.add('felt-' + CLOTHS[p.cloth]);
    this.lamp = s.add('lamp');
    s.card('shade', { image: 'shade', height: 2 * R, origin: 'middle', paint: 'clear' });
    s.card('shade-top', { image: 'shade-top', height: 2 * R, origin: 'middle', paint: 'clear' });
    s.card('shadow', { image: 'shadow', height: R * 3.3, origin: 'middle', paint: 'clear' });
    for (const [name, color] of [['line', '#fff6dccc'], ['line-ball', '#ffd67acc'], ['line-cue', '#ffffff66']]) s.model(name, [{ kind: 'box', size: [0.0042, 0.0004, 1], at: [0, 0, 0.5], color: color, bright: true }], { paint: 'clear' });
    s.model('head', [{ kind: 'box', size: [0.004, 0.0004, 2 * WIDE - 0.01], color: '#fff6dc77', bright: true }], { paint: 'clear' });
    s.model('ghost', [{ kind: 'ring', radius: R - 0.0015, thick: 0.0032, sides: 28, color: '#fff6dc', bright: true }], { paint: 'clear' });
    s.model('pocket', [{ kind: 'ring', radius: 0.074, thick: 0.009, sides: 32, color: '#ffd052', bright: true }], 'glow');
    for (const name of ['line', 'line-ball', 'line-cue']) this.lines.push(s.add(name, { visible: false }));
    this.ghost = s.add('ghost', { visible: false });
    this.ring = s.add('pocket', { visible: false, y: 0.052 });
    this.spotLine = s.add('head', { x: -LONG / 2, y: 0.0012, visible: false });
    this.cue = s.add('cue-' + CUES[p.cue], { visible: false });
  }

  /** Models from files cannot be changed in place, so the old cloth and cue make room for new ones. */
  dress(cloth: number, cue: number): void {
    this.felt.remove(); this.felt = this.stage.add('felt-' + CLOTHS[cloth]);
    this.cue.remove(); this.cue = this.stage.add('cue-' + CUES[cue], { visible: false });
  }

  /** Put the balls of a new rack on the table. */
  rack(t: Table, twist = true): void {
    for (const b of t.balls) {
      let k = this.balls.get(b.id);
      if (!k) {
        k = { shadow: this.stage.add('shadow', { rx: 90, y: 0.0008 }), ball: this.stage.add('ball-' + b.id), shade: this.stage.add('shade', { face: 'viewer' }), q: [1, 0, 0, 0], gone: -1, fx: 0, fy: 0, fz: 0, vx: 0, vy: 0, pocket: -1 };
        this.balls.set(b.id, k);
      }
      if (twist) { const a = (b.id * 2.4) % 6.28, h = Math.cos(0.5 + b.id * 0.31), m = Math.sin(0.5 + b.id * 0.31); k.q = [h, m * Math.cos(a), m * Math.sin(a) * 0.8, m * Math.sin(a) * 0.6]; }
      k.gone = b.on ? -1 : 9;
    }
    for (const [id, k] of this.balls) if (!t.balls.some((b) => b.id === id)) k.gone = 9;
    this.show(t, 0);
  }

  /** A ball falls: it goes on for a moment, over the edge and down. */
  fall(b: Ball, pocket: number, v: number, vx: number, vy: number): void {
    const k = this.balls.get(b.id)!, p = POCKETS[pocket], l = Math.hypot(vx, vy) || 1;
    k.gone = 0; k.fx = b.x; k.fy = 0; k.fz = b.y; k.pocket = pocket;
    k.vx = (vx / l) * clamp(v, 0.25, 1.6) + (p.x - b.x) * 3; k.vy = (vy / l) * clamp(v, 0.25, 1.6) + (p.y - b.y) * 3;
  }

  /** Bring everything to where the table has it. dt turns the balls. */
  show(t: Table, dt: number): void {
    const [ex, ey, ez] = this.at(), top = this.isTop;
    for (const b of t.balls) {
      const k = this.balls.get(b.id);
      if (!k) continue;
      let x = b.x, y = R, z = b.y;
      if (b.on) k.gone = -1;
      else {
        if (k.gone < 0) k.gone = 9;
        if (k.gone < 0.6) {
          const p = POCKETS[k.pocket], most = p.r - R - 0.002;
          k.gone += dt;
          k.fx += k.vx * dt; k.fz += k.vy * dt;
          const ox = k.fx - p.x, oz = k.fz - p.y, d = Math.hypot(ox, oz);
          if (d > most && k.gone > 0.04) { k.fx = p.x + (ox / d) * most; k.fz = p.y + (oz / d) * most; k.vx *= 0.3; k.vy *= 0.3; }
          x = k.fx; z = k.fz; y = R - 4.9 * k.gone * k.gone * 0.55;
        }
      }
      const seen = k.gone < 0.32;
      k.ball.visible = k.shade.visible = seen;
      k.shadow.visible = seen && k.gone < 0;
      if (!seen) continue;
      if (dt && (b.wx || b.wy || b.wz)) turn(k.q, -b.wx * dt, -b.wz * dt, -b.wy * dt);
      const [w, i, j, l] = k.q;
      // The turn as angles in the stage's order: rx, rz, ry.
      const m10 = 2 * (i * j + w * l), m11 = 1 - 2 * (i * i + l * l), m12 = 2 * (j * l - w * i), m00 = 1 - 2 * (j * j + l * l), m20 = 2 * (i * l - w * j);
      const g = k.ball;
      g.x = x; g.y = y; g.z = z;
      g.rz = Math.asin(clamp(m10, -1, 1)) * DEG; g.rx = Math.atan2(-m12, m11) * DEG; g.ry = Math.atan2(-m20, m00) * DEG;
      const dx = ex - x, dy = ey - y, dz = ez - z, d = Math.hypot(dx, dy, dz) || 1, out = (R * 1.03) / d, size = (d - R * 1.03) / Math.sqrt(d * d - R * R);
      k.shade.model(top ? 'shade-top' : 'shade');
      k.shade.x = x + dx * out; k.shade.y = y + dy * out; k.shade.z = z + dz * out;
      k.shade.scale(size * 1.01);
      k.shadow.x = x; k.shadow.z = z;
    }
  }

  /** The cue behind the ball. back: how far it is drawn, in metres; null puts it away. */
  hold(x: number, y: number, dx: number, dy: number, side: number, high: number, back: number | null): void {
    const c = this.cue;
    c.visible = back !== null;
    if (back === null) return;
    // It has to clear the cushion or a ball behind it.
    const tip = R + high * 0.0001 * R * 50, off = side * 0.01 * R * 0.5, far = R + 0.006 + back;
    const px = x - dx * far + dy * off, py = y - dy * far - dx * off;
    c.x = px; c.y = tip; c.z = py;
    c.ry = Math.atan2(dx, dy) * DEG;
    let lean = 4.5;
    const toRail = Math.min(dx > 0 ? (px + LONG) / dx : dx < 0 ? (px - LONG) / dx : 9, dy > 0 ? (py + WIDE) / dy : dy < 0 ? (py - WIDE) / dy : 9);
    if (toRail < 1.4) lean = Math.max(lean, Math.min(24, Math.atan2(0.062 - tip, Math.max(0.05, toRail)) * DEG));
    c.rx = this.lean = lean;
  }
  private lean = 4.5;

  /** The aiming line from the cue ball: to the first ball, on to where both go. */
  aim(t: Table, x: number, y: number, dx: number, dy: number, guide: number, high: number): Way | null {
    const [a, b, c] = this.lines;
    a.visible = b.visible = c.visible = this.ghost.visible = false;
    if (!guide) return null;
    const w = way(t, x, y, dx, dy, 0);
    this.stretch(a, x + dx * R, y + dy * R, dx, dy, Math.max(0, w.far - 2 * R));
    this.ghost.visible = true; this.ghost.x = w.x; this.ghost.y = 0.002; this.ghost.z = w.y;
    if (guide < 2) return w;
    if (w.ball) {
      const nx = (w.ball.x - w.x) / (2 * R), ny = (w.ball.y - w.y) / (2 * R), full = dx * nx + dy * ny;
      const on = way(t, w.ball.x, w.ball.y, nx, ny, w.ball.id);
      this.stretch(b, w.ball.x + nx * R, w.ball.y + ny * R, nx, ny, Math.min(on.far, 0.12 + 0.75 * full * full));
      let tx = dx - nx * full, ty = dy - ny * full;
      const l = Math.hypot(tx, ty);
      if (l > 0.05) { tx /= l; ty /= l; this.stretch(c, w.x + tx * R, w.y + ty * R, tx, ty, Math.min(way(t, w.x, w.y, tx, ty, w.ball.id).far, 0.05 + 0.5 * l)); }
      else if (high < -30) this.stretch(c, w.x - dx * R, w.y - dy * R, -dx, -dy, 0.2);
    } else if (w.nx || w.ny) { const v = 2 * (dx * w.nx + dy * w.ny); this.stretch(c, w.x, w.y, dx - v * w.nx, dy - v * w.ny, 0.3); }
    return w;
  }
  noAim(): void { for (const l of this.lines) l.visible = false; this.ghost.visible = false; }
  private stretch(l: Thing, x: number, y: number, dx: number, dy: number, far: number): void {
    l.visible = far > 0.004;
    l.x = x; l.y = 0.0016; l.z = y; l.ry = Math.atan2(dx, dy) * DEG;
    l.scale(1, 1, Math.max(0.004, far));
  }
  /** Marks the pocket that was named; -1 for none. */
  called(pocket: number): void { this.ring.visible = pocket >= 0; if (pocket >= 0) { this.ring.x = POCKETS[pocket].x; this.ring.z = POCKETS[pocket].y; } }
  /** The ring in which the white ball should stop. */
  zone(x: number, y: number, r: number): void {
    this.stage.model('zone-' + r, [{ kind: 'ring', radius: r - 0.004, thick: 0.008, sides: 48, color: '#ffdf8ecc', bright: true }, { kind: 'cylinder', radius: r - 0.008, height: 0.0002, sides: 48, color: '#ffdf8e22', bright: true }], { paint: 'clear' });
    this.stage.add('zone-' + r, { x: x, y: 0.0006, z: y });
  }
  headLine(on: boolean): void { this.spotLine.visible = on; }

  // ───────── The viewer ─────────

  /** Behind the cue ball, looking along the shot. `pitch` in degrees over the table. */
  behind(x: number, y: number, dx: number, dy: number, pitch: number, speed = 4): void {
    this.isTop = false; this.speed = speed;
    this.goal = { x: x + dx * 0.42, y: 0.03, z: y + dy * 0.42, yaw: Math.atan2(dx, dy) * DEG, pitch: pitch, dist: 1.42 };
  }
  /** Step back a little to watch the balls run. */
  watch(x: number, y: number, dx: number, dy: number, pitch: number): void {
    this.isTop = false; this.speed = 1.1;
    this.goal = { x: x * 0.35 + dx * 0.25, y: 0, z: y * 0.35 + dy * 0.12, yaw: Math.atan2(dx, dy) * DEG, pitch: Math.max(32, pitch + 8), dist: 2.05 };
  }
  above(): void { this.isTop = true; this.speed = 4.2; this.goal = { x: 0, y: 0, z: 0.03, yaw: 0, pitch: 89.6, dist: 2.24 }; }
  /** Slowly round the table, for the title and the end. */
  stroll(): void { this.isTop = false; this.speed = 0.8; this.goal = { x: 0, y: 0, z: 0, yaw: 24 + 14 * Math.sin(this.t * 0.05), pitch: 23, dist: 2.75 }; }
  jump(): void { this.eye = { ...this.goal }; }

  private at(): [number, number, number] {
    const e = this.eye, c = Math.cos(e.pitch * RAD) * e.dist;
    return [e.x - Math.sin(e.yaw * RAD) * c, e.y + Math.sin(e.pitch * RAD) * e.dist, e.z - Math.cos(e.yaw * RAD) * c];
  }
  look(dt: number): void {
    this.t += dt;
    const e = this.eye, g = this.goal, k = 1 - Math.exp(-dt * this.speed);
    let turnBy = (g.yaw - e.yaw) % 360;
    if (turnBy > 180) turnBy -= 360; else if (turnBy < -180) turnBy += 360;
    e.yaw += turnBy * k;
    for (const n of ['x', 'y', 'z', 'pitch', 'dist'] as const) e[n] += (g[n] - e[n]) * k;
    const [x, y, z] = this.at();
    this.stage.view.look({ x: clamp(x, -3.9, 3.9), y: Math.min(y, 2.25), z: clamp(z, -2.9, 2.9) }, { x: e.x, y: e.y, z: e.z });
    this.stage.view.fov = 50;
    this.lamp.visible = e.pitch < 48;
  }
  /** The place on the cloth under a point of the screen, seen from above. */
  under(px: number, py: number): [number, number] | null {
    const o = this.stage.toScreen(0, R, 0), a = this.stage.toScreen(0.5, R, 0), b = this.stage.toScreen(0, R, 0.5);
    if (!o || !a || !b) return null;
    const ax = (a.x - o.x) * 2, ay = (a.y - o.y) * 2, bx = (b.x - o.x) * 2, by = (b.y - o.y) * 2, det = ax * by - ay * bx;
    if (Math.abs(det) < 1) return null;
    return [((px - o.x) * by - (py - o.y) * bx) / det, (ax * (py - o.y) - ay * (px - o.x)) / det];
  }
}

/** Turn a quaternion by a small rotation given as a vector. */
function turn(q: [number, number, number, number], x: number, y: number, z: number): void {
  const a = Math.hypot(x, y, z);
  if (a < 1e-9) return;
  const s = Math.sin(a / 2) / a, w = Math.cos(a / 2), i = x * s, j = y * s, k = z * s, [qw, qi, qj, qk] = q;
  q[0] = w * qw - i * qi - j * qj - k * qk;
  q[1] = w * qi + i * qw + j * qk - k * qj;
  q[2] = w * qj - i * qk + j * qw + k * qi;
  q[3] = w * qk + i * qj - j * qi + k * qw;
}
