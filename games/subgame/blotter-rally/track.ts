// A track as the rules and the picture see it: a closed line, one mark every STEP metres. No pictures, no sound.
//
// A place on a track is s (metres along the middle line) and d (metres to the right of it).

/** Distance between two marks in metres. */
export const STEP = 2;

export interface Mark {
  x: number; y: number; z: number;
  /** Where the road heads, radians, 0 along z and growing to the right. */
  turn: number;
  /** Bend in 1/metre, positive to the right. */
  bend: number;
  /** Rise per metre. */
  rise: number;
  /** Lean of the surface in radians, positive when its right side is lower. */
  bank: number;
  /** Half the width of the road, and how far beside it the bumper stands. */
  half: number; soft: number;
}

/** What the wheels roll on: paper and mats hold well, wood slides a little, ink a lot, glue slows, a stroke of the marker pushes, a ruler laid over the felt carries as well as the road. */
export type Ground = 'road' | 'wood' | 'ink' | 'glue' | 'dash' | 'plank';
/** A spot of another surface: from and to along the road, left and right of the middle (over the whole road without them). */
export interface Patch { from: number; to: number; ground: Ground; left?: number; right?: number }
/** A ramp: it climbs `high` metres over `run` metres and then ends. */
export interface Ramp { at: number; run: number; high: number }

export interface Plan {
  id: string;
  /** Points of the middle line: x, z, height, and half the width if it changes there. The line goes round through all of them. */
  points: [number, number, number, number?][];
  half: number;
  ground: Ground;
  laps: number;
  /** Metres of soft desk beside the road where it lies on the desk; up on a bridge the bumper stands close. */
  soft: number;
  /** Where rows of parcels stand, metres along the road. */
  parcels: number[];
  ramps?: Ramp[];
  patches?: Patch[];
  /** Star stickers that stand on the road, metres along and right of the middle; survey() puts them there. */
  stars?: { s: number; d: number }[];
  /** How much the road leans into its bends, 0 to 1. */
  banked?: number;
}

export interface Track {
  plan: Plan;
  marks: Mark[];
  length: number;
  /** The line a good driver takes, metres right of the middle, one number for every mark; and how fast it can be ridden. */
  line: number[];
  pace: number[];
}

const TAU = Math.PI * 2;
export const wrap = (v: number, n: number): number => ((v % n) + n) % n;
/** The short way from angle b to angle a. */
export const apart = (a: number, b: number): number => { const v = wrap(a - b + Math.PI, TAU) - Math.PI; return v; };
/** The short way along the track from s to t, forwards positive. */
export const gap = (length: number, s: number, t: number): number => { const v = wrap(t - s + length / 2, length) - length / 2; return v; };

function smooth(list: number[], reach: number, times: number): number[] {
  const n = list.length;
  let a = list;
  for (let k = 0; k < times; k++) {
    const b = new Array<number>(n);
    let sum = 0;
    for (let i = -reach; i <= reach; i++) sum += a[wrap(i, n)];
    for (let i = 0; i < n; i++) { b[i] = sum / (reach * 2 + 1); sum += a[wrap(i + reach + 1, n)] - a[wrap(i - reach, n)]; }
    a = b;
  }
  return a;
}

