// Upstairs Billiards, the balls: how they slide, roll, spin, hit each other and the cushions, and fall.
//
// The table is seen from above: x runs along it, y across, in metres, the middle is 0, 0. A ball turns with w
// (radians a second) round x, y and the upright axis. Everything goes in steps of a thousandth of a second, and what
// happens within a step is put at its exact moment. Only + - * / and the square root are used, which every machine
// works out alike, so one stroke ends in the same table everywhere: two players at a distance send only the stroke.

export const R = 0.028575;
/** Half the length and half the width between the noses of the cushions: a nine-foot table. */
export const LONG = 1.27, WIDE = 0.635;
export const HEAD = -LONG / 2, FOOT = LONG / 2;
export const STEP = 0.001;

const G = 9.81, SLIDE = 0.2, ROLL = 0.009, SPIN = 11;
const SLIDE_A = SLIDE * G, ROLL_A = ROLL * G;

// ───────── The table ─────────

/** What a ball can touch: the noses of the cushions and the jaws of the pockets, seen from above. */
export interface Rail { x0: number; y0: number; x1: number; y1: number; jaw: boolean }
export interface Pocket { x: number; y: number; r: number; /** Where to aim: the middle of the mouth. */ mx: number; my: number; /** Into the pocket. */ dx: number; dy: number; corner: boolean }

const CORNER = 0.088, SIDE = 0.069, JAW = 0.075, D45 = Math.sqrt(0.5);
export const RAILS: Rail[] = [];
export const POCKETS: Pocket[] = [];
for (const sy of [-1, 1]) for (const sx of [-1, 0, 1]) {
  if (sx) POCKETS.push({ x: sx * (LONG + 0.022), y: sy * (WIDE + 0.022), r: 0.062, mx: sx * (LONG - CORNER / 2), my: sy * (WIDE - CORNER / 2), dx: sx * D45, dy: sy * D45, corner: true });
  else POCKETS.push({ x: 0, y: sy * (WIDE + 0.066), r: 0.06, mx: 0, my: sy * WIDE, dx: 0, dy: sy, corner: false });
}
{
  const rail = (x0: number, y0: number, x1: number, y1: number, jaw = false): void => { RAILS.push({ x0: x0, y0: y0, x1: x1, y1: y1, jaw: jaw }); };
  // The jaws turn off the cushion by 38 degrees at a corner and by 76 at the side.
  const cx = 0.788 * JAW, cy = 0.6157 * JAW, sx = 0.2419 * JAW, sy = 0.9703 * JAW;
  for (const b of [-1, 1]) {
    for (const a of [-1, 1]) {
      rail(a * SIDE, b * WIDE, a * (LONG - CORNER), b * WIDE);
      rail(a * (LONG - CORNER), b * WIDE, a * (LONG - CORNER + cx), b * (WIDE + cy), true);
      rail(a * SIDE, b * WIDE, a * (SIDE - sx), b * (WIDE + sy), true);
      rail(a * LONG, b * (WIDE - CORNER), a * (LONG + cy), b * (WIDE - CORNER + cx), true);
    }
    rail(b * LONG, -(WIDE - CORNER), b * LONG, WIDE - CORNER);
  }
}

// ───────── Balls ─────────

export interface Ball {
  id: number; x: number; y: number; vx: number; vy: number; wx: number; wy: number; wz: number;
  /** Still on the table. */
  on: boolean;
  /** Moving or turning. */
  live: boolean;
}

/** What happened, in order. `v` is how hard, in metres a second. */
export type Note =
  | { t: 'hit'; at: number; a: number; b: number; v: number }
  | { t: 'rail'; at: number; a: number; v: number; jaw: boolean }
  | { t: 'pot'; at: number; a: number; pocket: number; v: number };

/** A stroke in whole numbers, so that it can be sent and played again exactly. */
export interface Stroke {
  /** Direction in ten-thousandths of a degree, 0 along x, against the clock seen from above. */
  aim: number;
  /** Strength, 1 to 1000. */
  power: number;
  /** Where the tip meets the ball in hundredths of the most that holds: to the right, and up. */
  side: number; high: number;
}

