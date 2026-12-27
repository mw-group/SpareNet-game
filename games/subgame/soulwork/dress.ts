// Puts the painted parts of 03 (art/KIT.md) over the plain blocks of an area. The map stays as 06 wrote it: what one bumps into are still
// its floors and walls, the parts only take their place for the eye. What no part fits stays a block.
// Part axes in the game: y up, the front looks to +z; x is turned over against the file.

import type { Part } from '../../../engine/api/stage3d';
import { joints, type Side } from './joints';
import { groundOf, MODELS, WALLPICS } from './models';
import { houses, type Houses } from './houses';
import { DEG, type Area, type Floor, type Wall } from './types';
import { SLAB } from './doors';

export interface Kit {
  /** Names in assets.models. A part that is not made yet is left out, and its blocks stay. */
  road?: string; steps?: string; pier?: string; pillar?: string; rail?: string; counter?: string; pan?: string; ladder?: string;
  /** What the map calls so and is no higher than `to` is this part, as long, as high and as thick. `flat`: the part has no thickness of its own to change. */
  stand?: Record<string, { name: string; to: number; flat?: boolean }>;
  /** Looks of floors that the road stands for. */
  roads: string[];
  /** The road's piece is so many metres wide, else 4, and so thick. */
  plate?: [wide: number, thick: number];
  /** The walls by their look: storeys of 4 m that take turns, the uppermost with its cap, `high` metres; `front`: it has no back, and its face lies so far before its middle line, its hollows `back` behind that; `deep` else its thickness. `tall`: may be stretched so far upwards. `bare`: no cap, its top is the ground it lies on, and as a low bank it stays a block of that. */
  walls: Record<string, { mid: string[]; top: string; high: number; front?: number; back?: number; deep: number; pier?: boolean; tall?: number; bare?: boolean }>;
  /** What stands for a heap of crates (look `crate`): 2.6 wide, 1.5 high, 1.6 deep. */
  crates?: string;
  /** Rock walls with their middle here are a third lighter in the shade: one walks close along them, dark clothes before dark rock. */
  pale?: [x: number, z: number][];
  /** Stairs that climb away from the light, near x, z and between two heights: each as light as this, or the steps are one black slope. */
  climbs?: { x: number; z: number; from: number; to: number; light: number }[];
  /** And these stand at the end of a deep cut, where the sun does not come. */
  dim?: [x: number, z: number][];
  /** Single things that stand for one block of the map, or for a few side by side, by its look. */
  things?: Record<string, Single | Single[]>;
  /** Which way such a thing looks, near x, z: the map only knows its block. */
  turned?: [x: number, z: number, yaw: number][];
  /** Walls that are painted only on the side one is on, `wide` and `high` metres a piece; around `mid` (x, z) one stands inside. Those farther out than `out` are looked at from outside, in pieces `big` times as large. `laid`: inside it is one smooth wall with a picture laid on it, up to the height `old` an older one. */
  skin?: Record<string, { mid: string[]; wide: number; high: number; at: [number, number]; out: number; big: number; laid?: boolean; old?: number }>;
  /** Heaps of furniture (look `heap`): a face 4 wide and 3 high, open behind, and what lies on its upper edge, 1.2 deep and high. `also`: walls of these looks that stand on the ground and are as high as a heap. `other`: a second face, one in four; `crests`: what sticks out of the upper edge here and there. */
  heap?: { face: string; top: string; also?: string[]; other?: string[]; crests?: string[] };
  /** Within `r` of a foe of that kind this part stands for the look, one a little turned against the next. */
  near?: { look: string; name: string; foe: string; r: number }[];
  /** How light it is at which height, inside (kit.skin): the light comes from above. */
  tones?: [y: number, light: number][];
  /** A way through the wall that is lighter than its height says: from corner to corner, then the light of its floor and of its walls. */
  porch?: { from: [number, number, number]; to: [number, number, number]; floor: number; wall: number };
  /** Something thin and very high (a block of that look), in pieces of `high` metres on its lower end, which is `foot` high. */
  pole?: { look: string; mid: string; tip: string; high: number; foot: number; bright?: boolean; wide?: number ; /** The tip is painted lighter than the rest and gets this colour. */ tint?: string };
  /** The chair, which is tipped back on two stones, does that only in here (x0, z0, x1, z1). Elsewhere it stands level, the stones in the ground. */
  tips?: [number, number, number, number];
  /** Small blocks that the map does not have, painted like the ground of that look. `round`: not a box but a cone, how wide at its foot, how wide at its top, how high. A look without a picture has the colour given. */
  blocks?: { look: string; size?: [number, number, number]; round?: [number, number, number]; /** Not a box but this outline, across and up, so thick. */ plate?: [outline: [number, number][], thick: number]; color?: string; at: [number, number, number]; turn?: [number, number, number] }[];
  /** A cord on the ground (floors of that look), in pieces of 4 m. */
  cord?: { look: string; name: string };
  /** The parts that are hung on what the map calls `house` (houses.ts). */
  houses?: Houses;
  /** Parts that carry their light in their paint, and that light: no roof darkens them, and the sun does not reach them. */
  own?: { names: string[]; light: string };
  /** One part for several blocks: these looks, walls and floors, within `r` of x, z are left out. With `y` only what stands so high, a metre up or down. */
  stands?: { name: string; at: [number, number, number]; yaw: number; looks: string[]; r: number; scale?: [number, number, number]; y?: boolean }[];
  /** The wall that falls over (Floor.door), stood on its foot. */
  gable?: string;
  /** A door frame, 5 wide and 3.6 high, for a lintel (floor of look `beam`) and its two jambs. */
  frame?: string;
  /** A lamp on 2.2 m of rope. */
  hangs?: string;
  /** Parts that stand where the map has nothing: name, x, y, z, turn, and how much higher than their file. */
  set?: [name: string, x: number, y: number, z: number, turn: number, high?: number][];
  /** A mark on a wall: a picture whose rim fades out, its middle a hair before the face, `size` metres wide and high. */
  prints?: { image: string; at: [number, number, number]; yaw: number; size: number }[];
  /** How dark the blocks of a look are in this land, and its painted stairs (`steps`). */
  tints?: Record<string, string>;
  /** So many times as wide as elsewhere are the pieces it is drawn in: a land of large plain blocks. */
  wide?: number;
  /** A light so far off that it falls on everything alike, for blocks painted with one of these pictures: it keeps those in the shade from going black. */
  glow?: { pics: string[]; at: [number, number, number]; radius: number; power: number; color: string };
  /** Floors of these looks lose so much of the light and shade that their slopes would have. */
  even?: { looks: string[]; share: number; /** Far off and hazy, or as blank as paper: these have no light and shade at all. */ flat?: string[] };
  /** Walls of this look and thickness are the edge of open ground: in place of them the ground itself goes on and up, each step so far out and so high, in its own look. */
  banks?: { look: string; t: number; steps: [out: number, up: number, look: string][] };
  /** Painted parts farther off than this are not drawn: for a land that lies in two places. */
  hides?: number;
  /** Stairs are laid of whole slabs that are about this much higher each, instead of the painted piece `steps`. */
  treads?: number;
  /** What a slide is laid with, 4 by 4 metres a piece, for one that goes down along x. */
  slide?: string;
  /** The post something written stands on, if it is not that of area one. */
  board?: string;
  /** Open stairs of iron, 1.8 wide, with their railings: 1.8 up over 3 metres a piece, for the long flights of look `ironstairs`. */
  flight?: string;
  /** How long a piece of `rail` is, if not 4 metres. */
  span?: number;
  /** Names in the map (Area.props) that stand for a part. */
  props?: Record<string, string>;
  /** Only inside this piece of the land, x0 z0 x1 z1. Default everywhere. */
  only?: [number, number, number, number];
}
/** `size`: wide, high, deep. `from`: where its origin lies in that box, from 0 to 1 across and up, else in the middle at the bottom. `tall`: it keeps its height. `thin`: it keeps its width and depth. `turn`: its long side runs the other way. `walls`: only for blocks of about its height and at least its width. */
export interface Single { name: string; size: [number, number, number]; from?: [number, number]; tall?: boolean; thin?: boolean; turn?: number; walls?: boolean }
const made = (name: string | undefined): name is string => !!name && !!MODELS[name];

/** Of a step of stone one sees the top, the edge towards whoever comes up, and its ends where no wall stands: `down` the way the stairs go down, `ends` which ways it is open. */
export interface Tread { down: [x: number, z: number]; ends: [x: number, z: number][] }
export interface Dressed { /** Flat faces of walls and parts on which a picture that repeats is laid. */ faces: { x: number; z: number; part: Part; pic: string; /** Drawn with the floors of this look. */ look?: string; /** Metres one repeat of the picture is wide, where it is not as wide as elsewhere. */ tile?: number; /** The picture is a sheet on which the part has its own place. */ sheet?: boolean; /** Small, and only drawn near by. */ fine?: boolean; /** Only drawn while one is in this area, or only while one is not. */ side?: 'near' | 'far' }[]; parts: { x: number; z: number; part: Part }[]; /** These need no block. */ gone: Set<Floor | Wall>; /** These keep it, so much lower, as the body under the part. */ lower: Map<Floor, number>; /** Floors that are only drawn. */ more: (Floor & { tread?: Tread })[]; /** These are drawn with another body, a little back behind the part. */ body: Map<Wall, Wall> }

/** Parts are stretched by no more than this, so that the brush strokes keep their size. */
const LEAST = 0.48, MOST = 1.5;
/** Metres from which the relief of a rock is still seen as more than its picture. */
const SEES = 5.4;
/** How often a part of `size` goes into `long`, or 0 if it would be stretched too far. */
const times = (long: number, size: number): number => { const n = Math.max(1, Math.round(long / size)), k = long / n / size; return k >= LEAST && k <= MOST ? n : 0; };

/** High up nobody sees more than the simple form. */
const plain = (name: string): string => (MODELS[name + '-far'] ? name + '-far' : name);

/** Whether x, z lies on a floor (an outline without dents). */
function over(f: Floor, x: number, z: number): boolean {
  let side = 0; for (let i = 0; i < f.p.length; i++) { const a = f.p[i], b = f.p[(i + 1) % f.p.length], s = (b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (x - a[0]); if (s && side && s > 0 !== side > 0) return false; if (s) side = s; } return true;
}

/** The rectangle round a floor: whether x, z lies on it is asked for thousands of spots, and most floors are far off. */
function rimOf(f: Floor): { x0: number; x1: number; z0: number; z1: number } { const xs = f.p.map((q) => q[0]), zs = f.p.map((q) => q[1]); return { x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs) }; }

/** The rectangle of a floor along the axes, or null. */
function box(f: Floor): { x0: number; z0: number; x1: number; z1: number } | null {
  if (f.p.length !== 4) return null; const xs = f.p.map((p) => p[0]), zs = f.p.map((p) => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), z0 = Math.min(...zs), z1 = Math.max(...zs);
  return f.p.every(([x, z]) => (x === x0 || x === x1) && (z === z0 || z === z1)) ? { x0, z0, x1, z1 } : null;
}

/** How high a sloping rectangle lies at x, z. */
function level(f: Floor, x: number, z: number): number {
  const b = box(f)!, at = (px: number, pz: number): number => f.p.find((p) => p[0] === px && p[1] === pz)![2], y = at(b.x0, b.z0); return y + (at(b.x1, b.z0) - y) * (x - b.x0) / (b.x1 - b.x0) + (at(b.x0, b.z1) - y) * (z - b.z0) / (b.z1 - b.z0);
}

/** So much of its four metres a piece reaches up into the next one: between two that only touch, the sky shines through as a thin line. */
const LAP = 0.005;
/** The same for any floor; what is no rectangle is taken as flat. */
const ground = (f: Floor, x: number, z: number): number => (box(f) ? level(f, x, z) : f.p.reduce((n, c) => n + c[2], 0) / f.p.length);

/** A colour with so much of its light. */
export const dimmed = (color: string, k: number): string => '#' + [1, 3, 5].map((i) => Math.min(255, Math.round(parseInt(color.slice(i, i + 2), 16) * k)).toString(16).padStart(2, '0')).join('') + color.slice(7);
/** A smooth wall inside in bands, from one height of Kit.tones to the next: each fades from its lower light to its upper one. The lowest of it is older. */
export function bands(kit: Kit | undefined, w: Wall): Wall[] {
  const s = kit?.skin?.[w.look]; if (!s?.laid || Math.hypot((w.a[0] + w.b[0]) / 2 - s.at[0], (w.a[1] + w.b[1]) / 2 - s.at[1]) > s.out) return [w];
  const l = kit!.tones ?? [], cuts = [w.y0, w.y1, ...(s.old ? [s.old] : [])]; for (const [y] of l) cuts.push(y);
  const at = [...new Set(cuts)].filter((y) => y >= w.y0 && y <= w.y1).sort((p, q) => p - q);
  // A second, thin one stands close behind: where two pieces meet, no light comes through the hairline between them.
  const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], long = Math.hypot(dx, dz) || 1, out = Math.sign(((w.a[0] + w.b[0]) / 2 - s.at[0]) * -dz + ((w.a[1] + w.b[1]) / 2 - s.at[1]) * dx) || 1, off = w.t / 2 + (long > 10 ? 0.06 : 0.08), x = -dz / long * out * off, z = dx / long * out * off, e = 0.1 / long;
  const behind: Wall = { ...w, a: [w.a[0] + x - dx * e, w.a[1] + z - dz * e], b: [w.b[0] + x + dx * e, w.b[1] + z + dz * e], t: 0.08 };
  return [behind, ...at.slice(1).map((y, i) => ({ ...w, y0: at[i], y1: y, look: s.old && y <= s.old ? w.look + '-old' : w.look }))];
}
/** In the first area rock and wood are full of ink, built walls less; the ground stays pale, so that whoever stands on it is seen. */
export const inked = (pic: string, look = ''): number => (pic === 'crag' ? 0.77 : pic === 'planks' && look !== 'steps' ? 0.83 : pic === 'masonry' ? 0.89 : pic === '' ? 0.84 : 1);
/** How light it is there (Kit.tones); round a lamp it stays as light as the lamp makes it. */
export function tone(a: Area, kit: Kit, x: number, y: number, z: number): number {
  const l = kit.tones, s = kit.skin && Object.values(kit.skin)[0]; if (!l || !s || Math.hypot(x - s.at[0], z - s.at[1]) > s.out) return 1;
  const q = kit.porch; if (q && x > q.from[0] && x < q.to[0] && y > q.from[1] && y < q.to[1] && z > q.from[2] && z < q.to[2]) return Math.min(z - q.from[2], q.to[2] - z) < 1 ? q.wall : q.floor;
  let k = l[0][1]; for (let i = 1; i < l.length; i++) if (y > l[i - 1][0]) k = l[i - 1][1] + (l[i][1] - l[i - 1][1]) * Math.min(1, (y - l[i - 1][0]) / (l[i][0] - l[i - 1][0]));
  const lamps = [...a.rests.map((r) => ({ at: r.at, radius: 9 })), ...a.lamps], near = lamps.reduce((m, q) => Math.max(m, 1 - Math.hypot(q.at[0] - x, q.at[1] - y, q.at[2] - z) / q.radius), 0); return k + (1 - k) * Math.min(1, near * 1.5);
}

/** Whether a roof or a slab lies close over the top of this wall: a lintel under a ceiling. */
const ceiled = (a: Area, w: Wall): boolean => w.y1 - w.y0 < 2 && a.floors.some((f) => { const x = (w.a[0] + w.b[0]) / 2, z = (w.a[1] + w.b[1]) / 2; return f.look !== 'rail' && over(f, x, z) && Math.abs(ground(f, x, z) - w.y1) < 1; });

/** How far x, z is from the middle line of a wall. */
function apart(w: Wall, x: number, z: number): number {
  const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], k = Math.max(0, Math.min(1, ((x - w.a[0]) * dx + (z - w.a[1]) * dz) / (dx * dx + dz * dz || 1))); return Math.hypot(w.a[0] + dx * k - x, w.a[1] + dz * k - z);
}

/** Where the light comes from, and how strong the sun and the shade are: the stage lights everything with the same numbers. */
export const LIGHT = { dir: [0.8, -0.55, 0.3] as [number, number, number], sun: 0.8, ambient: 0.46 }, ROCK = 0.36, UNDER = '#a6a39e', DIM = '#4d4b48';
/** Rock and earth are lit as one face, by the way they look: their many small planes would else shine like cut glass. */
export function shadeOf(nx: number, nz: number, more = 1): string {
  const [x, y, z] = LIGHT.dir, k = ROCK * more + LIGHT.sun * Math.max(0, -(nx * x + nz * z) / Math.hypot(x, y, z)), v = Math.round(255 * Math.min(1, k)).toString(16).padStart(2, '0'); return `#${v}${v}${v}`;
}

