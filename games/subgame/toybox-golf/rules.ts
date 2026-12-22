// Toybox Golf, the rules without any drawing: how the ball rolls and what it carries.
//
// Everything runs in fixed steps of 1/120 second and every shot is one of a fixed set of angles
// and strengths, so a shot ends in exactly the same place here, in the proof and in the game.

export const STEP = 1 / 120;
export const BALL = 15;
export const CUP = 24;
/** The inside of the box: left, right, bottom, top. */
export const BOX = { l: -320, r: 320, b: -430, t: 490 };
/** Shots: TURNS angles to a full circle, POWERS strengths. */
export const TURNS = 720;
export const POWERS = 40;
const FASTEST = 640;

/** What the ball carries. */
export type Coat = 'dry' | 'wet' | 'honey' | 'magnet';
/** Braking for each coat. */
const DRAG: Record<Coat, number> = { dry: 330, wet: 105, honey: 640, magnet: 330 };

/** A box: centre x, y, width, height, angle in degrees. Belts push along their width. */
export type Box = [x: number, y: number, w: number, h: number, angle?: number];
export interface Hole {
  ball: [number, number];
  cup: [number, number];
  par: number;
  /** The toy this hole is about; without it the hole takes more strokes. */
  idea?: 'water' | 'honey' | 'tape' | 'towel' | 'belts' | 'pipes' | 'buttons';
  walls?: Box[];
  /** Zones that coat the ball: water, honey, magnetic tape, and a towel that wipes it clean. */
  water?: Box[];
  honey?: Box[];
  tape?: Box[];
  towel?: Box[];
  /** Holes in the floor: back to where the shot began. */
  pits?: Box[];
  /** Belts push the ball the way they point; honey holds on. */
  belts?: Box[];
  /** Round magnets pull a magnetic ball. */
  magnets?: [x: number, y: number][];
  /** Drums throw the ball back. */
  drums?: [x: number, y: number, r: number][];
  /** In at the first place, out at the second, rolling towards the angle. */
  pipes?: [x: number, y: number, outX: number, outY: number, angle: number][];
  /** Doors open for good when the ball rolls over their button. */
  doors?: Box[];
  buttons?: [x: number, y: number, door: number][];
  /** Trains go to and fro, but only while the ball rolls: box, way to go, seconds for there and back. */
  trains?: { box: Box; dx: number; dy: number; time: number }[];
}

export interface State {
  x: number;
  y: number;
  coat: Coat;
  /** Seconds the ball has rolled on this hole; trains go by it. */
  clock: number;
  /** One bit for every open door. */
  open: number;
}
export interface Roll extends State {
  vx: number;
  vy: number;
  left: number;
  end: '' | 'rest' | 'cup' | 'pit';
  /** What happened in the last step, for sounds. */
  news: string;
  hits: number;
  /** Set while the ball leaves the mouth of a pipe, so that it is not swallowed again. */
  free: number;
}

export const startOf = (h: Hole): State => ({ x: h.ball[0], y: h.ball[1], coat: 'dry', clock: 0, open: 0 });

/** Begin a shot; `turn` counts from the right, against the clock. */
export function shoot(s: State, turn: number, power: number): Roll {
  const a = (turn / TURNS) * Math.PI * 2, v = (FASTEST * power) / POWERS;
  return { ...s, vx: Math.cos(a) * v, vy: Math.sin(a) * v, left: 14, end: '', news: '', hits: 0, free: 0 };
}

const inside = (b: Box, x: number, y: number): boolean => {
  const a = ((b[4] ?? 0) * Math.PI) / 180, dx = x - b[0], dy = y - b[1];
  return Math.abs(dx * Math.cos(a) + dy * Math.sin(a)) < b[2] / 2 && Math.abs(dy * Math.cos(a) - dx * Math.sin(a)) < b[3] / 2;
};

export function trainAt(t: { box: Box; dx: number; dy: number; time: number }, clock: number): Box {
  const k = (clock / t.time) % 1, go = k < 0.5 ? k * 2 : 2 - k * 2;
  return [t.box[0] + t.dx * go, t.box[1] + t.dy * go, t.box[2], t.box[3], t.box[4]];
}