/** Works the marks out of the points of a plan. */
export function survey(plan: Plan): Track {
  const p = plan.points, n = p.length, raw: { x: number; z: number; y: number; half: number }[] = [];
  // A round line through the points (centripetal Catmull-Rom), finely cut.
  for (let i = 0; i < n; i++) {
    const q = [p[wrap(i - 1, n)], p[i], p[wrap(i + 1, n)], p[wrap(i + 2, n)]];
    const t = [0]; for (let k = 1; k < 4; k++) t[k] = t[k - 1] + Math.sqrt(Math.hypot(q[k][0] - q[k - 1][0], q[k][1] - q[k - 1][1]));
    const at = (u: number, c: (v: Plan['points'][number]) => number): number => {
      const l = (a: number, b: number, ta: number, tb: number): number => (a * (tb - u) + b * (u - ta)) / (tb - ta), v = q.map(c);
      const a1 = l(v[0], v[1], t[0], t[1]), a2 = l(v[1], v[2], t[1], t[2]), a3 = l(v[2], v[3], t[2], t[3]);
      return l(l(a1, a2, t[0], t[2]), l(a2, a3, t[1], t[3]), t[1], t[2]);
    };
    for (let k = 0; k < 60; k++) { const u = t[1] + ((t[2] - t[1]) * k) / 60; raw.push({ x: at(u, (v) => v[0]), z: at(u, (v) => v[1]), y: at(u, (v) => v[2]), half: at(u, (v) => v[3] ?? plan.half) }); }
  }
  const run = [0];
  for (let i = 1; i <= raw.length; i++) { const a = raw[i - 1], b = raw[i % raw.length]; run.push(run[i - 1] + Math.hypot(b.x - a.x, b.z - a.z)); }
  const count = Math.round(run[raw.length] / STEP);
  let xs: number[] = [], zs: number[] = [], ys: number[] = [], halves: number[] = [];
  for (let i = 0, k = 0; i < count; i++) {
    const s = (run[raw.length] * i) / count;
    while (run[k + 1] < s) k++;
    const f = (s - run[k]) / (run[k + 1] - run[k]), a = raw[k], b = raw[(k + 1) % raw.length], m = (u: number, v: number): number => u + (v - u) * f;
    xs.push(m(a.x, b.x)); zs.push(m(a.z, b.z)); ys.push(m(a.y, b.y)); halves.push(m(a.half, b.half));
  }
  xs = smooth(xs, 3, 2); zs = smooth(zs, 3, 2); ys = smooth(ys, 9, 3); halves = smooth(halves, 8, 2);
  const length = count * STEP, marks: Mark[] = [];
  const turns = xs.map((_, i) => Math.atan2(xs[wrap(i + 1, count)] - xs[wrap(i - 1, count)], zs[wrap(i + 1, count)] - zs[wrap(i - 1, count)]));
  const bends = smooth(turns.map((_, i) => apart(turns[wrap(i + 1, count)], turns[wrap(i - 1, count)]) / (2 * STEP)), 3, 2);
  const banks = smooth(bends.map((b) => Math.max(-0.2, Math.min(0.2, b * 9)) * (plan.banked ?? 0.5)), 8, 2);
  const lifts = ys.map(() => 0);
  for (const r of plan.ramps ?? []) for (let i = 0; i < count; i++) { const u = wrap(i * STEP - r.at, length); if (u <= r.run) { const t = u / r.run; lifts[i] = r.high * t * t * (1.7 - 0.7 * t); } }
  for (let i = 0; i < count; i++) marks.push({ soft: plan.soft, x: xs[i], y: ys[i] + lifts[i], z: zs[i], turn: turns[i], bend: bends[i], bank: banks[i], half: halves[i], rise: 0 });
  marks.forEach((m, i) => { const a = marks[wrap(i - 1, count)], b = marks[wrap(i + 1, count)]; m.rise = (b.y - a.y) / (2 * STEP); });
  // Behind the lip of a ramp the ground falls away; the slope of the last metres before it is what throws a rider up.
  for (const r of plan.ramps ?? []) { const i = Math.floor(wrap(r.at + r.run, length) / STEP); marks[i].rise = marks[wrap(i - 1, count)].rise; }
  const softs = smooth(marks.map((m) => (m.y > 0.9 ? 0.7 : plan.soft)), 4, 2); marks.forEach((m, i) => { m.soft = softs[i]; });
  const track: Track = { plan, marks, length, line: [], pace: [] };
  track.line = best(track);
  track.pace = paces(track);
  dress(track);
  return track;
}

/** Short cuts and stars: rulers over the felt inside the sharpest bends, and rows of three stars between the parcels. */
function dress(t: Track): void {
  const { plan, marks: m, length } = t, n = m.length, bends: { from: number; to: number; sharp: number; side: number }[] = [];
  for (let i = 0; i < n; i++) {
    const on = (k: number): boolean => Math.abs(m[wrap(k, n)].bend) > 1 / 36 && Math.sign(m[wrap(k, n)].bend) === Math.sign(m[i].bend);
    if (!on(i) || on(i - 1)) continue;
    let k = i, sharp = 0; while (on(k) && k - i < 40) { sharp += Math.abs(m[wrap(k, n)].bend); k++; }
    const from = i * STEP - 3, to = k * STEP + 1;
    if (from > 4 && to < length - 4 && m.slice(Math.max(0, i - 3), k + 3).every((q) => q.y < 0.3 && q.soft > 2.3)) bends.push({ from, to, sharp, side: Math.sign(m[i].bend) });
  }
  const cuts = bends.sort((a, b) => b.sharp - a.sharp).slice(0, 3).map((b): Patch => { const h = m[Math.floor(b.from / STEP)].half, c = h + plan.soft / 2 - 0.25, w = Math.min(1.5, plan.soft / 2 - 0.3); return { from: b.from, to: b.to, ground: 'plank', left: b.side * c - w, right: b.side * c + w }; });
  plan.patches = [...(plan.patches ?? []), ...cuts];
  plan.stars = [];
  plan.parcels.forEach((at, i) => {
    const next = plan.parcels[(i + 1) % plan.parcels.length] + (i + 1 === plan.parcels.length ? length : 0);
    for (const part of [0.36, 0.72]) for (let k = 0; k < 3; k++) {
      const s = wrap(at + (next - at) * part + k * 5, length), wide = m[Math.floor(s / STEP) % n].half - 2, d = Math.max(-wide, Math.min(wide, numberAt(t.line, s) * (part < 0.5 ? 1 : -0.7) + (k - 1) * 0.8));
      if (!['ink', 'glue', 'dash'].includes(groundAt(t, s, d))) plan.stars!.push({ s, d });
    }
  });
}