/** Areas where one walks over and under the same spot. */
const STOREYS = new Set(['high', 'chain', 'beam']);
/** Areas where the sides of walls that look into the ground are left out: the height of the bed under that ground, and between which heights such a wall ends. Higher ones can be seen from outside, through the slits at their corners. */
const BLIND: Record<string, [bed: number, from: number, to: number]> = { low: [-121, -100, -88] };
/** Ends of rock walls that the eye comes right up to: x, z. So close the rock is a smooth grey board; they are built up of stones, like the low wall that meets them there. */
const CLOSE: [area: string, x: number, z: number][] = [['gate', 20, -154], ['foundry', 125.44, 60], ['foundry', 125.44, 63]];
/** No row of a wall may be lighter or darker than the next one by more than this: a change of tone between two rows is a straight line. */
const SOFT = 1.035;
/** Everything the painted parts make of an area. `dressing` does it a little at a time, so that a play that is running does not stand still. */
export function dress(a: Area, kit: Kit): Dressed { const g = dressing(a, kit); for (;;) { const q = g.next(); if (q.done) return q.value; } }
export function* dressing(a: Area, kit: Kit): Generator<void, Dressed> {
  const storeys = STOREYS.has(a.id);
  const out: Dressed = { faces: [], parts: [], gone: new Set(), lower: new Map(), more: [], body: new Map() }, o = kit.only, inside = (x: number, z: number): boolean => !o || (x >= o[0] && x <= o[2] && z >= o[1] && z <= o[3]);
  /** Under a roof or an upper floor it is dark. */
  const lids = a.floors.map((f) => ({ f, h: f.p.reduce((n, c) => n + c[2], 0) / f.p.length, ...rimOf(f) }));
  const under = (x: number, y: number, z: number): boolean => lids.some((l) => l.h > y + 2.5 && l.h < y + 14 && x >= l.x0 && x <= l.x1 && z >= l.z0 && z <= l.z1 && over(l.f, x, z));
  /** Pieces whose ends are open, and which end (-1 or 1). */
  type Blunt = { name: string; at: [number, number, number]; turn: [number, number, number]; scale: [number, number, number]; color?: string }; const blunt: [Blunt, number][] = [];
  const lit = new Set(kit.own?.names.flatMap((n) => [n, n + '-far']));
  const put = (name: string, x: number, y: number, z: number, turn: number, scale: [number, number, number], shade = lit.has(name) ? kit.own!.light : undefined, lean = 0, below = under(x, y, z), tilt = 0): void => { out.parts.push({ x, z, part: { kind: 'glb', name, at: [x, y, z], turn: [tilt, turn, lean], scale, ...(shade ? { bright: true, color: shade } : below ? { color: FRAMES[name] ? RING : UNDER } : {}) } }); };

  for (const f of a.floors) { yield;
    const b = f.bears === undefined ? box(f) : null; if (!b || !inside((b.x0 + b.x1) / 2, (b.z0 + b.z1) / 2)) continue;
    const at = (x: number, z: number): number => f.p.find((p) => p[0] === x && p[1] === z)![2], y = at(b.x0, b.z0), ex = at(b.x1, b.z0) - y, ez = at(b.x0, b.z1) - y;
    if (kit.road && kit.roads.includes(f.look) && !ex && !ez) {
      const [tile, thick] = kit.plate ?? [4, 0.06], nx = times(b.x1 - b.x0, tile), nz = times(b.z1 - b.z0, tile); if (!nx || !nz) continue; const wx = (b.x1 - b.x0) / nx, wz = (b.z1 - b.z0) / nz;
      // Turned by halves only: a quarter turn would swap the two stretches.
      for (let i = 0; i < nx; i++) for (let k = 0; k < nz; k++) put(kit.road, b.x0 + (i + 0.5) * wx, y, b.z0 + (k + 0.5) * wz, ((i * 7 + k * 5) % 3) % 2 * 180, [wx / tile, 1, wz / tile]);
      // A little less than the plate is thick, or one would look in between the two at the edge.
      out.lower.set(f, thick > 0.1 ? thick - 0.08 : thick);
    } else if (made(kit.flight) && f.look === 'ironstairs' && Math.min(Math.abs(ex), Math.abs(ez)) < 0.01 && Math.max(Math.abs(ex), Math.abs(ez)) > 1.5) {
      const long = Math.abs(ex) > Math.abs(ez), up = long ? ex : ez, along = long ? b.x1 - b.x0 : b.z1 - b.z0, across = long ? b.z1 - b.z0 : b.x1 - b.x0, n = Math.max(1, Math.round(along / 3)), low = Math.min(y, y + up);
      for (let i = 0; i < n; i++) { const u = (long ? b.x0 : b.z0) + (i + 0.5) * along / n, v = long ? (b.z0 + b.z1) / 2 : (b.x0 + b.x1) / 2; put(kit.flight, long ? u : v, low + (up > 0 ? i : n - 1 - i) * Math.abs(up) / n, long ? v : u, long ? (up > 0 ? 270 : 90) : up > 0 ? 180 : 0, [across / 1.8, Math.abs(up) / n / 1.8, along / n / 3]); }
      out.gone.add(f);
    } else if (kit.treads && (f.look === 'steps' || f.look === 'ironstairs') && Math.min(Math.abs(ex), Math.abs(ez)) < 0.01 && Math.max(Math.abs(ex), Math.abs(ez)) > 0.4) {
      // Whole slabs, one behind the other, half a step above and below the slope one walks on. They are floors like the paving they lead to, so the same stones go on over them.
      const long = Math.abs(ex) > Math.abs(ez), up = long ? ex : ez, n = Math.max(2, Math.round(Math.abs(up) / kit.treads)), low = Math.min(y, y + up), [u0, u1] = long ? [b.x0, b.x1] : [b.z0, b.z1];
      // Iron stairs hang free: their treads stand out a little at both sides, or they would lie in one plane with the slab under them.
      const side = f.look === 'ironstairs' ? 0.015 : 0, [v0, v1] = long ? [b.z0 - side, b.z1 + side] : [b.x0 - side, b.x1 + side];
      const down: [number, number] = long ? [-Math.sign(up), 0] : [0, -Math.sign(up)], ways: [number, number][] = long ? [[0, -1], [0, 1]] : [[-1, 0], [1, 0]];
      for (let i = 0; i < n; i++) { const p = u0 + (u1 - u0) * i / n, q = u0 + (u1 - u0) * (i + 1) / n, h = low + (up > 0 ? i + 0.5 : n - i - 0.5) * Math.abs(up) / n, ends = ways.filter((_, k) => { const v = k ? v1 + 0.05 : v0 - 0.05; return !a.walls.some((w) => !w.when && !w.door && !/^(unseen|rail)/.test(w.look) && w.y0 < h - 0.6 && w.y1 > h && [p, q].every((u) => within(w, long ? u : v, long ? v : u))); });
        // Under the landing the back of the uppermost one shows as well.
        if (i === (up > 0 ? n - 1 : 0)) ends.push([-down[0], -down[1]]);
        out.more.push({ ...f, thick: 0.6, ...(f.look === 'steps' ? { tread: { down, ends } } : {}), p: long ? [[p, v0, h], [q, v0, h], [q, v1, h], [p, v1, h]] : [[v0, p, h], [v1, p, h], [v1, q, h], [v0, q, h]] }); }
      out.lower.set(f, 0.4);
    } else if (kit.steps && f.look === 'steps' && Math.min(Math.abs(ex), Math.abs(ez)) < 0.4 && Math.max(Math.abs(ex), Math.abs(ez)) > 0.4) {
      // In a house that leans the stairs lean a little to one side as well.
      const long = Math.abs(ex) > Math.abs(ez), along = long ? b.x1 - b.x0 : b.z1 - b.z0, across = long ? b.z1 - b.z0 : b.x1 - b.x0, up = long ? ex : ez, tilt = long ? ez : ex, n = times(along, 4), m = times(across, 4); if (!n || !m) continue;
      const rise = Math.abs(up) / n; if (rise / 2 < LEAST || rise / 2 > MOST) continue;
      const turn = long ? (up > 0 ? -90 : 90) : up > 0 ? 180 : 0, low = Math.min(y, y + up), lean = tilt ? Math.atan2(tilt, across) * DEG * (turn === 0 || turn === -90 ? 1 : -1) : 0;
      for (let i = 0; i < n; i++) for (let k = 0; k < m; k++) {
        const u = (i + 0.5) * along / n, v = (k + 0.5) * across / m, step = up > 0 ? i : n - 1 - i;
        put(kit.steps, b.x0 + (long ? u : v), low + step * rise + tilt * v / across, b.z0 + (long ? v : u), turn, [across / m / 4, rise / 2, along / n / 4], kit.tints?.steps, lean);
      }
      // The stone that carries them would look out between the steps.
      out.lower.set(f, 0.3);
      // A strip of stone on both sides shuts what is open between it and the steps. It reaches in under them and is a little lower there.
      for (const [e, l, r] of [[long ? b.z0 : b.x0, -0.05, 0.35], [long ? b.z1 : b.x1, -0.35, 0.05]]) { const q = (u: number, d: number): [number, number, number] => { const [x, z] = long ? [u, e + d] : [e + d, u]; return [x, z, level(f, Math.max(b.x0, Math.min(b.x1, x)), Math.max(b.z0, Math.min(b.z1, z))) - (Math.abs(d) > 0.1 ? 0.1 : 0.04)]; }, [u0, u1] = long ? [b.x0, b.x1] : [b.z0, b.z1]; out.more.push({ ...f, look: kit.tones ? 'under' : 'rock', p: [q(u0, l), q(u1, l), q(u1, r), q(u0, r)], thick: 0.46 }); }
      const x = (b.x0 + b.x1) / 2, z = (b.z0 + b.z1) / 2; for (const q of a.floors) if (q !== f && q.look === 'ledge' && over(q, x, z) && Math.abs(ground(q, x, z) - level(f, x, z)) < 0.12) out.lower.set(q, 0.34);
    }
  }

  yield* furnish(a, kit, out, put, under);
  // The painted plate is walked on 0.32 m above its origin.
  if (made(kit.slide)) for (const f of a.floors) {
    const b = f.look === 'slide' ? box(f) : null; if (!b) continue; const long = b.x1 - b.x0, y0 = level(f, b.x0, b.z0), y1 = level(f, b.x1, b.z0), all = Math.hypot(long, y1 - y0), n = Math.max(1, Math.round(all / 4));
    // The bed lies a finger above the floor of the map, which stays what one slides on.
    for (let i = 0; i < n; i++) { const u = (i + 0.5) / n; put(kit.slide, b.x0 + long * u, y0 + (y1 - y0) * u - 0.1, (b.z0 + b.z1) / 2, 90, [(b.z1 - b.z0) / 4 * 0.995, 1, all / n / 4], undefined, 0, undefined, Math.atan2(y1 - y0, long) * DEG); }
  }
  if (made(kit.pan)) for (const f of a.floors) { const b = f.look === 'pan' ? box(f) : null; if (b) { put(kit.pan, (b.x0 + b.x1) / 2, f.p[0][2] - 0.32, (b.z0 + b.z1) / 2, 0, [(b.x1 - b.x0) / 8, 1, (b.z1 - b.z0) / 8]); out.gone.add(f); } }
  // Ladders go on a little above the edge.
  if (made(kit.ladder)) for (const l of a.links) if (l.kind === 'ladder' && !l.look) {
    const high = l.high[1] - l.low[1] + 0.9, n = Math.max(1, Math.round(high / 1.8)), y = l.yaw / DEG;
    // Let down from above only: its lower part is drawn by scene.ts, once it hangs there.
    for (let i = l.first === 'high' ? n - 1 : 0; i < n; i++) put(kit.ladder, l.low[0] + Math.sin(y) * 0.2, l.low[1] + i * high / n, l.low[2] + Math.cos(y) * 0.2, l.yaw, [1, high / n / 1.8, 1]);
  }
  for (const w of a.walls) { yield;
    const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], long = Math.hypot(dx, dz), turn = Math.atan2(-dz, dx) * DEG, x = (w.a[0] + w.b[0]) / 2, z = (w.a[1] + w.b[1]) / 2;
    if (w.look === 'counter' && made(kit.counter)) { put(kit.counter, x, w.y0, z, turn, [long / 4.2, (w.y1 - w.y0) / 1.1, w.t]); out.gone.add(w); }
    if (w.look !== 'rail' || !made(kit.rail)) continue;
    // It stands on the floor, 0.2 above the foot of the wall. Beside stairs the wall is as high as its lower end and its upper end together (from a up to b): there the rail leans.
    const span = kit.span ?? 4, n = Math.max(1, Math.round(long / span)), foot = w.y0 + 0.2, up = Math.max(0, w.y1 - 1 - foot), rise = up > 0.3 ? up : 0, lean = Math.atan2(rise, long) * DEG, l = Math.hypot(long, rise) / n;
    for (let i = 0; i < n; i++) { const u = (i + 0.5) / n; put(kit.rail, w.a[0] + dx * u, foot + rise * u, w.a[1] + dz * u, turn, [l / span, 1.02, 1], undefined, lean); }
    out.gone.add(w);
  }

  // Low walls beside stairs stand in the map as pieces, each a step higher than the last. What is seen is one wall that goes along the slope.
  const lows = a.walls.filter((w) => w.look === 'low' && w.y1 - w.y0 > 1.25 && !w.door), next = (w: Wall): Wall | undefined => lows.find((o) => o !== w && o.a[0] === w.b[0] && o.a[1] === w.b[1] && Math.abs(Math.abs(o.y0 - w.y0) - (w.y1 - w.y0 - 1.2)) < 0.05);
  const top0 = kit.walls.low; if (top0 && made(top0.top)) for (const first of lows) {
    if (lows.some((o) => next(o) === first)) continue; const row = [first]; for (let w = next(first); w && !row.includes(w); w = next(w)) row.push(w); if (row.length < 2) continue;
    const last = row[row.length - 1], up = last.y0 > first.y0, h0 = up ? first.y0 + 0.2 : first.y1 - 1, h1 = up ? last.y1 - 1 : last.y0 + 0.2, x = (first.a[0] + last.b[0]) / 2, z = (first.a[1] + last.b[1]) / 2; if (!inside(x, z)) continue;
    // Its foot stands in the steps, its head in the wall it meets; leaning, its lower end has to stop short of that of the walls in the map.
    const dx = last.b[0] - first.a[0], dz = last.b[1] - first.a[1], long = Math.hypot(dx, dz), hyp = Math.hypot(long, h1 - h0), short = Math.max(0, (1.5 * Math.abs(h1 - h0) - 0.1 * hyp) / long), l = hyp + 0.15 - short, mid = 0.5 + Math.sign(h1 - h0) * (0.15 + short) / 2 / hyp, n = Math.max(1, Math.round(l / 4)), turn = Math.atan2(-dz, dx) * DEG, lean = Math.atan2(h1 - h0, long) * DEG, k = l / Math.hypot(long, h1 - h0);
    // Whoever walks under the stairs would look up into it.
    const wide = Math.max(0.8, first.t / top0.deep) * top0.deep, sole = (x: number, y: number, z: number, l: number, k: number, lean: number): void => { if (storeys) put(plain(top0.top), x + dz / long * 0.4 * k, y, z - dx / long * 0.4 * k, turn, [l + 0.004, k * 1.02, 0.01], undefined, lean, true, 90); };
    for (let i = 0; i < n; i++) { const u = mid + ((i + 0.5) / n - 0.5) * k; put(i % 2 ? plain(top0.top) : top0.top, first.a[0] + dx * u, h0 + (h1 - h0) * u - 0.45, first.a[1] + dz * u, turn, [l / n / 4 + 0.005, 1.36, Math.max(0.8, first.t / top0.deep) + (i % 2) * 0.012], undefined, lean); const q = out.parts[out.parts.length - 1].part as Blunt; if (!i) blunt.push([q, -1]); if (i === n - 1) blunt.push([q, 1]);
      sole(first.a[0] + dx * u + dx / long * 0.408 * Math.sin(lean / DEG), h0 + (h1 - h0) * u - 0.45 - 0.408 * Math.cos(lean / DEG), first.a[1] + dz * u + dz / long * 0.408 * Math.sin(lean / DEG), l / n / 4, wide / 1.4, lean); }
    // A post stands where it meets the level wall at its foot and at its head: else a wedge of sky stays open between the two.
    for (const i of [0, 1]) {
      const c = i ? last.b : first.a, o = i ? -0.16 : 0.16, thick = Math.max(0.8, first.t / top0.deep) * 1.14;
      put(plain(top0.top), c[0] + dx / long * o, i ? h1 : h0, c[1] + dz / long * o, turn, [0.72 / 4, 1.08, thick]); const q = out.parts[out.parts.length - 1].part as Blunt; blunt.push([q, -1], [q, 1]); sole(c[0] + dx / long * o, (i ? h1 : h0) - 0.324, c[1] + dz / long * o, 0.72 / 4, thick * top0.deep / 1.4, 0);
    }
    for (const w of row) out.gone.add(w);
  }

  yield* flats(a, kit, out, under); if (a.id === 'chain') { const round = mouths(a, out); bound(a, out, round); irons(out); } if (a.id === 'high') { limed(a, out); arches(a, out); }
  // Where a wall ends there is a pier, one for all walls that meet there.
  const piers = new Map<string, { x: number; z: number; y0: number; y1: number; turn: number; t: number; /** The walls that end here, each with the way it comes from and how long it is. */ ends: { w: Wall; ix: number; iz: number; long: number }[] }>();
  const pier = (x: number, z: number, w: Wall, turn: number, end: { w: Wall; ix: number; iz: number; long: number }): void => {
    const k = `${Math.round(x * 2)},${Math.round(z * 2)}`, p = piers.get(k);
    if (p) { p.y0 = Math.min(p.y0, w.y0); p.y1 = Math.max(p.y1, w.y1); p.t = Math.max(p.t, w.t); p.ends.push(end); } else piers.set(k, { x, z, y0: w.y0, y1: w.y1, turn, t: w.t, ends: [end] });
  };
  /** Whether a roof or a floor lies on it: then its upper edge has to be straight. */
  const roofed = (w: Wall): boolean => {
    const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], l = Math.hypot(dx, dz) || 1;
    return [-1, 0, 1].some((q) => { const x = (w.a[0] + w.b[0]) / 2 - dz / l * (w.t / 2 + 0.5) * q, z = (w.a[1] + w.b[1]) / 2 + dx / l * (w.t / 2 + 0.5) * q; return a.floors.some((f) => over(f, x, z) && f.p.every((c) => c[2] > w.y1 - 0.8 && c[2] < w.y1 + 1.6)); });
  };
  /** Low walls have no piers: where one meets another round a corner, both go on a little, so that no gap is left between them. */
  const round = (w: Wall): [number, number] => {
    const along = Math.atan2(w.b[1] - w.a[1], w.b[0] - w.a[0]), meets = (p: [number, number]): number => (a.walls.some((o) => o !== w && o.look === 'low' && Math.abs(o.y0 - w.y0) < 1 && [o.a, o.b].some((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) < 0.3) && Math.abs(Math.sin(Math.atan2(o.b[1] - o.a[1], o.b[0] - o.a[0]) - along)) > 0.2) ? 0.2 : 0);
    return [meets(w.a), meets(w.b)];
  };
  /** Whether a wall is seen from this side: there is ground at its foot (above 0), nothing at all (0), or it holds up the ground there (below 0). */
  const beside = (w: Wall, side: number): number => {
    const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], l = Math.hypot(dx, dz), off = (w.t / 2 + 0.8) * side; let sum = 0;
    for (const u of [0.25, 0.5, 0.75]) {
      const x = w.a[0] + dx * u - dz / l * off, z = w.a[1] + dz * u + dx / l * off; let y = -Infinity; for (const f of a.floors) if (over(f, x, z)) { const q = f.p.reduce((n, c) => n + c[2], 0) / f.p.length; if (q < w.y1 + 0.8) y = Math.max(y, q); }
      if (y > w.y0 - 3) sum += w.y1 - y < (w.y1 - w.y0) * 0.4 ? -1 : 1;
    }
    return sum;
  };
  /** Whether somebody can stand so near before this piece of rock, `nx`, `nz` its face (0, 0: from any side), that he sees more than its simple form. */
  const seen = a.floors.filter((f) => f.look !== 'unseen').map((f) => ({ p: f.p, x0: Math.min(...f.p.map((c) => c[0])), x1: Math.max(...f.p.map((c) => c[0])), z0: Math.min(...f.p.map((c) => c[1])), z1: Math.max(...f.p.map((c) => c[1])), y0: Math.min(...f.p.map((c) => c[2])), y1: Math.max(...f.p.map((c) => c[2])) }));
  const close = (x: number, y: number, z: number, nx: number, nz: number): boolean => seen.some((f) => f.y1 > y - 7 && f.y0 < y + 7 && Math.hypot(Math.max(f.x0 - x, 0, x - f.x1), Math.max(f.z0 - z, 0, z - f.z1)) < SEES && (!(nx || nz) || f.p.some((c) => (c[0] - x) * nx + (c[1] - z) * nz > 1.6)));
  for (const w of a.walls) { yield;
    if (out.gone.has(w) || out.body.has(w) || (kit.walls[w.look]?.bare && w.y1 - w.y0 < 2)) continue;
    const s = kit.walls[w.look], [e0, e1] = w.look === 'low' ? round(w) : [0, 0], l0 = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, ux = (w.b[0] - w.a[0]) / l0, uz = (w.b[1] - w.a[1]) / l0, ax = w.a[0] - ux * e0, az = w.a[1] - uz * e0, long = l0 + e0 + e1, dx = ux * long, dz = uz * long, all = w.y1 - w.y0; if (!s || w.door || !made(s.top) || !s.mid.every(made) || !inside((w.a[0] + w.b[0]) / 2, (w.a[1] + w.b[1]) / 2)) continue;
    // The end of a parapet, however short, is a stone like the rest of it: its picture is laid by metres.
    const n = times(long, 4) || (w.look === 'low' && long > 0.4 ? 1 : 0); if (!n) continue; const turn = Math.atan2(-dz, dx) * DEG, wide = long / n;
    const pale = kit.pale?.some((p) => Math.hypot(p[0] - (w.a[0] + w.b[0]) / 2, p[1] - (w.a[1] + w.b[1]) / 2) < 2) ? 1.35 : 1, dim = kit.dim?.some((p) => Math.hypot(p[0] - (w.a[0] + w.b[0]) / 2, p[1] - (w.a[1] + w.b[1]) / 2) < 1);
    // What has only a front looks to where there is ground at its foot; its back, seen from afar at most, is the simple form. Holding up the ground there, it needs none.
    let ways = [0], cap = s.mid.length === 0 || (!s.bare && !roofed(w)), open = false, holds = false; const nx = -dz / long, nz = dx / long;
    if (s.front) { const p = beside(w, 1), q = beside(w, -1), first = p >= q ? 0 : 180; open = Math.abs(p - q) < 1 || Math.max(p, q) <= 0; holds = Math.min(p, q) < 0; ways = holds && !open ? [first] : [first, 180 - first]; if (holds) cap = false; }
    const stairs = s.front && w.look === 'cliff' ? a.floors.find((f) => f.look === 'steps' && !!box(f) && over(f, w.a[0] + dx / 2, w.a[1] + dz / 2) && Math.abs(Math.min(...f.p.map((c) => c[2])) - w.y1) < 0.6) : undefined;
    if (stairs) { const b = box(stairs)!, first = ((b.x0 + b.x1) / 2 - w.a[0] - dx / 2) * nx + ((b.z0 + b.z1) / 2 - w.a[1] - dz / 2) * nz < 0 ? 0 : 180; ways = [first, 180 - first]; holds = true; open = cap = false; }
    // Before a slab of ground the relief is pressed flat and laid wholly in front of it, else the slab would look out of the hollows.
    const press = holds && !open, fold = press ? (s.back ? 0.17 : 0.3) : s.back ? 0.5 : 1, fore = press ? w.t / 2 + 0.03 + (s.back ?? 0) * fold : w.t / 2 - (s.front ?? 0) * fold;
    // The back lies close behind the middle line, where the slab below it ends: farther out one would look up between the two.
    const behind = (f: number): boolean => !!s.front && !open && f !== ways[0];
    // From below: whole storeys with a straight upper edge, and the cap, which keeps its height, only where the sky is above it.
    const rest = all - s.high, alone = !s.mid.length || rest < 4 * LEAST; let m = 0, k = 1, ck = 1;
    if (cap && alone) ck = all / s.high; else { const h = cap ? rest : all; m = Math.max(1, Math.round(h / 4)); k = h / m / 4; }
    if (k < 0.3 || k > MOST || ck < LEAST || ck > (s.tall ?? MOST)) continue;
    // Whether somebody who stands beside it, on one side or the other, has a roof over him: else it lies in the light, whatever covers it.
    const mx = (w.a[0] + w.b[0]) / 2, mz = (w.a[1] + w.b[1]) / 2, sheltered = [1, -1].some((d) => {
      const x = mx + nx * d * (w.t / 2 + 0.8), z = mz + nz * d * (w.t / 2 + 0.8), lows = a.floors.filter((f) => f.look !== 'unseen' && over(f, x, z)).map((f) => ground(f, x, z)).filter((y) => y > w.y0 - 1 && y < w.y1);
      return !lows.length || under(x, Math.min(...lows), z);
    });
    for (let i = 0; i < n; i++) for (const f of ways) {
      const u = (i + 0.5) / n, px = ax + dx * u, pz = az + dz * u, off = s.front ? (behind(f) ? 0.1 : fore) * (f ? -1 : 1) : 0, fx = nx * (f ? -1 : 1), fz = nz * (f ? -1 : 1);
      // Far down, or where nobody comes near, nobody sees more than the simple form.
      const simple = (q: number): boolean => behind(f) || m - q > 3 || (!!s.front && !close(px, w.y0 + (q + 0.5) * 4 * k, pz, fx, fz));
      for (let q = 0; q < m + (cap ? 1 : 0);) {
        // One simple piece of rock stands for three.
        const deep = s.front && q + 3 <= m && simple(q) && simple(q + 1) && simple(q + 2) ? 3 : 1, name = q === m ? s.top : s.mid[(i + q) % s.mid.length];
        // Pieces side by side reach a finger into each other, one a little thicker, or the sky would shine through as a thin line.
        put(simple(q) ? plain(q === m ? name : s.mid[0] ?? name) : name, px + nx * off, w.y0 + q * 4 * k, pz + nz * off, turn + (s.front ? f : ((i + q) % 2) * 180), [wide / 4 + (s.front || n < 2 ? 0 : 0.005), q === m ? ck : k * deep + (q + deep < m + (cap ? 1 : 0) ? LAP : 0), s.front ? (behind(f) ? 0.17 : fold) : Math.max(0.8, w.t / s.deep) + ((i + q) % 2) * 0.012], s.front ? (dim ? DIM : shadeOf(fx, fz, pale)) : undefined, 0, (sheltered && under(px + nx * off, w.y0 + q * 4 * k, pz + nz * off)) || ceiled(a, w)); q += deep;
      }
    }
    // It is open below: where one of its sides stands over an edge, one looks up into it. Where one floor lies over the other, one walks under the walls beside the stairs.
    if (w.look === 'low' && s.top === 'p-low') {
      const wide = Math.max(0.8, w.t / s.deep) * s.deep, foot = (d: number): boolean => [0.1, 0.5, 0.9].every((u) => { const x = w.a[0] + (w.b[0] - w.a[0]) * u + nx * d, z = w.a[1] + (w.b[1] - w.a[1]) * u + nz * d; return a.floors.some((f) => f.look !== 'unseen' && over(f, x, z) && ground(f, x, z) > w.y0 - 0.3 && ground(f, x, z) < w.y0 + 1); });
      if (storeys || !foot(wide / 2 + 0.1) || !foot(-wide / 2 - 0.1)) { const k = wide / 1.4, off = 0.4 * k; put(plain(s.top), ax + dx / 2 - nx * off, w.y0 - 0.3 * ck, az + dz / 2 - nz * off, turn, [long / 4, k, 0.01], undefined, 0, true, 90); }
      // And at its ends, unless one as high goes on there in the same line.
      for (const i of [0, 1]) {
        const c = i ? w.b : w.a; if (a.walls.some((q) => q !== w && !q.door && q.look === 'low' && !out.gone.has(q) && Math.abs(q.y0 - w.y0) < 0.02 && Math.abs(q.y1 - w.y1) < 0.02 && Math.abs((q.b[0] - q.a[0]) * uz - (q.b[1] - q.a[1]) * ux) < 0.1 * Math.hypot(q.b[0] - q.a[0], q.b[1] - q.a[1]) && apart(q, c[0], c[1]) < 0.05)) continue;
        // Nor where it stands in a high wall.
        const e = i ? e1 + 0.03 : -e0 - 0.03, deep = (v: number): boolean => a.walls.some((q) => q !== w && !q.door && q.look !== 'low' && q.look !== 'rail' && q.look !== 'unseen' && q.look !== 'counter' && q.y0 < w.y0 + 0.1 && q.y1 > w.y1 + 0.05 && within(q, c[0] + ux * e + nx * v, c[1] + uz * e + nz * v)); if (!close(c[0], w.y0, c[1], 0, 0)) continue; if (deep(-wide / 2 - 0.02) && deep(wide / 2 + 0.02)) continue;
        const o = out.parts.find(({ part: q }) => q.kind === 'glb' && q.name === s.top && Math.hypot(q.at![0] - ax - dx * (i ? n - 0.5 : 0.5) / n, q.at![2] - az - dz * (i ? n - 0.5 : 0.5) / n) < 0.001 && q.at![1] === w.y0); if (o) blunt.push([o.part as Blunt, (i ? 1 : -1) * (i && (n - 1) % 2 ? -1 : 1)]);
      }
    }
    // The rock under stairs goes up with them, in steps that the slab hides, or one would look in from the side.
    if (stairs) for (let c = Math.round(long / 2), i = 0; i < c; i++) {
      const u = (i + 0.5) / c, x = ax + dx * u, z = az + dz * u, more = level(stairs, x, z) - 0.6 - w.y1; if (more < 0.25) continue; const o = Math.max(1, Math.round(more / 4));
      for (let q = 0; q < o; q++) for (const f of ways) { const off = fore * (f ? -1 : 1); put(behind(f) ? plain(s.mid[0]) : s.mid[(i + q) % s.mid.length], x + nx * off, w.y1 + q * more / o, z + nz * off, turn + f, [long / c / 4, more / o / 4, behind(f) ? 0.17 : fold], shadeOf(nx * (f ? -1 : 1), nz * (f ? -1 : 1), pale)); }
    }
    // Two faces back to back are open at their ends: a pier closes them there.
    const ends = open || !!s.back; if (s.pier || ends) for (const i of [0, 1]) pier(ax + dx * i, az + dz * i, ends ? { ...w, y1: w.y1 - (cap ? 0.9 : 0.1), t: w.t * 0.7 } : w, turn, { w, ix: i ? -ux : ux, iz: i ? -uz : uz, long: l0 });
    if (s.bare) out.body.set(w, { ...w, y0: w.y1 - 0.25, y1: w.y1 + 0.02, t: w.t - 0.02 }); else out.gone.add(w);
  }
  for (const w of a.walls) { yield;
    const s = kit.stand?.[w.look]; if (!s || !made(s.name) || w.door || w.when || w.y1 - w.y0 > s.to) continue; const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], x = (w.a[0] + w.b[0]) / 2, z = (w.a[1] + w.b[1]) / 2;
    put(s.name, x, w.y0, z, Math.atan2(-dz, dx) * DEG + (s.flat ? 0 : Math.sin(x * 37 + z * 91) * 5), [Math.hypot(dx, dz), w.y1 - w.y0, s.flat ? 1 : w.t]); out.gone.add(w);
  }
  if (made(kit.pillar) && !wallpics(a)?.looks.pillar) for (const w of a.walls) { yield;
    const long = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]); if (w.look !== 'pillar' || Math.abs(long - w.t) > 0.3) continue; const m = Math.max(1, Math.round((w.y1 - w.y0) / 4)), k = (w.y1 - w.y0) / m;
    for (let q = 0; q < m; q++) put(kit.pillar, (w.a[0] + w.b[0]) / 2, w.y0 + q * k, (w.a[1] + w.b[1]) / 2, 0, [w.t / 0.9, k / 4, w.t / 0.9]); out.gone.add(w);
    // Where nothing lies on it, it has broken off: the break is rock, and a lump of the core still stands on a low one.
    const mx = (w.a[0] + w.b[0]) / 2, mz = (w.a[1] + w.b[1]) / 2; if (a.floors.some((f) => f.look !== 'unseen' && over(f, mx, mz) && Math.abs(ground(f, mx, mz) - w.y1) < 0.9) || a.walls.some((q) => q !== w && q.look !== 'unseen' && q.y0 < w.y1 + 0.5 && q.y1 > w.y1 && apart(q, mx, mz) < q.t / 2 + 0.05)) continue;
    const c = w.t / 2 - 0.004, e = c * 0.8; out.faces.push({ x: mx, z: mz, pic: 'crag', side: 'near', part: { kind: 'plate', points: [[-e, -c], [e, -c], [c, -e], [c, e], [e, c], [-e, c], [-c, e], [-c, -e]], depth: 0.1, at: [mx, w.y1 - 0.04, mz], turn: [-90, 0, 0], color: '#d0d0d0' } });
    if (w.y1 - w.y0 < 2.5) out.faces.push({ x: mx, z: mz, pic: 'crag', side: 'near', part: { kind: 'box', size: [w.t * 0.62, 0.3, w.t * 0.5], at: [mx - w.t * 0.1, w.y1 + 0.06, mz + w.t * 0.12], turn: [7, 24, -9], color: '#c4c4c4' } });
    // One that is broken off is open above.
    const x = (w.a[0] + w.b[0]) / 2, z = (w.a[1] + w.b[1]) / 2, wide = w.t * 0.97 / 1.4; if (made('p-low') && !a.floors.some((f) => f.look !== 'unseen' && over(f, x, z) && ground(f, x, z) > w.y1 - 0.5 && ground(f, x, z) < w.y1 + 1.5)) put(plain('p-low'), x, w.y1 - 0.03, z - 0.4 * wide, 0, [w.t * 0.97 / 4, wide, 0.02], undefined, 0, false, 90);
  }
  // A little higher and thicker than its walls, so that no two faces lie in one plane.
  if (made(kit.pier)) for (const p of piers.values()) { yield;
    const high = p.y1 - p.y0 + 0.05, m = Math.max(1, Math.round(high / 4)), wide = Math.max(1, p.t / 0.6);
    // Where one wall ends and nothing goes on, the pier stands within its length: beyond it one walks, and a doorway keeps its width. A lintel that goes on over the opening does not count, a wall round the corner does. How far it stands out goes by its width, so that two side by side are not in one plane.
    const feet = p.ends.filter((q) => q.w.y0 < p.y0 + 1), one = feet.length === 1 && p.ends.every((q) => q === feet[0] || q.ix * feet[0].ix + q.iz * feet[0].iz < -0.9) ? feet[0] : null;
    if (one && !a.walls.some((q) => q !== one.w && !q.door && q.look !== 'rail' && q.look !== 'unseen' && q.y0 < p.y0 + 1.5 && q.y1 > p.y0 + 0.5 && Math.min(apart(q, p.x, p.z), apart(q, p.x - one.ix * 0.35, p.z - one.iz * 0.35)) < q.t / 2 + 0.05)) {
      const by = Math.min(0.45 * wide - 0.02 - wide * 0.015, one.long / 2); p.x += one.ix * by; p.z += one.iz * by;
    }
    // Close under a roof the sun does not reach it: one bright side would look like a slit in the wall.
    const dim = a.floors.some((f) => { const h = f.p.reduce((q, c) => q + c[2], 0) / f.p.length; return h > p.y0 + 2.5 && h < p.y0 + 5 && over(f, p.x, p.z); }) ? DIM : undefined;
    // In the shade or not, but the whole of it: a pier that is dark below and bright above looks patched.
    const shaded = under(p.x, p.y0, p.z) && (m < 2 || under(p.x, p.y1 - 4, p.z));
    for (let k = 0; k < m;) {
      const simple = (q: number): boolean => m - q > 3 || !close(p.x, p.y0 + (q + 0.5) * high / m, p.z, 0, 0), deep = k + 3 <= m && simple(k) && simple(k + 1) && simple(k + 2) ? 3 : 1; put(simple(k) ? plain(kit.pier) : kit.pier, p.x, p.y0 + k * high / m, p.z, p.turn + (k % 2) * 180, [wide + (k % 2) * 0.012, high / m / 4 * deep + (k + deep < m ? LAP : 0), wide + (k % 2) * 0.012], dim, 0, shaded); k += deep;
    }
  }
  // Heaps of crates: as many as fit side by side, behind and on each other.
  if (made(kit.crates)) for (const w of a.walls) { yield;
    if (w.look !== 'crate' || w.door) continue; const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], long = Math.hypot(dx, dz), n = times(long, 2.6), m = times(w.y1 - w.y0, 1.5), r = times(w.t, 1.6); if (!n || !m || !r) continue;
    const turn = Math.atan2(-dz, dx) * DEG, nx = -dz / long, nz = dx / long;
    for (let i = 0; i < n; i++) for (let k = 0; k < m; k++) for (let q = 0; q < r; q++) {
      const u = (i + 0.5) / n, v = ((q + 0.5) / r - 0.5) * w.t; put(kit.crates, w.a[0] + dx * u + nx * v, w.y0 + k * (w.y1 - w.y0) / m, w.a[1] + dz * u + nz * v, turn + ((i + k + q) % 2) * 180, [long / n / 2.6, (w.y1 - w.y0) / m / 1.5, w.t / r / 1.64]);
    }
    out.gone.add(w);
  }
  for (const [kind, x, y, z, yaw, size] of a.tufts ?? []) { yield; put('p-tuft-' + kind, x, y, z, yaw, [size, size, size], undefined, 0); }
  for (const q of a.props) { yield; const p = { ...q, model: kit.props?.[q.model] ?? q.model }; if (MODELS[p.model] && p.model !== 'p-highpan' && !(p.model === SLAB.part && a.doors.some((d) => d.id === SLAB.door))) put(p.model, p.at[0], p.at[1], p.at[2], p.yaw ?? 0, Array.isArray(p.scale) ? p.scale : /^p-(pad|tuft)-/.test(p.model) ? [p.scale ?? 1, p.scale ?? 1, p.scale ?? 1] : [1, 1, 1], undefined, p.lean ?? 0); if (p.tint && MODELS[p.model]) (out.parts[out.parts.length - 1].part as { color?: string }).color = p.tint; }
  // No two clocks tell the same time.
  let clocks = 0; for (const { part } of out.parts) { const p = part as { name: string }; if (p.name === 'p-clock') { const c = ' bcdefghi'[clocks++ % 9]; if (c !== ' ' && made('p-clock-' + c)) p.name = 'p-clock-' + c; } }
  const w = kit.tips; if (w) for (const { x, z, part } of out.parts) { const p = part as { name: string; at: [number, number, number]; turn: [number, number, number] }; if (/^p-chair(-far)?$/.test(p.name) && !p.turn[2] && !(x > w[0] && x < w[2] && z > w[1] && z < w[3])) { p.turn = [22, p.turn[1], p.turn[2]]; p.at = [p.at[0], p.at[1] - 0.05, p.at[2]]; } }
  if (kit.houses && made(kit.houses.post)) { const q = yield* houses(a, kit.houses, (name, x, y, z, turn, scale) => { if (made(name)) put(name, x, y, z, turn, scale); }); for (const w of q.gone) out.gone.add(w); out.more.push(...q.more); }
  yield; unglued(out.parts); yield;
  // Only now is it settled how thick each piece is: a thin one across, leaning with it, shuts the open end.
  for (const [p, d] of blunt) {
    const yaw = p.turn[1] / DEG, lean = p.turn[2] / DEG, l = (p.scale[0] * 2 + 0.0006) * d, at: [number, number, number] = [p.at[0] + Math.cos(yaw) * Math.cos(lean) * l, p.at[1] + Math.sin(lean) * l, p.at[2] - Math.sin(yaw) * Math.cos(lean) * l];
    const cap: Part = { kind: 'glb', name: plain(p.name), at, turn: [-p.turn[2], p.turn[1] + 90, 0], scale: [p.scale[2] * 0.5 / 4 * 1.001, p.scale[1], 0.002], ...(p.color ? { color: p.color } : {}) }; shuts.set(cap, d); out.parts.push({ x: at[0], z: at[2], part: cap });
  }
  yield; lays(a, out); yield;
  if (a.id === 'gate') for (const { part, pic } of [...out.parts.map((o) => ({ ...o, pic: '' })), ...out.faces]) { const p = part as { name?: string; color?: string }, q = pic || !/^p-(steps|low)/.test(p.name ?? '') ? inked(pic) : 0.94; if (q !== 1) p.color = dimmed(p.color ?? '#ffffff', q); }
  if (kit.tones) for (const { x, z, part, pic } of [...out.parts.map((o) => ({ ...o, pic: '' })), ...out.faces]) { const p = part as { at: [number, number, number]; color?: string }, q = tone(a, kit, x, p.at[1] + 1.5, z), t = pic && q < 1 ? 0.45 + 0.55 * q : q, up = /^p-steps/.test((part as { name?: string }).name ?? '') ? kit.climbs?.find((c) => Math.hypot(c.x - x, c.z - z) < 8 && p.at[1] > c.from && p.at[1] < c.to) : undefined; if (up) p.color = hex(up.light); else if (t !== 1) p.color = dimmed(p.color ?? '#ffffff', t); }
  return out;
}

