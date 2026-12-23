// Ball and pins: a small rigid-body solver of its own.
//
// The same throw must end the same way on every machine, because in a net game only the throw is sent. So the steps have
// a fixed length and the solver uses nothing but + - * / and Math.sqrt, which every browser rounds alike; no sin, cos,
// pow or random. Sizes and weights are those of real ten-pin bowling: metres, kilograms, seconds.
// x is right, y up, z along the lane; the foul line is at z = 0 and the head pin stands at z = HEAD.

export const HEAD = 18.29, HALF = 0.527, GUTTER = 0.235, WALL = HALF + GUTTER, DECK_END = HEAD + 1.02, PIT_END = DECK_END + 0.85;
export const BALL_R = 0.1085, PIN_H = 0.381, STEP = 1 / 600;
const GUTTER_Y = -0.09, PIT_Y = -0.28, G = 9.81;
const BALL_M = 6.6, BALL_I = BALL_M * 0.0043, PIN_M = 1.55, CG = 0.147, I_LONG = 0.0021, I_SIDE = 0.0172;
/** Oil lies on the first part of the lane, so the ball slides there and turns in behind it. */
const OIL_END = 12, OIL = 0.035, DRY = 0.19;

/** The shape of a pin: spheres along its axis, [height of the centre, radius]. */
const SHAPE: [number, number][] = [[0.052, 0.046], [0.085, 0.0565], [0.116, 0.0605], [0.15, 0.0575], [0.184, 0.0465], [0.217, 0.032], [0.255, 0.0233], [0.298, 0.0266], [0.346, 0.0325]];
/** Points of the rim it stands on. */
const RIM: [number, number][] = [[1, 0], [0.70710678, 0.70710678], [0, 1], [-0.70710678, 0.70710678], [-1, 0], [-0.70710678, -0.70710678], [0, -1], [0.70710678, -0.70710678]].map(([a, b]) => [a * 0.0268, b * 0.0268]);

const ROW = 0.3048 * 0.8660254037844386;
/** Where the ten pins stand: number 1 in front, then row by row from left to right as the player sees them. */
export const SPOTS: [number, number][] = [[0, 0], [-0.5, 1], [0.5, 1], [-1, 2], [0, 2], [1, 2], [-1.5, 3], [-0.5, 3], [0.5, 3], [1.5, 3]].map(([x, r]) => [x * 0.3048, HEAD + r * ROW]);

/** What the player does: everything a net game has to send. */
export interface Throw {
  /** Where the ball is set down, from the middle of the lane. */
  x: number;
  /** Sideways part of the direction: metres to the right for each metre forward. */
  aim: number;
  /** Metres a second. */
  speed: number;
  /** Side spin, -1 to 1: positive curves to the left. */
  spin: number;
}

export interface Pin {
  /** 0 to 9. */
  readonly n: number;
  /** Middle of gravity. */
  x: number; y: number; z: number;
  vx: number; vy: number; vz: number;
  wx: number; wy: number; wz: number;
  /** Turning as a quaternion. */
  qx: number; qy: number; qz: number; qw: number;
  /** Its own axis, from the foot to the head. */
  ux: number; uy: number; uz: number;
  /** Not part of the throw: already down before it. */
  gone: boolean;
  /** Stands untouched and costs nothing. */
  still: boolean;
  /** Seconds it has hardly moved. */
  rest: number;
}
export interface Hit { kind: 'ball' | 'pin' | 'wall' | 'floor' | 'gutter' | 'pit' | 'land'; x: number; y: number; z: number; power: number }

const clean = (v: number): number => (v > -1e-12 && v < 1e-12 ? 0 : v);

export class Sim {
  readonly ball = { x: 0, y: BALL_R, z: 0, vx: 0, vy: 0, vz: 0, wx: 0, wy: 0, wz: 0, qx: 0, qy: 0, qz: 0, qw: 1, gutter: false, pit: false };
  readonly pins: Pin[];
  /** What was hit since the game last looked; the game empties it. */
  hits: Hit[] = [];
  time = 0;
  /** Seconds since the ball reached the pins; -1 before. */
  since = -1;
  done = false;
  private calm = 0;