/** Turn the ball back at a surface it has entered; nx, ny point away from the surface. */
function bounce(r: Roll, nx: number, ny: number, deep: number, back: number): void {
  r.x += nx * deep;
  r.y += ny * deep;
  const into = r.vx * nx + r.vy * ny;
  if (into >= 0) return;
  if (r.coat === 'honey') { r.vx = r.vy = 0; r.news = 'stick'; r.hits++; return; }
  r.vx -= (1 + back) * into * nx;
  r.vy -= (1 + back) * into * ny;
  if (into < -40) { r.news = 'wall'; r.hits++; }
}

function hitBox(r: Roll, b: Box): void {
  const a = ((b[4] ?? 0) * Math.PI) / 180, cos = Math.cos(a), sin = Math.sin(a);
  const dx = r.x - b[0], dy = r.y - b[1];
  if (dx * dx + dy * dy > (b[2] + b[3] + BALL * 2) ** 2 / 3) return;
  const px = dx * cos + dy * sin, py = dy * cos - dx * sin;
  const hw = b[2] / 2, hh = b[3] / 2;
  const cx = Math.max(-hw, Math.min(hw, px)), cy = Math.max(-hh, Math.min(hh, py));
  let nx = px - cx, ny = py - cy, d = Math.hypot(nx, ny);
  let deep = BALL - d;
  if (d >= BALL) return;
  if (d < 1e-6) {
    // The middle of the ball is inside: leave by the nearest side.
    const sx = hw - Math.abs(px), sy = hh - Math.abs(py);
    if (sx < sy) { nx = px < 0 ? -1 : 1; ny = 0; deep = sx + BALL; } else { nx = 0; ny = py < 0 ? -1 : 1; deep = sy + BALL; }
    d = 1;
  }
  nx /= d; ny /= d;
  bounce(r, nx * cos - ny * sin, nx * sin + ny * cos, deep, 0.72);
}

