// The long truck without any picture: a tractor, a hinge, a trailer whose last wheels are steered by somebody else. Metres
// and seconds, y to the north, angles counterclockwise from east. Nothing slides: a wheel rolls where it points. One moment
// of play is one small piece of data (Input), so that a whole run can be kept as a list of them.
export interface Box { x1: number; y1: number; x2: number; y2: number }
/** `turn` and `tail` -1 (right) to 1 (left) as each driver holds the wheel, `gas` -1 to 1. */
export interface Input { turn: number; tail: number; gas: number }
/** p: the hinge, a: heading of the tractor, b: heading of the trailer, v: speed at the hinge, d and e: the wheels as they stand. */
export interface Truck { x: number; y: number; a: number; b: number; v: number; d: number; e: number }
export interface Skill { tail: number; back: number; bend: number }

export const L1 = 4.6, L2 = 10.5, HALF = 1.25, NOSE = 1.0, REAR = 1.0, FOLD = 1.22, FRONT = 0.75;
/** How far the last wheels turn, how fast it goes back, how fast it may take a bend, for each level of training 0 to 4. */
export const TAIL = [0.35, 0.42, 0.49, 0.55, 0.61], BACK = [2.6, 3, 3.4, 3.8, 4.2], BEND = [3.8, 4.2, 4.6, 5, 5.4];
export const FAST = 9;
export const tailEnd = (t: Truck): [number, number] => [t.x - Math.cos(t.b) * L2, t.y - Math.sin(t.b) * L2];
export const fold = (t: Truck): number => { let q = t.a - t.b; while (q > Math.PI) q -= 2 * Math.PI; while (q < -Math.PI) q += 2 * Math.PI; return q; };
export type Hull = { x: number; y: number; a: number; l: number };
/** The two bodies as middle, direction and half length. */
export function hulls(t: Truck): [Hull, Hull] { const m = (L1 + NOSE - REAR) / 2, n = (0.6 - L2 - REAR) / 2; return [{ x: t.x + Math.cos(t.a) * m, y: t.y + Math.sin(t.a) * m, a: t.a, l: (L1 + NOSE + REAR) / 2 }, { x: t.x + Math.cos(t.b) * n, y: t.y + Math.sin(t.b) * n, a: t.b, l: (0.6 + L2 + REAR) / 2 }]; }
/** Room between a body and a box: below 0 they touch. Exact enough near the corners. */
export function room(h: Hull, w: Box): number {
  const c = Math.cos(h.a), s = Math.sin(h.a), mx = (w.x1 + w.x2) / 2, my = (w.y1 + w.y2) / 2, hx = (w.x2 - w.x1) / 2, hy = (w.y2 - w.y1) / 2, dx = h.x - mx, dy = h.y - my, ac = Math.abs(c), as = Math.abs(s);
  return Math.max(Math.abs(dx) - hx - h.l * ac - HALF * as, Math.abs(dy) - hy - h.l * as - HALF * ac, Math.abs(dx * c + dy * s) - h.l - hx * ac - hy * as, Math.abs(-dx * s + dy * c) - HALF - hx * as - hy * ac);
}
export const near = (t: Truck, walls: Box[]): Box[] => walls.filter((w) => t.x > w.x1 - 26 && t.x < w.x2 + 26 && t.y > w.y1 - 26 && t.y < w.y2 + 26);
export function clear(t: Truck, walls: Box[]): number { let m = 99; const [p, q] = hulls(t); for (const w of walls) m = Math.min(m, room(p, w), room(q, w)); return m; }

/** How far the tractor folds by itself for the tail when the truck goes back. */
export const EASY = 0.62;
/** It lets the tail swing out first and only then follows, so that the hinge stays in its lane. */
const letGo = (f: number, goal: number): number => (goal && f / goal >= 0 && f / goal < 1 ? 0 : Math.max(-1, Math.min(1, (f - goal) * 2.4)));
const to = (v: number, goal: number, most: number): number => (goal > v ? Math.min(goal, v + most) : Math.max(goal, v - most));
export type Bump = '' | 'wall' | 'fold';
/** One step of `dt` seconds. A wall or a hinge that is folded too far stops the truck where it is; the other way always goes. */
export function drive(t: Truck, i: Input, s: Skill, walls: Box[], dt: number): Bump {
  // Going back with the front wheel let go, the tractor folds itself the way the tail asks for: the one in the tail drives.
  const alone = i.gas < 0 && t.v <= 0.2 && Math.abs(i.turn) < 0.12, turn = alone ? letGo(fold(t), -i.tail * EASY) : i.turn;
  t.d = to(t.d, turn * FRONT, dt * 1.5); t.e = to(t.e, i.tail * TAIL[s.tail], dt * 1.5);
  const bent = Math.min(1, Math.max(Math.abs(t.d) / 0.35, Math.abs(fold(t)) / 0.5)), top = FAST + (BEND[s.bend] - FAST) * bent, goal = i.gas > 0 ? i.gas * top : i.gas * Math.min(BACK[s.back], top); t.v = to(t.v, goal, dt * (i.gas === 0 || goal * t.v < 0 || Math.abs(goal) < Math.abs(t.v) ? 9 : 3.6)); if (Math.abs(t.v) < 0.01) return '';
  const o = { ...t }, m = t.v * dt, f = fold(t); t.x += Math.cos(t.a) * m; t.y += Math.sin(t.a) * m; t.b += (m * Math.sin(f - t.e)) / (L2 * Math.cos(t.e)); t.a += (m * Math.tan(t.d)) / L1;
  const g = Math.abs(fold(t)), stop: Bump = g > FOLD && g > Math.abs(f) ? 'fold' : clear(t, near(t, walls)) < 0 && clear(t, walls) < clear(o, walls) ? 'wall' : ''; if (stop) { const { d, e } = t; Object.assign(t, o, { v: 0, d, e }); } return stop;
}
// The tail wheel as its driver holds it: he looks backwards, so "left" for the truck means the rear end goes left when
// rolling forward. `tail` > 0 sends the rear end to the truck's left while going forward.