  /** `standing`: which pins are up; `at`: where they stand, if not on their spots. */
  constructor(standing: boolean[] = Array(10).fill(true), at: [number, number][] = SPOTS) {
    this.pins = standing.map((up, n) => ({ n, x: at[n][0], y: CG, z: at[n][1], vx: 0, vy: 0, vz: 0, wx: 0, wy: 0, wz: 0, qx: 0, qy: 0, qz: 0, qw: 1, ux: 0, uy: 1, uz: 0, gone: !up, still: true, rest: 0 }));
    this.done = true;
  }

  roll(t: Throw): void {
    const b = this.ball;
    b.x = t.x; b.y = BALL_R; b.z = 0;
    b.vz = t.speed / Math.sqrt(1 + t.aim * t.aim); b.vx = b.vz * t.aim; b.vy = 0;
    // It leaves the hand turning a little less than it rolls; the side spin only grips behind the oil.
    b.wx = (b.vz / BALL_R) * 0.45; b.wy = 0; b.wz = t.spin * 22;
    this.time = 0; this.since = -1; this.calm = 0; this.done = false;
  }

  /** Whether a pin counts as standing. */
  stands(p: Pin): boolean { return !p.gone && p.uy > 0.94 && p.y > CG - 0.02 && p.z < DECK_END && p.x > -HALF && p.x < HALF; }

  /** A number that is the same on every machine if the throw ended the same. */
  checksum(): number {
    let s = 0;
    for (const p of this.pins) s = (s * 31 + Math.round(p.x * 1e6) * 7 + Math.round(p.y * 1e6) * 5 + Math.round(p.z * 1e6)) % 1000000007;
    return s;
  }

  run(steps: number): void { for (let i = 0; i < steps && !this.done; i++) this.step(); }

  private step(): void {
    const { ball: b, pins } = this;
    this.time += STEP;
    if (!b.pit || b.z < PIT_END) this.moveBall();
    let busy = false;
    for (const p of pins) {
      if (p.gone || p.still) continue;
      busy = true;
      p.vy -= G * STEP;
      // Air and the knocking about take a little of the turning.
      p.wx *= 0.9994; p.wy *= 0.9985; p.wz *= 0.9994;
    }
    if (b.z > HEAD - 0.3 || busy) {
      this.meet();
      for (const p of pins) if (!p.gone && !p.still) this.movePin(p);
    }
    if (this.since < 0) { if (b.z > HEAD - 0.12) this.since = 0; } else this.since += STEP;
    if (this.since > 1.2 && (b.pit || b.z > DECK_END)) {
      let quiet = true;
      // A pin that still stands has to settle; fallen ones only have to be slow, nobody waits for their last trembling.
      for (const p of pins) if (!p.gone && !p.still && p.z < DECK_END && (p.uy > 0.7 ? p.rest < 0.25 : p.vx * p.vx + p.vy * p.vy + p.vz * p.vz > 0.06)) quiet = false;
      this.calm = quiet ? this.calm + STEP : 0;
      if (this.calm > 0.2 || this.since > 6) this.done = true;
    }
    if (this.time > 25) this.done = true;
  }