const PULL = 270;
/** One step of the rolling ball. */
export function step(h: Hole, r: Roll): void {
  if (r.end) return;
  r.news = '';
  r.clock += STEP;
  r.left -= STEP;
  let ax = 0, ay = 0;
  if (r.coat === 'magnet') for (const [mx, my] of h.magnets ?? []) {
    const dx = mx - r.x, dy = my - r.y, d = Math.hypot(dx, dy);
    if (d < PULL && d > 1) { const f = 720 * (1 - d / PULL) + 100; ax += (dx / d) * f; ay += (dy / d) * f; }
  }
  if (r.coat !== 'honey') for (const b of h.belts ?? []) if (inside(b, r.x, r.y)) { const a = ((b[4] ?? 0) * Math.PI) / 180; ax += Math.cos(a) * 760; ay += Math.sin(a) * 760; }
  r.vx += ax * STEP;
  r.vy += ay * STEP;
  const v = Math.hypot(r.vx, r.vy), brake = DRAG[r.coat] * STEP;
  if (v <= brake) {
    r.vx = r.vy = 0;
    if (Math.hypot(ax, ay) <= DRAG[r.coat]) r.end = 'rest';
  } else { r.vx -= (r.vx / v) * brake; r.vy -= (r.vy / v) * brake; }
  r.x += r.vx * STEP;
  r.y += r.vy * STEP;

  if (r.x < BOX.l + BALL) bounce(r, 1, 0, BOX.l + BALL - r.x, 0.72);
  if (r.x > BOX.r - BALL) bounce(r, -1, 0, r.x - BOX.r + BALL, 0.72);
  if (r.y < BOX.b + BALL) bounce(r, 0, 1, BOX.b + BALL - r.y, 0.72);
  if (r.y > BOX.t - BALL) bounce(r, 0, -1, r.y - BOX.t + BALL, 0.72);
  for (const b of h.walls ?? []) hitBox(r, b);
  (h.doors ?? []).forEach((b, i) => { if (!(r.open & (1 << i))) hitBox(r, b); });
  for (const t of h.trains ?? []) hitBox(r, trainAt(t, r.clock));
  for (const [dx, dy, dr] of h.drums ?? []) {
    const nx = r.x - dx, ny = r.y - dy, d = Math.hypot(nx, ny);
    if (d < dr + BALL && d > 0) {
      const honey = r.coat === 'honey';
      bounce(r, nx / d, ny / d, dr + BALL - d, 1);
      if (!honey) { const w = Math.max(430, Math.hypot(r.vx, r.vy)); r.vx = (nx / d) * w; r.vy = (ny / d) * w; r.news = 'drum'; }
    }
  }
  for (const [mx, my] of h.magnets ?? []) {
    const nx = r.x - mx, ny = r.y - my, d = Math.hypot(nx, ny);
    if (d < 26 + BALL && d > 0) {
      bounce(r, nx / d, ny / d, 26 + BALL - d, 0.4);
      // A magnetic ball that is slow enough clings to the magnet.
      if (r.coat === 'magnet' && Math.hypot(r.vx, r.vy) < 260) { r.vx = r.vy = 0; r.end = 'rest'; r.news = 'cling'; }
    }
  }

  const coat: Coat = h.water?.some((b) => inside(b, r.x, r.y)) ? 'wet' : h.honey?.some((b) => inside(b, r.x, r.y)) ? 'honey'
    : h.tape?.some((b) => inside(b, r.x, r.y)) ? 'magnet' : h.towel?.some((b) => inside(b, r.x, r.y)) ? 'dry' : r.coat;
  if (coat !== r.coat) { r.coat = coat; r.news = coat; }
  for (const [bx, by, door] of h.buttons ?? []) if (!(r.open & (1 << door)) && Math.hypot(r.x - bx, r.y - by) < 34) { r.open |= 1 << door; r.news = 'door'; }
  r.free = Math.max(0, r.free - STEP);
  if (!r.free) for (const [px, py, ox, oy, angle] of h.pipes ?? []) if (Math.hypot(r.x - px, r.y - py) < 26) {
    const w = Math.max(240, Math.hypot(r.vx, r.vy) * 0.9), a = (angle * Math.PI) / 180;
    r.x = ox; r.y = oy; r.vx = Math.cos(a) * w; r.vy = Math.sin(a) * w; r.free = 0.4; r.news = 'pipe';
    if (r.end === 'rest') r.end = '';
    break;
  }
  if (h.pits?.some((b) => inside(b, r.x, r.y))) { r.end = 'pit'; r.news = 'pit'; return; }
  const cx = h.cup[0] - r.x, cy = h.cup[1] - r.y, far = Math.hypot(cx, cy), speed = Math.hypot(r.vx, r.vy);
  if (far < CUP && speed < 400) { r.end = 'cup'; r.news = 'cup'; return; }
  if (r.left <= 0) { r.vx = r.vy = 0; r.end = 'rest'; }
}

/** The whole shot at once: where it ends. */
export function play(h: Hole, s: State, turn: number, power: number): { end: Roll['end']; state: State; hits: number } {
  const r = shoot(s, turn, power);
  while (!r.end) step(h, r);
  return { end: r.end, hits: r.hits, state: after(s, r) };
}

/** The state for the next shot. From a pit the ball comes back dry-shod: as it was before the shot. */
export const after = (before: State, r: Roll): State => (r.end === 'pit'
  ? { ...before, clock: r.clock, open: r.open }
  : { x: r.x, y: r.y, coat: r.coat, clock: r.clock, open: r.open });

/** Strokes over par before the hole counts as lost. */
export const SPARE = 4;
export const starsOf = (h: Hole, strokes: number): number => (strokes < h.par ? 3 : strokes === h.par ? 2 : 1);
export const pointsOf = (h: Hole, strokes: number): number => Math.max(50, 300 + (h.par - strokes) * 100) + (strokes === 1 ? 300 : 0);