/** Sine and cosine from sums and products only; the built-in ones may differ in the last digit between machines. */
export function turned(aim: number): [cos: number, sin: number] {
  let a = aim % 3600000;
  if (a < 0) a += 3600000;
  const quarter = Math.floor((a + 450000) / 900000), x = ((a - quarter * 900000) / 10000) * 0.017453292519943295, q = x * x;
  const s = x * (1 - (q / 6) * (1 - (q / 20) * (1 - (q / 42) * (1 - (q / 72) * (1 - q / 110))))), c = 1 - (q / 2) * (1 - (q / 12) * (1 - (q / 30) * (1 - (q / 56) * (1 - (q / 90) * (1 - q / 132)))));
  return [[c, s], [-s, c], [-c, -s], [s, -c]][quarter % 4] as [number, number];
}
/** The direction of a stroke that sends the ball along dx, dy. Need not be the same everywhere: it is rounded and sent. */
export const aimOf = (dx: number, dy: number): number => { const a = Math.round((Math.atan2(dy, dx) * 180 / Math.PI) * 10000); return a < 0 ? a + 3600000 : a; };
/** How fast the cue ball leaves the tip. */
export const speedOf = (power: number): number => { const k = power / 1000; return 0.12 + k * (2.6 + k * 7.3); };
/** The furthest the tip can be off the middle without slipping, in radii of the ball. */
export const GRIP = 0.5;

export class Table {
  balls: Ball[] = [];
  notes: Note[] = [];
  /** Steps since the stroke. */
  steps = 0;
  /** Turn off to save time when nobody reads them. */
  moving = 0;

  static of(places: { id: number; x: number; y: number }[]): Table {
    const t = new Table();
    for (const p of places) t.balls.push({ id: p.id, x: p.x, y: p.y, vx: 0, vy: 0, wx: 0, wy: 0, wz: 0, on: true, live: false });
    return t;
  }
  copy(): Table {
    const t = new Table();
    t.balls = this.balls.map((b) => ({ ...b }));
    return t;
  }
  ball(id: number): Ball { return this.balls.find((b) => b.id === id)!; }

  strike(s: Stroke, id = 0): void {
    const b = this.ball(id), [dx, dy] = turned(s.aim), v = speedOf(s.power), k = (2.5 * GRIP * v) / (R * 100);
    b.vx = dx * v; b.vy = dy * v;
    b.wx = -dy * k * s.high; b.wy = dx * k * s.high; b.wz = k * s.side;
    b.live = true;
    this.notes = []; this.steps = 0; this.moving = 1;
  }

  /** Play on until everything lies still. Returns the seconds it took. */
  finish(most = 40): number {
    for (let i = most / STEP; i > 0 && this.moving; i--) this.step();
    this.settle();
    return this.steps * STEP;
  }

  /** Round to a thousandth of a millimetre, so that the next stroke starts from the same numbers everywhere. */
  settle(): void {
    for (const b of this.balls) { b.x = Math.round(b.x * 1e6) / 1e6; b.y = Math.round(b.y * 1e6) / 1e6; b.vx = b.vy = b.wx = b.wy = b.wz = 0; b.live = false; }
    this.moving = 0;
  }
  /** One number for the whole table: two machines that agree on it have the same picture. */
  sum(): number {
    let h = 17;
    for (const b of [...this.balls].sort((p, q) => p.id - q.id)) for (const n of [b.id, b.on ? 1 : 0, b.on ? Math.round(b.x * 1e6) : 0, b.on ? Math.round(b.y * 1e6) : 0]) h = (h * 31 + n + 2147483647) % 2147483647;
    return h;
  }

