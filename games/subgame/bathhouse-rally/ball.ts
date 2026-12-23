// The way of the ball: flight with spin, bounce, net, and how a stroke becomes a flight.
//
// A flight is worked out as a whole when the bat meets the ball. Over the network only the ball at that moment is sent,
// and both machines find the same way for it: fixed steps, and nothing but + - * / and Math.sqrt, which every browser
// rounds alike. The table is a real one (metres); the ball is a little larger and falls slower than a real one, so that
// it can be read and there is time to answer.
// x is right, y up from the floor, z along the table: side 0 plays from z < 0, side 1 from z > 0, the net stands at 0.

export const LONG = 1.37, WIDE = 0.7625, TABLE = 0.76, NET = 0.1525, R = 0.03, STEP = 1 / 240;
const G = 5.2, REST = 0.86, CURVE = 0.34, KICK = 0.85;

/** The ball at the moment it leaves the bat. `top` 1 is full topspin, -1 full backspin; `side` 1 curves to the right of its way. */
export interface Ball { x: number; y: number; z: number; vx: number; vy: number; vz: number; top: number; side: number }

export interface Spot { t: number; x: number; y: number; z: number }
export interface Mark extends Spot { kind: 'table' | 'edge' | 'net' | 'cord' | 'floor' }
/** A whole flight. */
export interface Path {
  /** Three numbers (x, y, z) for every step. */
  at: number[];
  marks: Mark[];
  /** The bounce on the side of the one who has to answer; null when the ball is not good. */
  land: Mark | null;
  /** The best moment for the answer and the last one, in seconds. */
  best: number;
  last: number;
  /** Seconds after which nothing more happens. */
  end: number;
  top: number;
  side: number;
}

/** Follows the ball from the bat to the floor. `from`: the side that struck it. */
export function fly(ball: Ball, from: number, serve: boolean): Path {
  let { x, y, z, vx, vy, vz, top, side } = ball;
  const at: number[] = [x, y, z], marks: Mark[] = [], dir = from ? -1 : 1;
  let land: Mark | null = null, bad = false, bounces = 0, floors = 0, best = 0, last = 0, t = 0;
  for (let n = 1; n < 900; n++) {
    t = n * STEP;
    const h = Math.sqrt(vx * vx + vz * vz), fx = h > 1e-6 ? vx / h : 0, fz = h > 1e-6 ? vz / h : 0, pull = CURVE * h * STEP;
    vy -= G * STEP + pull * top * 1.25;
    vx += pull * side * fz * 1.2; vz -= pull * side * fx * 1.2;
    const before = z;
    x += vx * STEP; y += vy * STEP; z += vz * STEP;
    // Through the plane of the net?
    if (before * z <= 0 && before !== z && x < WIDE + 0.15 && x > -WIDE - 0.15) {
      if (y < TABLE + NET - R * 0.4) {
        if (y > TABLE - 0.02) { z = before; vz *= -0.12; vx *= 0.3; vy *= 0.3; top = side = 0; bad = true; marks.push({ kind: 'net', t, x, y, z }); }
      } else if (y < TABLE + NET + R) { vz *= 0.72; vy = 0.75; top *= 0.4; side *= 0.4; marks.push({ kind: 'cord', t, x, y, z }); }
    }
    const over = x < WIDE + R * 0.6 && x > -WIDE - R * 0.6 && z < LONG + R * 0.6 && z > -LONG - R * 0.6;
    if (over && vy < 0 && y < TABLE + R && y > TABLE - 0.06) {
      const edge = x > WIDE - 0.012 || x < -WIDE + 0.012 || z > LONG - 0.012 || z < -LONG + 0.012, there = z * dir > 0;
      y = TABLE + R; vy *= -REST;
      const kick = KICK * top, now = h + (kick < -h * 0.55 ? -h * 0.55 : kick);
      vx = fx * now + fz * side * 0.55; vz = fz * now - fx * side * 0.55;
      top *= 0.55; side *= 0.55;
      if (edge) { vx += (x > 0 ? 0.5 : -0.5); vy *= 0.7; }
      const mark: Mark = { kind: edge ? 'edge' : 'table', t, x, y, z };
      marks.push(mark);
      bounces++;
      if (!bad && !land) { if (there) { if (!serve || bounces === 2) land = mark; else bad = true; } else if (!serve || bounces > 1) bad = true; }
      else if (land && !last) last = t;
      if (vy < 0.25) vy = 0.25;
    } else if (y < R) {
      y = R; vy *= -0.62; vx *= 0.72; vz *= 0.72;
      if (floors++ < 5) marks.push({ kind: 'floor', t, x, y, z });
      if (land && !last) last = t;
      if (!land) bad = true;
    }
    // The top of the bounce, or earlier when the ball is fast: nobody runs to the back wall.
    if (land && !best && (vy <= 0 || z * dir > 2.45 || t - land.t > 0.36)) best = t;
    // Too low or too far behind the table to be reached.
    if (land && best && !last && (y < 0.52 || z * dir > 3.7)) last = t;
    at.push(x, y, z);
    if (floors >= 4 || z * dir > 6 || z * dir < -6) break;
  }
  if (land && !last) last = t;
  return { at, marks, land, best: land ? best : 0, last, end: t, top, side };
}
export function spot(path: Path, t: number): Spot {
  const n = path.at.length / 3 - 1, k = Math.max(0, Math.min(n, t / STEP)), i = Math.min(n - 1, Math.floor(k)), f = k - i, a = path.at, j = i * 3;
  return { t, x: a[j] + (a[j + 3] - a[j]) * f, y: a[j + 1] + (a[j + 4] - a[j + 1]) * f, z: a[j + 2] + (a[j + 5] - a[j + 2]) * f };
}