/** How near pieces of one kind can run into each other. */
const REACH: Record<string, number> = { 'p-heap-top': 4.6, 'p-heap': 4.6, 'p-low': 4.2, 'p-parapet': 4.2, 'p-corner': 0.9 };
/** Where the face of a pier lies in the plane of the wall beside it. */
const FLUSH = [[0, -66.6], [-27.8, 26.8]];
/** Two faces in one plane flicker while one walks. Of pieces that run into each other every one stands a few millimetres off the others. */
function unglued(parts: Dressed['parts']): void {
  const done = new Map<string, { at: number[]; k: number }[]>();
  for (const { part } of parts) {
    const p = part as { name: string; at: [number, number, number]; scale: [number, number, number] }, n = p.name.replace(/-far$/, '').replace(/^p-heap-[bm]$/, 'p-heap'), reach = REACH[n];
    if (n === 'p-hoist' || n === 'p-knot' || n === 'p-hollow') p.at = [p.at[0], p.at[1] + 0.015, p.at[2]]; else if (n === 'p-arch') p.scale = [p.scale[0], p.scale[1], p.scale[2] * 1.03];
    if (!reach) continue;
    const before = done.get(n) ?? [], [x, y, z] = p.at, used = new Set(before.filter((q) => Math.abs(q.at[0] - x) < reach && Math.abs(q.at[2] - z) < reach && Math.abs(q.at[1] - y) < 12 && (n !== 'p-corner' || q.at[0] !== x || q.at[2] !== z)).map((q) => q.k));
    let k = n === 'p-corner' && FLUSH.some(([u, v]) => Math.hypot(u - x, v - z) < 1.2) || n === 'p-parapet' ? 1 : 0; while (used.has(k)) k++;
    before.push({ at: [x, y, z], k }); done.set(n, before); if (!k) continue;
    if (n === 'p-corner') p.scale = [p.scale[0] * (1 - k * 0.02), p.scale[1], p.scale[2] * (1 - k * 0.02)];
    else if (n === 'p-low' || n === 'p-parapet') { p.at = [x, y + k * 0.007, z]; p.scale = [p.scale[0], p.scale[1], p.scale[2] * (1 + k * 0.02)]; }
    else p.at = [x + k * 0.007, y - k * 0.007, z + k * 0.007];
  }
}

