// Doors that turn open: two leaves, each hung at its side, or one. The way is free as soon as the bolt is off, as it always was: the leaves are
// only seen, the ground knows nothing of them. So that he never walks through one, a leaf that is still on its way is pushed on by whoever comes.
import type { Part, Thing } from '../../../engine/api/stage3d';

type V3 = [number, number, number];
const DEG = 180 / Math.PI;
/** In these areas a door is simply gone once it is open, as it was: nothing changes there before the user has said so. */
export const STILL = new Set(['gate', 'field', 'pillar']);
/** The dead wall at the foot of the pillar is a slab before the opening, wider than it: how wide, and half as thick as it is. */
export const SLAB = { door: 'low-root', part: 'p-deadwall', wide: 4, deep: 0.3 };
/** The hatch in the middle of the well sinks into the floor, so far: behind it hangs the scale, before it stands he, so there is no room to turn. */
const SUNK = new Set(['pillar-hatch']), DOWN = 1.2;
/** When the leaves set out after the latch, and how long they take: the creak in the sound of a door. Where a bar is pushed back first, the door is heard so much later. */
const LATCH = 0.3, TURNS = 1.6, BAR = 0.9;
/** How far a leaf stands open: a little less than square, or it would lie inside the wall of a passage as wide as the door. */
const WIDE = 84;
/** Half of him and a little air, and how fast a leaf gives way before him, in degrees a second. */
const BODY = 0.42, GIVES = 420;
/** Once it moves it does not stand still again before it is open. */
const DRIFTS = 20;
/** From so far on the boards nailed across it are not drawn, and from so far on nor is a leaf that stands open: one sees it from its edge. */
const SMALL = 36, STANDS = 60;
/** A leaf the eye is as near to as this, or that is between the eye and him, is seen through; nearer than INSIDE it is not drawn. It stays so for HOLDS seconds at least. */
const CLOSE = 0.6, INSIDE = 0.3, HOLDS = 0.3;
/** How much is left of a leaf that is seen through. */
const VEIL = '50';
/** What was nailed across falls in this time. */
const FALLS = 0.55;

/** One leaf: where it hangs, how it lies when shut (degrees round the upright axis), how long it is, and what it is made of, seen from its hinge. */
export interface Leaf { at: V3; shut: number; long: number; parts: Part[]; /** Half as thick as it is, where that counts. */ deep?: number }
/** A door that turns. `nx, nz` points straight through it; the leaves open that way (`to` is 1) or the other (-1). */
export interface Hung { id: string; whole: Thing; leaves: { leaf: Leaf; it: Thing; way: number; /** The same leaf, seen through. */ veil?: Thing }[]; /** So long the leaves are still seen through. */ veiled: number; nx: number; nz: number; x: number; z: number; bar: boolean; nailed?: Thing; /** It goes down instead of round. */ sinks: boolean; /** The side the leaves open to; 0 while nobody has opened it. */ to: number; /** The side it is taken to have been opened to when nobody saw it. */ usual: number; t: number; open: number }

/** One leaf as a model that hangs from its hinge, shut: its light is reckoned as it lies there, so that nothing changes when it sets out. */
export const alone = (l: Leaf): Part[] => l.parts.map((p) => set(p, { ...l, at: [0, 0, 0] }));
/** The same leaf seen through, for a model that is painted 'clear'. */
export const veil = (l: Leaf): Part[] => alone(l).map((p) => ({ ...p, color: ((p as { color?: string }).color ?? '#ffffff').slice(0, 7) + VEIL }) as Part);
/** The leaves of a door as parts of one model, shut. */
export const joined = (leaves: Leaf[]): Part[] => leaves.flatMap((l) => l.parts.map((p) => set(p, l)));
function set(p: Part, l: Leaf): Part {
  const [x, y, z] = p.at ?? [0, 0, 0], s = Math.sin(l.shut / DEG), c = Math.cos(l.shut / DEG), [rx, ry, rz] = p.turn ?? [0, 0, 0];
  return { ...p, at: [l.at[0] + x * c + z * s, l.at[1] + y, l.at[2] - x * s + z * c], turn: [rx, ry + l.shut, rz] };
}
/** Which way round a leaf turns so that its free edge goes towards `nx, nz`. */
export const wayOf = (l: Leaf, nx: number, nz: number): number => Math.sign(-Math.sin(l.shut / DEG) * nx - Math.cos(l.shut / DEG) * nz) || 1;

/** How far open after `t` seconds, 0 to 1: slow at first, and it stops with weight behind it. */
export function swing(t: number, bar: boolean): number { const s = Math.max(0, Math.min(1, (t - LATCH - (bar ? BAR : 0)) / TURNS)); return s * s * (2.2 - 1.2 * s); }