  private moveBall(): void {
    const b = this.ball, r = BALL_R;
    if (!b.gutter && !b.pit) {
      // The floor drags on the point where the ball touches it, until it rolls without sliding.
      const sx = b.vx + r * b.wz, sz = b.vz - r * b.wx, s = Math.sqrt(sx * sx + sz * sz);
      if (b.y <= r + 0.002 && s > 1e-6) {
        const mu = b.z < OIL_END - 2 ? OIL : b.z > OIL_END ? DRY : OIL + (DRY - OIL) * (b.z - OIL_END + 2) / 2;
        // Never more than what stops the sliding.
        const grip = 1 / (1 / BALL_M + (r * r) / BALL_I), j = Math.min(mu * BALL_M * G * STEP, s * grip), fx = (-sx / s) * j, fz = (-sz / s) * j;
        b.vx += fx / BALL_M; b.vz += fz / BALL_M; b.wz += (r * fx) / BALL_I; b.wx -= (r * fz) / BALL_I;
      }
      if (b.x > HALF || b.x < -HALF) { b.gutter = true; this.hits.push({ kind: 'gutter', x: b.x, y: 0, z: b.z, power: Math.min(1, b.vz / 9) }); }
    }
    const floor = b.pit ? PIT_Y + r : b.gutter ? GUTTER_Y + r : r;
    b.vy -= G * STEP;
    b.x += b.vx * STEP; b.y += b.vy * STEP; b.z += b.vz * STEP;
    if (b.y < floor) { if (b.pit && b.vy < -1) this.hits.push({ kind: 'pit', x: b.x, y: b.y, z: b.z, power: 1 }); b.y = floor; b.vy = b.vy < -0.6 ? -b.vy * 0.15 : 0; }
    if (b.gutter && !b.pit) {
      // A round channel: it swings to the middle and stays there.
      const mid = b.x > 0 ? HALF + GUTTER / 2 : -HALF - GUTTER / 2;
      b.vx += ((mid - b.x) * 90 - b.vx * 9) * STEP; b.wx = b.vz / r; b.wz = 0;
    }
    if (!b.pit && b.z > DECK_END) b.pit = true;
    if (b.x > WALL - r) { b.x = WALL - r; b.vx = -b.vx * 0.3; } else if (b.x < r - WALL) { b.x = r - WALL; b.vx = -b.vx * 0.3; }
    if (b.z > PIT_END - r) { b.z = PIT_END - r; b.vz = -b.vz * 0.12; b.vx *= 0.5; }
    turnBy(b);
  }

  private movePin(p: Pin): void {
    p.x += p.vx * STEP; p.y += p.vy * STEP; p.z += p.vz * STEP;
    turnBy(p); axis(p);
    const slow = p.vx * p.vx + p.vy * p.vy + p.vz * p.vz < 0.0016 && p.wx * p.wx + p.wy * p.wy + p.wz * p.wz < 0.05;
    p.rest = slow ? p.rest + STEP : 0;
    // A pin that has come to rest upright is left alone again.
    if (p.rest > 0.3 && p.uy > 0.9999) { p.still = true; p.vx = p.vy = p.vz = p.wx = p.wy = p.wz = 0; }
  }

  // ───── contacts ─────

  private count = 0;
  private readonly list: Contact[] = [];
  private add(a: Pin, b: Pin | 'ball' | null, x: number, y: number, z: number, nx: number, ny: number, nz: number, deep: number, bounce: number, grip: number): Contact {
    const c = (this.list[this.count] ??= {} as Contact); this.count++;
    c.a = a; c.b = b; c.x = x; c.y = y; c.z = z; c.nx = nx; c.ny = ny; c.nz = nz; c.deep = deep; c.bounce = bounce; c.grip = grip; c.jn = 0; c.want = 0;
    return c;
  }

  private meet(): void {
    const { pins, ball: b } = this; this.count = 0;
    for (let i = 0; i < 10; i++) {
      const p = pins[i]; if (p.gone) continue;
      // Ball and pin.
      let dx = p.x - b.x, dz = p.z - b.z;
      if (!b.gutter && dx * dx + dz * dz < 0.16) {
        let best = 0, bx = 0, by = 0, bz = 0, br = 0;
        for (const [h, r] of SHAPE) {
          const k = h - CG, x = p.x + p.ux * k, y = p.y + p.uy * k, z = p.z + p.uz * k, ex = x - b.x, ey = y - b.y, ez = z - b.z, d2 = ex * ex + ey * ey + ez * ez, R = r + BALL_R;
          if (d2 < R * R) { const deep = R - Math.sqrt(d2); if (deep > best) { best = deep; bx = x; by = y; bz = z; br = r; } }
        }
        if (best > 0) {
          let nx = bx - b.x, ny = by - b.y, nz = bz - b.z; const d = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1; nx /= d; ny /= d; nz /= d;
          p.still = false; p.rest = 0;
          this.add(p, 'ball', bx - nx * br, by - ny * br, bz - nz * br, nx, ny, nz, best, 0.68, 0.12);
        }
      }
      // Pin and pin.
      for (let k = i + 1; k < 10; k++) {
        const q = pins[k]; if (q.gone || (p.still && q.still)) continue;
        dx = p.x - q.x; dz = p.z - q.z; const dy = p.y - q.y;
        if (dx * dx + dy * dy + dz * dz > 0.2) continue;
        this.pair(p, q);
      }
      if (!p.still) this.ground(p);
    }
    if (!this.count) return;
    for (let i = 0; i < this.count; i++) this.prepare(this.list[i]);
    for (let turn = 0; turn < 8; turn++) for (let i = 0; i < this.count; i++) this.solve(this.list[i]);
    // Push apart what overlaps, softly, without adding speed.
    for (let i = 0; i < this.count; i++) {
      const c = this.list[i], push = (c.deep - 0.0006) * 0.25; if (push <= 0) continue;
      if (c.b && c.b !== 'ball') { c.a.x += c.nx * push * 0.5; c.a.y += c.ny * push * 0.5; c.a.z += c.nz * push * 0.5; c.b.x -= c.nx * push * 0.5; c.b.y -= c.ny * push * 0.5; c.b.z -= c.nz * push * 0.5; }
      else { c.a.x += c.nx * push; c.a.y += c.ny * push; c.a.z += c.nz * push; }
    }
  }