type Put = (name: string, x: number, y: number, z: number, turn: number, scale: [number, number, number], shade?: string, lean?: number, below?: boolean) => void;
/** Furniture, the walls of a shaft, and what else stands for a block of its own. */
function* furnish(a: Area, kit: Kit, out: Dressed, put: Put, under: (x: number, y: number, z: number) => boolean): Generator<void> {
  const angle = (p: number, q: number): number => Math.abs(((p - q) % 360 + 540) % 360 - 180);
  for (const [name, x, y, z, turn, high] of kit.set ?? []) if (made(name)) put(name, x, y, z, turn, [1, high ?? 1, 1]);
  for (const s of kit.stands ?? []) if (made(s.name)) {
    put(s.name, ...s.at, s.yaw, s.scale ?? [1, 1, 1]); const near = (x: number, z: number): boolean => Math.hypot(x - s.at[0], z - s.at[2]) < s.r;
    for (const w of a.walls) if (!w.door && s.looks.includes(w.look) && (!s.y || Math.abs(w.y0 - s.at[1]) < 1) && near((w.a[0] + w.b[0]) / 2, (w.a[1] + w.b[1]) / 2)) out.gone.add(w);
    for (const f of a.floors) if (s.looks.includes(f.look) && near(f.p.reduce((n, c) => n + c[0], 0) / f.p.length, f.p.reduce((n, c) => n + c[1], 0) / f.p.length)) out.gone.add(f);
  }
  if (kit.cord && made(kit.cord.name)) for (const f of a.floors) if (f.look === kit.cord.look && f.p.length === 4) {
    const m = (i: number, k: number): [number, number] => [(f.p[i][0] + f.p[k][0]) / 2, (f.p[i][1] + f.p[k][1]) / 2], e = Math.hypot(f.p[0][0] - f.p[1][0], f.p[0][1] - f.p[1][1]) > Math.hypot(f.p[1][0] - f.p[2][0], f.p[1][1] - f.p[2][1]), [p, q] = e ? [m(0, 3), m(1, 2)] : [m(0, 1), m(2, 3)], long = Math.hypot(q[0] - p[0], q[1] - p[1]), n = times(long, 4); if (!n) continue;
    for (let i = 0; i < n; i++) put(kit.cord.name, p[0] + (q[0] - p[0]) * (i + 0.5) / n, f.p[0][2] - (f.thick ?? 0.05), p[1] + (q[1] - p[1]) * (i + 0.5) / n, Math.atan2(-(q[1] - p[1]), q[0] - p[0]) * DEG, [long / n / 4, 0.6, 0.6]); out.gone.add(f);
  }
  // What hangs from a roof hangs straight: a rope and the weight below it are one lamp.
  if (made(kit.hangs)) for (const w of a.walls) if (w.look === 'rope' && w.y1 - w.y0 > 4 && w.y1 - w.y0 < 8) {
    const x = (w.a[0] + w.b[0]) / 2, z = (w.a[1] + w.b[1]) / 2, l = a.walls.find((o) => o.look === 'lead' && !o.door && Math.hypot((o.a[0] + o.b[0]) / 2 - x, (o.a[1] + o.b[1]) / 2 - z) < 0.2 && Math.abs(o.y1 - w.y0) < 0.2); if (!l) continue;
    put(kit.hangs, x, l.y0, z, 0, [1, 1, 1]); out.gone.add(l); out.body.set(w, { ...w, y0: l.y0 + 2.18 });
  }
  // A frame leans as the floor does that it was built on.
  if (made(kit.frame)) for (const f of a.floors) {
    const b = f.look === 'beam' ? box(f) : null; if (!b) continue; const wide = Math.max(b.x1 - b.x0, b.z1 - b.z0), flat = b.x1 - b.x0 > b.z1 - b.z0; if (Math.abs(wide - 5) > 0.3) continue;
    const y = level(f, (b.x0 + b.x1) / 2, (b.z0 + b.z1) / 2), up = flat ? level(f, b.x1, b.z0) - level(f, b.x0, b.z0) : 0, x = (b.x0 + b.x1) / 2, z = (b.z0 + b.z1) / 2; put(kit.frame, x, y - 3.65, z, flat ? 0 : 90, [wide / 5, 1, 1], undefined, Math.atan2(up, wide) * DEG); out.gone.add(f);
    for (const w of a.walls) if (w.look === 'beam' && w.y1 - w.y0 > 3 && w.y1 - w.y0 < 4 && Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) < 1 && w.a[0] > b.x0 - 0.3 && w.a[0] < b.x1 + 0.3 && w.a[1] > b.z0 - 0.3 && w.a[1] < b.z1 + 0.3 && Math.abs(w.y1 - y) < 1) out.gone.add(w);
  }
  const piled = (w: Wall): boolean => w.look === 'heap' || (!!kit.heap?.also?.includes(w.look) && w.y0 > -0.5 && w.y1 - w.y0 > 3), heaps = a.walls.filter(piled);
  /** Whether anybody comes close enough to see more than the simple form. */
  const paths = a.floors.filter((f) => f.look !== 'unseen').map((f) => { const q = (i: number): number[] => f.p.map((c) => c[i]); return { x0: Math.min(...q(0)), x1: Math.max(...q(0)), z0: Math.min(...q(1)), z1: Math.max(...q(1)), y0: Math.min(...q(2)), y1: Math.max(...q(2)) }; });
  const nigh = (x: number, y: number, z: number, nx = 0, nz = 0): boolean => paths.some((f) => y > f.y0 - 3 && y < f.y1 + 2.4 && Math.hypot(Math.max(f.x0 - x, 0, x - f.x1), Math.max(f.z0 - z, 0, z - f.z1)) < 6 && (!(nx || nz) || (nx > 0 ? f.x1 - x : x - f.x0) * Math.abs(nx) + (nz > 0 ? f.z1 - z : z - f.z0) * Math.abs(nz) > 0.4));
  for (const w of a.walls) { yield;
    if (w.door || out.gone.has(w) || out.body.has(w)) continue; const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], long = Math.hypot(dx, dz) || 1, ux = dx / long, uz = dz / long, nx = -uz, nz = ux, turn = Math.atan2(-dz, dx) * DEG, all = w.y1 - w.y0, x = (w.a[0] + w.b[0]) / 2, z = (w.a[1] + w.b[1]) / 2;
    const pole = kit.pole; if (pole && w.look === pole.look && made(pole.mid) && made(pole.tip)) { const n = Math.round((all - pole.foot) / pole.high), k = (all - pole.foot) / n / pole.high, c = pole.bright ? '#ffffff' : undefined; const s = pole.wide ?? 1; put(pole.tip, x, w.y0, z, 0, [s, 1, s], pole.tint ?? c); for (let i = 0; i < n; i++) put(i > 5 ? plain(pole.mid) : pole.mid, x, w.y0 + pole.foot + i * pole.high * k, z, 0, [s, k, s], c); out.gone.add(w); continue; }

    const skin = kit.skin?.[w.look]; if (skin?.laid && Math.hypot(x - skin.at[0], z - skin.at[1]) <= skin.out) continue; if (skin && skin.mid.every(made)) {
      const outer = Math.hypot(x - skin.at[0], z - skin.at[1]) > skin.out, side = ((skin.at[0] - x) * nx + (skin.at[1] - z) * nz > 0) !== outer ? 1 : -1, size = outer ? skin.big : 1, n = Math.max(1, Math.round(long / skin.wide / size)), m = Math.max(1, Math.round(all / skin.high / size)); if (long / n / skin.wide / size < 0.25) continue;
      const off = w.t / 2 * side, back = 0.05;
      for (let i = 0; i < n; i++) for (let k = 0; k < m; k++) {
        // Turned over by a number that has nothing to do with rows, so that no pattern shows. The hollow of the second one is pressed flat.
        const u = (i + 0.5) / n, pick = (i * 7 + k * 11 + Math.round(x + z)) % 9 === 4 && !outer ? 1 : 0, name = skin.mid[pick] ?? skin.mid[0];
        put(name, w.a[0] + dx * u + nx * off, w.y0 + k * all / m, w.a[1] + dz * u + nz * off, turn + (side > 0 ? 0 : 180), [long / n / skin.wide, all / m / skin.high, pick ? 0.16 : 1], undefined, 0, false);
      }
      out.body.set(w, { ...w, a: [w.a[0] - nx * back / 2 * side, w.a[1] - nz * back / 2 * side], b: [w.b[0] - nx * back / 2 * side, w.b[1] - nz * back / 2 * side], t: w.t - back }); continue;
    }

    if (piled(w) && kit.heap && made(kit.heap.face) && made(kit.heap.top)) {
      // Under a floor it ends straight; in the open its upper edge is furniture that lies as it fell.
      const open = !a.floors.some((f) => over(f, x, z) && f.p.every((c) => c[2] > w.y1 - 0.8)) && all > 2, cap = open && !heaps.some((o) => o !== w && o.y1 > w.y1 + 1 && Math.abs(o.y0 - w.y1) < 1.2 && apart(o, x, z) < o.t / 2 + 0.1 && ((x - o.a[0]) * (x - o.b[0]) + (z - o.a[1]) * (z - o.b[1])) < 0) ? Math.min(1, all / 4) : 0, high = all - cap * 1.2, m = Math.max(1, Math.round(high / 3)), deep = 0.7;
      const inside = (px: number, py: number, pz: number): boolean => heaps.some((o) => o !== w && o.y0 < py && o.y1 > py + 0.5 && apart(o, px, pz) < o.t / 2 && ((px - o.a[0]) * (px - o.b[0]) + (pz - o.a[1]) * (pz - o.b[1])) < 0);
      const piles = [kit.heap.face, ...(kit.heap.other ?? []).filter(made)];
      for (const [side, size, off, ax, az, ox, oz] of [[0, long, w.t / 2, ux, uz, nx, nz], [180, long, w.t / 2, ux, uz, -nx, -nz], [90, w.t, long / 2, nx, nz, ux, uz], [-90, w.t, long / 2, nx, nz, -ux, -uz]] as const) {
        if (size < 0.5) continue; const wide = size + 0.36, n = Math.max(1, Math.round(wide / 4)), over = (wide + 0.7) / wide;
        for (let i = 0; i < n; i++) {
          const u = ((i + 0.5) / n - 0.5) * wide, px = x + ax * u + ox * off, pz = z + az * u + oz * off;
          // Neither beside nor above a piece lies the same one the same way up, and the rows are not level from one to the next.
          const seed = Math.abs(Math.round(x * 3 + z)) + Math.round(side / 90) + 1, row = (k: number): number => w.y0 + (k + (k > 0 && k < m ? ((i + seed) % 2 ? 0.14 : -0.14) : 0)) * high / m;
          for (let k = 0; k < m; k++) { const y = row(k), y1 = row(k + 1), way = (i * 2 + k * 5 + seed) % (piles.length * 2); if ([-0.35, 0, 0.35].some((e) => !inside(px + ox * 0.4 + ax * e * wide / n, y + high / m / 2, pz + oz * 0.4 + az * e * wide / n))) { const face = piles[way % piles.length], over = way >= piles.length; put(nigh(px, y, pz, ox, oz) ? face : plain(face), px, over ? y1 : y, pz, turn + side, [wide / n / 4 * (((i + k) % 2) || side % 180 ? 1 : 1.004), (y1 - y) / 3, deep], undefined, over ? 180 : 0); } }
          if (cap) for (let q = 0, r = side % 180 ? 1 : Math.max(1, Math.round(w.t / 2 / 1.2)); q < r; q++) { const inn = side % 180 ? 0 : w.t / 2 / r, back = q * inn; put(q || !nigh(px, w.y1, pz, ox, oz) ? plain(kit.heap.top) : kit.heap.top, px + ax * u * (over - 1) - ox * back, w.y0 + high - (0.12 + ((i * 5 + q * 3) % 4) * 0.05) * cap, pz + az * u * (over - 1) - oz * back, turn + side, [wide * over / n / 4, cap, side % 180 ? 0.7 : Math.max(0.3, inn / 1.2)]); }
        }
      }
      const crests = (kit.heap.crests ?? []).filter(made); if (cap && crests.length) for (const side of w.t > 1.6 ? [1, -1] : [1]) for (let u = 2.5 + Math.abs(Math.round(x + z)) % 4, c = side + 1; u < long - 1; u += 9 + (c * 5) % 4, c++) {
        const px = w.a[0] + ux * u + nx * side * (w.t / 2 - 0.35), pz = w.a[1] + uz * u + nz * side * (w.t / 2 - 0.35); if (a.floors.some((f) => f.look !== 'unseen' && [0, 1, 2, 3].some((q) => over(f, px + [1.2, -1.2, 0, 0][q], pz + [0, 0, 1.2, -1.2][q])) && Math.abs(f.p.reduce((q, c) => q + c[2], 0) / f.p.length - w.y1) < 2)) continue;
        put(nigh(px, w.y1, pz) ? crests[c % crests.length] : plain(crests[c % crests.length]), px, w.y1 - 0.95, pz, turn + (side > 0 ? 0 : 180) + ((c * 37) % 50) - 25, [1, 1, 1]);
      }
      out.body.set(w, { ...w, y1: w.y0 + high + 0.1 * cap - 0.04, t: Math.max(0.1, w.t - 0.06), a: [w.a[0] + ux * 0.03, w.a[1] + uz * 0.03], b: [w.b[0] - ux * 0.03, w.b[1] - uz * 0.03] }); continue;
    }

    const list = [kit.things?.[w.look] ?? []].flat().filter((o) => made(o.name)); if (!list.length) continue;
    // A flat thing that stands on its end shows its underside.
    const flat = list.find((o) => o.size[1] < o.size[0] * 0.4); if (flat && all > w.t * 3 && !list.some((o) => o.walls && all > o.size[1] * 0.8 && long > o.size[0] * 0.8)) { const [fw, fh, fd] = flat.size, up = turn - 90; put(flat.name, x + Math.cos(up / DEG) * w.t / 2, w.y0 + all / 2, z - Math.sin(up / DEG) * w.t / 2, up, [all / fw, w.t / fh, long / fd], undefined, 90); out.gone.add(w); continue; }
    const far = (o: Single): number => Math.abs(Math.log(Math.max(long, w.t) / Math.max(o.size[0], o.size[2]))), q = list.find((o) => o.walls && all > o.size[1] * 0.8 && long > o.size[0] * 0.8) ?? list.filter((o) => !o.walls).reduce((m, o) => (far(o) < far(m) ? o : m));
    const [sw, sh, sd] = q.size, fits = (k: number, least = 0.4): boolean => k >= least && k <= 2.6;
    // What lies: a tall thing in a low, long block.
    if (sh > sw * 1.4 && !q.thin && all < long * 0.7) { if (fits(all / sw) && fits(long / sh) && fits(w.t / sd)) { put(q.name, x + ux * long / 2, w.y0 + all / 2, z + uz * long / 2, turn, [all / sw, long / sh, w.t / sd], undefined, 90); out.gone.add(w); } continue; }
    const strain = (l: number, t: number): number => Math.abs(Math.log(l / Math.max(1, Math.round(l / sw)) / sw)) + Math.abs(Math.log(t / sd)), cross = !q.thin && strain(w.t, long) < strain(long, w.t), l = cross ? w.t : long, t = cross ? long : w.t;
    const n = q.thin || all / sh > 1.5 ? 1 : Math.max(1, Math.round(l / sw)), kx = q.thin ? 1 : l / n / sw, ky = q.tall && all < sh ? 1 : all / sh, kz = q.thin ? 1 : t / sd; if (!fits(kx) || !fits(ky) || !fits(kz, 0.2)) continue;
    const base = turn + (cross ? 90 : 0) + (q.turn ?? 0), want = (kit.turned ?? []).find((c) => Math.hypot(c[0] - x, c[1] - z) < 1.2)?.[2], face = want !== undefined && angle(base, want) > 90 ? base + 180 : base, c = Math.cos(face / DEG), g = Math.sin(face / DEG), [fx, fy] = q.from ?? [0.5, 0];
    for (let i = 0; i < n; i++) { const u = ((i + fx) / n - 0.5) * l; const px = x + c * u, pz = z - g * u, o = kit.near?.find((o) => o.look === w.look && made(o.name) && a.foes.some((f) => f.kind === o.foe && Math.hypot(f.at[0] - px, f.at[2] - pz) < o.r)); put(o?.name ?? q.name, px, w.y0 + fy * all, pz, face + (o ? (Math.round(px * 7 + pz * 11) % 5) - 2 : 0), [kx, ky, kz], undefined, 0, under(x, w.y0, z)); }
    out.gone.add(w);
  }
  // The cord has its weight already.
  if ([kit.things?.rope ?? []].flat().some((o) => made(o.name))) for (const w of a.walls) if (w.look === 'lead' && !w.door && a.walls.some((o) => o.look === 'rope' && out.gone.has(o) && apart(o, (w.a[0] + w.b[0]) / 2, (w.a[1] + w.b[1]) / 2) < 0.2 && Math.abs(o.y0 - w.y1) < 0.2)) out.gone.add(w);
  // Where the map has the thing itself beside its block, one of the two is enough.
  for (const p of a.props) for (const w of a.walls) if (w.look === p.model.slice(2) && Math.hypot((w.a[0] + w.b[0]) / 2 - p.at[0], (w.a[1] + w.b[1]) / 2 - p.at[2]) < 0.3) { out.gone.add(w); if (MODELS[p.model]) out.parts = out.parts.filter((o) => !((o.part as { name: string }).name === p.model && Math.hypot(o.x - p.at[0], o.z - p.at[2]) < 0.3)); }
}