/** What a player wants the ball to do, seen from his own side. */
export interface Stroke {
  /** Where to, across the table: -1 left edge, 1 right edge. */
  aim: number;
  /** 0 just behind the net, 1 at the far edge. */
  deep: number;
  /** 0 a slow high ball, 1 all the force there is. */
  pace: number;
  top: number;
  side: number;
}

/** Where the ball comes down first on the table plane, and how high it crosses the net. */
function first(b: Ball, serve: boolean): { x: number; z: number; t: number; net: number; own: number } {
  let { x, y, z, vx, vy, vz, top, side } = b, net = 9, own = 0, left = serve ? 1 : 0, t = 0;
  for (let n = 1; n < 700; n++) {
    t = n * STEP;
    const h = Math.sqrt(vx * vx + vz * vz), fx = h > 1e-6 ? vx / h : 0, fz = h > 1e-6 ? vz / h : 0, pull = CURVE * h * STEP, before = z;
    vy -= G * STEP + pull * top * 1.25;
    vx += pull * side * fz * 1.2; vz -= pull * side * fx * 1.2;
    x += vx * STEP; y += vy * STEP; z += vz * STEP;
    if (before < 0 && z >= 0) net = y;
    if (vy < 0 && y < TABLE + R) {
      if (!left) return { x, z, t, net, own };
      left--; own = z;
      y = TABLE + R; vy *= -REST;
      const kick = KICK * top, now = h + (kick < -h * 0.55 ? -h * 0.55 : kick);
      vx = fx * now + fz * side * 0.55; vz = fz * now - fx * side * 0.55;
      top *= 0.55; side *= 0.55;
    }
  }
  return { x, z, t, net, own };
}

const turned = (b: Ball): Ball => ({ ...b, x: -b.x, z: -b.z, vx: -b.vx, vz: -b.vz });

/** Finds the flight for a stroke from the point where the bat meets the ball. `off` is how far the hand is out: across, along, upwards. */
export function shoot(from: { x: number; y: number; z: number }, side: number, s: Stroke, off: [number, number, number] = [0, 0, 0], serve = false, tries = 0): Ball {
  const k = side ? -1 : 1, tx = s.aim * (WIDE - 0.09), tz = 0.3 + s.deep * 0.84;
  const b: Ball = { x: from.x * k, y: from.y, z: from.z * k, vx: 0, vy: 0, vz: 0, top: s.top, side: s.side };
  if (serve) {
    // Three wishes: the first bounce on the own half, then the place on the other one.
    const own = -0.62 - s.pace * 0.3;
    b.vz = 2.6 + s.pace * 1.3; b.vy = -0.6; b.vx = (tx - b.x) / 1.1;
    for (let i = 0; i < 9; i++) {
      const f = first(b, true), e = [own - f.own, tz - f.z, tx - f.x], d = 0.01;
      const y = first({ ...b, vy: b.vy + d }, true), z = first({ ...b, vz: b.vz + d }, true);
      // Up and forward together make the two bounces; sideways hardly touches them.
      const a11 = (y.own - f.own) / d, a12 = (z.own - f.own) / d, a21 = (y.z - f.z) / d, a22 = (z.z - f.z) / d, det = a11 * a22 - a12 * a21 || 1;
      const dy = (e[0] * a22 - a12 * e[1]) / det, dz = (a11 * e[1] - a21 * e[0]) / det;
      b.vy += dy > 0.6 ? 0.6 : dy < -0.6 ? -0.6 : dy; b.vz += dz > 0.6 ? 0.6 : dz < -0.6 ? -0.6 : dz;
      b.vx += e[2] / f.t;
    }
    // A short ball with much spin does not always fit over the net: then a little longer, with a little less.
    if (tries < 6 && !fly(b, 0, true).land) return shoot(from, side, { ...s, deep: s.deep * 0.7 + 0.24, side: s.side * 0.6, top: s.top * 0.6, aim: s.aim * 0.85 }, off, true, tries + 1);
  } else {
    // The faster it should be, the shorter the time; when the ball would not clear the net, it has to go higher and slower.
    let time = 1.02 - s.pace * 0.62;
    if (s.top < 0) time = time < 0.8 ? 0.8 : time;
    for (let k = 0; k < 14; k++, time *= 1.07) {
      const fall = G + CURVE * 1.25 * s.top * ((tz - b.z) / time);
      b.vx = (tx - b.x) / time; b.vz = (tz - b.z) / time; b.vy = (TABLE + R - b.y) / time + 0.5 * fall * time;
      let net = 0;
      for (let i = 0; i < 6; i++) {
        const f = first(b, false);
        b.vx += (tx - f.x) / time; b.vz += (tz - f.z) / time; b.vy += (time - f.t) * fall * 0.5;
        net = f.net;
      }
      if (net > TABLE + NET + R + 0.025) break;
    }
  }
  b.vx += off[0]; b.vz += off[1]; b.vy += off[2];
  return side ? turned(b) : b;
}