  private pair(p: Pin, q: Pin): void {
    // The two places that overlap most: lying side by side they touch in more than one.
    let d1 = 0, a1 = 0, b1 = 0, d2 = 0, a2 = 0, b2 = 0;
    for (let i = 0; i < SHAPE.length; i++) {
      const h = SHAPE[i][0] - CG, r = SHAPE[i][1], x = p.x + p.ux * h, y = p.y + p.uy * h, z = p.z + p.uz * h;
      for (let k = 0; k < SHAPE.length; k++) {
        const g = SHAPE[k][0] - CG, R = r + SHAPE[k][1], ex = x - q.x - q.ux * g, ey = y - q.y - q.uy * g, ez = z - q.z - q.uz * g, s = ex * ex + ey * ey + ez * ez;
        if (s >= R * R) continue;
        const deep = R - Math.sqrt(s);
        if (deep > d1) { if (Math.abs(i - a1) > 2) { d2 = d1; a2 = a1; b2 = b1; } d1 = deep; a1 = i; b1 = k; } else if (deep > d2 && Math.abs(i - a1) > 2) { d2 = deep; a2 = i; b2 = k; }
      }
    }
    if (d1 > 0) this.touch(p, q, a1, b1, d1);
    if (d2 > 0) this.touch(p, q, a2, b2, d2);
  }
  private touch(p: Pin, q: Pin, i: number, k: number, deep: number): void {
    const h = SHAPE[i][0] - CG, g = SHAPE[k][0] - CG, r = SHAPE[i][1];
    let nx = p.x + p.ux * h - q.x - q.ux * g, ny = p.y + p.uy * h - q.y - q.uy * g, nz = p.z + p.uz * h - q.z - q.uz * g;
    const d = Math.sqrt(nx * nx + ny * ny + nz * nz); if (d > 1e-9) { nx /= d; ny /= d; nz /= d; } else { nx = 1; ny = 0; nz = 0; }
    p.still = q.still = false; p.rest = Math.min(p.rest, 0.1); q.rest = Math.min(q.rest, 0.1);
    this.add(p, q, p.x + p.ux * h - nx * r, p.y + p.uy * h - ny * r, p.z + p.uz * h - nz * r, nx, ny, nz, deep, 0.62, 0.14);
  }