const wallpics = (a: Area) => WALLPICS[a.kit ?? a.id];
const hex = (v: number): string => { const h = Math.round(255 * Math.max(0, Math.min(1, v))).toString(16).padStart(2, '0'); return `#${h}${h}${h}`; };
/** How light a face stands to the sun: the shaded side is no darker than this share of the lit one. */
const SHADED = 0.6;
/** A weak light from the side the sun does not reach: there the painting is still seen. */
export const FILL = { at: [LIGHT.dir[0] * 1e4, LIGHT.dir[1] * 1e4, LIGHT.dir[2] * 1e4] as [number, number, number], color: '#ffffff', radius: 1e7, power: 0.25 };
/** Parts that keep their shape and take the new picture. */
function lays(a: Area, out: Dressed): void {
  const pics = wallpics(a)?.parts; if (!pics) return;
  out.parts = out.parts.filter((o) => { const p = o.part as { name: string }, pic = pics[p.name.replace(/^p-/, '').replace(/-far$/, '')]; if (pic) { const q = p as { color?: string; bright?: boolean }; if (q.color) { const v = parseInt(q.color.slice(1, 3), 16) / 255; q.color = hex(q.bright ? 0.56 + 0.44 * Math.max(0, (v - 0.36) / 0.64) : Math.max(v, 0.84)); } if (wallpics(a).gloom) q.color = dimmed(q.color ?? '#ffffff', 0.56);
      // Where so much stands close together, every other stone of a parapet has a whole edge.
      const face = asFace(o.part) as Part & { name: string }; if ((a.id === 'street' || a.id === 'foundry') && face.name === 'p-low' && Math.round(o.x / 3 + o.z / 3) % 2) face.name = 'p-low-far';
      out.faces.push({ ...o, pic, part: face }); } return !pic; });
}
/** Lead that has gone cold: at the foot of the walls it stopped in a bent, uneven edge, and its skin has a few shallow folds. Where it ran on into more lead there is no edge, and over a kerb it hangs down. `tone`: '-w' for the parts of a white pool. */
function cooled(a: Area, f: Floor, tone: string, out: Dressed): void {
  const xs = f.p.map((q) => q[0]), zs = f.p.map((q) => q[1]), y = f.p[0][2], x0 = Math.min(...xs), x1 = Math.max(...xs), z0 = Math.min(...zs), z1 = Math.max(...zs), wx = x1 - x0, wz = z1 - z0;
  if (f.p.length !== 4 || (f.thick ?? 0.4) < 0.5 || Math.min(wx, wz) < 2) return;
  // Down a slope it came in folds, and at the foot it ran on over the ground.
  if (f.p.some((q) => q[2] !== y)) {
    const low = Math.min(...f.p.map((q) => q[2])), high = Math.max(...f.p.map((q) => q[2])), foot = f.p.filter((q) => q[2] === low); if (foot.length !== 2 || high - low > 3) return;
    const x = (foot[0][0] + foot[1][0]) / 2, z = (foot[0][1] + foot[1][1]) / 2, dx = x - (x0 + x1) / 2, dz = z - (z0 + z1) / 2, run = Math.hypot(dx, dz) * 2, yaw = Math.atan2(dx, dz) * DEG, wide = Math.hypot(foot[0][0] - foot[1][0], foot[0][1] - foot[1][1]), tilt = Math.atan2(high - low, run) * DEG;
    const lay = (name: string, back: number, side: number, up: number, k: number, lean = 0): void => { const s = back / run, px = x - dx * 2 * s + dz / run * 2 * side, pz = z - dz * 2 * s - dx / run * 2 * side; out.faces.push({ x: px, z: pz, pic: 'whitelead', side: 'near', part: { kind: 'glb', name: name + tone, at: [px, low + (high - low) * s + up, pz], turn: [lean, yaw, 0], scale: [k, 1, lean ? k : 1], color: tone ? '#ffffff' : '#cecece' } }); };
    lay('p-spill', 0, 0, 0.004, wide / 6); lay('p-fold-a', run * 0.32, wide * 0.08, 0.014, wide / 8, tilt); lay('p-fold-b', run * 0.7, -wide * 0.1, 0.014, wide / 8, tilt); return;
  }
  // The big pool is seen from high above: the same, six times as large. The walls round it stand half a metre in it.
  const big = Math.max(wx, wz) > 50, size = big ? 6 : Math.min(wx, wz) > 20 ? 2 : 1, back = big ? 0.5 : 0, lay = (name: string, x: number, z: number, yaw: number, high: number, long: number, wide = size): void => { out.faces.push({ x, z, pic: 'whitelead', side: 'near', part: { kind: 'glb', name, at: [x, y + high, z], turn: [0, yaw, 0], scale: [long, size, wide], color: tone ? '#ffffff' : '#cecece' } }); };
  const runs = (x: number, z: number): Floor | undefined => a.floors.find((g) => g !== f && g.look === 'lead' && Math.abs(g.p[0][2] - y) < 0.3 && over(g, x, z));
  const dice = (px: number, pz: number, k: number, m: number): number => { const v = Math.sin(px * 12.9898 + pz * 78.233 + k * 37.719 + m * 4.7) * 43758.5453; return v - Math.floor(v); };
  // Along each side; `n` looks away from the wall.
  for (const [ax, az, ux, uz, long, nx, nz, yaw] of [[x0, z0, 1, 0, wx, 0, 1, 0], [x0, z1, 1, 0, wx, 0, -1, 180], [x0, z0, 0, 1, wz, 1, 0, 90], [x1, z0, 0, 1, wz, -1, 0, 270]]) {
    const n = Math.max(1, Math.round(long / size / 4)), part = long / n;
    for (let i = 0; i < n; i++) { const u = (i + 0.5) * part, x = ax + ux * u, z = az + uz * u; const near = [-0.3, 0, 0.3].map((k) => runs(x + ux * k * part - nx * 0.06, z + uz * k * part - nz * 0.06)).filter((g) => !!g); if (near.length) { if (near.length > 1 && near.every((g) => g.p[0][2] > y + 0.2)) lay('p-shore-k', x, z, yaw, 0, part / 4, 1); continue; } lay('p-shore-' + (big ? 'big' : 'abc'[Math.floor(dice(x, z, 1, 1) * 3)] + tone), x + nx * back, z + nz * back, yaw, ux ? 0.014 : 0.018, part / 4, Math.min(size, Math.min(wx, wz) / 4.2)); }
  }
  // The folds lie across the way it ran, which is the longer one.
  if (big) return; const nu = Math.floor(Math.max(wx, wz) / size / 5.5), nv = Math.max(1, Math.floor(Math.min(wx, wz) / size / 7)), way = wx > wz ? 90 : 0, k = Math.min(size, Math.min(wx, wz) / 8);
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) {
    const d = (q: number): number => dice(x0 + i, z0 + j, q, 5), u = (i + 0.3 + 0.4 * d(1)) / nu, v = (j + 0.4 + 0.2 * d(2)) / nv, x = x0 + wx * (way ? u : v), z = z0 + wz * (way ? v : u); 
    lay((d(3) < 0.5 ? 'p-fold-a' : 'p-fold-b') + tone, x, z, way + (d(5) - 0.5) * 40, 0.012, k, k);
  }
}
/** How far the two sides of a wall go on beyond each of its ends, to meet the sides of the walls it runs into there. `whole`: it is higher or lower than they are, and so it ends in a face of its own. */
interface Ends { a: [number, number]; b: [number, number]; whole: [boolean, boolean]; /** Another wall of the same height closes it. */ shut: [boolean, boolean]; /** Two rocks meet here on this side with an outer corner: the way the other one goes on. */ bend: ([number, number] | null)[][] }
/** So many metres from an outer corner the rock begins to turn. */
const BEND = 0.8;
export function endsOf(walls: Wall[], rock: (w: Wall) => boolean = () => false): Map<Wall, Ends> {
  const out = new Map<Wall, Ends>();
  walls.forEach((w, index) => {
    const long = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]); if (long < 0.05) return; const ux = (w.b[0] - w.a[0]) / long, uz = (w.b[1] - w.a[1]) / long, h = w.t / 2, r: Ends = { a: [0, 0], b: [0, 0], whole: [false, false], shut: [false, false], bend: [[null, null], [null, null]] };
    for (const i of [0, 1]) {
      const p = i ? w.b : w.a, o = i ? 1 : -1, ox = ux * o, oz = uz * o, e: [number, number] = i ? r.b : r.a, less: [number, number] = [0, 0]; let whole = false;
      walls.forEach((q, k) => {
        if (q === w || Math.min(q.y1, w.y1) - Math.max(q.y0, w.y0) < 0.5) return;
        const l = Math.hypot(q.b[0] - q.a[0], q.b[1] - q.a[1]), part = q.y1 < w.y1 - 0.02 || q.y0 > w.y0 + 0.3, far = part ? less : e; if (l < 0.05) return; let met = false;
        for (const [c, f] of [[q.a, q.b], [q.b, q.a]]) {
          const dx = (f[0] - c[0]) / l, dz = (f[1] - c[1]) / l, gx = c[0] - p[0], gz = c[1] - p[1], cross = dx * oz - dz * ox; if (Math.hypot(gx, gz) > h + q.t / 2 + 0.35) continue;
          if (Math.abs(cross) < 0.1) { const gap = gx * ox + gz * oz; if (dx * ox + dz * oz > 0 && k > index && gap > 0.005 && gap < 0.7 && Math.abs(gx * oz - gz * ox) < 0.3) { e[0] = Math.max(e[0], gap); e[1] = Math.max(e[1], gap); } continue; }
          // It goes on past the other one: no corner, but an end that shows.
          if (-(gx * ox + gz * oz) > q.t / 2 + 0.02) continue;
          met = true;
          for (const j of [0, 1]) {
            // This side, and the side of the other wall that it meets: outside with outside, inside with inside.
            const mx = j ? uz : -uz, mz = j ? -ux : ux, outer = mx * dx + mz * dz < 0; let qx = -dz, qz = dx; if ((qx * -ox + qz * -oz < 0) !== outer) { qx = -qx; qz = -qz; }
            const tx = gx + qx * q.t / 2 - mx * h, tz = gz + qz * q.t / 2 - mz * h, k = (tx * dz - tz * dx) / (ox * dz - oz * dx); if (k > 0.004 && k < 1.8 && (tx - ox * k) * dx + (tz - oz * k) * dz < 1.2) { far[j] = Math.max(far[j], outer ? k : k + 0.02); if (outer && Math.abs(cross) > 0.35 && long > 2.6 && l > 2.6 && Math.abs(q.y1 - w.y1) < 0.2 && Math.abs(q.y0 - w.y0) < 0.3 && rock(q) && rock(w)) r.bend[i][j] = [dx, dz]; }
          }
          if (part) whole = true; else r.shut[i] = true;
        }
        // It ends a little before another one that goes past.
        if (!met) { const dx = (q.b[0] - q.a[0]) / l, dz = (q.b[1] - q.a[1]) / l, cross = Math.abs(dx * oz - dz * ox), off = apart(q, p[0], p[1]) - q.t / 2; if (cross > 0.4 && off > 0.004 && off < 0.35 && apart(q, p[0] + ox * 0.4, p[1] + oz * 0.4) < q.t / 2 + off) { const k = off / cross + 0.02; e[0] = Math.max(e[0], k); e[1] = Math.max(e[1], k); } }
      });
      // Where one of its own height shuts it, the lower ones do not count.
      if (whole && !r.shut[i]) { r.bend[i] = [null, null]; e[0] = e[1] = Math.max(...e, ...less); r.whole[i] = e[0] > 0 && !r.shut[i]; }
    }
    out.set(w, r);
  });
  return out;
}
/** The pieces that shut an open end, and which way they look (1: the way they are turned). */
const shuts = new WeakMap<Part, number>();
/** Such a piece as one face, dark at its foot; anything else as it is. Low walls are 1.4 high, 0.3 of it below their foot. */
function asFace(part: Part): Part {
  const d = shuts.get(part); if (!d || part.kind !== 'glb') return part;
  const [x, y, z] = part.at!, [tilt, yaw] = part.turn!, s = part.scale as [number, number, number], low = -0.3 * s[1], t = tilt / DEG, f = yaw / DEG;
  return { ...part, name: 'p-face-0011', at: [x + low * Math.sin(t) * Math.sin(f), y + low * Math.cos(t), z + low * Math.sin(t) * Math.cos(f)], turn: [tilt * d, yaw + (d > 0 ? 0 : 180), part.turn![2] * d], scale: [s[0] * 4, s[1] * 1.4, 1] };
}

/** Whether a point lies in a wall as one looks down on it: not beyond its ends. */
function within(w: Wall, x: number, z: number): boolean {
  const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], l = Math.hypot(dx, dz) || 1, u = ((x - w.a[0]) * dx + (z - w.a[1]) * dz) / l; return u >= 0 && u <= l && Math.abs((x - w.a[0]) * dz - (z - w.a[1]) * dx) / l < w.t / 2;
}

/** The dark strip at the foot of a wall (art/joints.py): how high it is, how light its upper edge, and how light a dark corner of a face is. */
const FOOT = 0.5, TOP = 0.559, SHADOW = 0.375;
/** A wall as flat faces: dark at its foot, in its corners and under what covers it, lighter in between. */
/** Over the rooms of the street: boards on beams instead of the underside of whatever is walked on above. */
function ceilings(a: Area, out: Dressed): void {
  const floors = a.floors.filter((f) => !f.door && f.look !== 'unseen'), flat = (f: Area['floors'][0]): number | null => (f.p.every((c) => Math.abs(c[2] - f.p[0][2]) < 0.01) ? f.p[0][2] : null);
  for (const f of floors) {
    const b = box(f), y = flat(f); if (!b || y === null || f.look === 'planks' || f.bears !== undefined || f.layer) continue;
    const wide = b.x1 - b.x0, deep = b.z1 - b.z0, foot = y - (f.thick ?? 0.4) - 0.004; if (wide < 1.6 || deep < 1.6 || (f.thick ?? 0.4) < 0.15) continue;
    if (![0.2, 0.5, 0.8].some((u) => [0.2, 0.5, 0.8].some((v) => { const x = b.x0 + wide * u, z = b.z0 + deep * v; return floors.some((g) => g !== f && over(g, x, z) && foot - ground(g, x, z) > 2 && foot - ground(g, x, z) < 6); }))) continue;
    const n = Math.max(1, Math.round(wide / 4.4)), z = (b.z0 + b.z1) / 2;
    for (let i = 0; i < n; i++) { const x = b.x0 + (i + 0.5) * wide / n; out.faces.push({ x, z, pic: 'planks', look: 'beam', part: { kind: 'glb', name: 'p-ceiling', at: [x, foot, z], turn: [0, 0, 0], scale: [wide / n / 4 - 0.002, 1, deep - 0.01] } });
      // The beams are the timbers of the houses' fronts, laid on their backs.
      const m = Math.max(1, Math.round(deep / 4)); for (const u of [-1.33, 0, 1.33]) for (let k = 0; k < m; k++) { const bx = x + u * wide / n / 4 + 0.12, bz = b.z0 + (k + 0.5) * deep / m; out.parts.push({ x: bx, z: bz, part: { kind: 'glb', name: 'p-tie', at: [bx, foot + 0.01, bz], turn: [90, k % 2 ? 90 : -90, 0], scale: [deep / m / 3 + 0.004, 1, 2.7 + k % 2 * 0.1], bright: true, color: '#b4b4b4' } }); if (k % 2) out.parts[out.parts.length - 1].part.at![0] -= 0.24; } }
  }
}

/** Old felt lies thick and dark on the iron, and its edges have curled up: from afar one sees where it is soft. */
function felts(a: Area, out: Dressed): void {
  for (const f of a.floors) if (f.look === 'felt') f.p.forEach((c, i) => {
    const d = f.p[(i + 1) % f.p.length], long = Math.hypot(d[0] - c[0], d[1] - c[1]), n = Math.max(1, Math.round(long / 2.4)), yaw = Math.atan2(-(d[1] - c[1]), d[0] - c[0]) * DEG, mid = f.p.reduce((s, q) => [s[0] + q[0] / f.p.length, s[1] + q[1] / f.p.length], [0, 0]);
    for (let k = 0; k < n; k++) {
      const u = (k + 0.5) / n, x = c[0] + (d[0] - c[0]) * u, z = c[1] + (d[1] - c[1]) * u, v = Math.sin((x * 3.1 + z) * 12.9898) * 43758.5453, die = v - Math.floor(v), side = Math.sin(yaw / DEG) * (mid[0] - x) + Math.cos(yaw / DEG) * (mid[1] - z) > 0 ? 0 : 180;
      out.faces.push({ x: mid[0], z: mid[1], pic: 'earth', look: 'felt', part: { kind: 'glb', name: 'p-roll', at: [x, c[2] - 0.004 + (k % 2) * 0.003, z], turn: [0, yaw + side + (die - 0.5) * 2, 0], scale: [long / n - 0.02 + (k % 2) * 0.05, 0.75 + 0.6 * die, 0.9 + 0.7 * die] } });
    }
  });
}
/** The scale of the needle, high on the wall across from the gate: a bow cut into the stone and blackened, with its strokes. The nought, the long stroke, is where the needle ought to stand; it does not. */
function dial(out: Dressed): void {
  const ROUND = 25, MID = 58.6, Z = 19.95, NOUGHT = 5, cut = (deg: number, r: number, wide: number, high: number, off: number): void => {
    const x = Math.sin(deg / DEG) * r, y = MID - Math.cos(deg / DEG) * r; out.faces.push({ x, z: Z, pic: 'oldstone', part: { kind: 'glb', name: 'p-face-1111', at: [x, y, Z - off], turn: [0, 180, deg], scale: [wide, high, 1], color: '#1b1916' } });
  };
  for (let i = -10; i <= 10; i++) { const five = (i - NOUGHT) % 5 === 0, [wide, high] = i === NOUGHT ? [0.62, 4.6] : five ? [0.36, 2.3] : [0.24, 1.3]; if (i < 10) cut(i * 3 + 1.5, ROUND, ROUND * 3 / DEG + 0.02, 0.26, 0); cut(i * 3, ROUND - 0.1, wide, high, 0.012); }
}
/** On the wall that one sees first when one comes in: a nought as tall as a man, struck out. Beside it an older one, half of it cut away again. */
function nought(a: Area, kit: Kit, out: Dressed): void {
  const X = 19.984, die = (n: number): number => { const v = Math.sin(n * 91.7) * 43758.5453; return v - Math.floor(v); };
  /** A cut from one point of the wall to another, z and y. */
  const cut = (z0: number, y0: number, z1: number, y1: number, wide: number, off: number, color: string): void => { out.faces.push({ x: X, z: (z0 + z1) / 2, pic: 'oldstone', part: { kind: 'glb', name: 'p-face-1111', at: [X - off, y0, z0], turn: [0, 270, Math.atan2(y1 - y0, z1 - z0) * DEG - 90], scale: [wide, Math.hypot(z1 - z0, y1 - y0) + wide * 0.3, 1], color: dimmed(color, 0.5 + 0.5 * tone(a, kit, X, y0, z0)) } }); };
  const ring = (z: number, y: number, w: number, h: number, thick: number, color: string, keeps: (i: number) => boolean): void => { const p = (i: number): [number, number] => { const t = i / 14 * Math.PI * 2, k = 1 + 0.06 * Math.sin(3 * t + 1); return [z + Math.sin(t) * w * k, y + Math.cos(t) * h * k]; }; for (let i = 0; i < 14; i++) if (keeps(i)) cut(...p(i), ...p(i + 1), thick * (0.75 + 0.5 * die(i + z)), 0.002 * (i % 2), color); };
  ring(-8.6, 25.72, 0.62, 0.94, 0.2, '#23201c', () => true); cut(-9.55, 24.72, -7.7, 26.86, 0.15, 0.006, '#1b1916');
  ring(-6.1, 25.5, 0.5, 0.78, 0.15, '#3a362f', (i) => i > 6 && i < 13);
  // Where it was cut away the stone is fresh.
  for (let i = 0; i < 11; i++) { const z = -6.15 + die(i + 3) * 0.75, y = 24.75 + i * 0.145, l = 0.3 + 0.25 * die(i + 9), t = 0.5 + die(i + 20) * 0.5; cut(z, y, z + l * Math.cos(t), y + l * Math.sin(t), 0.09 + 0.07 * die(i + 40), 0.002 * (i % 3), '#e6dfd2'); }
}
/** Each storey of the pillar was marked by its masons with rows of dark stones, one row more than the storey below. They took them for level: against the courses of the wall one sees how far each storey leans. */
function rows(a: Area, kit: Kit, out: Dressed): void {
  [41.6, 57, 77.6, 90.6].forEach((y, k) => { const lean = Math.tan((k + 1) / DEG); for (let i = 0; i <= k; i++) for (const [x, z, yaw] of [[0, 19.988, 180], [0, -19.988, 0], [-19.988, 0, 90], [19.988, 0, 270]]) {
    const at = y + i * 0.8 + x * lean; out.faces.push({ x, z, pic: 'oldstone', part: { kind: 'glb', name: 'p-face-1111', at: [x, at, z], turn: [0, yaw, x ? 0 : yaw ? k + 1 : -k - 1], scale: [39.9, 0.42, 1], color: dimmed('#736e65', 0.45 + 0.55 * tone(a, kit, x, at, z)) } });
  } });
}
/** The joints between the courses of oldstone.jpg, metres above a multiple of its five. */
const COURSES = [0.2, 0.86, 1.17, 2.07, 2.7, 3.09, 3.63, 3.98, 4.79];
/** Where masonry goes over into rock in one plane, whole stones of it reach over the rock, in some courses far and in some hardly: as if it had been built up against it. */
function* teeth(out: Dressed): Generator<void> {
  type Seen = { x: number; z: number; yaw: number; off: number; from: number; to: number; y0: number; y1: number; color?: string };
  const all: Record<string, Seen[]> = { oldstone: [], crag: [] };
  for (const q of out.faces) {
    const p = q.part; if (q.side === 'far' || !all[q.pic] || p.kind !== 'glb' || !p.name.startsWith('p-face-') || !p.at || p.turn?.[0]) continue;
    const yaw = p.turn?.[1] ?? 0, t = yaw / DEG, u = p.at[0] * Math.cos(t) - p.at[2] * Math.sin(t), [wide, high] = p.scale as [number, number, number]; all[q.pic].push({ x: p.at[0], z: p.at[2], yaw: ((yaw % 360) + 360) % 360, off: p.at[0] * Math.sin(t) + p.at[2] * Math.cos(t), from: u - wide / 2, to: u + wide / 2, y0: p.at[1], y1: p.at[1] + high, color: p.color });
  }
  for (const s of all.oldstone) for (const side of [-1, 1]) { yield;
    const end = side > 0 ? s.to : s.from, met = all.crag.filter((r) => Math.abs(r.yaw - s.yaw) < 1 && Math.abs(r.off - s.off) < 0.35 && Math.abs((side > 0 ? r.from : r.to) - end) < 0.7 && r.to - r.from > 0.9 && Math.min(r.y1, s.y1) - Math.max(r.y0, s.y0) > 0.4); if (!met.length) continue;
    const y0 = Math.max(s.y0, Math.min(...met.map((r) => r.y0))), y1 = Math.min(s.y1, Math.max(...met.map((r) => r.y1))), front = Math.max(s.off, ...met.map((r) => r.off)), t = s.yaw / DEG;
    for (let five = Math.floor(y0 / 5) * 5; five < y1; five += 5) COURSES.forEach((c, i) => {
      const low = Math.max(y0, five + c), top = Math.min(y1, five + (COURSES[i + 1] ?? 5 + COURSES[0])); if (top - low < 0.2) return;
      const v = Math.sin((five + c) * 12.9898 + end * 7.13) * 43758.5453, over = 0.12 + 0.75 * (v - Math.floor(v)), wide = over + 0.3; if (over < 0.36) return; const u = end + side * (over - 0.3) / 2, x = u * Math.cos(t) + front * Math.sin(t), z = -u * Math.sin(t) + front * Math.cos(t);
      out.faces.push({ x, z, pic: 'oldstone', side: 'near', part: { kind: 'glb', name: 'p-slab', at: [x, (low + top) / 2, z], turn: [0, s.yaw, 0], scale: [wide, top - low - 0.015, 0.06 + 0.05 * over], color: s.color } });
    });
  }
}

