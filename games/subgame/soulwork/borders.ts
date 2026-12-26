// How far the great scale has come back to level, what of an area is there at that step, and the porches that lead from one area
// into another that lies somewhere else (docs/SCALE.md). No state of its own.

import type { Area, Deeds } from './types';

/** The great ones that move the scale, in this order, by their places in the areas. */
const MOVES = ['gate-swallower', 'low-bearer', 'high-gatherer'];
/** 0 to 3. Only read when he rests, wakes or goes on with a journey: nothing changes under his feet. */
export const stepOf = (d: Deeds): number => MOVES.reduce((n, id, i) => (d.done.includes(id) ? i + 1 : n), 0);

/** What decides how the areas look. It is taken when he rests, wakes or goes on with a journey, and holds until the next time. */
export interface Now { step: number; done: string[] }
export const nowOf = (d: Deeds): Now => ({ step: stepOf(d), done: [...d.done] });

type When = NonNullable<Area['floors'][number]['when']>;
type Timed = { when?: When };
const LISTS = ['floors', 'walls', 'rests', 'foes', 'items', 'people', 'doors', 'links', 'signs', 'falls', 'airs', 'props', 'lamps', 'seams', 'joins', 'shops', 'windows'] as const;
/** One of the steps, if any are named, and every mark, or with a `!` before it none. */
const there = (n: Now) => (q: Timed): boolean => { if (!q.when) return true; const steps = q.when.filter((w) => typeof w === 'number'); return (!steps.length || steps.includes(n.step)) && q.when.every((w) => typeof w === 'number' || (w[0] === '!' ? !n.done.includes(w.slice(1)) : n.done.includes(w))); };
/** Whether the map says where one goes from here into that area. */
const leads = (a: Area, id: string): boolean => [a.seams, a.joins, a.doors, a.links, a.ways].some((l) => (l as { to?: string }[] | undefined)?.some((q) => q.to === id));
/** The area as it is now, always an object of its own, so that `renew` never touches what was fetched. */
export function asOf(a: Area, n: Now): Area {
  const now: Record<string, unknown> = {};
  for (const k of LISTS) { const all = a[k] as Timed[] | undefined; if (all?.some((q) => !there(n)(q))) now[k] = all.filter(there(n)); }
  // Whereto no way leads at this step is not beside it.
  const as = { ...a, ...now } as Area, next = a.next.filter((id) => !leads(a, id) || leads(as, id));
  // Something may still lie on a floor that is not there now: world.ts brings it to where one can stand.
  return { ...as, next, ...(now.floors ? { bygone: a.floors.filter((f) => !there(n)(f as Timed)) } : {}) };
}
/** What is not seen, so that nothing has to be built anew for it. */
const QUIET = ['joins', 'shops', 'windows'] as const;
/** Brings that part of an area that is in the world up to now. */
export function renew(there: Area, fetched: Area, n: Now): void { const as = asOf(fetched, n); there.next = as.next; for (const k of QUIET) if (fetched[k]) Object.assign(there, { [k]: as[k] }); }
/** Whether it has to be built anew: another porch behind the same door is nothing one sees. */
export const differs = (a: Area, one: Now, two: Now): boolean => LISTS.some((k) => !(QUIET as readonly string[]).includes(k) && (a[k] as Timed[] | undefined)?.some((q) => there(one)(q) !== there(two)(q)));

type Join = NonNullable<Area['joins']>[number];
type Spot = { x: number; y: number; z: number };
/** What a step through the middle of a porch does: every place and every heading of the one porch as it is in the other. */
export interface Passage { to: string; /** Degrees to add to every heading. */ turn: number; at(p: Spot): Spot; /** A direction or a speed on the ground. */ way(x: number, z: number): [x: number, z: number] }

/** How high above its floor a porch still counts. */
const HIGH = 5;
function passage(from: Join, to: Join, area: string): Passage {
  const ax = from.b[0] - from.a[0], az = from.b[1] - from.a[1], bx = to.b[0] - to.a[0], bz = to.b[1] - to.a[1], l = Math.hypot(ax, az) * Math.hypot(bx, bz);
  const cos = (ax * bx + az * bz) / l, sin = (ax * bz - az * bx) / l, way = (x: number, z: number): [number, number] => [x * cos - z * sin, x * sin + z * cos];
  // Headings go the other way round than x to z: 0 looks along z, 90 along x.
  return { to: area, turn: -Math.atan2(sin, cos) * 180 / Math.PI, way, at: (p) => { const [x, z] = way(p.x - from.a[0], p.z - from.a[1]); return { x: to.a[0] + x, y: p.y - from.y0 + to.y0, z: to.a[1] + z }; } };
}
/** The porch whose middle the way from `p` to `q` goes through, whether or not the area behind it is there. */
export function crossed(areas: Area[], here: string, p: Spot, q: Spot): Join | null {
  for (const j of areas.find((a) => a.id === here)?.joins ?? []) {
    if (q.y < j.y0 - 1 || q.y > j.y0 + HIGH) continue;
    const dx = j.b[0] - j.a[0], dz = j.b[1] - j.a[1], side = (s: Spot): number => dx * (s.z - j.a[1]) - dz * (s.x - j.a[0]), u = side(p), v = side(q); if (u === 0 || u * v > 0 || u === v) continue;
    const t = u / (u - v), x = p.x + (q.x - p.x) * t, z = p.z + (q.z - p.z) * t, k = ((x - j.a[0]) * dx + (z - j.a[1]) * dz) / (dx * dx + dz * dz); if (k < 0 || k > 1) continue;
    return j;
  }
  return null;
}
/** If the way from `p` to `q` goes through the middle of a porch, what leads on; `areas`: those that are there, as they are at this step. */
export function through(areas: Area[], here: string, p: Spot, q: Spot): Passage | null {
  const j = crossed(areas, here, p, q), to = j && areas.find((a) => a.id === j.to), other = to?.joins?.find((o) => o.id === j!.at); return other ? passage(j!, other, to!.id) : null;
}