  /** Floor, gutters, pit and the walls beside the deck. */
  private ground(p: Pin): void {
    const m = matrix(p);
    if (p.uy > 0.3) for (const [a, c] of RIM) this.floor(p, p.x - p.ux * CG + m[0] * a + m[2] * c, p.y - p.uy * CG + m[3] * a + m[5] * c, p.z - p.uz * CG + m[6] * a + m[8] * c, 0);
    for (let i = 0; i < SHAPE.length; i += 1) {
      const h = SHAPE[i][0] - CG, r = SHAPE[i][1], x = p.x + p.ux * h, y = p.y + p.uy * h, z = p.z + p.uz * h;
      if ((i === 0 || i === 2 || i === 4 || i === 8) && p.uy < 0.93) this.floor(p, x, y, z, r);
      if (i !== 2 && i !== 8) continue;
      if (x > WALL - r) this.add(p, null, WALL, y, z, -1, 0, 0, x + r - WALL, 0.5, 0.2);
      else if (x < r - WALL) this.add(p, null, -WALL, y, z, 1, 0, 0, r - WALL - x, 0.5, 0.2);
      if (z > PIT_END - r) this.add(p, null, x, y, PIT_END, 0, 0, -1, z + r - PIT_END, 0.08, 0.4);
    }
  }
  private floor(p: Pin, x: number, y: number, z: number, r: number): void {
    const pit = z > DECK_END, out = x > HALF || x < -HALF, level = pit ? PIT_Y : out ? GUTTER_Y : 0, deep = level + r - y;
    if (deep <= 0) return;
    if (deep > 0.045 + r * 0.3 && !pit) {
      // It comes from below, out of the gutter or the pit: the edge holds it back.
      if (z > DECK_END - 0.08) this.add(p, null, x, y, z, 0, 0, 1, Math.min(0.01, DECK_END - z), 0.1, 0.3);
      else if (!out) this.add(p, null, x, y, z, x > 0 ? 1 : -1, 0, 0, Math.min(0.01, HALF - Math.abs(x)), 0.1, 0.3);
      return;
    }
    this.add(p, null, x, level, z, 0, 1, 0, deep, pit ? 0.05 : 0.38, pit ? 0.7 : 0.3);
  }

  private prepare(c: Contact): void {
    const { a, b } = c;
    c.rx = c.x - a.x; c.ry = c.y - a.y; c.rz = c.z - a.z;
    let k = 1 / PIN_M + spinning(a, c.rx, c.ry, c.rz, c.nx, c.ny, c.nz);
    if (b === 'ball') { c.sx = c.x - this.ball.x; c.sy = c.y - this.ball.y; c.sz = c.z - this.ball.z; k += 1 / BALL_M; }
    else if (b) { c.sx = c.x - b.x; c.sy = c.y - b.y; c.sz = c.z - b.z; k += 1 / PIN_M + spinning(b, c.sx, c.sy, c.sz, c.nx, c.ny, c.nz); }
    c.mass = 1 / k;
    this.speed(c); const vn = V.x * c.nx + V.y * c.ny + V.z * c.nz;
    if (vn < -0.25) {
      c.want = -vn * c.bounce;
      const power = Math.min(1, (-vn - 0.25) / 6);
      if (power > 0.04) this.hits.push({ kind: b === 'ball' ? 'ball' : b ? 'pin' : c.ny > 0.5 ? (c.z > DECK_END ? 'pit' : 'floor') : 'wall', x: c.x, y: c.y, z: c.z, power });
    }
  }
  private speed(c: Contact): void {
    const { a, b } = c;
    V.x = a.vx + a.wy * c.rz - a.wz * c.ry; V.y = a.vy + a.wz * c.rx - a.wx * c.rz; V.z = a.vz + a.wx * c.ry - a.wy * c.rx;
    if (!b) return;
    const o = b === 'ball' ? this.ball : b;
    V.x -= o.vx + o.wy * c.sz - o.wz * c.sy; V.y -= o.vy + o.wz * c.sx - o.wx * c.sz; V.z -= o.vz + o.wx * c.sy - o.wy * c.sx;
  }
  private solve(c: Contact): void {
    this.speed(c);
    const vn = V.x * c.nx + V.y * c.ny + V.z * c.nz, old = c.jn;
    c.jn = Math.max(0, old + (c.want - vn) * c.mass);
    const j = c.jn - old;
    if (j !== 0) this.push(c, c.nx * j, c.ny * j, c.nz * j);
    if (c.jn <= 0) return;
    this.speed(c);
    const v2 = V.x * c.nx + V.y * c.ny + V.z * c.nz, tx = V.x - v2 * c.nx, ty = V.y - v2 * c.ny, tz = V.z - v2 * c.nz, s = Math.sqrt(tx * tx + ty * ty + tz * tz);
    if (s < 1e-7) return;
    const ux = tx / s, uy = ty / s, uz = tz / s;
    let k = 1 / PIN_M + spinning(c.a, c.rx, c.ry, c.rz, ux, uy, uz);
    if (c.b === 'ball') k += 1 / BALL_M; else if (c.b) k += 1 / PIN_M + spinning(c.b, c.sx, c.sy, c.sz, ux, uy, uz);
    // An eighth in each of the eight rounds keeps the drag within what the pressure allows.
    const f = Math.min(s / k, (c.grip * c.jn) / 2.5);
    this.push(c, -ux * f, -uy * f, -uz * f);
  }
  private push(c: Contact, jx: number, jy: number, jz: number): void {
    knock(c.a, c.rx, c.ry, c.rz, jx, jy, jz);
    if (c.b === 'ball') { const b = this.ball; b.vx -= jx / BALL_M; b.vz -= jz / BALL_M; b.vy -= Math.min(0, jy) / BALL_M; }
    else if (c.b) knock(c.b, c.sx, c.sy, c.sz, -jx, -jy, -jz);
  }
}