  step(): void {
    const all = this.balls;
    this.steps++;
    this.moving = 0;
    for (const b of all) if (b.live && b.on) { this.roll(b); if (b.live) this.moving++; }
    if (!this.moving) return;
    for (let i = 0; i < all.length; i++) {
      const a = all[i];
      if (!a.on) continue;
      for (let j = i + 1; j < all.length; j++) {
        const b = all[j];
        if (!b.on || (!a.live && !b.live)) continue;
        const dx = b.x - a.x, dy = b.y - a.y;
        if (dx > 2 * R || dx < -2 * R || dy > 2 * R || dy < -2 * R) continue;
        const d2 = dx * dx + dy * dy;
        if (d2 < 4 * R * R) this.meet(a, b, dx, dy, d2);
      }
    }
    for (const b of all) if (b.live && b.on) this.edge(b);
  }

  private roll(b: Ball): void {
    const ux = b.vx - R * b.wy, uy = b.vy + R * b.wx, u = Math.sqrt(ux * ux + uy * uy);
    let left = STEP;
    if (u > 1e-9) {
      // Sliding: the cloth pulls against the way the lowest point moves, until the ball rolls.
      const t = Math.min(left, u / (3.5 * SLIDE_A)), ax = (-ux / u) * SLIDE_A, ay = (-uy / u) * SLIDE_A, w = (2.5 / R) * t;
      b.x += b.vx * t + 0.5 * ax * t * t; b.y += b.vy * t + 0.5 * ay * t * t;
      b.vx += ax * t; b.vy += ay * t;
      b.wx += ay * w; b.wy -= ax * w;
      left -= t;
    }
    if (left > 0) {
      const v = Math.sqrt(b.vx * b.vx + b.vy * b.vy), slow = ROLL_A * left;
      if (v <= slow) b.vx = b.vy = 0;
      else { const k = 1 - slow / v; b.x += b.vx * left * (1 + k) * 0.5; b.y += b.vy * left * (1 + k) * 0.5; b.vx *= k; b.vy *= k; }
      b.wx = -b.vy / R; b.wy = b.vx / R;
    }
    const s = SPIN * STEP;
    b.wz = b.wz > s ? b.wz - s : b.wz < -s ? b.wz + s : 0;
    if (b.vx === 0 && b.vy === 0 && b.wx === 0 && b.wy === 0 && b.wz === 0) b.live = false;
  }

  private meet(a: Ball, b: Ball, dx: number, dy: number, d2: number): void {
    const rx = b.vx - a.vx, ry = b.vy - a.vy, dot = dx * rx + dy * ry;
    let back = 0;
    if (dot < 0) {
      // Back to the moment they touched.
      const v2 = rx * rx + ry * ry, q = dot * dot - v2 * (d2 - 4 * R * R);
      back = Math.min(STEP, (dot + Math.sqrt(q)) / v2);
      if (back < 0) back = 0;
    }
    a.x -= a.vx * back; a.y -= a.vy * back; b.x -= b.vx * back; b.y -= b.vy * back;
    let nx = b.x - a.x, ny = b.y - a.y;
    const d = Math.sqrt(nx * nx + ny * ny) || 1;
    nx /= d; ny /= d;
    if (d < 2 * R) { const e = (2 * R - d) / 2; a.x -= nx * e; a.y -= ny * e; b.x += nx * e; b.y += ny * e; }
    const vn = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny;
    if (vn > 0) {
      const jn = 0.5 * (1 + (vn > 0.02 ? 0.96 : 0.5)) * vn;
      // How the two skins rub: along the table and up or down. It throws the hit ball a little and hands on spin.
      const tx = -ny, ty = nx, wz = a.wz + b.wz, along = (a.vx - b.vx) * tx + (a.vy - b.vy) * ty + R * wz;
      const up = R * ((a.wx + b.wx) * ny - (a.wy + b.wy) * nx), slip = Math.sqrt(along * along + up * up);
      a.vx -= jn * nx; a.vy -= jn * ny; b.vx += jn * nx; b.vy += jn * ny;
      if (slip > 1e-9) {
        const mu = 0.01 + 0.1 / (1 + slip * (1.4 + 0.9 * slip)), jt = Math.min(mu * jn, slip / 7), ja = (jt * along) / slip, ju = (jt * up) / slip, w = 2.5 / R;
        a.vx -= ja * tx; a.vy -= ja * ty; b.vx += ja * tx; b.vy += ja * ty;
        a.wz -= ja * w; b.wz -= ja * w;
        a.wx -= ju * ny * w; a.wy += ju * nx * w; b.wx -= ju * ny * w; b.wy += ju * nx * w;
      }
      a.live = b.live = true;
      this.notes.push({ t: 'hit', at: this.steps, a: a.id, b: b.id, v: vn });
    }
    a.x += a.vx * back; a.y += a.vy * back; b.x += b.vx * back; b.y += b.vy * back;
  }