/** The line with the widest bends that stays on the road. */
function best(t: Track): number[] {
  const n = t.marks.length, room = t.marks.map((m) => m.half - 1.3);
  let d = t.marks.map(() => 0);
  const px = (i: number): number => t.marks[i].x + Math.cos(t.marks[i].turn) * d[i], pz = (i: number): number => t.marks[i].z - Math.sin(t.marks[i].turn) * d[i];
  for (const far of [16, 8, 4, 2]) for (let k = 0; k < 260; k++) {
    for (let i = 0; i < n; i++) {
      const a = wrap(i - far, n), b = wrap(i + far, n), m = t.marks[i];
      const mx = (px(a) + px(b)) / 2, mz = (pz(a) + pz(b)) / 2;
      const want = (mx - m.x) * Math.cos(m.turn) - (mz - m.z) * Math.sin(m.turn);
      d[i] = Math.max(-room[i], Math.min(room[i], d[i] + (want - d[i]) * 0.6));
    }
  }
  d = smooth(d, 4, 2);
  return d;
}

/** How well the wheels hold, and how fast it goes there, compared with paper. */
export const GRIP: Record<Ground, number> = { road: 1, wood: 0.8, ink: 0.3, glue: 1.1, dash: 1, plank: 1 };
export const FAST: Record<Ground, number> = { road: 1, wood: 1, ink: 0.9, glue: 0.55, dash: 1.1, plank: 1 };
/** How quickly a kart turns, radians a second, at speed v. */
export const turning = (v: number): number => 1.72 - 0.42 * Math.min(1, Math.max(0, (v - 8) / 20));

/** Bend of the good line, 1/metre. */
export function lineBend(t: Track, i: number): number {
  const n = t.marks.length, at = (k: number): [number, number] => { const m = t.marks[wrap(k, n)], d = t.line[wrap(k, n)]; return [m.x + Math.cos(m.turn) * d, m.z - Math.sin(m.turn) * d]; };
  const [ax, az] = at(i - 3), [bx, bz] = at(i), [cx, cz] = at(i + 3), u = Math.atan2(bx - ax, bz - az), v = Math.atan2(cx - bx, cz - bz);
  return apart(v, u) / ((Math.hypot(bx - ax, bz - az) + Math.hypot(cx - bx, cz - bz)) / 2);
}

function paces(t: Track): number[] {
  const n = t.marks.length, v = t.marks.map((_, i) => Math.min(60, (turning(24) * 0.95 * GRIP[t.plan.ground] ** 0.3) / Math.max(Math.abs(lineBend(t, i)), 0.002)));
  // Braking has to start in time.
  for (let k = 0; k < 2; k++) for (let i = n - 1; i >= 0; i--) { const next = v[wrap(i + 1, n)]; v[i] = Math.min(v[i], Math.sqrt(next * next + 2 * 13 * STEP)); }
  return v;
}

/** The mark at s, blended between its neighbours. */
export function markAt(t: Track, s: number): Mark {
  const u = wrap(s, t.length) / STEP, i = Math.floor(u), f = u - i, n = t.marks.length, a = t.marks[i % n], b = t.marks[(i + 1) % n], m = (p: number, q: number): number => p + (q - p) * f;
  return { x: m(a.x, b.x), y: m(a.y, b.y), z: m(a.z, b.z), turn: a.turn + apart(b.turn, a.turn) * f, bend: m(a.bend, b.bend), rise: m(a.rise, b.rise), bank: m(a.bank, b.bank), half: m(a.half, b.half), soft: m(a.soft, b.soft) };
}
export const numberAt = (list: number[], s: number): number => { const n = list.length, u = wrap(s / STEP, n), i = Math.floor(u), f = u - i; return list[i % n] * (1 - f) + list[(i + 1) % n] * f; };

export function groundAt(t: Track, s: number, d: number): Ground {
  const u = wrap(s, t.length);
  for (const p of t.plan.patches ?? []) if (u >= p.from && u < p.to && d >= (p.left ?? -99) && d <= (p.right ?? 99)) {
    if (p.left === undefined || p.ground === 'dash' || p.ground === 'plank') return p.ground;
    // A spilt puddle is round.
    const x = (u - (p.from + p.to) / 2) / ((p.to - p.from) / 2), y = (d - (p.left + p.right!) / 2) / ((p.right! - p.left) / 2);
    if (x * x + y * y < 1) return p.ground;
  }
  return t.plan.ground;
}

/** Where a kart is in the world: d metres right of the middle, `up` metres over the surface. */
export function place(m: Mark, d: number, up = 0): { x: number; y: number; z: number } {
  return { x: m.x + Math.cos(m.turn) * d, y: m.y - Math.sin(m.bank) * d + up, z: m.z - Math.sin(m.turn) * d };
}