interface Contact { a: Pin; b: Pin | 'ball' | null; x: number; y: number; z: number; nx: number; ny: number; nz: number; deep: number; bounce: number; grip: number; jn: number; want: number; mass: number; rx: number; ry: number; rz: number; sx: number; sy: number; sz: number }
const V = { x: 0, y: 0, z: 0 };

/** How easily a push along n at r turns the pin. It is round about its axis, so two numbers describe it. */
function spinning(p: Pin, rx: number, ry: number, rz: number, nx: number, ny: number, nz: number): number {
  const cx = ry * nz - rz * ny, cy = rz * nx - rx * nz, cz = rx * ny - ry * nx, along = cx * p.ux + cy * p.uy + cz * p.uz;
  return (cx * cx + cy * cy + cz * cz - along * along) / I_SIDE + (along * along) / I_LONG;
}
function knock(p: Pin, rx: number, ry: number, rz: number, jx: number, jy: number, jz: number): void {
  p.vx += jx / PIN_M; p.vy += jy / PIN_M; p.vz += jz / PIN_M;
  const cx = ry * jz - rz * jy, cy = rz * jx - rx * jz, cz = rx * jy - ry * jx, k = (cx * p.ux + cy * p.uy + cz * p.uz) * (1 / I_LONG - 1 / I_SIDE);
  p.wx += cx / I_SIDE + p.ux * k; p.wy += cy / I_SIDE + p.uy * k; p.wz += cz / I_SIDE + p.uz * k;
}
interface Turning { qx: number; qy: number; qz: number; qw: number; wx: number; wy: number; wz: number }
function turnBy(p: Turning): void {
  const h = STEP / 2, { qx, qy, qz, qw, wx, wy, wz } = p;
  const x = qx + h * (wx * qw + wy * qz - wz * qy), y = qy + h * (wy * qw + wz * qx - wx * qz), z = qz + h * (wz * qw + wx * qy - wy * qx), w = qw - h * (wx * qx + wy * qy + wz * qz), n = Math.sqrt(x * x + y * y + z * z + w * w);
  p.qx = clean(x / n); p.qy = clean(y / n); p.qz = clean(z / n); p.qw = w / n;
}
function axis(p: Pin): void {
  p.ux = 2 * (p.qx * p.qy - p.qw * p.qz); p.uy = 1 - 2 * (p.qx * p.qx + p.qz * p.qz); p.uz = 2 * (p.qy * p.qz + p.qw * p.qx);
}
const M = [0, 0, 0, 0, 0, 0, 0, 0, 0];
/** The turning as nine numbers, row by row. */
export function matrix(p: { qx: number; qy: number; qz: number; qw: number }): number[] {
  const { qx: x, qy: y, qz: z, qw: w } = p;
  M[0] = 1 - 2 * (y * y + z * z); M[1] = 2 * (x * y - w * z); M[2] = 2 * (x * z + w * y);
  M[3] = 2 * (x * y + w * z); M[4] = 1 - 2 * (x * x + z * z); M[5] = 2 * (y * z - w * x);
  M[6] = 2 * (x * z - w * y); M[7] = 2 * (y * z + w * x); M[8] = 1 - 2 * (x * x + y * y);
  return M;
}