  private edge(b: Ball): void {
    if (b.x < LONG - R && b.x > R - LONG && b.y < WIDE - R && b.y > R - WIDE) return;
    for (let i = 0; i < POCKETS.length; i++) {
      const p = POCKETS[i], dx = b.x - p.x, dy = b.y - p.y;
      if (dx * dx + dy * dy < p.r * p.r) {
        this.notes.push({ t: 'pot', at: this.steps, a: b.id, pocket: i, v: Math.sqrt(b.vx * b.vx + b.vy * b.vy) });
        b.on = false; b.live = false;
        return;
      }
    }
    for (const r of RAILS) {
      const ex = r.x1 - r.x0, ey = r.y1 - r.y0;
      let k = ((b.x - r.x0) * ex + (b.y - r.y0) * ey) / (ex * ex + ey * ey);
      k = k < 0 ? 0 : k > 1 ? 1 : k;
      let nx = r.x0 + k * ex - b.x, ny = r.y0 + k * ey - b.y;
      const d2 = nx * nx + ny * ny;
      if (d2 >= R * R || d2 < 1e-12) continue;
      const d = Math.sqrt(d2);
      nx /= d; ny /= d;
      const vn = b.vx * nx + b.vy * ny, back = vn > 1e-6 ? Math.min(STEP, (R - d) / vn) : 0;
      if (back) { b.x -= b.vx * back; b.y -= b.vy * back; } else { b.x -= nx * (R - d); b.y -= ny * (R - d); }
      if (vn > 0) this.bounce(b, nx, ny, vn, r.jaw);
      b.x += b.vx * back; b.y += b.vy * back;
    }
  }

  /** Off a cushion. Its nose touches the ball a little above the middle and rubs, so spin turns the way it comes off. */
  private bounce(b: Ball, nx: number, ny: number, vn: number, jaw: boolean): void {
    const S = 0.27, C = 0.9628603, tx = -ny, ty = nx;
    const e = Math.max(0.6, (jaw ? 0.76 : 0.98) - 0.024 * vn), jn = (1 + e) * vn * C;
    // Turning seen from the cushion: wn round the way to it, wt round the way along it.
    const vt = b.vx * tx + b.vy * ty, wn = b.wx * nx + b.wy * ny, wt = b.wx * tx + b.wy * ty;
    // The speed of the touched point along the cushion, and up and down its face.
    const along = vt + R * (b.wz * C - wn * S), up = -vn * S - R * wt, slip = Math.sqrt(along * along + up * up);
    let dvn = -jn * C, dvt = 0;
    if (slip > 1e-9) {
      const jt = Math.min(0.2 * jn, slip / 3.5), ja = (-jt * along) / slip, ju = (-jt * up) / slip, w = 2.5 / R;
      dvt = ja; dvn -= ju * S;
      const dn = -ja * S * w, dt = -ju * w;
      b.wz += ja * C * w;
      b.wx += dn * nx + dt * tx; b.wy += dn * ny + dt * ty;
    }
    b.vx += dvn * nx + dvt * tx; b.vy += dvn * ny + dvt * ty;
    b.live = true;
    this.notes.push({ t: 'rail', at: this.steps, a: b.id, v: vn, jaw: jaw });
  }
}