/** Each link of the chain has its own iron, from below: oily, eaten by rust, mended with boards, rubbed bright at the height of the shoulders, grey, rust under boards, and one that nobody has lived in yet. */
const LINK = ['#a09a90', '#cdb2a3', '#cfcbc3', '#968f86', '#b0b5b2', '#c3a596', '#e2d5cb'];
/** The height at which the lowest link ends, and how far apart the links are. */
const FLOOR0 = 4.9, STOREY = 23.8;
/** The round mouths in the walls of the chain: how far the wall is open to each side of the middle, how high, and the half axes of the hole. */
const MOUTHS: Record<string, { half: number; high: number; hole: [number, number] }> = { 'p-oval': { half: 5, high: 4.1, hole: [4.62, 1.9] }, 'p-round': { half: 2.4, high: 4.2, hole: [1.98, 1.98] } };
interface Mouth { x: number; y: number; z: number; half: number }
/** The wall is open there in a square, and the part is only the lip of the hole: what lies between them is wall too, as thick, in the same picture and tone. */
function mouths(a: Area, out: Dressed): Mouth[] {
  return a.props.filter((p) => MOUTHS[p.model]).map((p) => {
    const [x, y, z] = p.at, { half, high, hole: [w, h] } = MOUTHS[p.model], yaw = p.yaw ?? 0, mid = high / 2;
    const beside = out.faces.flatMap((q) => (q.pic === 'iron' && q.part.kind === 'glb' && q.part.name.startsWith('p-face-') && q.part.at && q.part.color && Math.abs(q.part.at[1] - y) < 4 && !q.part.turn?.[0] && Math.abs(Math.sin(((q.part.turn?.[1] ?? 0) - yaw) / DEG)) < 0.1 ? [{ d: Math.hypot(q.x - x, q.z - z), color: q.part.color }] : [])).sort((p, q) => p.d - q.d)[0];
    for (const up of [1, -1]) {
      const rim = Array.from({ length: 13 }, (_, i): [number, number] => { const t = Math.PI * (1 - i / 12); return [Math.cos(t) * w, mid + up * Math.sin(t) * h]; }), edge = up > 0 ? high : 0;
      out.faces.push({ x, z, pic: 'iron', part: { kind: 'plate', points: [...rim, [half, mid], [half, edge], [-half, edge], [-half, mid]], depth: 0.5, at: [x, y, z], turn: [0, yaw, 0], color: beside?.color ?? '#b0aca6' } });
    }
    return { x, y, z, half };
  });
}
/** Where a sheet of iron ends or turns, an upright stands on its edge, and a strip runs along under the ceiling: walls, door and ceiling do not simply run against each other. They are darker than the sheets: the plates' pattern runs on through them, and in the same tone they look like glass. */
function bound(a: Area, out: Dressed, round: Mouth[]): void {
  interface Post { x0: number; x1: number; z0: number; z1: number; y0: number; y1: number }
  const posts: Post[] = [], lay = (x: number, y: number, z: number, size: [number, number, number], yaw: number): void => { out.faces.push({ x, z, pic: 'iron', part: { kind: 'box', size, at: [x, y, z], turn: [0, yaw, 0], color: '#7f7a73' } }); };
  for (const w of a.walls) {
    const [ax, az] = w.a, [bx, bz] = w.b, long = Math.hypot(bx - ax, bz - az), high = w.y1 - w.y0; if (w.look !== 'iron' || w.door || w.t < 0.4 || w.t > 1 || long < 1 || high < 1.5) continue;
    lay((ax + bx) / 2, w.y1 - 0.16, (az + bz) / 2, [long, 0.26, w.t + 0.08], Math.atan2(az - bz, bx - ax) * DEG); if (high < 3) continue;
    for (const [x, z] of [w.a, w.b]) {
      // Beside a round mouth the wall runs on.
      if (round.some((m) => Math.abs(Math.hypot(x - m.x, z - m.z) - m.half) < 0.3 && w.y0 < m.y + 2 && w.y1 > m.y + 2)) continue;
      const p = posts.find((q) => x > q.x0 - 0.45 && x < q.x1 + 0.45 && z > q.z0 - 0.45 && z < q.z1 + 0.45 && w.y0 < q.y1 && w.y1 > q.y0);
      if (p) Object.assign(p, { x0: Math.min(p.x0, x), x1: Math.max(p.x1, x), z0: Math.min(p.z0, z), z1: Math.max(p.z1, z), y0: Math.min(p.y0, w.y0), y1: Math.max(p.y1, w.y1) }); else posts.push({ x0: x, x1: x, z0: z, z1: z, y0: w.y0, y1: w.y1 });
    }
  }
  // An upright through several links changes its iron where the walls do (irons).
  for (const p of posts) for (let y0 = p.y0; y0 < p.y1 - 0.01;) {
    const next = FLOOR0 + STOREY * (Math.floor((y0 - FLOOR0 + 0.3) / STOREY) + 1), y1 = next > p.y1 - 0.3 ? p.y1 : next;
    lay((p.x0 + p.x1) / 2, (y0 + y1) / 2, (p.z0 + p.z1) / 2, [p.x1 - p.x0 + 0.64, y1 - y0 - (y1 === p.y1 ? 0.04 : 0), p.z1 - p.z0 + 0.64], 0); y0 = y1;
  }
}
function irons(out: Dressed): void {
  const more: Dressed['faces'] = [], die = (n: number): number => { const v = Math.sin(n * 12.9898) * 43758.5453; return v - Math.floor(v); };
  // A wall that goes through several links is cut at every floor, so that the iron changes there and nowhere else.
  const cut = FLOOR0, up = STOREY, all: Dressed['faces'] = [];
  for (const q of out.faces) {
    const p = q.part; if (q.pic !== 'iron' || p.kind !== 'glb' || !/^p-face-[01]{4}$/.test(p.name) || !p.at || !p.scale || p.turn?.[0] || p.turn?.[2]) { all.push(q); continue; }
    const [x, y, z] = p.at, [wide, high] = p.scale as [number, number, number], c = p.name.slice(7), ends = [y]; for (let e = cut + up * Math.ceil((y - cut + 0.3) / up); e < y + high - 0.3; e += up) ends.push(e); ends.push(y + high);
    ends.slice(1).forEach((to, i) => all.push(ends.length === 2 ? q : { ...q, part: { ...p, name: 'p-face-' + (i < ends.length - 2 ? c[0] + c[1] + c[1] + c[0] : c[3] + c[2] + c[2] + c[3]), at: [x, ends[i], z], scale: [wide, to - ends[i], 1] } }));
  }
  out.faces.splice(0, out.faces.length, ...all);
  for (const q of out.faces) {
    const p = q.part; if (q.pic !== 'iron' || !('at' in p) || !p.at || !p.color) continue; const [x, y, z] = p.at, tall = p.kind === 'glb' && p.name.startsWith('p-face-') && !p.turn?.[0] ? (p.scale as [number, number, number])[1] : 0, k = Math.max(0, Math.min(6, Math.floor((y + tall / 2 - cut) / up))), was = p.color;
    p.color = '#' + [1, 3, 5].map((i) => Math.round(parseInt(was.slice(i, i + 2), 16) * parseInt(LINK[k].slice(i, i + 2), 16) / 255).toString(16).padStart(2, '0')).join('') + was.slice(7);
    if (q.side === 'far' || p.kind !== 'glb' || !p.name.startsWith('p-face-') || p.turn?.[0] || p.turn?.[2]) continue;
    const [wide, high] = p.scale as [number, number, number], yaw = p.turn?.[1] ?? 0, s = Math.sin(yaw / DEG), c = Math.cos(yaw / DEG), foot = (y - cut + 0.05) % up, on = (u: number, up: number, w: number, h: number, off: number, roll: number, pic: string, color: string): void => { const X = x + c * u + s * off, Z = z - s * u + c * off; more.push({ x: X, z: Z, pic, side: 'near', part: { kind: 'glb', name: 'p-face-1111', at: [X, y + up, Z], turn: [0, yaw, roll], scale: [w, h, 1], color } }); };
    const rub = ({ '0011': 'rub', '0010': 'rub-l', '0001': 'rub-r' } as Record<string, string>)[p.name.slice(7)];
    if (k === 3 && foot < 0.3 && wide > 0.8 && rub && Math.abs(high - 1.7) < 0.35) more.push({ x: x + s * 0.006, z: z + c * 0.006, pic: 'iron', side: 'near', part: { kind: 'glb', name: 'p-' + rub, at: [x + s * 0.006, y, z + c * 0.006], turn: [0, yaw, 0], scale: [wide, high / 1.7, 1], color: dimmed(p.color, 1.33) } });
    if (wide < 2.4 || high < 2.5 || foot > 2) continue;
    if (k === 2 || k === 5) { const n = Math.max(1, Math.floor(wide / 5)); for (let i = 0; i < n; i++) { const u = (i + 0.3 + 0.4 * die(x + z + i)) / n * wide - wide / 2, up = 0.8 - foot + die(z - x + i) * 1.4; for (let b = 0; b < 3; b++) if (Math.abs(u) < wide / 2 - 0.9) on(u + (die(i * 3 + b) - 0.5) * 0.2, up + b * 0.27, 1.3 + die(i + b * 7) * 0.4, 0.25, 0.012 + b * 0.003, (die(b + x) - 0.5) * 7, 'planks', dimmed(was, 0.85 + 0.2 * die(b + i))); } }
  }
  out.faces.push(...more);
}
/** The round frames of the high pan (docs/ARCHES.md): half the width and the height of the square hole they stand in, and the line under the middle of the ring: its middle and its half axes. */
const FRAMES: Record<string, { half: number; high: number; mid: number; line: [number, number]; blind?: boolean }> = { 'p-higharch': { half: 3.5, high: 8.4, mid: 4.9, line: [3.6, 3.6] }, 'p-highround': { half: 2.5, high: 5.9, mid: 2.95, line: [2.4, 2.85] }, 'p-highblind': { half: 2, high: 5, mid: 3, line: [1.8, 1.8], blind: true } };
/** How far the corners reach into the wall: edge to edge a line of light shows between them. */
const CORNER = 0.02;
/** Under a roof the frames are as light as the wall beside them, and as grey: their own picture is a little green. */
const RING = '#dadbdf';
/** The hole in the wall stays square, the part is only the ring of stones: the corners between them are wall, as thick, in its picture and tone. Behind a walled-up arch the wall is darker. */
function arches(a: Area, out: Dressed): void {
  for (const p of a.props) {
    const f = FRAMES[p.model]; if (!f) continue; const [x, y, z] = p.at, yaw = p.yaw ?? 0, [sx, sy] = Array.isArray(p.scale) ? p.scale : [p.scale ?? 1, p.scale ?? 1], { half, high, mid, line: [w, h] } = f;
    const beside = out.faces.flatMap((q) => (q.pic === 'white' && q.part.kind === 'glb' && q.part.name.startsWith('p-face-') && q.part.at && q.part.color && Math.abs(q.part.at[1] - y) < 6 && !q.part.turn?.[0] && Math.abs(Math.sin(((q.part.turn?.[1] ?? 0) - yaw) / DEG)) < 0.1 ? [{ d: Math.hypot(q.x - x, q.z - z), color: q.part.color }] : [])).sort((p, q) => p.d - q.d)[0]?.color ?? '#c8c6c2';
    const lay = (points: [number, number][], depth: number, off: number, color: string): void => { out.faces.push({ x, z, pic: 'white', part: { kind: 'plate', points: points.map(([u, v]) => [u * sx, v * sy]), depth, at: [x + Math.sin(yaw / DEG) * off, y, z + Math.cos(yaw / DEG) * off], turn: [0, yaw, 0], color } }); };
    if (f.blind) { lay([...Array.from({ length: 9 }, (_, i): [number, number] => { const t = Math.PI * i / 8; return [Math.cos(t) * w, mid + Math.sin(t) * h]; }), [-w, 0], [w, 0]], 0.03, 0.02, dimmed(beside, 0.62)); continue; }
    for (const side of [1, -1]) for (const up of mid * 2 > high + 0.1 ? [1] : [1, -1]) {
      const from = w > half ? Math.acos(half / w) : 0, to = mid + h > high ? Math.asin((high - mid) / h) : Math.PI / 2, edge = up > 0 ? high + CORNER : -CORNER, rim = half + CORNER;
      const arc = Array.from({ length: 5 }, (_, i): [number, number] => { const t = from + (to - from) * i / 4; return [side * Math.cos(t) * w, mid + up * Math.sin(t) * h]; });
      const all: [number, number][] = [...arc, ...(Math.abs(arc[4][1] - edge) > 0.02 ? [[arc[4][0], edge] as [number, number]] : []), [side * rim, edge], ...(Math.abs(Math.abs(arc[0][0]) - rim) > 0.001 ? [[side * rim, arc[0][1]] as [number, number]] : [])];
      lay(side * up > 0 ? all : all.reverse(), 0.79, 0, beside);
    }
  }
}
/** Sides of the houses on the pan that look into the narrow gaps between them, where nobody ever is and into which no window opens (looked for with rays from everywhere one can stand): which way they look, how far out they lie that way, from and to which height. They are drawn for whoever looks up from far off, and not from close by. */
const BURIED: [yaw: number, off: number, y0: number, y1: number][] = [[270, 290.4, 0, 999], [90, -294, 0, 999], [90, -293.6, 113, 152], [90, -293.6, 156, 999], [0, 20.4, 0, 145], [180, 20.4, 0, 150], [0, 4, 0, 999], [180, -2.8, 0, 999], [0, 12.8, 0, 999], [180, 12.8, 0, 999], [0, 14.4, 0, 999], [180, 6.4, 0, 999], [0, -7.6, 0, 999], [90, -257.2, 0, 999]];
/** The whitewashed walls of the city on the pan, where one walks beside them: the whitewash does not reach down to the floor, there the stones are bare; and at the height of the hands it is rubbed bright, in stretches. */
function limed(a: Area, out: Dressed): void {
  /** Whether one can walk along the foot of this piece of wall: there is a floor before it at that height, and no other wall right in front. */
  const beside = (x: number, y: number, z: number, s: number, c: number, wide: number): boolean => [-0.4, 0, 0.4].some((u) => {
    const at = (d: number): [number, number] => [x + s * d + c * u * wide, z + c * d - s * u * wide], [px, pz] = at(0.7), [qx, qz] = at(0.3);
    return a.floors.some((f) => f.look !== 'unseen' && over(f, px, pz) && Math.abs(ground(f, px, pz) - y) < 0.7) && !a.walls.some((w) => w.look !== 'unseen' && w.y0 < y + 0.6 && w.y1 > y + 1.5 && Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) > 1 && inside(w, qx, qz));
  });
  const inside = (w: Wall, x: number, z: number): boolean => { const l = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]), dx = (w.b[0] - w.a[0]) / l, dz = (w.b[1] - w.a[1]) / l, u = (x - w.a[0]) * dx + (z - w.a[1]) * dz; return u > 0 && u < l && Math.abs((x - w.a[0]) * -dz + (z - w.a[1]) * dx) < w.t / 2; };
  const more: Dressed['faces'] = [], WASH = 0.88, feet = new Map<string, { on: [number, number, string][]; y: number; yaw: number; off: number }>();
  for (const q of out.faces) {
    const p = q.part; if (q.pic !== 'white' || p.kind !== 'glb' || !/^p-(face|band)-/.test(p.name) || !p.at || !p.scale || !p.color) continue;
    const was = p.color, [x, y, z] = p.at, [wide, high] = p.scale as [number, number, number]; p.color = dimmed(was, WASH);
    const kind = ({ 'p-face-0011': '', 'p-face-0010': '-l', 'p-face-0001': '-r' } as Record<string, string>)[p.name]; if (kind === undefined || p.turn?.[0] || p.turn?.[2] || Math.abs(high - 1.7) > 0.35 || wide < 0.3) continue;
    const yaw = p.turn?.[1] ?? 0, s = Math.sin(yaw / DEG), c = Math.cos(yaw / DEG), die = (n: number): number => { const v = Math.sin(x * 12.9898 + z * 78.233 + yaw + n * 37.719) * 43758.5453; return v - Math.floor(v); };
    if (!beside(x, y, z, s, c, wide)) continue;
    if (wide > 1.2 && die(1) < 0.5) more.push({ x: x + s * 0.006, z: z + c * 0.006, pic: 'white', side: 'near', fine: true, part: { kind: 'glb', name: 'p-wipe' + kind, at: [x + s * 0.006, y, z + c * 0.006], turn: [0, yaw, 0], scale: [wide, high / 1.7, 1], color: dimmed(p.color, 1.14) } });
    if (y < 125) continue; // down at the winch it is dark, and nobody ever whitewashed there
    const u = x * c - z * s, off = x * s + z * c, key = [Math.round(yaw), off.toFixed(2), y.toFixed(1)].join(), own = feet.get(key) ?? { on: [], y, yaw, off }; feet.set(key, own); own.on.push([u - wide / 2, u + wide / 2, dimmed(was, 0.96)]);
  }
  // Where a wall is drawn in several pieces side by side, the stones run on through all of them.
  const stood: [yaw: number, off: number, y: number, u0: number, u1: number][] = [];
  for (const { on, y, yaw, off } of feet.values()) {
    const s = Math.sin(yaw / DEG), c = Math.cos(yaw / DEG), runs: [number, number, string][] = []; for (const q of on.sort((p, r) => p[0] - r[0])) { const l = runs[runs.length - 1]; if (l && q[0] < l[1] + 0.02) l[1] = Math.max(l[1], q[1]); else runs.push([...q]); }
    for (const [u0, u1, color] of runs) { const long = u1 - u0, n = Math.max(1, Math.round(long / 4.4)); if (long < 1.2) continue; stood.push([yaw, off, y, u0, u1]); for (let i = 0; i < n; i++) { const u = u0 + (i + 0.5) / n * long, x = c * u + s * off, z = c * off - s * u, d = Math.abs(Math.sin(x * 12.9898 + z * 78.233) * 43758.5453) % 1; more.push({ x, z, pic: 'whitestone', side: 'near', fine: true, part: { kind: 'glb', name: 'p-plinth-' + (d < 0.5 ? 'a' : 'b'), at: [x, y, z], turn: [0, yaw, 0], scale: [long / n, 0.85 + 0.3 * (d * 7 % 1), 1], color } }); } }
  }
  // The camera looks down on the wardrobes along the road, and under this sky their light boards on top do not belong to the black sides.
  for (const w of a.walls) if (w.look === 'wardrobe' && out.gone.has(w)) { const x = (w.a[0] + w.b[0]) / 2, z = (w.a[1] + w.b[1]) / 2; more.push({ x, z, pic: 'planks', side: 'near', part: { kind: 'glb', name: 'p-face-1111', at: [x + (w.b[1] - w.a[1]) / Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) * -w.t / 2, w.y1 + 0.006, z + (w.b[0] - w.a[0]) / Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) * w.t / 2], turn: [-90, Math.atan2(-(w.b[1] - w.a[1]), w.b[0] - w.a[0]) * DEG, 0], scale: [Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]), w.t, 1], color: '#6a6660' } }); }
  for (const q of out.faces) {
    const p = q.part; if (q.pic !== 'white' || q.side || p.kind !== 'glb' || !/^p-(face|band)-/.test(p.name) || !p.at || p.turn?.[0] || p.turn?.[2]) continue;
    const yaw = p.turn?.[1] ?? 0, [x, y, z] = p.at, off = x * Math.sin(yaw / DEG) + z * Math.cos(yaw / DEG);
    if (BURIED.some((b) => Math.abs(Math.sin((b[0] - yaw) / DEG / 2)) < 0.01 && Math.abs(b[1] - off) < 0.06 && y >= b[2] && y < b[3])) q.side = 'far';
  }
  // Behind them nobody sees the dark strip at the foot of the wall.
  out.faces = out.faces.filter(({ part: p }) => { if (p.kind !== 'glb' || !p.name.startsWith('p-band-') || !p.at) return true; const yaw = p.turn?.[1] ?? 0, s = Math.sin(yaw / DEG), c = Math.cos(yaw / DEG), [x, y, z] = p.at, u = x * c - z * s, off = x * s + z * c; return !stood.some((q) => Math.abs(q[1] - off) < 0.02 && u > q[3] && u < q[4] && Math.abs(q[2] - y) < 0.1 && Math.abs(q[0] - yaw) < 0.5); });
  out.faces.push(...more);
}
/** Open ground that goes up at its sides (Kit.banks): every corner of the walls there gets a row of points outwards, no two rows alike, and the skin between them is drawn. */
function* banks(a: Area, of: NonNullable<Kit['banks']>, out: Dressed): Generator<void> {
  const land = a.floors.filter((f) => f.p.length === 3 && !f.when && f.felt), rims = land.map((f) => ({ f, ...rimOf(f) })), on = (x: number, z: number): boolean => rims.some((r) => x >= r.x0 && x <= r.x1 && z >= r.z0 && z <= r.z1 && over(r.f, x, z)), points = land.flatMap((f) => f.p);
  const near = (x: number, z: number): [number, number, number] | null => { let best: [number, number, number] | null = null, d = 1.2; for (const p of points) { const q = Math.hypot(p[0] - x, p[1] - z); if (q < d) { d = q; best = p; } } return best; };
  const sides: { w: Wall; a: [number, number, number]; b: [number, number, number] }[] = []; for (const w of a.walls) if (w.look === of.look && w.t === of.t) { yield; const p = near(...w.a), q = near(...w.b); if (p && q && p !== q) sides.push({ w, a: p, b: q }); }
  const key = (p: [number, number, number]): string => `${p[0]},${p[1]}`, ways = new Map<string, [number, number]>(), edge = new Map<string, [number, number, number]>();
  for (const q of sides) { yield;
    const dx = q.b[0] - q.a[0], dz = q.b[1] - q.a[1], l = Math.hypot(dx, dz), mx = (q.a[0] + q.b[0]) / 2, mz = (q.a[1] + q.b[1]) / 2, s = on(mx - dz / l * 0.5, mz + dx / l * 0.5) ? -1 : 1;
    for (const p of [q.a, q.b]) { const n = ways.get(key(p)) ?? [0, 0]; ways.set(key(p), [n[0] - dz / l * s, n[1] + dx / l * s]); edge.set(key(p), p); }
  }
  const rim = [...edge.values()], rows = new Map<string, [number, number, number][]>();
  for (const [k, p] of edge) { yield;
    const n = ways.get(k)!, l = Math.hypot(...n) || 1, die = (i: number): number => { const v = Math.sin(p[0] * 12.9898 + p[1] * 78.233 + i * 37.7) * 43758.5453; return v - Math.floor(v); }; let last = 0;
    // On the inner side of a bend they stay so close that they do not lie on the ground across.
    let high = 0; rows.set(k, [p, ...of.steps.map(([d, up], i): [number, number, number] => { const before = last; for (let m = d * (0.85 + 0.3 * die(i)); m > Math.max(last, 0.4); m *= 0.8) { const x = p[0] + n[0] / l * m, z = p[1] + n[1] / l * m; if (rim.every((q) => Math.hypot(q[0] - x, q[1] - z) > m * 0.8) && !on(x, z)) { last = m; break; } } high = last > before ? Math.max(high, Math.min(up * (0.8 + 0.4 * die(i + 9)), high + (last - before) * 0.75)) : high; return [p[0] + n[0] / l * last, p[1] + n[1] / l * last, p[2] + high]; })]);
  }
  for (const q of sides) {
    out.gone.add(q.w); const l = rows.get(key(q.a))!, r = rows.get(key(q.b))!;
    of.steps.forEach(([, , look], i) => { for (const p of [[l[i], r[i], r[i + 1]], [l[i], r[i + 1], l[i + 1]]]) { const size = Math.hypot((p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[1][1] - p[0][1]) * (p[2][0] - p[0][0])); if (size > 0.05) out.more.push({ p, look, thick: 0.1 }); } });
    // Behind its crest it goes down again, or from across the land one would look in under it.
    const look = of.steps[of.steps.length - 1][2], [back, side] = [l, r].map((m): [number, number, number] => { const e = m[m.length - 1], o = m[0], d = Math.hypot(e[0] - o[0], e[1] - o[1]), k = Math.min(4, d * 0.4) / (d || 1); return [e[0] + (e[0] - o[0]) * k, e[1] + (e[1] - o[1]) * k, e[2] - Math.min(7, e[2] - o[2] + 1.5)]; }); if (Math.min(...[l, r].map((m) => Math.hypot(m[m.length - 1][0] - m[0][0], m[m.length - 1][1] - m[0][1]))) > 1) out.more.push({ p: [l[l.length - 1], r[r.length - 1], side], look, thick: 0.1 }, { p: [l[l.length - 1], side, back], look, thick: 0.1 });
  }
}