/** How far a leaf has to be open so that somebody standing there does not touch it; 0 where he is not in its way. */
export function needs(l: Leaf, nx: number, nz: number, x: number, z: number): number {
  const s = Math.sin(l.shut / DEG), c = Math.cos(l.shut / DEG), dx = x - l.at[0], dz = z - l.at[2], along = dx * c - dz * s, out = dx * nx + dz * nz, d = Math.hypot(along, out), r = BODY + (l.deep ?? 0);
  if (along < -r || d > l.long + r || out < -r) return 0;
  return Math.max(0, Math.min(WIDE, Math.atan2(out, along) * DEG + Math.asin(Math.min(1, r / Math.max(d, 0.01))) * DEG));
}

/** How far the eye at `ex, ez` is from a leaf as it stands now, seen from above; 0 where the leaf is between the eye and him. */
export function room(l: Leaf, ry: number, ex: number, ez: number, x: number, z: number): number {
  const f = (l.shut + ry) / DEG, c = Math.cos(f), s = -Math.sin(f), ax = ex - l.at[0], az = ez - l.at[2], bx = x - l.at[0], bz = z - l.at[2];
  const along = ax * c + az * s, off = az * c - ax * s, hisAlong = bx * c + bz * s, hisOff = bz * c - bx * s;
  if (off * hisOff < 0) { const at = along + (hisAlong - along) * off / (off - hisOff); if (at > 0 && at < l.long) return 0; }
  return Math.hypot(along - Math.max(0, Math.min(l.long, along)), off);
}

/** One frame of a door. `did`: it is open; `x, z`: where he stands; `far`: how far it is from the eye, `ex, ez`: where that is. */
export function turn(d: Hung, did: boolean, dt: number, x: number, z: number, far: number, ex: number, ez: number): void {
  const near = far < SMALL;
  const show = (it: Thing, v: boolean): void => { if (it.visible !== v) it.visible = v; };
  if (!did) { if (d.to) { d.to = 0; d.t = 0; d.open = 0; } show(d.whole, true); if (d.nailed) { show(d.nailed, near); if (d.nailed.y) d.nailed.y = 0; } for (const l of d.leaves) { show(l.it, false); if (l.veil) show(l.veil, false); } d.veiled = 0; return; }
  if (!d.to) d.to = Math.sign((d.x - x) * d.nx + (d.z - z) * d.nz) || 1;
  if (d.open < WIDE || d.t < FALLS) {
    d.t += dt; let most = Math.max(swing(d.t, d.bar) * WIDE, d.open && d.open + DRIFTS * dt);
    if (d.t > 0.1) for (const l of d.leaves) most = Math.max(most, Math.min(d.sinks ? (Math.hypot(x - d.x, z - d.z) < l.leaf.long / 2 + BODY && Math.abs((x - d.x) * d.nx + (z - d.z) * d.nz) < BODY + 0.12 ? WIDE : 0) : needs(l.leaf, d.nx * d.to, d.nz * d.to, x, z), d.open + GIVES * dt));
    d.open = Math.min(WIDE, Math.max(d.open, most)); if (d.nailed) d.nailed.y = -9 * d.t * d.t;
  }
  show(d.whole, false); if (d.nailed) show(d.nailed, near && d.t < FALLS);
  // Both leaves are seen through together: one alone would still stand before half the picture.
  const rooms = d.leaves.map((l) => l.veil && !d.sinks && far < SMALL ? room(l.leaf, l.way * d.to * d.open, ex, ez, x, z) : 9); d.veiled = Math.min(...rooms) < CLOSE ? HOLDS : Math.max(0, d.veiled - dt);
  d.leaves.forEach((l, i) => { if (d.sinks) { show(l.it, d.open < WIDE); l.it.y = l.leaf.at[1] - DOWN * d.open / WIDE; } else {
    const ry = l.way * d.to * d.open; show(l.it, far < STANDS && !d.veiled); l.it.ry = ry;
    if (l.veil) { show(l.veil, !!d.veiled && (rooms[i] === 0 || rooms[i] > INSIDE)); l.veil.ry = ry; }
  } });
}
/** A new door, shut; or, where `did`, one that has stood open for long. */
export function hang(id: string, whole: Thing, leaves: Leaf[], add: (l: Leaf, i: number) => [Thing, Thing?], at: readonly number[], yaw: number, side: readonly number[] | undefined, did: boolean): Hung {
  const nx = Math.sin(yaw / DEG), nz = Math.cos(yaw / DEG), usual = (side && Math.sign((at[0] - side[0]) * nx + (at[2] - side[2]) * nz) || 1);
  return { id, whole, leaves: leaves.map((leaf, i) => { const [it, veil] = add(leaf, i); return { leaf, it, veil, way: wayOf(leaf, nx, nz) }; }), nx, nz, x: at[0], z: at[2], bar: !!side, veiled: 0, sinks: SUNK.has(id), usual, ...(did ? { to: usual, t: 99, open: WIDE } : { to: 0, t: 0, open: 0 }) };
}