function* flats(a: Area, kit: Kit, out: Dressed, under: (x: number, y: number, z: number) => boolean): Generator<void> {
  if (wallpics(a)?.gloom) for (const f of a.floors) if (f.look === 'lead') cooled(a, f, kit.tints?.lead ? '' : '-w', out);
  if (a.id === 'street') ceilings(a, out);
  if (a.id === 'pillar') { nought(a, kit, out); dial(out); rows(a, kit, out); }
  if (kit.tints?.felt) felts(a, out);
  if (kit.banks) yield* banks(a, kit.banks, out);
  const pics = wallpics(a)?.looks, { hewn, gloom, rubbed } = wallpics(a) ?? {};
  if (a.id === 'street') out.faces.push(...yield* joints(a, a.walls.filter((w) => !w.door && (w.look === 'house' || w.look === 'wall') && w.y1 - w.y0 > 1.5).flatMap((w) => {
    const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], l = Math.hypot(dx, dz); if (l < 1) return [];
    return [1, -1].map((k): Side => { const n: [number, number] = [-dz / l * k, dx / l * k], at = (p: [number, number]): [number, number] => [p[0] + n[0] * w.t / 2, p[1] + n[1] * w.t / 2]; return { w, main: true, ends: [at(w.a), at(w.b)], n, yaw: Math.atan2(n[0], n[1]) * DEG, y0: w.y0, y1: w.y1, pic: '', wild: false }; });
  }), { over, ground, apart, groundOf, under, deep: () => 1, lit: () => '#ffffff' }));
  if (!pics) return;
  const sides: Side[] = [];
  const deep = (y: number): number => { if (!gloom) return 1; let k = gloom[0][1]; for (let i = 1; i < gloom.length; i++) if (y > gloom[i - 1][0]) k = gloom[i - 1][1] + (gloom[i][1] - gloom[i - 1][1]) * Math.min(1, (y - gloom[i - 1][0]) / (gloom[i][0] - gloom[i - 1][0])); return k; };
  const lamps = [...a.rests.map((r) => r.at), ...a.lamps.map((l) => l.at)], flat = a.walls.filter((q) => !q.door && !out.body.has(q) && !out.gone.has(q) && !kit.skin?.[q.look] && (pics[q.look] || gloom && q.look === 'low' && q.y1 - q.y0 < 0.6)), ends = endsOf(flat, (q) => pics[q.look] === 'crag');
  /** Whether a point lies in one of the walls beside this one. */
  const filled = (w: Wall, x: number, y: number, z: number): boolean => flat.some((q) => { if (q === w || y < q.y0 - 0.01 || y > q.y1 + 0.01) return false; const e = ends.get(q); if (!e) return false; const l = Math.hypot(q.b[0] - q.a[0], q.b[1] - q.a[1]), dx = (q.b[0] - q.a[0]) / l, dz = (q.b[1] - q.a[1]) / l, u = (x - q.a[0]) * dx + (z - q.a[1]) * dz, v = (x - q.a[0]) * -dz + (z - q.a[1]) * dx, j = v > 0 ? 0 : 1; return Math.abs(v) < q.t / 2 + 0.005 && u > -e.a[j] - 0.005 && u < l + e.b[j] + 0.005; });
  /** Whether this side of a wall looks into the ground: the pavement lies right over it, and nowhere before it, down to the bed, is there a floor. Nobody ever sees it. */
  const blind = (w: Wall, x: number, z: number, ox: number, oz: number, size: number): boolean => BLIND[a.id] !== undefined && w.y1 > BLIND[a.id][1] && w.y1 < BLIND[a.id][2] && [0.06, 0.5, 0.94].every((u) => [0.12, 0.75, 2, 5].every((q) => {
    const px = x - oz * (u - 0.5) * size + ox * q, pz = z + ox * (u - 0.5) * size + oz * q; let lid = false;
    for (const f of a.floors) if (f.look !== 'unseen' && over(f, px, pz)) { const y = ground(f, px, pz); if (y > w.y1 - 0.1 && y < w.y1 + 1.2) lid = true; else if (y > BLIND[a.id][0] + 1 && y < w.y1) return false; }
    return lid;
  }));
  for (const w of a.walls) { yield;
    const rock = pics[w.look] ?? (gloom && w.look === 'low' && w.y1 - w.y0 < 0.6 ? 'oldstone' : undefined); if (!rock || w.door || out.gone.has(w) || out.body.has(w) || kit.skin?.[w.look]) continue;
    const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], bare = Math.hypot(dx, dz); if (bare < 0.05) continue;
    const ux = dx / bare, uz = dz / bare;
    // At a corner each side goes on until it meets the side of the other wall, else a notch stays open there.
    // Where it stands on another one, a hand's breadth higher than that one ends, it goes down to it: the sky must not shine through between them.
    const sunk = Math.max(0, ...flat.filter((q) => q !== w && w.y0 - q.y1 > 0.005 && w.y0 - q.y1 < 0.9 && Math.abs((q.b[0] - q.a[0]) * uz - (q.b[1] - q.a[1]) * ux) < 0.05 * Math.hypot(q.b[0] - q.a[0], q.b[1] - q.a[1]) && [0.25, 0.75].some((k) => apart(q, w.a[0] + dx * k, w.a[1] + dz * k) < (q.t + w.t) / 2 - 0.02)).map((q) => w.y0 - q.y1 + 0.03));
    const own = ends.get(w)!, tall = w.y1 - w.y0;
    // Another wall of its height meets it here. Where that one does not cover its end, it ends there, in a face of its own.
    for (const i of [0, 1]) if (own.shut[i]) {
      const e = i ? own.b : own.a, d = i ? 1 : -1, g = Math.min(...e) + 0.02, p = i ? w.b : w.a, n = Math.max(2, Math.ceil(tall)); let open = 0;
      for (let r = 0; r <= n; r++) if ([-0.3, 0, 0.3].some((v) => !filled(w, p[0] + ux * d * g - uz * w.t * v, w.y0 + 0.02 + (tall - 0.04) * r / n, p[1] + uz * d * g + ux * w.t * v))) open++;
      if (open > 1) { own.shut[i] = false; own.bend[i] = [null, null]; e[0] = e[1] = g - 0.02; own.whole[i] = e[0] > 0; }
    }
    const trim = [0, 1].map((i) => own.bend[i].map((q) => (q ? BEND : 0))), reach = [0, 1].map((j) => bare + own.a[j] + own.b[j] - trim[0][j] - trim[1][j]), long = Math.max(...reach), all = w.y1 - w.y0, turn = Math.atan2(-dz, dx) * DEG;
    const face = (cx: number, cz: number, ox: number, oz: number, size: number, yaw: number, main: boolean, cleft = -1): void => {
      const close = !main && CLOSE.some((q) => q[0] === a.id && Math.hypot(cx - q[1], cz - q[2]) < 0.6), pic = close ? 'masonry' : hewn && w.look === 'cliff' && a.floors.some((f) => f.look === 'roof' && over(f, cx + ox * 0.6, cz + oz * 0.6) && ground(f, cx + ox * 0.6, cz + oz * 0.6) > w.y0 + 1.5 && ground(f, cx + ox * 0.6, cz + oz * 0.6) < w.y1 + 2) ? hewn : rock;
      // The floors that touch this side, and what lies over it.
      const feet = new Set<number>(), real = new Map<number, number>(), share = new Map<number, number>(); let roof = false, spots = 0;
      for (let u = 0.4; u < size || u === 0.4; u += 1.2) {
        spots++; const k = Math.min(u, size - 0.1) - size / 2, x = cx + (main ? ux : -oz) * k + ox * 0.5, z = cz + (main ? uz : ox) * k + oz * 0.5;
        for (const f of a.floors) if (f.look !== 'unseen' && f.look !== 'rail' && over(f, x, z)) { const y = ground(f, x, z); if (y > w.y0 - 0.4 && y < w.y1 - 0.4) { const r = Math.round(y * 2) / 2; feet.add(r); share.set(r, (share.get(r) ?? 0) + 1); real.set(r, Math.max(real.get(r) ?? y, y)); } else if (y >= w.y1 - 0.4 && y < w.y1 + 1.5) roof = true; }
      }
      // Heights with their light: 0 dark, 1 light.
      const rows: [number, number][] = [[w.y0 - sunk, [...feet].some((y) => Math.abs(y - w.y0) < 0.6) ? 0 : 1], [w.y1 + (gloom ? 0.004 : 0), roof ? 0 : 1]], add = (y: number, l: number): void => { if (y > w.y0 + 0.3 && y < w.y1 - 0.3 && !rows.some((r) => Math.abs(r[0] - y) < 0.3)) rows.push([y, l]); };
      // Where floor lies over floor, one that touches only a part of the wall would draw a straight dark line across all of it.
      if (STOREYS.has(a.id)) { const least = Math.min(...feet); for (const y of feet) if (y !== least && share.get(y)! < spots * 0.6) feet.delete(y); }
      const some = [...feet].sort((p, q) => p - q).slice(0, feet.size > 3 ? 1 : 3);  // beside stairs only the lowest foot counts
      for (const y of some) add(y, 0); for (const y of some) { add(y + 1.7, 1); if (y > w.y0 + 2.5) add(y - 1.4, 1); } if (roof) add(w.y1 - 1.4, 1); if (rows[0][1] === 0 && all > 2.2) add(w.y0 + 1.7, 1);
      const cols: [number, number][] = [[-size / 2, 1], [size / 2, 1]], put = (u: number, l: number): void => { if (Math.abs(u) < size / 2 - 0.2 && !cols.some((r) => Math.abs(r[0] - u) < 0.2)) cols.push([u, l]); };
      if (cleft >= 0) cols[cleft][1] = 0;
      if (main) for (const i of [0, 1]) {
        const e = i ? size / 2 : -size / 2, x = cx + ux * e + ox * 0.7, z = cz + uz * e + oz * 0.7;
        if (a.walls.some((q) => q !== w && !q.door && q.look !== 'rail' && q.look !== 'unseen' && q.look !== 'low' && q.y0 < w.y0 + 1.5 && q.y1 > w.y0 + 1.5 && apart(q, x, z) < q.t / 2 + 0.35 && Math.abs((q.b[0] - q.a[0]) * uz - (q.b[1] - q.a[1]) * ux) > 0.4 * Math.hypot(q.b[0] - q.a[0], q.b[1] - q.a[1]))) { cols[i][1] = 0; put(e + (i ? -1 : 1) * Math.min(1.5, size / 2), 1); }
      }
      // An iron wall that reaches a little way past the one it meets stands in that one's corner there: the narrow strip is as dark as the corner.
      if (main && pic === 'iron') for (const i of [0, 1]) for (const q of a.walls) {
        if (q === w || q.look !== 'iron' || q.door || Math.min(q.y1, w.y1) - Math.max(q.y0, w.y0) < 2 || Math.abs((q.b[0] - q.a[0]) * ux + (q.b[1] - q.a[1]) * uz) > 0.01) continue;
        const at = (q.a[0] - cx) * ux + (q.a[1] - cz) * uz, rest = size / 2 - (i ? at : -at) - q.t / 2; if (rest < 0.21 || rest > 0.6 || apart(q, cx + ux * at, cz + uz * at) > q.t / 2 + 0.35) continue;
        cols[i][1] = 0; put(i ? size / 2 - rest : rest - size / 2, 0); break;
      }
      // The light of a lamp is worked out at the corners of the faces.
      const my = (w.y0 + w.y1) / 2; for (const l of lamps) { const u = (l[0] - cx) * ux + (l[2] - cz) * uz, off = Math.abs((l[0] - cx) * ox + (l[2] - cz) * oz); if (main && off < 9 && Math.abs(u) < size / 2 + 9 && Math.abs(l[1] - my) < all / 2 + 9) { for (let q = -8; q <= 8; q += 2) put(u + q, 1); for (let q = -4; q <= 6; q += 2) add(l[1] + q, 1); } }
      const worn = !!rubbed && main && pic === hewn && w.y0 === rubbed[4] && cx > rubbed[0] && cx < rubbed[2] && cz > rubbed[1] && cz < rubbed[3]; if (worn) rows.splice(0, rows.length, [w.y0, 0], [w.y0 + 1.1, 0], [w.y0 + 1.42, 1], [w.y0 + 1.74, 0], [w.y1, 0]);
      rows.sort((p, q) => p[0] - q[0]); if (all > 1 && rows.every((q) => !q[1])) rows.splice(1, 0, [(w.y0 + w.y1) / 2, 1]); cols.sort((p, q) => p[0] - q[0]);
      const [lx, ly, lz] = LIGHT.dir, sun = -(ox * lx + oz * lz) / Math.hypot(lx, ly, lz), k = LIGHT.ambient + LIGHT.sun * Math.max(0, sun) + FILL.power * (0.25 + 0.75 * Math.max(0, -sun)), want = !main && pic === 'iron' && [-0.4, 0.4].some((e) => [w.y0, w.y1 - 11, w.y1 - 5].some((y) => under(cx + ox * 0.8 + oz * e, Math.max(w.y0, y), cz + oz * 0.8 - ox * e))) ? SHADED * 1.1 : Math.max(SHADED, Math.min(1, k * 1.02)); // the end of a wall in a room stands in a corner: as light as they are, whichever way it looks
      // Rock is repeated too: what the eye reads from afar are upright clefts at unequal distances, a tone of its own between two of them, and light and dark in patches of many metres.
      const dice = (n: number): number => { const v = Math.sin(cx * 12.9898 + cz * 78.233 + yaw * 3.7 + n * 37.719) * 43758.5453; return v - Math.floor(v); }, clefts: number[] = [], wild = main && pic === 'crag' && size > 8 && all > 6;
      if (wild) {
        for (let u = -size / 2 + 3 + dice(1) * 5, n = 2; u < size / 2 - 2.5; u += 5.5 + dice(n++) * 8) { const e = 0.5 + dice(n + 50) * 1.3; clefts.push(u); for (let c = cols.length - 1; c >= 0; c--) if (Math.abs(cols[c][0] - u) < e + 0.2 && Math.abs(cols[c][0]) < size / 2 - 0.01) cols.splice(c, 1); cols.push([u - e, 1], [u, 0], [u + e * 0.7, 1]); }
        for (let y = w.y0 + 4.5 + dice(90) * 3, n = 91; y < w.y1 - 2; y += 4.5 + dice(n++) * 4) add(y, 1);
        rows.sort((p, q) => p[0] - q[0]); cols.sort((p, q) => p[0] - q[0]);
      }
      // The long fronts of the low pan: one even row of stones after the other. Damp has come down from the eaves and up from the street, never twice at the same distance.
      const damp = a.id === 'low' && main && w.look === 'house' && size > 9 && all > 3;
      if (damp) {
        for (let u = -size / 2 + 2 + dice(1) * 6, n = 2; u < size / 2 - 2; u += 6 + dice(n++) * 7) put(u, 1);
        cols.sort((p, q) => p[0] - q[0]);
      }
      // The end of a wall of rock is too narrow for the picture's own clefts: it gets dark patches, and is no lighter than rock in the shade.
      const stub = cleft < 0 && !main && pic === 'crag' && all > 2;
      if (wild) out.faces.push({ x: cx, z: cz, pic, side: 'far', part: { kind: 'glb', name: 'p-face-1111', at: [cx, w.y0, cz], turn: [0, yaw, 0], scale: [size, all, 1], color: hex(want * 0.86 * deep((w.y0 + w.y1) / 2) / k) } });
      const ex = main ? ux : -oz, ez = main ? uz : ox; sides.push({ w, main, ends: [[cx - ex * size / 2, cz - ez * size / 2], [cx + ex * size / 2, cz + ez * size / 2]], n: [ox, oz], yaw, y0: w.y0, y1: w.y1, pic, wild });
      const light = (c: number, i: number): number => (cols[c][1] && rows[i][1] && !((wild ? i > 0 : stub || (damp && c > 0 && c < cols.length - 1)) && dice(200 + c * 13 + i * 7) < (stub || damp ? 0.45 : 0.3)) ? 1 : 0);
      // One tone for all of a wall that goes through several storeys: else a line would run across it where the roof is no longer near.
      const covered = (y: number): boolean => under(cx + ox * 0.8, Math.max(w.y0, y), cz + oz * 0.8), whole = STOREYS.has(a.id) ? covered(rows[rows.length - 2][0]) : rows.slice(1).reduce((n, r, i) => n + (r[0] - rows[i][0]) * (covered(rows[i][0]) ? 1 : -1), 0) > 0;
      const roofs = (y: number): number => (whole ? 0.86 : 1);
      // The gloom of each row; where two that touch differ too much, they meet half way.
      const deeps = rows.slice(1).map((r, i) => deep((rows[i][0] + r[0]) / 2));
      for (let turn = 0, calm = false; turn < 60 && !calm; turn++) { calm = true; for (let i = 0; i + 1 < deeps.length; i++) { const [p, q] = [deeps[i], deeps[i + 1]]; if (Math.max(p / q, q / p) < SOFT + 0.001) continue; const mid = Math.sqrt(p * q), half = Math.sqrt(SOFT); deeps[i] = p > q ? mid * half : mid / half; deeps[i + 1] = p > q ? mid / half : mid * half; calm = false; } }
      for (let i = 0; i + 1 < rows.length; i++) {
        const y0 = rows[i][0], y1 = rows[i + 1][0], dark = roofs(y0), color = hex((stub ? Math.min(want, 0.8) * 0.88 : cleft >= 0 ? Math.min(want, 0.86) * 0.9 : want) * dark * deeps[i] * (worn ? 1.35 : 1) / k);
        for (let c = 0; c + 1 < cols.length; c++) {
          const u0 = cols[c][0], u1 = cols[c + 1][0], m = (u0 + u1) / 2, x = cx + (main ? ux : 0) * m, z = cz + (main ? uz : 0) * m;
          const [L, R] = yaw === turn || !main ? [c, c + 1] : [c + 1, c], own = wild ? dimmed(color, 0.86 + 0.14 * dice(300 + clefts.filter((q) => q < m).length)) : color;
          out.faces.push({ x, z, pic, ...(wild ? { side: 'near' as const } : {}), ...(close ? { tile: 1.9 } : {}), part: { kind: 'glb', name: 'p-face-' + light(L, i) + light(R, i) + light(R, i + 1) + light(L, i + 1), at: [x, y0, z], turn: [0, yaw, 0], scale: [u1 - u0, y1 - y0, 1], color: own } });
        }
      }
      // Half a metre above each floor it stands on the wall is darker still, unevenly. Above, this strip is as light as the wall behind it.
      if (!wild && !worn) for (const y of some) {
        const foot = real.get(y) ?? y, top = foot + FOOT, i = rows.findIndex((r, k) => k + 1 < rows.length && r[0] <= top && rows[k + 1][0] >= top); if (i < 0 || foot < w.y0 - 0.05) continue;
        const dark = roofs(rows[i][0]), own = want * dark * deeps[i] / k, share = (top - rows[i][0]) / (rows[i + 1][0] - rows[i][0]);
        for (let c = 0; c + 1 < cols.length; c++) {
          const v = [c, c + 1].map((q) => { const [p, r] = [light(q, i), light(q, i + 1)].map((l) => (l ? 1 : SHADOW)); return p + (r - p) * share; }), n = Math.max(1, Math.round((cols[c + 1][0] - cols[c][0]) / 3.4)), all = v[0] + v[1], flat = Math.abs(v[0] - v[1]) < 0.02;
          for (let q = 0; q < n; q++) {
            const at = (e: number): number => cols[c][0] + (cols[c + 1][0] - cols[c][0]) * e / n, m = (at(q) + at(q + 1)) / 2, [L, R] = yaw === turn || !main ? v : [v[1], v[0]];
            // In a corner the wall is dark at one end and light at the other.
            const name = flat ? (v[0] < SHADOW + 0.02 ? 'k' : (q + c + Math.round(cx + cz)) % 2 ? 'a' : 'b') : n > 1 ? '' : L < R ? 'l' : 'r', base = flat ? (name === 'k' ? SHADOW : TOP) : (SHADOW + TOP) / 2; if (!name) continue;
            out.faces.push({ x: cx + ex * m, z: cz + ez * m, pic, side: 'near', part: { kind: 'glb', name: 'p-band-' + name, at: [cx + ex * m + ox * 0.005, foot, cz + ez * m + oz * 0.005], turn: [0, yaw, 0], scale: [at(q + 1) - at(q), FOOT, 1], color: hex(own * (all / 2 / base) ** (1 / 2.2)) } });
          }
        }
      }
    };
    const nx = -uz, nz = ux, h = w.t / 2, eb = Math.max(...own.b), ea = Math.max(...own.a), mx = (w.a[0] + w.b[0] + ux * (eb - ea)) / 2, mz = (w.a[1] + w.b[1] + uz * (eb - ea)) / 2;
    for (const j of [0, 1]) { yield; const k = j ? -1 : 1, off = (own.b[j] - trim[1][j] - own.a[j] + trim[0][j]) / 2; if (blind(w, (w.a[0] + w.b[0]) / 2 + ux * off + nx * h * k, (w.a[1] + w.b[1]) / 2 + uz * off + nz * h * k, nx * k, nz * k, reach[j])) continue; face((w.a[0] + w.b[0]) / 2 + ux * off + nx * h * k, (w.a[1] + w.b[1]) / 2 + uz * off + nz * h * k, nx * k, nz * k, reach[j], turn + j * 180, true); }
    // Half of the turn round each outer corner belongs to this rock: from where it leaves the straight line to a dark cleft in the middle.
    for (const i of [0, 1]) for (const j of [0, 1]) { const to = own.bend[i][j]; if (!to) continue; const p = i ? w.b : w.a, d = i ? 1 : -1, k = j ? -1 : 1, e = (i ? own.b : own.a)[j], x = p[0] + nx * h * k + ux * d * e, z = p[1] + nz * h * k + uz * d * e, bx = to[0] - ux * d, bz = to[1] - uz * d, l = Math.hypot(bx, bz), c = -(bx * ux + bz * uz) * d / l, m = BEND * (1 / c - Math.sqrt(1 / (c * c) - 1)), px = x - ux * d * BEND, pz = z - uz * d * BEND, qx = x + bx / l * m, qz = z + bz / l * m, size = Math.hypot(qx - px, qz - pz); let ox = -(qz - pz) / size, oz = (qx - px) / size; if (ox * nx * k + oz * nz * k < 0) { ox = -ox; oz = -oz; } face((px + qx) / 2, (pz + qz) / 2, ox, oz, size, Math.atan2(ox, oz) * DEG, false, (qx - px) * -oz + (qz - pz) * ox > 0 ? 1 : 0); }
    yield;
    // Its end is closed wherever one could see into it: what the walls beside it do not fill, over its whole height and width.
    for (const i of [0, 1]) {
      const p = i ? w.b : w.a, d = i ? 1 : -1, e = own.whole[i] ? (i ? own.b : own.a)[0] - 0.001 : 0, x = p[0] + ux * d * e, z = p[1] + uz * d * e, n = Math.max(2, Math.ceil(all)); let open = false; if (own.shut[i]) continue;
      for (let r = 0; r <= n && !open; r++) for (const v of [-0.98, 0, 0.98]) if (!filled(w, x + ux * d * 0.02 + nx * h * v, w.y0 + 0.02 + (all - 0.04) * r / n, z + uz * d * 0.02 + nz * h * v)) open = true;
      if (open) face(x, z, ux * d, uz * d, w.t, turn + d * 90, false);
    }
    // Its underside, where neither the ground nor another wall is below it: over a doorway, or where it stands out over an edge.
    const hangs = [0.02, 0.25, 0.5, 0.75, 0.98].some((u) => [-0.9, 0, 0.9].some((v) => { const y = w.y0 - sunk, x = w.a[0] + dx * u + nx * h * v, z = w.a[1] + dz * u + nz * h * v; return !filled(w, x, y - 0.03, z) && !a.floors.some((f) => f.look !== 'unseen' && over(f, x, z) && ground(f, x, z) > y - 0.02 && ground(f, x, z) < y + 0.5); }));
    if (hangs) out.faces.push({ x: mx, z: mz, pic: rock, part: { kind: 'glb', name: 'p-face-1111', at: [mx - nx * h, w.y0 - sunk + 0.002, mz - nz * h], turn: [90, turn, 0], scale: [bare + ea + eb, w.t, 1], color: hex(SHADED * 0.8 * deep(w.y0)) } });
    // Its upper side. Rock ends in a broken edge where nothing stands on it and nobody walks beside it; a built wall has a course of flat stones.
    const lies = (v: number): boolean => a.floors.some((f) => { const x = mx + nx * h * v, z = mz + nz * h * v; return f.look !== 'unseen' && over(f, x, z) && ground(f, x, z) >= w.y1 - 0.3 && ground(f, x, z) < w.y1 + 0.8; }) || flat.some((q) => q !== w && q.y0 < w.y1 + 0.95 && q.y1 > w.y1 + 0.5 && within(q, mx + nx * h * v, mz + nz * h * v));
    // Where a floor, or a wall that goes on above, lies on its middle but not out to its edge, a plain face; down in the gloom too.
    const bald = !lies(0);
    if (rock === 'crag') {
      const above = flat.some((q) => q !== w && q.y0 > w.y1 - 0.6 && q.y0 < w.y1 + 1.6 && [0.1, 0.5, 0.9].some((k) => apart(q, w.a[0] + dx * k, w.a[1] + dz * k) < q.t / 2 + h)) || a.walls.some((q) => q !== w && !flat.includes(q) && q.look !== 'unseen' && q.y0 > w.y1 - 0.6 && q.y0 < w.y1 + 1.6 && [0.1, 0.5, 0.9].some((k) => apart(q, w.a[0] + dx * k, w.a[1] + dz * k) < 1)), walked = a.floors.some((f) => f.look !== 'unseen' && [0.1, 0.35, 0.65, 0.9].some((k) => [-1, 1].some((v) => { const x = w.a[0] + dx * k + nx * (h + 0.6) * v, z = w.a[1] + dz * k + nz * (h + 0.6) * v; return over(f, x, z) && Math.abs(ground(f, x, z) - w.y1) < 1.2; })));
      if (bald) out.faces.push({ x: mx, z: mz, pic: rock, part: { kind: 'glb', name: 'p-face-1111', at: [mx + nx * h, w.y1 - 0.004, mz + nz * h], turn: [-90, turn, 0], scale: [bare + ea + eb, w.t, 1], color: '#e4e4e4' } });
      // Tall rock that stands against the sky has peaks and gaps, and its free ends are broken too. In the first area that is only drawn for those who look back at it.
      if (!above && all > 6 && bare > 1.5 && (a.id === 'gate' || a.id === 'field' && bald && !walked)) {
        const side = a.id === 'gate' ? 'far' as const : undefined, high = Math.min(4, all * 0.13), n = Math.max(1, Math.round(bare / 6.5)), lay = (x: number, y: number, z: number, roll: number, long: number, tall: number, k: number): void => { out.faces.push({ x, z, pic: rock, ...(side ? { side } : {}), part: { kind: 'glb', name: k % 2 ? 'p-ridge-a' : 'p-ridge-b', at: [x, y, z], turn: [0, turn + (roll ? 0 : k % 3 ? 0 : 180), roll], scale: [long / 4, tall, h], color: hex(0.86 * deep(y)) } }); }, seed = Math.abs(Math.round(mx * 3 + mz));
        for (let i = 0; i < n; i++) { const u = (i + 0.5) / n; lay(w.a[0] + dx * u, w.y1, w.a[1] + dz * u, 0, bare / n, high * [1, 0.55, 0.8][(i + seed) % 3], i + seed); }
        for (const [c, roll] of [[w.a, 90], [w.b, -90]] as const) if (!a.walls.some((q) => q !== w && q.look !== 'unseen' && q.y1 > w.y1 - all * 0.6 && q.y0 < w.y1 - 2 && apart(q, c[0], c[1]) < q.t / 2 + 0.5)) { const m = Math.max(1, Math.round(all / 9)); for (let i = 0; i < m; i++) lay(c[0], w.y0 + (i + 0.5) / m * all, c[1], roll, all / m, i ? [3.4, 1.8, 2.6][(i + seed) % 3] : 0.8, i + seed); }
      }
      if (bald && !above && !walked && bare > 1.5) for (const j of [0, 1]) {
        const k = j ? -1 : 1, sun = -(nx * k * LIGHT.dir[0] + nz * k * LIGHT.dir[2]) / Math.hypot(...LIGHT.dir), light = LIGHT.ambient + LIGHT.sun * Math.max(0, sun) + FILL.power * (0.25 + 0.75 * Math.max(0, -sun)), long = reach[j], n = Math.max(1, Math.round(long / (a.id === 'field' ? 7 : 4.6))), from = -bare / 2 - own.a[j] + trim[0][j];
        for (let i = 0; i < n; i++) { const u = from + (i + 0.5) * long / n, x = (w.a[0] + w.b[0]) / 2 + ux * u + nx * h * k, z = (w.a[1] + w.b[1]) / 2 + uz * u + nz * h * k, v = Math.sin((x + z * 3) * 12.9898) * 43758.5453, die = v - Math.floor(v); out.faces.push({ x, z, pic: rock, side: 'near', part: { kind: 'glb', name: 'p-brow-' + (die < 0.5 ? 'a' : 'b'), at: [x, w.y1 - 0.01, z], turn: [0, turn + j * 180, 0], scale: [long / n, Math.min(1.1, all * 0.12) * (0.65 + 0.7 * die), h], color: hex(Math.max(SHADED, Math.min(1, light * 1.02)) * deep(w.y1) / light) } }); }
      }
    }
    if (rock !== 'crag' || !bald) {
    if (gloom || !bald) { if (![-0.9, 0, 0.9].every(lies)) out.faces.push({ x: mx, z: mz, pic: rock, part: { kind: 'glb', name: 'p-face-1111', at: [mx + nx * h, w.y1 + 0.004, mz + nz * h], turn: [-90, turn, 0], scale: [bare + ea + eb, w.t, 1], color: hex(0.9 * deep(w.y1)) } }); }
    else out.faces.push({ x: mx, z: mz, pic: rock, part: { kind: 'box', size: [bare + ea + eb + 0.06, 0.22, w.t + 0.08], at: [mx, w.y1 - 0.08, mz], turn: [0, turn, 0], color: STOREYS.has(a.id) && a.floors.some((f) => f.look !== 'unseen' && over(f, mx, mz) && ground(f, mx, mz) > w.y1 - 0.1 && ground(f, mx, mz) < w.y1 + 1.5) ? '#9c9c9c' : '#e4e4e4' } });
    }
    out.gone.add(w);
  }
  const small = yield* joints(a, sides, { over, ground, apart, groundOf, under, deep, lit: (nx, nz, by) => { const [lx, ly, lz] = LIGHT.dir, sun = -(nx * lx + nz * lz) / Math.hypot(lx, ly, lz), k = LIGHT.ambient + LIGHT.sun * Math.max(0, sun) + FILL.power * (0.25 + 0.75 * Math.max(0, -sun)); return hex(Math.max(SHADED, Math.min(1, k * 1.02)) * by / k); } });
  // Hewn rock is not split: no loose slabs lean on its edges, and what lies at its foot is as dark as it is.
  yield; if (hewn) yield* teeth(out);
  if (hewn) for (const q of small) { if (q.part.kind === 'glb' && q.part.name.startsWith('p-knag')) continue; out.faces.push({ ...q, part: { ...q.part, color: dimmed(q.part.color ?? '#ffffff', 0.8 * deep(q.part.at![1])) } }); } else out.faces.push(...small);
}
