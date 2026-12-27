// What is seen: the land in blocks, area by area, lamps, doors, ladders, lifts, mist, the heap, things that lie about, the bodies,
// sparks and marks. It reads the world and changes nothing in it.

import type { Ctx } from '../../../engine/api/core';
import { stage3d, type Lamp, type ModelLook, type Paint, type Part, type Stage3D, type Thing, type ThingDef } from '../../../engine/api/stage3d';
import type { Look } from './camera';
import { stepOf } from './borders';
import { BoxFoe } from './boxfoe';
import { Family, FAMILY } from './family';
import type { LiftDown } from './lift-down';
import { filesOf, first, folkOf, heldOf, Near, wearOf, type Who } from './near';
import { Far } from './far';
import { broad, fewer } from './fewer';
import { roofed, roofs } from './roof';
import { Swish } from './fight/swish';
import { Lamplighter } from './lamplighter';
import { Lead } from './lead';
import type { Shot } from './fight/types';
import { ChainLink } from './chain-link';
import { Lines } from './lines';
import { Cords } from './cords';
import { AIRS, Breeze, SWINGS } from './breeze';
import { Nooses } from './noose';
import { slim } from './map/ground';
import { BOXES } from './foes/boxes';
import { solid, stepAt } from './faint';
import { Figure, JUNK, MOVES, movesOf } from './figure';
import { cord, roped } from './grasp';
import { FILL, bands, dimmed, dressing, inked, LIGHT, shadeOf, tone, type Dressed, type Tread } from './dress';
import { alone, hang, joined, SLAB, turn, veil, type Hung, type Leaf } from './doors';
import { WALLPICS, ALWAYS, CARVED, COPIED, FIGURES, FINDS, groundOf, KITS, landOf, MODELS, sheetOf, tileOf, PEOPLE, SHUT, shutIn, turnedAway } from './models';
import { Puppet, type Cut } from './puppet';
import { voices } from './sound/ear';
import { soundless } from './sounds';
import type { Link, Area, Body, Floor, PersonPlace, Spot, Wall } from './types';
import { DEG } from './types';
import type { World } from './world';

/** Light ground and dark walls, as if washed in with ink; warm is only what gives rest or is worth something. */
const FLOORS: Record<string, string> = { stone: '#a8a39a', mud: '#837e77', planks: '#79736a', steps: '#afaaa1', tiles: '#9f9b92', crate: '#777065', pan: '#908b83', rock: '#928e85', wood: '#767069', earth: '#8c867d', junk: '#5f574e', beam: '#6a5f54', plaster: '#aaa49a', lead: '#66645f', iron: '#6c6965', water: '#7b7a77', roof: '#5f5c58' };
const WALLS: Record<string, string> = { wall: '#7d7972', low: '#8d8981', cliff: '#5b5852', earth: '#625c54', counter: '#6b655c', crate: '#77705f', pillar: '#8a867e', roof: '#5f5b56', rock: '#5f5c56', rail: '#4f4b46', wood: '#57524b', lead: '#4c4a48', iron: '#4a4846', door: '#4f473d', heap: '#474440', chairs: '#6b6357', chair: '#6f675a', leaf: '#8b8377', wardrobe: '#4b443b', bed: '#a39c90', table: '#6a5f50', clock: '#54483a', plaster: '#aaa49a', rope: '#5a5148', junk: '#665d50', shaft: '#8d8880', needle: '#f0ece2', beam: '#5c5247', mat: '#8f8778', cord: '#5a5148' };
/** The sky is the paper itself, and what is far away fades into it. */
/** Areas whose floor by the lamps is pale. */
const PALE = new Set(['pillar', 'beam']);
/** A weak white light on the sides the sun does not reach, where the pictures of the area are paler there than the sun alone leaves them. */
const SOFT: Record<string, Partial<typeof FILL>> = { street: { at: [5e3, -3e3, 8e3], power: 0.45 }, high: { power: 0.5 }, foundry: { power: 0.4 }, chain: { power: 0.95 } };
export const WARM = '#f0a040', SKY = { top: '#fffcf4', horizon: '#fffcf4', bottom: '#fffcf4' }, FOG = { color: '#fffcf4', near: 26, far: 330 };
const TINT = '#cfccc6';
/** Down in the low pan no mist drifts in from outside: one sees across to the streets on the other side. */
const BOWL = { near: 90, far: 850 };
/** In the street the morning mist lies between the houses: what stands twenty metres off is still plain to see, the houses behind it are only pale shapes. */
const MORNING = { near: 13, far: 200 };
/** Between the rocks of the first area hangs mist: what is near stands in full ink before it. */
const GORGE = { near: 30, far: 250 };
/** In the pillar the light comes from above: the lower one stands, the darker is the mist in there. From which height on, and its colour. */
const WELL = ([[96, '#a9a59d'], [78, '#9f9b93'], [60, '#87837c'], [41, '#6b6863'], [23, '#4b4945']] as const).map(([from, color]) => ({ from, near: from > 90 ? 30 : 14, far: from > 90 ? 260 : 150, color }));
/** A cell of painted parts, near by and in its simple form, and the wider cell that stands for it when all around it is far off. */
interface Swap { x: number; z: number; /** The middle of its storey, where rooms stand one above the other. */ y?: number; near: Thing; far: Thing; plain: boolean; /** Nearer to its middle than this along both x and z, the wider form is not drawn. */ edge?: number; /** Nearer to its middle than this along both x and z, it is not drawn at once with others: that form has no posts and ties. */ alone?: number; /** Farther off than `to` it is not drawn at all. */ to: number; gone?: boolean; /** From how many metres on it is the simple form. */ from: number; wide?: Wide }
interface Wide { /** Every one of its cells shows its simple form, or none at all. */ plain?: boolean; gone?: boolean; it: Thing; of: Swap[] }
const CELL = 20;
/** What lies at the foot of the walls, in cells of its own: farther off than FOOTNEAR, from the middle of the cell, it is not drawn. */
const FOOTCELL = 24, FOOTNEAR = 34;
/** Areas whose small things are put together in larger cells: many of them lie near one another there, and every cell is a draw. */
const FOOTWIDE: Record<string, number> = { chain: 48 };
/** How far from the climber's feet the face of the rock is that holes are cut into. */
const HOLES = 0.46;
/** Metres from the way between two areas at which the other one is shown whole. */
const SEAM = 32;
/** Small things on the roofs that are not drawn from afar. */
const NIGH = new Set(['p-roof-hang', 'p-roof-weight']);
/** A way that lies higher or lower than this shows nothing of the land behind it but the sill: metres beyond that count threefold. */
const LEVEL = 6;
/** Lower than this one is under the ground, and what lies above and below it do not see each other. */
const BURIED = -190;
/** A wall that falls over and becomes a slope: seconds it takes. */
const TOPPLE = 1.1;
/** The same for the painted parts, which are light. */
const WIDE = 32;
/** Metres across which narrow things are drawn together. */
const HANDFUL = 24;
/** So many pieces or fewer in a cell of the land are not worth a draw of their own. */
const FEW = 4;
/** The heaps of furniture lie close together and are all relief: in smaller cells, so that fewer of them are near. */
const sizeOf = (sheet: string): number => (sheet === 'drop' ? WIDE / 2 : WIDE);
/** What of an area's lays is the ground itself, with the picture of the grass, or of bare earth where it stands upright; the others are skins on it, each with a picture of its own. */
const GROWN = /^p-mud(land|clay)-/, skinOf = (n: string): string => ({ 'p-nestskins': 'pressed', 'p-mudshores': 'shore' })[n] ?? n.slice(2);
/** The cells of the white city and of the chain are twice as wide: things stand far apart there. */
const cellOf = (area: string, sheet: string): number => (area === 'high' || area === 'chain' ? WIDE * 2 : sizeOf(sheet));
/** The share of its distance at which the great pan is drawn. */
const PAN = 0.4;
/** The middle of the low pan at its lowest ground. */
const PIT: V = [325, -122, 0];
/** What is read there is a sheet of paper under a stone. */
const PAPERS = ['look-rail'], BOARDS = ['look-wanted'];
/** Painted blocks that are darker than their picture. */
/** The upper edge of a slab. The old wall is painted darker by so much; where the two meet it is made as light as the other. */
const EDGE = 0.04, OLD = 1.2;
const SHADE: Record<string, string> = { path: '#c6c0b4', 'earth-back': '#4d4a46', roof: '#8a867f', crate: '#e4e0d8', low: '#d8d4cb', under: '#8f8c86', counter: '#b5afa4', berth: '#9c968e', rail: '#dedad2' };
/** From here on a cell of the land shows its simple forms; what is painted on `cast` half as far again: chain and ladles hang in one open well and would be seen changing. */
const PLAIN = 32;
/** Cells so full of roofs that they are four, each with its own simple form from so far on: one is never near all of them. No piece is simple nearer by than in a whole cell. */
const QUARTERED = new Set(['street:gate:0,-2', 'street:gate:1,-2']), QUARTER = 17;
/** The same for the cells twice as wide: from the middle to a corner it is 45 m, and nothing close by may be simple. */
const BROAD = 58;
/** Areas whose small things of the sheet `parts` have a simple form from afar: elsewhere nothing is gained by it. */
const SPARED = new Set(['gate', 'foundry', 'high']);
/** The links of the chain stand one above the other, this far apart, from here on. */
const LINK = 23.8, LINK0 = 4;
/** So near the edge of a cell of houses its posts and beams are still drawn: the form for four cells has none. */
const TIMBER = 20;
/** From here on a thing that lies about shows its simple form. */
const SMALL = 14;
/** How high the warm light hangs over what is taller than the rest. */
const GLEAM: Record<string, number> = { 'find-lid': 0.66, 'find-pole': 0.5 };
/** How a weapon lies on the ground: across the way, its middle at the spot, the heavy head a little higher. Two lean: the cutter with its grip on the ground, back towards -x; the axe on its head, its handle against the wall. */
const LYING: Record<string, ThingDef> = { 'held-maul': { x: -0.63, y: 0.06, rx: 85.7, ry: 90 }, 'held-lead-cutter': { x: -0.116, y: 0.32, rz: 20 }, 'held-kindling-axe': { x: -0.18, y: 0.464, rz: 195 } };
/** For so many seconds a floor that gave way is seen to fall. */
const DOWN = 1.4;
/** The boards one stands on where a mat floats up to: they are not drawn while it is so near below them, or he would come up through them. */
const LID = 2.4;
const lidOf = (a: Area, f: Floor): Link | undefined => f.look !== 'planks' ? undefined : a.links.find((l) => l.kind === 'lift' && !!l.floats && Math.abs(f.p[0][2] - l.high[1]) < 0.01 && f.p.every((p) => Math.hypot(p[0] - l.high[0], p[1] - l.high[2]) < 2));
/** How thick the boards of a wooden floor are. */
const BOARD = 0.1;

const hue = (table: Record<string, string>, look: string, other: string): string => table[look] ?? table[look.split('-')[0]] ?? other;
type V = [number, number, number];
const cross = (a: V, b: V): V => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

/** What one sees of a step: its top, its edge and its open ends, each a flat face with the slab's colour. */
function shown(f: Floor & { tread?: Tread }, slab: Part): Part[] {
  const xs = f.p.map((q) => q[0]), zs = f.p.map((q) => q[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), z0 = Math.min(...zs), z1 = Math.max(...zs), y = f.p[0][2], thick = f.thick ?? 0.4, { down, ends } = f.tread!, paint = { color: slab.color, ...(slab.bright ? { bright: true } : {}) };
  const face = ([nx, nz]: [number, number], flat: boolean): Part => ({ kind: 'glb', name: 'p-face-1111', at: [(x0 + x1) / 2 + nx * (x1 - x0) / 2, flat ? y : y - thick, (z0 + z1) / 2 + nz * (z1 - z0) / 2], turn: [flat ? -90 : 0, Math.atan2(nx, nz) * DEG, 0], scale: [nx ? z1 - z0 : x1 - x0, flat ? (nx ? x1 - x0 : z1 - z0) : thick, 1], ...paint });
  return [face(down, true), face(down, false), ...ends.map((n) => face(n, false))];
}

/** A slab as one part: its outline laid into its own slope, every corner `over` metres farther out. */
export function slab(f: Floor, over = 0): Part {
  const n = f.p.length, mid: V = [0, 0, 0]; for (const [x, z, y] of f.p) { mid[0] += x / n; mid[1] += y / n; mid[2] += z / n; }
  // Normal by the sum over all corners, turned up.
  let up: V = [0, 0, 0];
  for (let i = 0; i < n; i++) { const a = f.p[i], b = f.p[(i + 1) % n], c = cross([a[0] - mid[0], a[2] - mid[1], a[1] - mid[2]], [b[0] - mid[0], b[2] - mid[1], b[1] - mid[2]]); up = [up[0] + c[0], up[1] + c[1], up[2] + c[2]]; }
  const l = Math.hypot(...up) * Math.sign(up[1] || 1); up = [up[0] / l, up[1] / l, up[2] / l];
  // u lies level, v runs against the slope: together with the normal they are a turn.
  const h = Math.hypot(up[0], up[2]), u: V = h < 1e-6 ? [1, 0, 0] : [up[2] / h, 0, -up[0] / h], v = cross(up, u), thick = (f.thick ?? 0.4) * up[1];
  const points = f.p.map(([x, z, y]): [number, number] => { const d: V = [x - mid[0], y - mid[1], z - mid[2]]; return [d[0] * u[0] + d[1] * u[1] + d[2] * u[2], d[0] * v[0] + d[1] * v[1] + d[2] * v[2]]; }).map(([p, q]): [number, number] => { const k = 1 + over / (Math.hypot(p, q) || 1); return [p * k, q * k]; });
  return { kind: 'plate', points, depth: thick, at: [mid[0] - up[0] * thick / 2, mid[1] - up[1] * thick / 2, mid[2] - up[2] * thick / 2], turn: [Math.atan2(-up[1], v[1]) * DEG, Math.atan2(-u[2], u[0]) * DEG, 0], color: hue(FLOORS, f.look, '#a5a097') };
}
/** How much more or less paint a slope gets, so that only the rest of the `share` of its light and shade is left: soft ground is not folded like paper. */
function evened(f: Floor, share: number): number {
  const [a, b, c] = f.p, n = cross([b[0] - a[0], b[2] - a[2], b[1] - a[1]], [c[0] - a[0], c[2] - a[2], c[1] - a[1]]), l = Math.hypot(...n) * (Math.sign(n[1]) || 1), [x, y, z] = LIGHT.dir, d = Math.hypot(x, y, z);
  const lit = (u: number, v: number, w: number): number => LIGHT.ambient * (1 + 0.18 * v) + LIGHT.sun * Math.max(0, -(u * x + v * y + w * z) / d); return (lit(0, 1, 0) / lit(n[0] / l, n[1] / l, n[2] / l)) ** share;
}
/** The same wall a little thicker, and longer at both ends, so that its faces lie in no plane of its neighbours. */
function longer(w: Wall, by: number): Wall {
  const k = by / (Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1), x = (w.b[0] - w.a[0]) * k, z = (w.b[1] - w.a[1]) * k; return { ...w, a: [w.a[0] - x, w.a[1] - z], b: [w.b[0] + x, w.b[1] + z], t: w.t + 0.02 };
}
/** Whether the light of a lamp comes as far as this part. */
function reaches(l: Lamp, p: Part, x: number, z: number): boolean {
  if (p.kind !== 'box' || !p.at) return Math.hypot(l.at[0] - x, l.at[2] - z) < l.radius + (p.kind === 'plate' ? Math.max(...p.points.map((q) => Math.hypot(...q))) : 4);
  // The nearest point of the block: it stands upright and is turned round its height only.
  const t = (p.turn?.[1] ?? 0) / DEG, dx = l.at[0] - p.at[0], dy = l.at[1] - p.at[1], dz = l.at[2] - p.at[2], u = dx * Math.cos(t) - dz * Math.sin(t), v = dx * Math.sin(t) + dz * Math.cos(t), out = (d: number, s: number): number => Math.max(0, Math.abs(d) - s / 2);
  return Math.hypot(out(u, p.size[0]), out(dy, p.size[1]), out(v, p.size[2])) < l.radius;
}
/** An upright wall in up to five pieces: the one the lamps reach, and what is left at both sides, above and below. */
function around(p: Part & { kind: 'box' }, lamps: Lamp[]): (Part & { kind: 'box'; at: V })[] {
  const [w, h, d] = p.size, at = p.at ?? [0, 0, 0], t = (p.turn?.[1] ?? 0) / DEG, c = Math.cos(t), s = Math.sin(t), us: number[] = [], ys: number[] = [];
  for (const l of lamps) if (reaches(l, p, at[0], at[2])) { const u = (l.at[0] - at[0]) * c - (l.at[2] - at[2]) * s, y = l.at[1] - at[1], r = l.radius + 0.1; us.push(u - r, u + r); ys.push(y - r, y + r); }
  const u0 = Math.max(-w / 2, Math.min(...us)), u1 = Math.min(w / 2, Math.max(...us)), y0 = Math.max(-h / 2, Math.min(...ys)), y1 = Math.min(h / 2, Math.max(...ys));
  return [[u0, y0, u1, y1], [-w / 2, -h / 2, u0, h / 2], [u1, -h / 2, w / 2, h / 2], [u0, -h / 2, u1, y0], [u0, y1, u1, h / 2]].filter(([a, b, e, f]) => e - a > 0.01 && f - b > 0.01).map(([a, b, e, f]) => ({ ...p, size: [e - a, f - b, d], at: [at[0] + (a + e) / 2 * c, at[1] + (b + f) / 2, at[2] - (a + e) / 2 * s] }));
}
/** The middle of a block. */
const heightOf = (p: Part): number => { const q = p as { at?: V; points?: V[] }; return (q.at?.[1] ?? 0) + (q.points ? q.points.reduce((n, c) => n + c[1], 0) / q.points.length : 0); };
export function upright(w: Wall, color = hue(WALLS, w.look, '#7d7972')): Part {
  const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1];
  return { kind: 'box', size: [Math.hypot(dx, dz), w.y1 - w.y0, w.t], at: [(w.a[0] + w.b[0]) / 2, (w.y0 + w.y1) / 2, (w.a[1] + w.b[1]) / 2], turn: [0, Math.atan2(-dz, dx) * DEG, 0], color };
}

interface Walks { way: number; rest: number; pace: number; halt: boolean; talks: boolean; chain: (walks: boolean) => void }
const FIRST = { way: 1, rest: 0, pace: 0, halt: false, talks: false };
/** How long what people do once takes, in seconds. */
const ONCE: Record<string, number> = { flinch: 1.2, read: 2.6, give: 2.4, bow: 1.8, gives: 2.8, lifts: 3 };
const kitOf = (a: Area): string => a.kit ?? a.id;
/** The painted parts of an area, laid out once. */
const LAID = new WeakMap<Area, Dressed>();
/** What roofs are made of besides the painted parts. */
const COVERS = new WeakMap<Area, ReturnType<typeof roofs>>();
/** So many parts of an area seen from afar are built in one go. */
const MANY = 1400;
function* laying(a: Area): Generator<void, Dressed | null> {
  const kit = KITS[kitOf(a)]; if (!kit) return null; const old = LAID.get(a); if (old) return old;
  const d = yield* dressing(a, kit), tops = d.more.filter((f) => f.look === 'roof'), l = roofs(a, tops); d.more = d.more.filter((f) => !tops.includes(f)); COVERS.set(a, l); for (const q of l) if (q.part?.kind === 'glb' && MODELS[q.part.name]) d.parts.push({ x: q.x, z: q.z, part: q.part }); LAID.set(a, d); return d;
}
function laid(a: Area): Dressed | null { const g = laying(a); for (;;) { const q = g.next(); if (q.done) return q.value; } }
/** The floors that may be carved: stairs have painted steps, and what lies under other things is not seen. */
const SLABS = new Set(['stone', 'tiles', 'rock', 'ledge', 'lead', 'street', 'tread']);
/** Whether no ground is carved: on a phone, and where the address says ?flat=1, for a machine that finds it heavy. */
export const flatGround = (ctx: Ctx): boolean => ctx.input?.device === 'touch' || /[?&]flat=1(&|$)/.test((globalThis as { location?: { search: string } }).location?.search ?? '');
/** A lift that goes aslant hangs from a cable, and one sits in it. Its chair is drawn so much larger than its file; the seat, and the groove of the wheel, are so high. */
const glides = (l: { kind: string; low: readonly number[]; high: readonly number[]; self?: boolean }): boolean => l.kind === 'lift' && !l.self && Math.hypot(l.high[0] - l.low[0], l.high[2] - l.low[2]) > 20, CHAIR = 1.25, SEAT = 0.55, CABLE = 1.6 * CHAIR;
/** The second of `stand` at which one is on one's feet; it ends just after. */
const UP = 1.9;
/** The files an area is made of, besides those that always stay. */
export function needs(a: Area, flat = false): string[] {
  const out = new Set<string>(), low = laid(a), part = (n: string): void => { for (const q of [n, n + '-far']) if (MODELS[q]) { out.add(q); out.add(sheetOf(kitOf(a), n)); } };
  if (low) { for (const n of new Set(low.parts.map((p) => (p.part as { name: string }).name.replace(/-far$/, '')))) part(n); part('p-door'); part('p-lamp'); if (AIRS[a.id]) out.add('p-face-1111'); if (a.doors.some((d) => d.id === 'gate-pitdoor')) part('p-pitdoor'); if (a.doors.some((d) => d.id === SLAB.door)) { part(SLAB.part); out.add(sheetOf(kitOf(a), SLAB.part)); } if (a.props.some((q) => q.model === 'p-highpan')) part('p-highpan'); if (KITS[kitOf(a)].gable && a.floors.some((f) => f.door)) part(KITS[kitOf(a)].gable!); if (a.links.some((l) => l.look === 'holes')) { if (WALLPICS[kitOf(a)]) { out.add('p-holes'); if (a.id === 'gate') out.add('p-holes-far'); } else part('p-holes'); } }
  for (const n of landOf(a.id)) out.add(n); for (const q of KITS[kitOf(a)]?.prints ?? []) out.add(q.image); if (!flat) for (const f of a.floors) { const c = CARVED[groundOf(a.id, f.look)]; if (c && SLABS.has(f.look)) out.add(c.height); }
  if (low?.more.some((q) => q.tread)) out.add('p-face-1111');
  for (const q of low?.faces ?? []) { if (q.part.kind === 'glb') for (const n of [q.part.name, q.part.name + '-far']) if (MODELS[n]) out.add(n); out.add(q.pic); if (!flat && CARVED[q.pic]) out.add(CARVED[q.pic]!.height); }
  if (WALLPICS[kitOf(a)]) for (const n of [...Object.values(WALLPICS[kitOf(a)].looks), ...(WALLPICS[kitOf(a)].hewn ? [WALLPICS[kitOf(a)].hewn!] : [])]) { out.add(n); if (!flat && CARVED[n]) out.add(CARVED[n]!.height); }
  if (a.props.some((q) => q.model === 'p-pane')) part('p-underglow'); for (const q of a.lays ?? []) { out.add(q.model); if (!GROWN.test(q.model)) out.add(skinOf(q.model)); }
  if (a.ropes?.some((q) => !q.iron)) for (const n of ['p-robe-a', 'p-robe-b', 'p-knot-taut', 'p-knot-slack']) part(n);
  if (a.links.some((l) => l.floats)) part('p-floatmat'); if (a.id === 'low') { part('p-sinkfloor'); out.add('pan-rim'); out.add('panwall'); } if (a.links.some((l) => glides(l))) part('p-ropechair'); if (a.links.some((l) => l.alone)) out.add('plummet'); if (a.doors.some((d) => d.id === 'high-farwindow')) { part('p-window-shut-l'); part('p-window-shut-r'); out.add(sheetOf(kitOf(a), 'p-window-shut')); }
  { const n = KITS[kitOf(a)]?.board; if (n && a.signs?.some((q) => q.id.startsWith('board-'))) part(n); }
  for (const f of a.foes) for (const n of voices(f.kind)) out.add(n); for (const i of a.items) if (FINDS[i.item]?.startsWith('held-')) out.add(FINDS[i.item]);
  for (const p of a.people) { const q = PEOPLE[p.who]; if (q?.lays) out.add(q.lays[0]); }
  return [...out].filter((n) => !ALWAYS.includes(n) );
}
/** Sheets of things that are closed all round. The others hold walls, stairs, rock and heaps, thin sheets that one may come to stand behind. */
const CLOSED = new Set(['highpan']);
/** Whether the opening may be in view: it lies ahead, or close by. */
function through(l: Look, g: { at: [number, number, number]; y0: number; y1: number }): boolean {
  const x = g.at[0] - l.eye.x, y = g.at[1] - l.eye.y, z = g.at[2] - l.eye.z, d = Math.hypot(x, y, z), u = l.at.x - l.eye.x, v = l.at.y - l.eye.y, w = l.at.z - l.eye.z;
  return l.eye.y > g.y0 && l.eye.y < g.y1 && (d < 5 || (x * u + y * v + z * w) / d / Math.hypot(u, v, w) > 0.5);
}

/** All that stands on the stage for one area. */
interface Built {
  needs: string[]; things: Set<Thing>; models: string[]; area: Area;
  /** The area as one sees it when in it. */
  /** All of it is there. Before that nothing of it is shown. */
  whole?: boolean;
  fine: Thing;
  /** The same as another area sees it: only ground, rock in its simplest form and what is large, one model for each picture. */
  shell: Thing;
}

interface Shown { it: Thing; id: string }
interface Item extends Shown { near?: Thing; far?: Thing; /** Has still to be turned to the open side. */ turn?: boolean }
/** Narrow things that stand near each other, one draw; while one of them hides him, the others are shown without it. `each`: every piece by itself, made with the area, because its picture is let go afterwards. */
interface Loose { it: Thing; swap: Swap | null; pieces: { x: number; z: number; y0: number; y1: number; r: number; part: Part; /** Seconds it stays away yet. */ off: number }[]; each: Thing[]; own: Built }
interface Spark { it: Thing; t: number; long: number; x: number; y: number; z: number; vx: number; vy: number; vz: number; size: number; grow: number }

/** Three splashes of a few drops each, about the size of a finger's end. */
const SPLASH: [x: number, y: number, z: number, size: number, long: number, turn: number][][] = [
  [[0, 0, 0, 0.026, 1.5, 30], [0.055, 0.03, 0.01, 0.013, 1.1, 75], [-0.03, 0.06, -0.03, 0.009, 1.9, 110]], [[0, 0, 0, 0.02, 2.1, 65], [-0.05, -0.02, 0.03, 0.016, 1.2, 15], [0.035, 0.05, 0.02, 0.008, 1, 0]], [[0, 0, 0, 0.017, 1.3, 100], [0.04, -0.035, -0.02, 0.019, 1.7, 50], [-0.045, 0.025, 0.035, 0.011, 1.4, 140], [0.01, 0.08, 0, 0.007, 1, 0]],
];
/** The most of each kind in the air at once. */
const MOST: Record<string, number> = { chip: 11, dust: 5, lead: 7, spark: 10, ink: 9, bead: 20, flash: 2 };
export class Scene {
  readonly stage: Stage3D; private world: World; private ctx: Ctx; private built = new Map<string, Built>(); private over = false;
  private boards: { it: Thing; floor: Floor; fell?: number; mat?: Link; /** All that may break of one picture in this area, as one thing: drawn while every one of them still lies there. */ set?: { it: Thing; of: Floor[] } }[] = []; private doors: (Shown & { /** Too small to be seen from afar. */ near?: [number, number] })[] = []; private hung: Hung[] = []; private items: Item[] = []; private lamps: (Shown & { at: readonly number[]; post?: Thing })[] = []; private mists: Shown[] = []; private lifts: Shown[] = []; private cables: Shown[] = [];
  /** What is seen in his hands. */
  private step = 0; private arms = { right: '', left: '' }; /** What he is seen in: what he has put on, once its file is there. */ clothes: Record<string, string> = {}; private bodies = new Map<number, Puppet | BoxFoe | Figure | Family>(); private spare: (Puppet | BoxFoe | Figure | Family)[] = []; private hero: Puppet | Figure; private heap: Thing; private lock: Thing; private sparks: Spark[] = []; private spill = 0; private pool: Record<string, Spark[]> = {}; private marks = new Map<number, Thing>();
  readonly near: Near; readonly guide: Lamplighter; private time = 0; private swish: Swish; private lines: Lines; private chain: ChainLink; private cords: Cords; private breeze: Breeze; private nooses: Nooses; private far: Far; private slope: Thing | null = null; private mist: { near: number; far: number; color?: string } | null = null; private leads: Lead; private steam = 0; private cut: (b: Body) => Cut | null;

  constructor(ctx: Ctx, world: World, cut: (b: Body) => Cut | null) {
    this.world = world; this.cut = cut; this.ctx = ctx; this.flat = flatGround(ctx);
    const s = this.stage = stage3d(ctx, { sky: SKY, fog: FOG, tint: TINT, light: LIGHT });
    // Not 'lamp': the music by the lamps is called so, and when the game lets go of a file the stage drops the model of the same name.
    s.model('lamp-post', [{ kind: 'cylinder', radius: 0.06, height: 1.7, at: [0, 0.85, 0], color: '#3a3632' }, { kind: 'cylinder', radius: 0.4, top: 0.3, height: 0.12, at: [0, 0.06, 0], color: '#3f3c3a' }, { kind: 'cylinder', radius: 0.05, top: 0.3, height: 0.16, at: [0, 1.74, 0], color: '#4a443c' }]);
    s.model('flame', [{ kind: 'sphere', radius: 0.17, scale: [1, 1.5, 1], at: [0, 1.98, 0], color: '#ffc05a', bright: true }], 'shine');
    s.model('glow', [{ kind: 'sphere', radius: 0.34, detail: 10, color: '#f0a04040', bright: true }, { kind: 'sphere', radius: 0.6, detail: 12, color: '#f0a04022', bright: true }, { kind: 'sphere', radius: 0.95, detail: 12, color: '#f0a04014', bright: true }], 'clear');
    s.model('mist', [{ kind: 'box', size: [1, 1, 0.25], at: [0, 0.5, 0], color: '#f4f1eacc', bright: true }], 'clear');
    // Out in the open it only lies along the edge, thinner towards the top: a wall of it would hide whoever stands before the sky.
    s.model('mist-low', (['b4', '8c', '64', '3c', '1c'] as const).map((k, i) => ({ kind: 'box' as const, size: [1, 0.2, 0.25] as V, at: [0, 0.1 + i * 0.2, 0] as V, color: '#f4f1ea' + k, bright: true })), 'clear');
    if (!this.painted('heap', 'burden')) s.model('heap', [{ kind: 'box', size: [0.34, 0.2, 0.28], at: [0, 0.1, 0], color: '#3f3c39', bevel: 0.05 }, { kind: 'box', size: [0.24, 0.18, 0.22], at: [0.05, 0.29, 0.02], turn: [0, 30, 0], color: '#55514c', bevel: 0.05 }, { kind: 'sphere', radius: 0.1, at: [0.02, 0.5, 0], color: WARM, bright: true }], 'shine');
    for (const n of new Set(['find', ...Object.values(FINDS)])) if (n.startsWith('find')) for (const q of [n, n + '-far']) s.model(q, [{ kind: 'glb', name: 'p-' + q }], { image: 'parts', fit: 'file' });
    // A little warm light over everything that may be taken: it is seen from afar where the thing itself is only a stroke.
    s.card('gleam', { image: 'lit', height: 0.9, width: 0.9, origin: 'middle', paint: 'clear', color: '#ffffff90' });
    if (!this.painted('chest')) s.model('chest', [{ kind: 'box', size: [0.95, 0.5, 0.6], at: [0, 0.25, 0], color: '#6b6257', bevel: 0.05 }, { kind: 'box', size: [1, 0.08, 0.64], at: [0, 0.52, 0], color: '#4f4a46' }]);
    if (!this.painted('sign')) s.model('sign', [{ kind: 'box', size: [0.08, 1.1, 0.08], at: [0, 0.55, -0.03], color: '#5a4c3c' }, { kind: 'box', size: [0.7, 0.45, 0.05], at: [0, 1.05, 0.04], color: '#a8987c' }]);
    s.model('person', [{ kind: 'cylinder', radius: 0.32, top: 0.2, height: 1.35, at: [0, 0.68, 0], color: '#7e7468' }, { kind: 'sphere', radius: 0.15, at: [0, 1.56, 0], color: '#c9ab90' }]);
    if (!this.painted('plate', 'basket')) s.model('plate', [{ kind: 'box', size: [2.4, 0.16, 2.4], at: [0, -0.08, 0], color: '#737a84', bevel: 0.03 }, { kind: 'box', size: [0.1, 1.1, 0.1], at: [-1.1, 0.55, 1.1], color: '#50555c' }, { kind: 'box', size: [0.1, 1.1, 0.1], at: [1.1, 0.55, 1.1], color: '#50555c' }]);
    s.model('mark', [{ kind: 'sphere', radius: 0.07, color: '#b03a26', bright: true }], 'shine');
    s.model('spark', [{ kind: 'sphere', radius: 0.034, detail: 8, color: '#d98f3a', bright: true }], 'shine'); s.model('ink', [{ kind: 'sphere', radius: 0.05, detail: 8, color: '#26221e', bright: true }]); s.model('chip', [{ kind: 'sphere', radius: 0.05, detail: 5, scale: [1, 0.7, 0.85], turn: [20, 35, 10], color: '#3a3733' }]);
    // What splashes and splinters: a few small uneven drops that fly together, no two of the three alike.
    for (const [i, drops] of SPLASH.entries()) s.model('drops' + i, drops.map(([x, y, z, size, long, turn]) => ({ kind: 'sphere' as const, radius: size, detail: 5, scale: [0.7, long, 0.55] as [number, number, number], at: [x, y, z] as [number, number, number], turn: [turn, turn * 2.3, turn * 0.7] as [number, number, number], color: '#34312d' })));
    s.model('flash', [{ kind: 'sphere', radius: 0.14, detail: 10, color: '#24211e50', bright: true }], 'clear'); s.model('dust', [[0.15, '0b'], [0.125, '0c'], [0.1, '0c'], [0.072, '0b'], [0.042, '0a']].map(([radius, pale]) => ({ kind: 'sphere' as const, radius: radius as number, detail: 9, color: '#5d5850' + pale })), 'clear'); s.model('bead', [[0, 0, 0], [0.2, 0.17, 0.1], [-0.17, 0.26, -0.12], [0.06, -0.24, -0.2]].map((at) => ({ kind: 'sphere' as const, radius: 0.05, detail: 5, scale: [0.8, 1.7, 0.8] as [number, number, number], at: at as [number, number, number], color: '#5f5a52' }))); s.model('lead', [{ kind: 'sphere', radius: 0.045, detail: 8, color: WARM, bright: true }], 'shine');
    // Edges darker than the middle would look like a hole: it is one even wash.
    s.model('shade', [{ kind: 'cylinder', radius: 1, height: 0.02, color: '#1b1a187a', bright: true }], 'clear'); s.model('pillow', [{ kind: 'box', size: [0.72, 0.2, 0.46], at: [0, 0.11, 0], color: '#cfcabf', bevel: 0.09 }]);
    s.model('junk', [{ kind: 'box', size: [1.1, 1.5, 0.6], color: '#4a443d', bevel: 0.04 }, { kind: 'box', size: [0.46, 1.2, 0.06], at: [-0.25, 0, 0.32], color: '#6a6258' }, { kind: 'box', size: [0.46, 1.2, 0.06], at: [0.25, 0, 0.32], color: '#6a6258' }, { kind: 'box', size: [0.09, 0.4, 0.09], at: [0.45, -0.9, 0.2], color: '#37322d' }, { kind: 'box', size: [0.09, 0.4, 0.09], at: [-0.45, -0.9, 0.2], color: '#37322d' }]);
    s.card('halo', { image: 'halo', height: 1, width: 1, origin: 'middle', paint: 'clear' });
    this.heap = s.add('heap', { visible: false }); this.heapGlow = s.add('glow', { parent: this.heap, y: 0.36, scale: 0.42 }); s.model('rope', [{ kind: 'cylinder', radius: 0.035, height: 1, at: [0, 0.5, 0], color: '#4b453d' }]); this.lock = s.add('mark', { visible: false, face: 'viewer' });
    const h = world.hero; this.near = new Near(ctx, s, (n) => this.strip(n)); this.near.there(first(world.areas, h, world.deeds.worn));
    this.hero = this.make('hero', world.hero.tall) as Puppet | Figure; this.hero.wear(world.hero); if (this.hero instanceof Figure) this.hero.onGround((x, z, y) => world.ground.floorAt(x, z, y));
    for (const n of movesOf(world.deeds.worn.right)) this.learns(n);
    this.swish = new Swish(s); this.guide = new Lamplighter(s, this.near); this.lines = new Lines(s); this.chain = new ChainLink(s); this.cords = new Cords(s); this.breeze = new Breeze(s); this.nooses = new Nooses(s); this.far = new Far(s, stepOf(world.deeds)); this.leads = new Lead(s, () => (this.hero instanceof Figure ? this.hero.shins() : []), (n) => this.near.has([n]));
    for (const a of world.areas) { for (const _ of this.raise(a)) void _; this.built.get(a.id)!.whole = true; }
    ctx.release(COPIED);
  }
  /** The play is left: what is still on its way is not built any more. */
  stop(): void { this.over = true; this.near.stop(); }

  /** A thing that stands alone, from the painted parts; false if there is none. */
  private painted(name: string, part = name): boolean { if (!MODELS['p-' + part]) return false; this.stage.model(name, [{ kind: 'glb', name: 'p-' + part }], { image: 'parts', fit: 'file' }); return true; }
  /** Fetches the files of an area and builds it, a little in every frame, so that the play does not stand still. */
  async bring(a: Area): Promise<boolean> {
    if (this.built.has(a.id)) return true; const breath = (): Promise<void> => this.ctx.time.wait(0.01);
    let from = Date.now(); for (const _ of laying(a)) { void _; if (Date.now() - from < 5) continue; await breath(); if (this.over) return false; from = Date.now(); }
    // The files of what lies behind go first, or for a moment there would be more on the card than it holds.
    while (this.going.length) { this.sweep(this.going[0], 4); await breath(); if (this.over) return false; }
    this.coming = needs(a, this.flat); await this.ctx.load([...this.coming.filter(soundless), ...COPIED.filter((n) => ALWAYS.includes(n))]); await breath(); from = Date.now();
    // A file that did not come is only missed here: then nothing of the area stays, and it is fetched again later.
    try { for (const _ of this.raise(a)) { void _; if (Date.now() - from < 5) continue; await breath(); if (this.over) return false; from = Date.now(); } } catch { this.coming = []; await breath(); if (!this.over) { this.drop(a.id); this.ctx.release(COPIED); } return false; }
    void this.voices(this.coming.filter((n) => !soundless(n))); this.coming = []; this.built.get(a.id)!.whole = true; this.ctx.release(COPIED); return true;
  }
  /** The hero's motions with other weapons: those of the one in his hand are there from the start, all others come when the rest is done, or at once when he takes one up. */
  private known = new Set<string>();
  private learns(file: string): void { if (this.known.has(file) || !(this.hero instanceof Figure)) return; this.known.add(file); this.hero.learns(file); }
  async learn(files: string[] = MOVES): Promise<void> { for (const n of files) if (!this.known.has(n)) { await this.ctx.load([n]); if (this.over) return; this.learns(n); } }
  /** What only the foes of an area are heard with comes after it, and nobody waits for it. If its area is gone by then, it goes too: a file on its way cannot be let go. */
  private still = new Set<string>();
  private async voices(files: string[]): Promise<void> {
    for (const n of files) this.still.add(n); await this.ctx.load(files); for (const n of files) this.still.delete(n); if (this.over) return;
    const used = new Set([...this.coming, ...[...this.built.values()].flatMap((q) => q.needs)]), free = files.filter((n) => !used.has(n)); if (free.length) this.ctx.release(free);
  }
  /** Takes an area away that the world has let go, with every file no other area uses. */
  drop(id: string): void {
    const b = this.built.get(id); if (!b) return; this.built.delete(id); this.paths = null;
    const w = this.world, stays = (q: { it: Thing }): boolean => !b.things.has(q.it), kinds = new Set(w.areas.flatMap((a) => a.foes.map((f) => f.kind)));
    this.boards = this.boards.filter(stays); this.doors = this.doors.filter(stays); this.hung = this.hung.filter((q) => !b.things.has(q.whole)); this.let = this.let.filter(stays); this.items = this.items.filter(stays); this.lamps = this.lamps.filter(stays); this.mists = this.mists.filter(stays); this.lifts = this.lifts.filter(stays); this.cables = this.cables.filter(stays); for (const q of this.people) if (!stays(q)) q.man?.remove(); this.people = this.people.filter(stays); this.pools = this.pools.filter(stays); this.warmths = this.warmths.filter(stays);
    this.ropes = this.ropes.filter((q) => !b.things.has(q)); this.cords.forget((q) => b.things.has(q)); this.breeze.forget((q) => b.things.has(q)); this.swaps = this.swaps.filter((q) => !b.things.has(q.near)); this.loose = this.loose.filter((q) => q.own !== b); this.topples = this.topples.filter((q) => !b.things.has(q.wall));
    // Bodies of foes that no area here has any more.
    for (const [i, p] of this.bodies) if (!w.all.some((f) => f.id === i)) { p.visible = false; this.bodies.delete(i); this.cover.delete(i); this.spare.push(p); }
    for (const i of this.cover.keys()) if (i < 0 || !w.all.some((f) => f.id === i)) this.cover.delete(i);
    this.spare = this.spare.filter((p) => { if (kinds.has(p.sort)) return true; if (p instanceof Figure) { this.halos.get(p)?.it.remove(); this.halos.delete(p); } p.remove(); return false; });
    if (this.pan && b.things.has(this.pan.it)) this.pan = null; if (this.slope && b.things.has(this.slope)) this.slope = null;
    // What has come down from above hangs on no area, yet its model is this one's: a model still in use cannot go, and then nothing here would.
    if (b.models.includes('junk-falls')) { for (const q of this.falling) { q.dark.remove(); q.it.remove(); } this.falling = []; }
    if (b.models.includes('lead-block')) this.leads.clear();
    for (const t of b.things) t.remove(); this.going.push(b);
  }
  /** Areas that have been taken away and whose models still have to go: a few in every frame, for each one costs a look over the whole stage. The files go after the last of them. */
  private going: Built[] = [];
  /** Files that have been sent for by an area that is not built yet. Empty again once it stands: from then on the area itself holds them, and lets them go with it. */
  private coming: string[] = [];
  private sweep(b: Built, most: number): void {
    for (const m of b.models.splice(0, most)) if (![...this.built.values()].some((q) => q.models.includes(m))) this.stage.drop(m); if (b.models.length) return; this.going.splice(this.going.indexOf(b), 1);
    const used = new Set([...this.coming, ...[...this.built.values()].flatMap((q) => q.needs)]), free = b.needs.filter((n) => !used.has(n) && !this.near.keeps(n) && !this.still.has(n)); if (free.length) this.ctx.release(free);
  }

  /** This file goes: whoever is made of it is taken off the stage, and made anew when it is back. False if an area itself has need of it, as of a weapon that lies there. */
  private strip(file: string): boolean {
    if ([...this.built.values()].some((b) => b.needs.includes(file))) return false;
    const of = (p: { sort: string }): boolean => p !== this.hero && filesOf(p.sort).includes(file), off = (p: Puppet | BoxFoe | Figure | Family): void => { if (p instanceof Figure) { this.halos.get(p)?.it.remove(); this.halos.delete(p); } p.remove(); };
    for (const [i, p] of this.bodies) if (of(p)) { off(p); this.bodies.delete(i); } this.spare = this.spare.filter((p) => { if (of(p)) off(p); return !of(p); });
    for (const p of this.people) if (p.man && folkOf(p.place.who).includes(file)) { p.man.remove(); p.man = null; } if (file === 'pair') this.chain.strip();
    // It is never let go while he has it on; if it were, he would stand there in his own clothes and not with none.
    if (file.startsWith('wear-')) { for (const n of Object.keys(this.clothes)) if ('wear-' + this.clothes[n] === file) this.clothes[n] = ''; if (this.hero instanceof Figure) this.hero.dress(this.clothes); }
    this.guide.strip(file); this.leads.strip(file); if (file === 'held-pillow') { for (const it of this.soft) it.remove(); this.soft = []; } return true;
  }
  /** Everybody whose file may be needed here. */
  private all = (): Who[] => [
    ...this.world.all.map((f): Who => ({ files: filesOf(f.sort), at: { x: f.x, y: f.y + f.lift, z: f.z }, far: this.away(f) })).filter((q) => q.files.length > 0),
    ...this.people.filter((p) => this.world.there(p.place) && PEOPLE[p.place.who]).map((p): Who => ({ files: folkOf(p.place.who), at: { x: p.it.x, y: p.it.y, z: p.it.z }, folk: true })),
    ...this.guide.who(),
  ];

  /** Builds an area; it may be interrupted at every yield. */
  private *raise(a: Area): Generator<void> {
    const stage = this.stage, fine = stage.add(null), shell = stage.add(null, { visible: false }), own: Built = { needs: needs(a, this.flat), things: new Set([fine, shell]), models: [], area: a, fine, shell }, cells = new Map<string, Part[]>(), kit = KITS[kitOf(a)], low = laid(a); this.built.set(a.id, own); this.paths = null;
    const s = { add: (name: string | null, def?: ThingDef): Thing => { const t = stage.add(name, { parent: fine, ...def }); own.things.add(t); return t; }, model: (name: string, parts: Part[], look?: Paint | ModelLook): void => { for (const q of this.going) { const i = q.models.indexOf(name); if (i >= 0) { q.models.splice(i, 1); stage.drop(name); } } stage.model(name, parts, look); own.models.push(name); } };
    const lamps: Lamp[] = [...a.rests.map((r): Lamp => ({ at: [r.at[0], r.at[1] + 2, r.at[2]], color: WARM, radius: 9, power: a.id === 'street' ? 0.4 : 0.9 })), ...a.lamps.map((l): Lamp => ({ at: l.at, color: l.color ?? WARM, radius: l.radius, power: a.id === 'street' ? 0.3 : 0.75 }))];
    // Right beside a lamp a corner has all the red it can take, and more light would only add green: a stone there turned the colour of moss. So much green and blue is taken away again that it stays as warm as a little further off.
    const lights: Lamp[] = [...lamps, ...a.rests.map((r): Lamp => ({ at: [r.at[0], r.at[1] + 1.85, r.at[2]], color: '#00ff99', radius: 3.5, power: -0.55 }))];
    // The pale floors of these two are already as light as they can be, so the lamp left them olive: there more is taken away, and wider.
    const ground: Lamp[] = PALE.has(a.id) ? a.rests.map((r): Lamp => ({ at: [r.at[0], r.at[1] + 1.85, r.at[2]], color: '#00ffb0', radius: 6.5, power: -0.9 })) : [];
    // What is dark by itself never has all the red it can take: without its green and blue nothing but red is left. On the beam, where most is taken away, such parts are drawn on their own.
    const dim = (c?: string): boolean => a.id === 'beam' && !!c && [1, 3, 5].reduce((n, i) => n + parseInt(c.slice(i, i + 2), 16), 0) < 480;
    // What some foes throw is painted on a picture that goes when all is built.
    // What comes down from above in the plain: a wardrobe, held by its middle. It falls too fast for more than its simple form.
    if (a.falls?.length && MODELS['p-wardrobe']) s.model('junk-falls', [{ kind: 'glb', name: MODELS['p-wardrobe-far'] ? 'p-wardrobe-far' : 'p-wardrobe', at: [0, -1.05, 0] }], { image: sheetOf('field', 'p-wardrobe'), fit: 'file' });
    // What slides from the back of the one who bears for all: a pile of the same pigs that lie about down there, a metre and a half wide.
    if (a.foes.some((f) => f.kind === 'allbearer') && MODELS['p-load']) s.model('lead-block', [{ kind: 'glb', name: 'p-load', scale: [0.75, 1.5, 1.25] }], { image: sheetOf(kitOf(a), 'p-load'), fit: 'file' });
    if (a.foes.some((f) => FIGURES[f.kind]?.foe?.tosses)) for (const [part] of JUNK) if (MODELS[part]) s.model('junk-' + part, [{ kind: 'glb', name: part }], { image: sheetOf('field', part), fit: 'file' });
    // Only what a lamp reaches is cut into small pieces for its light.
    // In a narrow street the fronts of the houses stand in the shade, and still one has to see what they are made of.
    const soft: typeof FILL | null = SOFT[a.id] ? { ...FILL, ...SOFT[a.id] } : null;
    // In the iron so much is cut up for the light of the lamps that a cell of it would take too long to build in one go.
    // Floor lies there above floor, a hundred metres high: only those beside a lamp take its light.
    const shaft = a.id === 'chain', lamplit = shaft ? CELL : CELL * 2;
    const lit = new Set<string>(), fills = new Set<string>(), half = (p: Part): number => (p.kind === 'plate' ? Math.max(...p.points.map((q) => Math.hypot(...q))) : p.kind === 'box' ? Math.hypot(...p.size) / 2 : 4);
    // Seen from another area, a part of its own is always its simple form.
    const seen = new Map<string, Part[]>(), afar = (pic: string, ...l: Part[]): void => { const p = l.map((q) => (q.kind === 'glb' && !q.name.endsWith('-far') && MODELS[q.name + '-far'] ? { ...q, name: q.name + '-far' } : q)), c = seen.get(pic); if (c) c.push(...p); else seen.set(pic, [...p]); };
    const put = (x: number, z: number, p: Part, look = '', floor = false, only = ''): void => {
      // The boards over the lamp on the plain stay grey: its light would turn so dark a ceiling brown.
      // Painted blocks lie in wider cells, those in the light of a lamp apart from the rest, one for each picture; dark ones keep a little of their own shade.
      // In the chain one stands over the other, so many cells are in view at once: there the dark ground is drawn with the floor it lies on. In the street too, which has no draw to spare.
      const fresh = kit && (!floor || look === 'under') ? WALLPICS[kitOf(a)]?.looks[look] : undefined, pic = fresh ?? (kit ? groundOf(a.id, look) : ''), near = !(look === 'roof' && a.id === 'field') && lamps.some((l) => reaches(l, look === 'felt' && p.kind === 'glb' ? { kind: 'box', size: [1, 0.1, 1], at: p.at!, color: '#ffffff' } : p, x, z) && !(shaft && p.kind === 'plate' && Math.abs(heightOf(p) - l.at[1]) > l.radius + 3)), small = !shaft && a.id !== 'street' && p.kind === 'glb' && p.name.startsWith('p-shade-'), wide = small ? FOOTWIDE[a.id] ?? FOOTCELL : (near ? lamplit : pic || a.id !== 'gate' || look === 'cloth' ? CELL * 4 : CELL) * (kit?.wide ?? 1), k = `${pic}:${small ? 'small' : ''}${(floor && kit && SLABS.has(look) || fresh) && CARVED[pic] && own.needs.includes(CARVED[pic]!.height) ? 'carved' : ''}${near ? 'lit' : ''}${near && dim(kit?.tints?.[look]) ? 'dim' : ''}${Math.floor(x / wide)},${Math.floor(z / wide)}`; if (pic) p.color = kit?.tints?.[look] ?? (fresh ? undefined : SHADE[look]) ?? '#ffffff'; if (fresh) fills.add(k); if (a.id === 'gate' && !(near && floor)) { const q = inked(pic, look); if (q !== 1) p.color = dimmed(p.color ?? '#ffffff', q); } if (kit?.tones) { const fades = p.kind === 'box' && look.startsWith('shaft'), high = fades ? p.size[1] / 2 - 0.01 : 0, base = p.color ?? '#ffffff', y = heightOf(p), soft = (v: number): number => (fresh ? 0.45 + 0.55 * v : v), t = soft(tone(a, kit, x, y + high, z)); if (t < 1) p.color = dimmed(base, t * (look.endsWith('-old') && !fresh ? OLD : 1)); if (fades && p.kind === 'box') p.bottom = dimmed(base, soft(tone(a, kit, x, y - high, z))); }
      if (only === 'far') { afar(pic, p); return; }
      // Of a very large wall only the piece the light falls on is cut up; what is left of it only roughly, for the same soft light.
      const into = (k: string, ...l: Part[]): void => { let c = cells.get(k); if (!c) cells.set(k, c = []); c.push(...l); if (near) lit.add(k); };
      if (near && a.id === 'street' && p.kind === 'box' && p.size[0] * p.size[1] > 300 && !p.turn?.[0] && !p.turn?.[2]) { const [bright, ...rest] = around(p, lamps); into(k, bright); if (rest.length) into(k.replace(/-?\d+,-?\d+$/, (q) => 'whole' + q), ...rest); } else into(k, p);
      if (only !== 'near' && !shutIn(a.id, x, z) && (pic || half(p) > 6)) afar(pic, p);
    };
    for (const f of a.floors) if (f.bears !== undefined || f.door || f.layer || lidOf(a, f)) {
      const name = `f-${a.id}-${own.models.length}`, xs = f.p.map((p) => p[0]), zs = f.p.map((p) => p[1]), long = Math.max(...zs) - Math.min(...zs), wide = Math.max(...xs) - Math.min(...xs);
      // A narrow bridge of boards on ropes, laid from pieces of two metres.
      if (kit && MODELS['p-bridge'] && f.look === 'planks' && Math.abs(wide - 1.8) < 0.3 && f.p.every((p) => p[2] === f.p[0][2])) {
        const n = Math.max(1, Math.round(long / 2)); s.model(name, Array.from({ length: n }, (_, i): Part => ({ kind: 'glb', name: 'p-bridge', at: [(Math.max(...xs) + Math.min(...xs)) / 2, f.p[0][2], Math.min(...zs) + (i + 1) * long / n], scale: [wide / 1.8, 1, long / n / 2] })), { image: 'parts', fit: 'file', twoSided: true }); this.boards.push({ it: s.add(name), floor: f }); continue;
      }
      const pic = kit ? groundOf(a.id, f.look) : ''; s.model(name, [pic ? { ...slab(f), color: '#ffffff' } : slab(f)], pic ? { image: pic, tile: tileOf(pic) } : {}); const it = s.add(name, { visible: !f.door }); if (!f.door) this.boards.push({ it, floor: f, mat: lidOf(a, f) }); else this.leans(a, f, it, name); yield; }
    { const of = kit ? this.boards.filter((b) => a.floors.includes(b.floor) && b.floor.bears !== undefined && !b.floor.layer && !b.mat && own.things.has(b.it) && !(b.floor.look === 'planks' && MODELS['p-bridge'] && Math.abs(Math.max(...b.floor.p.map((p) => p[0])) - Math.min(...b.floor.p.map((p) => p[0])) - 1.8) < 0.3)) : [], pics = new Set(of.map((b) => groundOf(a.id, b.floor.look)));
      if (of.length > 1 && pics.size === 1) { const pic = [...pics][0], name = `f-${a.id}-set`; s.model(name, of.map((b) => (pic ? { ...slab(b.floor), color: '#ffffff' } : slab(b.floor))), pic ? { image: pic, tile: tileOf(pic) } : {}); const set = { it: s.add(name, { visible: false }), of: of.map((b) => b.floor) }; for (const b of of) b.set = set; yield; } }
    const bare = kit ? roofed(a) : new Set<Floor>(), treads = new Map<Part, Floor & { tread?: Tread }>();
    for (const f0 of [...a.floors, ...(low?.more ?? [])]) if (!bare.has(f0) && f0.bears === undefined && !f0.door && !f0.layer && !lidOf(a, f0) && f0.look !== 'unseen' && !f0.felt && !low?.gone.has(f0)) {
      const f: Floor = low?.lower.has(f0) ? { ...f0, p: f0.p.map(([x, z, y]): [number, number, number] => [x, z, y - low.lower.get(f0)!]) } : f0, thick = f.thick ?? 0.4, bed = kit && f.look === 'wood' && thick >= 0.3;
      const one = (q: Floor, over = 0): void => { const p = slab(q, over) as Part & { at: V }; if ((q as { tread?: Tread }).tread) treads.set(p, q); put(p.at[0], p.at[2], p, q.look, q.look === f.look && !low?.lower.has(f0)); if (kit?.even?.flat?.some((l) => l === q.look || l === q.look.split('-')[0])) { p.bright = true; p.color = kit.tints?.[q.look] ?? p.color; } else if (kit?.even?.looks.includes(q.look.split('-')[0])) p.color = dimmed(p.color ?? '#ffffff', evened(q, kit.even.share)); };
      // Boards lie on a bed of stone: one dark block of wood would be heavier in the picture than the people on it.
      // Where light falls down a shaft, only the upper edge of a slab takes it.
      if (kit?.tones && f.look === 'ledge' && thick > EDGE * 2) { one({ ...f, thick: EDGE }); const n = f.p.length, mx = f.p.reduce((q, c) => q + c[0], 0) / n, mz = f.p.reduce((q, c) => q + c[1], 0) / n, wide = 1.006; one({ ...f, look: 'under', thick: thick - EDGE, p: f.p.map(([x, z, y]): [number, number, number] => [mx + (x - mx) * wide, mz + (z - mz) * wide, y - EDGE]) }); }
      else if (bed) { one({ ...f, thick: BOARD }); one({ ...f, look: 'rock', thick: thick - BOARD, p: f.p.map(([x, z, y]): [number, number, number] => [x, z, y - BOARD]) }); } else one(f);
    }
    // The hollows: the ground itself, but a mesh, in the light of the slab it lies in.
    for (const q of a.lays ?? []) if (GROWN.test(q.model)) { const [n, m, o] = q.turn.map((v) => v / DEG), up = [-Math.sin(o) * Math.cos(n), Math.cos(o) * Math.cos(n), Math.sin(n)], x = up[0] * Math.cos(m) + up[2] * Math.sin(m), z = up[2] * Math.cos(m) - up[0] * Math.sin(m), p: Part = { kind: 'glb', name: q.model, at: [...q.at] as V, turn: [...q.turn] as V, scale: [...q.size] as V }; const side = /^p-mudclay-[23]$/.test(q.model); put(q.at[0], q.at[2], p, side ? 'bank-1' : q.model.startsWith('p-mudclay-') ? 'earth' : 'grass', true); if (side) { /* it goes on into the banks beside it, and like them it is never black */ p.bright = true; p.color = dimmed(kit?.tints?.['bank-1'] ?? '#ffffff', 0.84); } else if (kit?.even) p.color = dimmed(p.color ?? '#ffffff', evened({ p: [[0, 0, 0], [1, 0, -x / up[1]], [0, 1, -z / up[1]]], look: 'grass' }, kit.even.share)); }
    if (kit) for (const q of COVERS.get(a) ?? []) if (q.part?.kind !== 'glb') { const p = q.floor ? slab(q.floor) : q.part!; put(q.x, q.z, p, q.look, false, q.far ? 'far' : q.near ? 'near' : ''); if (q.dim) p.color = dimmed(p.color ?? '#ffffff', q.dim); }
    // Blocks under a stair and beams under a gallery are as dark as the slabs they carry, and reach a hair into each other, so that no light comes through between them.
    // The posts under one flight stand side by side: all of them in one plane and a little into one another, or the narrow side of each shows as a bright thread. Those of another flight lie in another plane.
    const flight = (q: Wall): number => (Math.round(Math.min(...(Math.abs(q.a[0] - q.b[0]) > Math.abs(q.a[1] - q.b[1]) ? [q.a[0], q.b[0]] : [q.a[1], q.b[1]]))) % 3 + 3) % 3;
    for (const q of a.walls) if (!q.door && q.look !== 'unseen' && !low?.gone.has(q)) for (const o of bands(kit, low?.body.get(q) ?? q)) { const stone = kit?.tones && o.look === 'ledge'; put((q.a[0] + q.b[0]) / 2, (q.a[1] + q.b[1]) / 2, upright(stone ? { ...longer(o, 0.06 + flight(q) * 0.003), t: o.t + 0.04 } : o), stone ? 'under' : o.look); }
    if (!kit?.ladder) for (const l of a.links) if (l.kind === 'ladder' && !l.look) {
      const high = l.high[1] - l.low[1], c = Math.cos(l.yaw / DEG), n = Math.sin(l.yaw / DEG), at = (u: number, y: number): V => [l.low[0] + c * u + n * 0.2, l.low[1] + y, l.low[2] - n * u + c * 0.2];
      for (const u of [-0.28, 0.28]) put(l.low[0], l.low[2], { kind: 'box', size: [0.07, high + 0.9, 0.07], at: at(u, (high + 0.9) / 2), turn: [0, l.yaw, 0], color: '#5a5148' });
      for (let y = 0.3; y < high + 0.6; y += 0.36) put(l.low[0], l.low[2], { kind: 'box', size: [0.52, 0.05, 0.05], at: at(0, y), turn: [0, l.yaw, 0], color: '#6a6055' });
    }
    // Holes cut into the rock, a piece for every 1.8 metres: close together below, farther and farther apart above.
    const rock = WALLPICS[kitOf(a)]?.looks.cliff, holes: { x: number; z: number; part: Part }[] = [];
    if (low && MODELS['p-holes']) for (const l of a.links) if (l.look === 'holes') {
      // They end a hand's breadth below the edge: whoever stands up there does not see the back of them.
      const high = l.high[1] - l.low[1] - 0.2, n = Math.max(1, Math.round(high / 1.8)), all = n + 0.12 * n * (n - 1) / 2; let y = l.low[1];
      for (let i = 0; i < n; i++) { const part = high * (1 + 0.12 * i) / all; holes.push({ x: l.low[0], z: l.low[2], part: { kind: 'glb', name: 'p-holes', at: [l.low[0] + Math.sin(l.yaw / DEG) * HOLES, y, l.low[2] + Math.cos(l.yaw / DEG) * HOLES], turn: [0, l.yaw, 0], scale: [1, part / 1.8, 1], bright: true, color: shadeOf(-Math.sin(l.yaw / DEG), -Math.cos(l.yaw / DEG)) } }); y += part; }
    }
    for (const q of [...(low?.faces ?? []), ...(rock ? holes.map((h): Dressed['faces'][0] => ({ ...h, pic: rock, side: 'near' })) : [])]) {
      if (q.side === 'far') { afar(q.pic, q.part); continue; }
      if (q.look) { put(q.x, q.z, q.part, q.look, true, 'near'); continue; }
      const near = lamps.some((l) => reaches(l, q.part, q.x, q.z)), wide = q.sheet || q.fine ? FOOTWIDE[a.id] ?? FOOTCELL : (near ? lamplit : CELL * 4) * (a.id === 'low' ? 8 : a.id === 'chain' || WALLPICS[kitOf(a)]?.gloom ? 2 : 1), k = `${q.pic}:${q.sheet ? 'smallsheet' : q.fine ? 'small' : own.needs.includes(q.pic + '-h') ? 'carved' : ''}${near ? 'lit' : ''}${near && dim(q.part.color) ? 'dim' : ''}${q.tile ? 'tile' + q.tile + ' ' : ''}${Math.floor(q.x / wide)},${Math.floor(q.z / wide)}`;
      let c = cells.get(k); if (!c) cells.set(k, c = []); c.push(q.part); fills.add(k); if (near) lit.add(k); if (q.side !== 'near' && !shutIn(a.id, q.x, q.z) && !(q.part.kind === 'glb' && turnedAway(a.id, q.part.name, q.part.at![0], q.part.at![2], q.part.turn?.[1] ?? 0))) afar(q.pic, q.part);
    }
    if (low) {
      const drawn = new Map<string, Part[]>(), lay = (x: number, z: number, p: Part): void => { const pic = sheetOf(kitOf(a), (p as { name: string }).name.replace('-far', '')), w = pic === 'parts' ? WIDE * (['field', 'high', 'chain'].includes(a.id) ? 3 : 2) : cellOf(a.id, pic), one = (v: number): number => Math.floor(v / w), half = (v: number): number => (Math.floor(v / w * 2) + 0.5) / 2 - 0.5, at = QUARTERED.has(`${a.id}:${pic}:${one(x)},${one(z)}`) ? half : one, k = `${pic}:${at(x)},${at(z)}${a.id === 'chain' ? ',' + Math.floor(((p as { at: V }).at[1] - LINK0) / LINK) : ''}`; let c = drawn.get(k); if (!c) drawn.set(k, c = []); c.push(p); };
      const swing: { name: string; p: Part & { at?: V } }[] = [];
      for (const p of low.parts) { const n = (p.part as { name: string }).name; if (SWINGS[n] && this.breeze) swing.push({ name: n, p: p.part as Part & { at?: V } }); else lay(p.x, p.z, p.part); }
      if (swing.length) this.breeze.hang(a, swing, (name, n, parts) => s.model(name, parts, { image: sheetOf(kitOf(a), n), fit: 'file', twoSided: true, ...(soft ? { lamps: [soft] } : {}) }), s.add);
      // What the eye does not make way for (map/ground.ts, slim) is left out while it hides him, and so it is not one with the rest.
      const thin = a.walls.filter((q) => slim(q) && q.look !== 'rail' && q.y1 - q.y0 > 1.3 && q.y1 - q.y0 < 14), alone = new Map<Part, Loose['pieces'][0]>();
      for (const p of low.parts) { const y = (p.part as { at: V }).at[1], q = thin.find((o) => Math.hypot((o.a[0] + o.b[0]) / 2 - p.x, (o.a[1] + o.b[1]) / 2 - p.z) < 0.6 && y > o.y0 - 0.3 && y < o.y1); if (q) alone.set(p.part, { x: p.x, z: p.z, y0: q.y0, y1: q.y1, r: Math.max(q.t, Math.hypot(q.a[0] - q.b[0], q.a[1] - q.b[1])) / 2 + 0.05, part: p.part, off: 0 }); }
      const apart = function* (this: Scene, k: string, parts: Part[], swap: Swap | null, image: string, twoSided: boolean): Generator<void> {
        const groups = new Map<string, Loose['pieces']>(); for (const p of parts) { const q = alone.get(p); if (!q) continue; const c = `${Math.floor(q.x / HANDFUL)},${Math.floor(q.z / HANDFUL)}`; let g = groups.get(c); if (!g) groups.set(c, g = []); g.push(q); }
        for (const [c, pieces] of groups) { const name = `l-${a.id}-${k}-${c}`; s.model(name, pieces.map((q) => q.part), { image, fit: 'file', twoSided }); const each = pieces.length < 2 ? [] : pieces.map((q, i) => { s.model(`${name}-${i}`, [q.part], { image, fit: 'file', twoSided }); return s.add(`${name}-${i}`, { visible: false }); }); this.loose.push({ it: s.add(name), swap, pieces, each, own }); yield; }
      }.bind(this);
      for (const q of kit?.blocks ?? []) put(q.at[0], q.at[2], { ...(q.round ? { kind: 'cylinder', radius: q.round[0], top: q.round[1], height: q.round[2], sides: a.id === 'high' && q.round[0] > 3 && q.round[0] < 9 ? 11 : 16 } : q.plate ? { kind: 'plate', points: q.plate[0], depth: q.plate[1] } : { kind: 'box', size: q.size ?? [1, 1, 1] }), at: [...q.at], turn: q.turn ?? [0, 0, 0], color: q.color ?? '#ffffff' }, q.look);
      if (!rock) for (const h of holes) lay(h.x, h.z, h.part);
      // Only what somebody has written up stands on a board. What is merely looked at has none: it would point at the answer.
      if (MODELS['p-sign']) for (const q of a.signs ?? []) { const name = q.id.startsWith('board-') || BOARDS.includes(q.id) ? kit?.board ?? 'p-sign' : PAPERS.includes(q.id) ? 'p-find-paper' : ''; if (name) lay(q.at[0], q.at[2], { kind: 'glb', name, at: [...q.at] as V, turn: [0, q.yaw ?? 0, 0] }); }
      const wide = new Map<string, { parts: Part[]; look: { image: string; fit: 'file'; twoSided: boolean; lamps?: (typeof FILL)[] }; of: Swap[] }>();
      for (const [k, parts] of drawn) {
        // Near by the full parts, farther off their simple forms: a whole cell changes at once, where the mist already hides it.
        // The small things of the sheet `parts` are light enough to stay as they are, in wider cells.
        const rest = parts.filter((p) => !alone.has(p)); if (k.startsWith('parts:')) { if (rest.length) {
            // From far off, in the areas where one looks a long way over many of them, their simple forms do: no thing within forty metres is one.
            const n = `k-${a.id}-${k}`, look = { image: 'parts', fit: 'file' as const, twoSided: true }, w = WIDE * (['field', 'high', 'chain'].includes(a.id) ? 3 : 2), [x, z] = k.slice(6).split(',').map((q) => (Number(q) + 0.5) * w) as [number, number]; s.model(n, rest, look); const near = s.add(n);
            if (SPARED.has(a.id)) { s.model(n + '-far', rest.map((p) => (p.kind === 'glb' && MODELS[p.name + '-far'] ? { ...p, name: p.name + '-far' } : p)), look); this.swaps.push({ x, z, near, far: s.add(n + '-far', { visible: false }), plain: false, to: Infinity, from: w * 0.71 + 40 }); }
          } yield; yield* apart(k, parts, null, 'parts', true); continue; }
        const name = `k-${a.id}-${k}`, plain = parts.filter((p) => p.kind !== 'glb' || !NIGH.has(p.name)).map((p) => (p.kind === 'glb' && MODELS[p.name + '-far'] ? { ...p, name: p.name + '-far', ...(p.name.startsWith('p-roof-') ? { color: dimmed(p.color ?? '#ffffff', 0.85) } : {}) } : p)), [pic, cell] = k.split(':'), [cx, cz] = cell.split(',').map((q) => (Number(q) + 0.5) * cellOf(a.id, pic)), look = { image: pic, fit: 'file' as const, twoSided: !CLOSED.has(pic), ...(soft ? { lamps: [soft] } : {}) };
        if (rest.length) s.model(name, rest, look); yield; s.model(name + '-far', plain, look); const storey = cell.split(',')[2], swap: Swap = { x: cx, z: cz, ...(storey ? { y: LINK0 + (Number(storey) + 0.5) * LINK } : {}), near: s.add(rest.length ? name : null), far: s.add(name + '-far', { visible: false }), plain: false, to: a.id === 'street' && pic === 'drop' ? 60 : kit?.hides ?? Infinity, from: cell.includes('.') ? QUARTER : cellOf(a.id, pic) > WIDE ? BROAD : PLAIN * (sizeOf(pic) < WIDE ? 0.6 : pic === 'cast' ? 1.5 : pic === 'lane' ? 0.5 : a.id === 'street' && pic === 'gate' ? 0.75 : 1), ...(pic === 'lane' ? { alone: sizeOf(pic) / 2 + 6 } : {}), ...(a.id === 'street' && (pic === 'lane' || pic === 'gate') ? { edge: sizeOf(pic) / 2 + TIMBER } : {}) }; this.swaps.push(swap); yield; yield* apart(k, parts, swap, pic, look.twoSided);
        const wk = `${pic}:${cell.split(',').map((q) => Math.floor(Math.round(Number(q)) * sizeOf(pic) / WIDE / 2))}`; let g = wide.get(wk); if (!g) wide.set(wk, g = { parts: [], look, of: [] }); g.parts.push(...(a.id === 'street' ? plain.filter((p) => p.kind !== 'glb' || !/^p-((tie|post|roof-verge|roof-ridge)-far|rope-up)$/.test(p.name)) : /* of three boards of castings only the lowest, and those of the closed rooms further down not at all */ a.id === 'foundry' ? plain.filter((p) => p.kind !== 'glb' || !p.name.startsWith('p-six') || p.at![1] > -20 && (p.at![1] + 80) % 8 < 2) : plain)); g.of.push(swap); if (pic === 'walls') afar('walls', ...plain.filter((p) => p.kind === 'glb' && /^p-(wall|cliff|earth|corner)/.test(p.name) && !shutIn(a.id, p.at![0], p.at![2]) && !turnedAway(a.id, p.name, p.at![0], p.at![2], p.turn?.[1] ?? 0)).map((p) => (p.kind === 'glb' && p.name === 'p-cliff-b-far' ? { ...p, name: 'p-cliff-far' } : p))); yield;
      }
      // Four cells that are all far off are drawn at once.
      for (const [k, g] of wide) if (g.of.length > 1) { const name = `k-${a.id}-${k}-wide`, few = fewer(g.parts); yield; s.model(name, few, g.look); const w: Wide = { it: s.add(name, { visible: false }), of: g.of }; for (const q of g.of) q.wide = w; yield; }
    }
    const glow = kit?.glow;
    const deep = (p: Part): boolean => { const at = (p as { at?: V }).at; return !!at && (a.seams ?? []).every((q) => Math.hypot(at[0] - q.a[0], at[2] - q.a[1]) > 150); };
    // Of the high pan one sees the houses and domes from the street, not the low walls between them.
    // Of the foundry one sees the rock from outside, and the long way over to the low pan: not the railings, ledges and beams in its halls.
    const shut = (p: Part, pic: string): boolean => { const at = (p as { at?: V }).at; return pic === 'ledge' || (!!at && ((pic === 'planks' && at[0] < 160) || (p.kind === 'glb' && p.name === 'p-low-far' && at[0] < 136 && (at[2] > 25 || at[0] < 80)))); };
    for (const [pic, parts] of seen) { const name = `shell-${a.id}-${pic}`, few = pic === 'walls' ? fewer(parts) : a.id === 'high' ? broad(parts.filter((p) => p.kind !== 'glb' || p.name !== 'p-low-far'), deep) : broad(a.id === 'foundry' ? parts.filter((p) => !shut(p, pic)) : parts); yield;
      // A very large one is built in pieces, so that no picture waits for the whole of it.
      const n = Math.ceil(few.length / MANY); for (let i = 0; i < n; i++) { const part = name + (i ? '-' + i : ''); s.model(part, few.slice(Math.floor(few.length * i / n), Math.floor(few.length * (i + 1) / n)), pic === 'walls' ? { image: pic, fit: 'file', twoSided: true } : pic ? { image: pic, tile: tileOf(pic), ...(glow?.pics.includes(pic) ? { lamps: [glow] } : {}) } : {}); s.add(part, { parent: shell }); yield; } }
    // Cells with hardly anything in them are one draw for the whole area and not one each: what goes into them costs less than asking for it.
    const heads = new Map<string, string[]>(); for (const [k, parts] of cells) if (parts.length <= (shaft || a.id === 'high' ? FEW * 4 : a.id === 'gate' ? FEW * 5 : a.id === 'street' ? FEW * 3 : a.id === 'pillar' ? FEW / 2 : FEW) && !k.includes(':small')) { const h = k.replace(/-?\d+,-?\d+$/, ''); heads.set(h, [...(heads.get(h) ?? []), k]); }
    for (const [h, ks] of heads) if (ks.length > 1) { const all = ks.flatMap((k) => cells.get(k)!), one = h + 'few', bright = lit.has(ks[0]); for (const k of ks) { cells.delete(k); lit.delete(k); } cells.set(one, all); if (bright) lit.add(one); }
    // Of the steps only what one sees: hundreds of whole slabs one behind the other weigh three times as much.
    if (treads.size) for (const [k, l] of cells) if (l.some((p) => treads.has(p))) cells.set(k, l.flatMap((p) => (treads.has(p) ? shown(treads.get(p)!, p) : [p])));
    for (const [k, parts] of cells) { const name = `a-${a.id}-${k}`; const pic = k.split(':')[0], far: (typeof FILL)[] = glow?.pics.includes(pic) ? [glow] : []; if (soft) far.push(lit.has(k) ? { ...soft, power: soft.power * (a.id === 'chain' ? 1 : 0.55) } : soft); else if (fills.has(k)) far.push(FILL); const look: ModelLook = { ...(lit.has(k) ? { cut: k.includes('whole') ? 12 : shaft ? 6 : a.id === 'high' && k.startsWith('white:') ? 9 : 4, lamps: [...(fills.has(k) ? (k.includes('dim') ? lamps : lights).map((l) => ({ ...l, power: (l.power ?? 1) * 0.55 })) : k.includes('dim') ? lamps : [...lights, ...ground]), ...far] } : far.length ? { lamps: far } : {}), ...(k.includes('sheet') ? { image: pic, fit: 'file' as const } : pic ? { image: pic, tile: Number(/tile([\d.]+) /.exec(k)?.[1]) || tileOf(pic) } : {}), ...(k.includes(':carved') ? { relief: CARVED[pic] } : {}) }; s.model(name, parts, look); const thing = s.add(name);
      // The edge of the high court, the holes in the climbing wall and the low walls of the foundry are full stones near by; the cell with them has a second form for whoever stands more than forty metres off, so that it stays one draw.
      const some = (a.id === 'gate' || a.id === 'foundry') && /:carved-?\d/.test(k) ? parts.filter((p) => p.kind === 'glb' && (p.name === 'p-holes' || p.name === 'p-low' && (a.id === 'foundry' || p.at![1] > 22))) : [];
      if (some.length > 9) { const at = some.map((p) => (p as { at: V }).at), [x, z] = [0, 2].map((i) => (Math.min(...at.map((q) => q[i])) + Math.max(...at.map((q) => q[i]))) / 2) as [number, number]; s.model(name + '-far', parts.map((p) => (p.kind === 'glb' && some.includes(p) ? { ...p, name: p.name + '-far' } : p)), look); this.swaps.push({ x, z, near: thing, far: s.add(name + '-far', { visible: false }), plain: false, to: Infinity, from: 42 + Math.max(...at.map((q) => Math.hypot(q[0] - x, q[2] - z))) }); }
      if (k.includes(':small')) { const [cx, cz] = k.replace(/^.*?(?=-?\d+,)/, '').split(',').map((q) => (Number(q) + 0.5) * (FOOTWIDE[a.id] ?? FOOTCELL)); this.swaps.push({ x: cx, z: cz, near: thing, far: s.add(null), plain: false, to: Infinity, from: FOOTNEAR }); } yield; }
    // Light comes up out of the windows in the ground. From so far that the mist has them it is not drawn.
    const panes = a.props.filter((q) => q.model === 'p-pane'); if (panes.length && MODELS['p-underglow']) {
      s.model('underglow', panes.map((q): Part => ({ kind: 'glb', name: 'p-underglow', at: [...q.at] as V, turn: [0, q.yaw ?? 0, 0], bright: true, color: '#f4f0b870' })), { image: 'lit', fit: 'file', paint: 'clear', twoSided: true });
      const mid = [0, 2].map((i) => panes.reduce((n, q) => n + q.at[i], 0) / panes.length); this.swaps.push({ x: mid[0], z: mid[1], near: s.add('underglow'), far: s.add(null), plain: false, to: Infinity, from: 170 });
    }
    for (const n of new Set((a.lays ?? []).map((q) => q.model))) if (!GROWN.test(n)) { const name = `lays-${a.id}-${n}`; s.model(name, a.lays!.filter((q) => q.model === n).map((q): Part => ({ kind: 'glb', name: n, at: [...q.at] as V, turn: [...q.turn] as V, scale: [...q.size] as V, color: kit?.tints?.grass })), { image: skinOf(n), fit: 'file', paint: 'clear' }); s.add(name); }
    for (const q of kit?.prints ?? []) { stage.card('print-' + q.image, { image: q.image, height: q.size, width: q.size, origin: 'middle', paint: 'clear' }); s.add('print-' + q.image, { x: q.at[0], y: q.at[1], z: q.at[2], ry: q.yaw }); }
    if (kit) for (const r of a.rests) {
      // The painted scale lamp: its glass hangs at one end of the beam (files come in with left and right changed over). What it throws on the ground is a soft warm picture.
      if (!own.models.includes('scale-lamp-' + a.id)) s.model('scale-lamp-' + a.id, [{ kind: 'glb', name: 'p-lamp', bright: true }], { image: sheetOf(kitOf(a), 'p-lamp'), fit: 'file', twoSided: true }); stage.card('lit', { image: 'lit', height: 7, width: 7, origin: 'middle', paint: 'clear' });
      const post = s.add('scale-lamp-' + a.id, { x: r.at[0], y: r.at[1], z: r.at[2], ry: r.yaw ?? 0 }), it = s.add('glow', { parent: post, x: 0.585, y: 1.59, scale: 0.6 }); this.pools.push({ it: s.add('lit', { parent: it, y: -1.52 / 0.6, z: 0.3, rx: -90, scale: 1 / 0.6 }), x: r.at[0], z: r.at[2] }); this.lamps.push({ it, id: r.id, at: r.at, post });
    } else for (const r of a.rests) { s.add('lamp-post', { x: r.at[0], y: r.at[1], z: r.at[2] }); const it = s.add('flame', { x: r.at[0], y: r.at[1], z: r.at[2] }); this.lamps.push({ it, id: r.id, at: r.at }); s.add('glow', { x: 0, y: 1.98, z: 0, scale: 0.9, parent: it }); }
    // A leaf of a door, and the same one seen through for when the eye is close to it.
    const leafOf = (name: string, l: Leaf, look: ModelLook | Paint): [Thing, Thing] => [name, name + '~'].map((n, i) => { s.model(n, i ? veil(l) : alone(l), i ? { ...(typeof look === 'string' ? {} : look), paint: 'clear' } : look); return s.add(n, { x: l.at[0], y: l.at[1], z: l.at[2], visible: false }); }) as [Thing, Thing];
    for (const q of a.walls) if (q.door && q.look !== 'unseen' && !a.floors.some((f) => f.door === q.door)) {
      const name = `d-${a.id}-${own.models.length}`; const wide = Math.hypot(q.b[0] - q.a[0], q.b[1] - q.a[1]), high = q.y1 - q.y0, turn = Math.atan2(q.a[1] - q.b[1], q.b[0] - q.a[0]) * DEG;
      // Two leaves, one hung at each side, or a single one. A picture from a file looks the other way along the wall.
      const paint = (n: string): ModelLook => ({ image: sheetOf(kitOf(a), n), fit: 'file', twoSided: true }), two = (l: (which: number) => Part): Leaf[] => [{ at: [q.a[0], q.y0, q.a[1]], shut: turn, long: wide / 2, parts: [l(0)] }, { at: [q.b[0], q.y0, q.b[1]], shut: turn + 180, long: wide / 2, parts: [l(1)] }], one = (p: Part): Leaf[] => [{ at: [q.a[0], q.y0, q.a[1]], shut: turn, long: wide, parts: [p] }];
      const it = a.doors.find((d) => d.id === q.door), round = q.door === 'high-farwindow' && !!MODELS['p-window-shut-l'];
      let look: ModelLook | Paint = {}, leaves: Leaf[], whole: Part[] | undefined;
      if (kit && MODELS['p-gateleaf'] && wide > 3.9 && high > 3.9) { look = { image: 'parts', fit: 'file' }; leaves = two((k) => ({ kind: 'glb', name: k ? 'p-gateleaf-b' : 'p-gateleaf', turn: [0, k ? 0 : 180, 0], scale: [wide / 6, (high + 0.35) / 6, 1] })); }
      else if (kit && MODELS['p-pitdoor'] && q.door === 'gate-pitdoor') { look = { image: sheetOf(kitOf(a), 'p-pitdoor'), fit: 'file' }; leaves = one({ kind: 'glb', name: 'p-pitdoor', at: [wide / 2, 0, 0], scale: [wide / 2, high / 1.95, 1] }); }
      else if (round) { look = paint('p-window-shut'); leaves = two((k) => ({ kind: 'glb', name: k ? 'p-window-shut-l' : 'p-window-shut-r', at: [wide / 2, 0, 0], turn: [0, k ? 180 : 0, 0], scale: [wide / 2.82, high / 3.3, 1] })); }
      else if (kit && MODELS['p-door'] && wide < 3.1 && high > 2) { look = paint('p-door'); leaves = two(() => ({ kind: 'glb', name: 'p-door', turn: [0, 180, 0], scale: [wide / 2, high / 3, 1], bright: true })); }
      else { look = kit ? { image: 'planks', tile: tileOf('planks') } : {}; const p = upright(q, kit ? '#ffffff' : undefined); whole = [p]; leaves = one({ ...p, at: [wide / 2, high / 2, 0], turn: [0, 0, 0] } as Part); }
      s.model(name, whole ?? joined(leaves), look); const door = s.add(name), turns = !!it;
      const hung = turns ? hang(q.door, door, leaves, (l, i) => leafOf(name + '-' + i, l, look), it!.at, it!.yaw, it!.side, this.world.did(q.door)) : null;
      if (hung) this.hung.push(hung); else this.doors.push({ it: door, id: q.door });
      // The window towards the street: boards nailed across it from this side, and painted over.
      if (q.door === 'high-farwindow') {
        const x = q.a[0], z = (q.a[1] + q.b[1]) / 2, r = 1.32, my = 1.65, boards = (list: [number, number][], thick: number, tall: number, off: number, color: string): Part[] => list.flatMap(([y, tilt]): Part[] => [{ kind: 'box', size: [thick, tall, wide + 0.3], at: [x - off, q.y0 + y, z], turn: [tilt, 0, 0], color }, ...[-1, 1].map((d): Part => ({ kind: 'box', size: [0.03, 0.08, 0.08], at: [x - off - thick / 2 - 0.01, q.y0 + y - d * Math.sin(tilt / DEG) * (wide / 2 - 0.05), z + d * (wide / 2 - 0.05)], color: '#3b3733' }))]);
        // The frame is round and the hole is not: what is left of it in the corners.
        if (round) { s.model(name + '-frame', [-1, 1].flatMap((d) => [0, 1].map((up): Part => { const w = wide / 2, points: [number, number][] = [[w, up ? high - my : my], ...Array.from({ length: 7 }, (_, i): [number, number] => { const c = i / 6 * Math.PI / 2; return [Math.cos(c) * r * w / 1.41, Math.sin(c) * (up ? high - my : my) * r / 1.41]; })]; return { kind: 'plate', points: points.map(([u, v]): [number, number] => [u * d, up ? v : -v]), depth: 0.3, at: [x, q.y0 + my, z], turn: [0, 90, 0], color: '#c3c0b9' }; }))); this.doors.push({ it: s.add(name + '-frame'), id: '', near: [x, z] }); }
        s.model(name + '-nailed', round ? boards([[0.62, 4], [1.6, -5], [2.6, 3]], 0.06, 0.26, 0.3, '#b5afa3') : boards([[0.7, 4], [1.5, -5], [2.3, 3]], 0.05, 0.24, 0.2, '#a39c90')); const nailed = s.add(name + '-nailed');
        if (hung) hung.nailed = nailed; else this.doors.push({ it: nailed, id: q.door, near: [x, z] });
      }
    }
    // The dead wall is pushed open from behind, all of it in one piece.
    for (const it of a.doors) if (it.id === SLAB.door && MODELS[SLAB.part]) {
      const look: ModelLook = { image: sheetOf(kitOf(a), SLAB.part), fit: 'file', twoSided: true }, leaf: Leaf = { at: [it.at[0] + 0.01, it.at[1], it.at[2] - SLAB.wide / 2], shut: -90, long: SLAB.wide, deep: SLAB.deep, parts: [{ kind: 'glb', name: SLAB.part, at: [SLAB.wide / 2, 0, 0], turn: [0, 180, 0], bright: true, color: '#484644' }] };
      s.model('slab', joined([leaf]), look); this.hung.push(hang(it.id, s.add('slab'), [leaf], (l) => leafOf('slab-0', l, look), it.at, it.yaw, it.side, this.world.did(it.id)));
    }
    // A ladder let down from above hangs short until somebody has done it.
    if (kit?.ladder && MODELS[kit.ladder]) for (const l of a.links) if (l.kind === 'ladder' && l.first === 'high' && !l.look) {
      const high = l.high[1] - l.low[1] + 0.9, n = Math.max(1, Math.round(high / 1.8)), y = l.yaw / DEG, name = `down-${l.id}`;
      s.model(name, Array.from({ length: n - 1 }, (_, i): Part => ({ kind: 'glb', name: kit.ladder!, at: [l.low[0] + Math.sin(y) * 0.2, l.low[1] + i * high / n, l.low[2] + Math.cos(y) * 0.2], turn: [0, l.yaw, 0], scale: [1, high / n / 1.8, 1] })), { image: sheetOf(kitOf(a), kit.ladder), fit: 'file' }); this.let.push({ it: s.add(name), id: l.id });
    }
    for (const i of a.items) {
      const at = { x: i.at[0], y: i.at[1], z: i.at[2] }, name = FINDS[i.item] ?? 'find', held = name.startsWith('held-'); if (i.chest) { this.items.push({ it: s.add('chest', { ...at, ry: i.yaw ?? 0 }), id: i.id }); continue; }
      const it = s.add(null, { ...at, ry: i.yaw ?? 0 }), near = solid(s.add(name, { parent: it, ...LYING[name] }), name); s.add('gleam', { parent: it, y: GLEAM[name] ?? 0.28, face: 'viewer' });
      this.items.push({ it, id: i.id, near, far: held ? undefined : s.add(name + '-far', { parent: it, visible: false }), turn: i.yaw === undefined });
    }
    for (const q of a.props) if (q.model === 'p-highpan' && MODELS[q.model]) { s.model('pan', [{ kind: 'glb', name: q.model, bright: true, color: '#c8c5c0' }], { image: 'highpan', fit: 'file' }); this.pan = { it: s.add('pan', { visible: false, scale: PAN, ry: (q.yaw ?? 0) + 60 }), at: [...q.at] as V }; }
    // The slope of the pan with the rest of the town, for whoever is down in it. Seen from anywhere else it would stand before the pan.
    if (a.id === 'low') { s.model('pan-rim-all', [{ kind: 'glb', name: 'pan-rim', bright: true, color: '#ffffff' }], { image: 'panwall', fit: 'file', twoSided: true, paint: 'cut' }); this.slope = s.add('pan-rim-all', { x: PIT[0], y: PIT[1], z: PIT[2], visible: false }); }
    for (const p of a.people) {
      const it = s.add(PEOPLE[p.who] ? null : 'person', { x: p.at[0], y: p.at[1], z: p.at[2], ry: p.yaw ?? 0 }), lays = PEOPLE[p.who]?.lays; this.people.push({ clip: '', t: 0, it, place: p, given: [PEOPLE[p.who]?.gift?.talk, PEOPLE[p.who]?.bears?.heard].some((m) => !!m && this.world.did(m)) });
      if (lays) for (let i = 0; i < lays[1]; i++) s.add(lays[0], { parent: it, y: 0.02, z: lays[2] + 2 * i });
    }
    if (!kit || !MODELS['p-sign']) for (const q of a.signs ?? []) s.add('sign', { x: q.at[0], y: q.at[1], z: q.at[2], ry: q.yaw ?? 0 });
    this.breeze?.stands(a); this.cords?.dress(s, a); // a check builds an area without them
    for (const l of a.links) if (l.kind === 'lift') {
      if (l.alone) s.model('plummet', [{ kind: 'glb', name: 'plummet', color: '#d8dade' }], { image: sheetOf(kitOf(a), 'plummet'), fit: 'file' });
      const sinks = !!l.self && a.id === 'low', own = l.floats ? 'p-floatmat' : sinks ? 'p-sinkfloor' : glides(l) ? 'p-ropechair' : '';
      if (own && MODELS[own]) {
        s.model('plate-' + l.id, [{ kind: 'glb', name: own, ...(l.floats || sinks ? {} : { scale: [CHAIR, CHAIR, CHAIR] }) }], { image: sheetOf(kitOf(a), own), fit: 'file', twoSided: true }); /* What glides from one area into another is there on all of its way, whichever of them he is in. */ const free = l.floats || sinks ? {} : { parent: undefined }, it = s.add('plate-' + l.id, { ry: l.yaw, ...free }); this.lifts.push({ it, id: l.id }); this.ropes.push(s.add(null));
        // The cable itself, a little beyond either end.
        if (!l.floats && !sinks) { const u = [0, 1, 2].map((i) => l.high[i] - l.low[i]), long = Math.hypot(...u), e = u.map((q) => q / long), flat = Math.hypot(e[0], e[2]), [m, n] = [4.2, 4.4]; s.model('cable-' + l.id, [{ kind: 'cylinder', radius: 0.045, height: long + m + n, at: [0, 1, 2].map((i) => (l.high[i] + l.low[i]) / 2 + e[i] * (n - m) / 2 + (i === 1 ? CABLE : 0)) as V, turn: [0, Math.atan2(e[0], e[2]) * DEG - 90, -Math.atan2(flat, e[1]) * DEG], color: '#38342f' }]); this.cables.push({ it: s.add('cable-' + l.id, free), id: l.id }); }
        continue;
      }
      const it = s.add('plate', { ry: l.yaw }); this.lifts.push({ it, id: l.id }); if (MODELS['p-basket']) this.ropes.push(s.add('rope', { parent: it, y: 4 }));
    }
    for (const r of a.rooms) if (r.glow) { const boss = a.foes.find((q) => q.room === r.id)?.id ?? ''; stage.card('lit', { image: 'lit', height: 7, width: 7, origin: 'middle', paint: 'clear' }); for (const [x, y, z, wide, long] of r.glow) this.warmths.push({ it: s.add('lit', { x, y, z, rx: -90, visible: false }), x, z, boss, wide: wide / 7, long: long / 7, k: this.world.did(boss) ? 1 : 0 }); }
    for (const r of a.rooms) for (const m of r.mist) {
      const dx = m.b[0] - m.a[0], dz = m.b[1] - m.a[1], open = a.id === 'beam', it = s.add(open ? 'mist-low' : 'mist', { x: (m.a[0] + m.b[0]) / 2, y: m.y0, z: (m.a[1] + m.b[1]) / 2, ry: Math.atan2(-dz, dx) * DEG, visible: false }); it.scale(Math.hypot(dx, dz), open ? 1.5 : m.y1 - m.y0, 1); this.mists.push({ it, id: r.id });
    }
  }

  /** The way that is most open around a spot: what lies there shows its face to whoever comes. */
  private open(at: Spot): number {
    let x = 0, z = 0; for (let k = 0; k < 12; k++) { const dx = Math.sin(k * Math.PI / 6), dz = Math.cos(k * Math.PI / 6), far = this.world.ground.ray({ x: at.x, y: at.y + 0.5, z: at.z }, { x: at.x + dx * 6, y: at.y + 0.5, z: at.z + dz * 6 }); x += dx * far; z += dz * far; }
    return Math.hypot(x, z) < 0.2 ? 0 : Math.atan2(x, z) * DEG;
  }

  // ───────── Sparks and dust ─────────
  /** Every one costs a draw: when a kind is at its most, the oldest of it flies again. */
  private one(model: string, x: number, y: number, z: number, long: number, size: number): Spark {
    const same = this.sparks.filter((q) => (q as Spark & { model: string }).model === model); if (same.length >= (MOST[model] ?? 8)) { this.sparks.splice(this.sparks.indexOf(same[0]), 1); (this.pool[model] ??= []).push(same[0]); }
    const free = (this.pool[model] ??= []).pop(), s: Spark = free ?? { it: this.stage.add(model === 'chip' || model === 'ink' ? 'drops' + this.sparks.length % SPLASH.length : model), t: 0, long, x, y, z, vx: 0, vy: 0, vz: 0, size, grow: 0 };
    s.t = 0; s.long = long; s.x = x; s.y = y; s.z = z; s.size = size; s.vx = s.vy = s.vz = s.grow = 0; s.it.visible = true; (s as Spark & { model: string }).model = model; this.sparks.push(s); return s;
  }
  /** To all sides, or `to` one side in degrees, within a fan of `fan`. */
  burst(model: 'spark' | 'ink' | 'chip' | 'dust' | 'lead', at: Spot, count: number, speed: number, long: number, size = 1, to = 0, fan = 360): void {
    for (let i = 0; i < Math.min(count, MOST[model]); i++) { const s = this.one(model, at.x, at.y, at.z, long * (0.6 + Math.random() * 0.5), size * (0.6 + Math.random() * 0.6)), a = (to + (Math.random() - 0.5) * fan) / DEG, v = speed * (0.4 + Math.random() * 0.8); s.vx = Math.sin(a) * v; s.vz = Math.cos(a) * v; s.vy = model === 'dust' ? 0.5 : speed * (0.3 + Math.random() * 0.9); if (model === 'dust') s.grow = 1.4; }
  }
  // ───────── What he carried falls from him ─────────
  private heapGlow!: Thing; private heapCome = 1; private fallT = 99; private lumps: { it: Thing; from: Spot; mid: Spot; to: Spot; wait: number; size: number }[] = [];
  /** He has died with weight on him: a few lumps slide from his chest and roll to where it will lie. */
  drops(): void {
    const w = this.world, h = w.hero, d = w.deeds.drop; for (const l of this.lumps) l.it.remove(); this.lumps = []; this.fallT = 99; if (!d) return;
    // Fallen off an edge, he lies far below it: there they only roll the last piece along the edge.
    const [x, y, z] = d.at, firm = (px: number, pz: number): boolean => { const q = w.ground.floorAt(px, pz, y + 0.4); return q !== null && Math.abs(q - y) < 0.4; }, far = Math.hypot(h.x - x, h.z - z), deep = Math.abs(h.y - y) > 1.2, reach = (): number => { let m = 0; while (m < 1.4 && firm(x + (h.x - x) / far * (m + 0.3), z + (h.z - z) / far * (m + 0.3))) m += 0.1; return m; }, k = deep && far > 0.01 ? Math.min(far, reach()) / far : 1, sx = x + (h.x - x) * k, sz = z + (h.z - z) * k;
    const floor = (px: number, pz: number): number => w.ground.floorAt(px, pz, y + 0.6) ?? y; this.fallT = 0;
    for (let i = 0; i < 4; i++) {
      const a = (i * 97 + 40) / DEG, off = 0.12 + (i % 2) * 0.1, out = 0.3 + off * 0.5, ends = firm(x + Math.sin(a) * (out + 0.1), z + Math.cos(a) * (out + 0.1)) ? out : 0.05, tx = x + Math.sin(a) * ends, tz = z + Math.cos(a) * ends, m = 0.16, off2 = firm(sx + (x - sx) * m + Math.sin(a) * off * 1.6, sz + (z - sz) * m + Math.cos(a) * off * 1.6) ? off : 0, mx = sx + (x - sx) * m + Math.sin(a) * off2, mz = sz + (z - sz) * m + Math.cos(a) * off2, size = 1.25 + (i * 7 % 4) * 0.22;
      const mid = { x: mx, y: floor(mx, mz) + 0.04 * size, z: mz }, it = this.stage.add('chip', { visible: false }); it.scale(size * (0.8 + (i % 3) * 0.2), size * (0.75 + (i % 2) * 0.3), size * (1.25 - (i % 3) * 0.2));
      this.lumps.push({ it, from: { x: sx + Math.sin(a) * 0.1, y: deep ? mid.y : h.y + 0.8, z: sz + Math.cos(a) * 0.1 }, mid, to: { x: tx, y: floor(tx, tz) + 0.04 * size, z: tz }, wait: 0.3 + i * 0.13, size });
    }
  }
  /** Moves them. Gives how far the heap has come out: 0 while they roll, 1 when its light is whole. They stay beside it until it is taken up. */
  private falls(dt: number, d: { at: number[] } | null | undefined): number {
    if (!this.lumps.length) return 1; if (!d || this.world.bearer) { for (const l of this.lumps) l.it.remove(); this.lumps = []; return 1; }
    this.fallT += dt; const FALL = 0.36, ROLL = 0.8;
    for (const l of this.lumps) {
      const t = this.fallT - l.wait; if (t < 0) continue; l.it.visible = true; const p = Math.min(1, t / FALL), r = Math.max(0, Math.min(1, (t - FALL) / ROLL)), e = 1 - (1 - r) ** 3;
      const at = (a: number, b: number, c: number): number => (r > 0 ? b + (c - b) * e : a + (b - a) * p); l.it.x = at(l.from.x, l.mid.x, l.to.x); l.it.z = at(l.from.z, l.mid.z, l.to.z);
      l.it.y = r > 0 ? Math.max(l.mid.y + (l.to.y - l.mid.y) * e, (this.world.ground.floorAt(l.it.x, l.it.z, Math.max(l.mid.y, l.to.y) + 0.5) ?? -1e9) + 0.04 * l.size) : l.from.y + (l.mid.y - l.from.y) * p * p; l.it.rx = e * 540 + l.size * 90; l.it.ry = Math.atan2(l.to.x - l.mid.x, l.to.z - l.mid.z) * DEG;
    }
    const k = this.fallT - 0.3 - 3 * 0.13 - FALL - ROLL * 0.7; return k <= 0 ? 0 : Math.max(0.01, Math.min(1, k));
  }
  /** What the big one throws up: dark water and small weights, far out while it bites, and once in a heap before its feet. */
  private spout(b: Body, dt: number): void {
    const c = b.stance === 'act' ? this.cut(b) : null, spew = !!c && b.move === 'spew' && b.t > c.hit - 0.1 && b.t < c.miss, all = b.move === 'retch' && b.stance === 'act' && b.t > 1.9 && b.t < 2.9; if (dt <= 0 || (!spew && !all)) return;
    this.spill = Math.min(3, this.spill + dt * 34);
    for (; this.spill >= 1; this.spill--) {
      const a = (b.face + (Math.random() - 0.5) * (spew ? 44 : 60)) / DEG, v = spew ? 6 + Math.random() * 9 : 1.2 + Math.random() * 2.4, m = Math.random() < 0.15 ? 'chip' : 'bead', out = b.r * 0.75;
      const s = this.one(m, b.x + Math.sin(b.face / DEG) * out, b.y + b.tall * (spew ? 0.62 : 0.4), b.z + Math.cos(b.face / DEG) * out, 0.62, 0.7 + Math.random()); s.vx = Math.sin(a) * v; s.vz = Math.cos(a) * v; s.vy = spew ? -1.5 + Math.random() * 1.5 : 0.5;
    }
  }
  /** How high a jump has carried the body as it is drawn. */
  /** On a phone the ground stays flat: walking into it costs too much for every point of the picture. */
  private flat = false;
  private aim: Puppet | BoxFoe | Figure | Family | null = null;
  high(b: Body): number { const p = this.bodies.get(b.id); return p instanceof Figure ? p.above : b.lift + (p instanceof BoxFoe ? p.high : 0); }
  nudge(b: Body, to: number, by: number, back?: number): void { const p = b === this.world.hero ? this.hero : this.bodies.get(b.id); if (p instanceof Figure) p.nudge(to, by, back); else p?.nudge(to, by); }
  flash(at: Spot, size: number): void { this.one('flash', at.x, at.y, at.z, 0.16, size); }

  // ───────── Every frame ─────────
  /** A foe whose file has not a clip for every blow yet stays made of blocks: they show the warning before it. */
  private made = new Map<string, boolean>();
  private make(sort: string, tall: number, other = false): Puppet | BoxFoe | Figure | Family {
    const p = this.shaped(sort, tall, other); p.shadow.floor = (x, z, y) => this.world.ground.floorAt(x, z, y); if (p instanceof Figure) p.ground = this.world.ground; return p;
  }
  private shaped(sort: string, tall: number, other = false): Puppet | BoxFoe | Figure | Family {
    const own = FIGURES[sort], f = other && own?.twin ? { ...own, model: own.twin } : own;
    if (sort === 'household' && FAMILY.every((n) => MODELS[n])) return new Family(this.stage, sort);
    if (f && this.made.get(sort) !== false) { const p = new Figure(this.stage, sort, f, tall); if (!f.foe || p.can(this.world.parts.moves(sort))) return p; this.made.set(sort, false); p.remove(); }
    return BOXES[sort] ? new BoxFoe(this.stage, sort) : new Puppet(this.stage, sort, tall);
  }
  /** Behind every figure near by the paper stays bare, so that it stands out from a dark wall; not where somebody else is behind it, who would pale. */
  private halos = new Map<Figure, { it: Thing; k: number }>();
  private bare(look: Look, dt: number): void {
    const all = [this.hero, ...this.bodies.values()], seen = all.filter((p) => p.visible && p.body).map((p) => { const b = p.body!, dx = b.x - look.eye.x, dz = b.z - look.eye.z; return { p, b, d: Math.hypot(dx, dz) || 1, a: Math.atan2(dx, dz) }; }), done = new Set<Figure>();
    for (const q of seen) {
      const { p, b, d } = q; if (!(p instanceof Figure) || p.still || d > 26 || (b.stance === 'dead' && b !== this.world.hero)) continue; done.add(p);
      const hides = seen.some((o) => o !== q && o.d > d && o.d < d + 14 && Math.abs(Math.sin((o.a - q.a) / 2)) * 2 < (b.r + 0.6) / d + (o.b.r + 0.3) / o.d);
      let h = this.halos.get(p); if (!h) this.halos.set(p, h = { it: this.stage.add('halo', { face: 'viewer' }), k: 0 }); h.k += ((hides ? 0 : 1) - h.k) * (1 - Math.exp(-6 * dt));
      const it = h.it, back = b.r + 0.35, k = b.tall * 1.5 * h.k, v = h.k > 0.05; if (it.visible !== v) it.visible = v; if (!v) continue;
      it.x = b.x + Math.sin(q.a) * back; it.z = b.z + Math.cos(q.a) * back; it.y = b.y + b.lift + b.tall * 0.62; it.scale(k * (b.r > 0.5 ? 0.95 : 0.6), k, 1);
    }
    for (const [p, h] of this.halos) if (!done.has(p)) { h.k = 0; if (h.it.visible) h.it.visible = false; }
  }
  /** The great pan right above the plain. The haze would swallow it where it hangs: it is drawn nearer and as much smaller, seen from the eye. */
  private pan: { it: Thing; at: V } | null = null;
  private pulls = new Map<string, Thing>();
  /** The rope of each lift, from its ring up to where the wheel is. */
  private ropes: Thing[] = []; private lead: { it: Thing; rope: Thing } | null = null; private leadOf = ''; private leadAt = 0;
  /** The plumb on its way down beside the lift `id`: 1 above, 0 in its hollow. Without a name it is over. */
  plumb(id: string, k: number): void { this.leadOf = id; this.leadAt = k; }
  private people: { /** The place he sits or stands at, and himself, once his file is there. */ it: Thing; man?: Thing | null; place: PersonPlace; /** What it does once, and since when. */ clip: string; t: number; /** Seconds since it last did what it does now and then. */ idle?: number; /** Those who walk up and down: which way, how long they still rest, how fast they are, and whether they stand because of him. */ walks?: Walks; /** The gift is out of the house: he sits otherwise from then on. */ given?: boolean; /** On his feet for good. */ up?: boolean }[] = [];
  /** Who is speaking with the hero now, '' if nobody. */
  speaker = '';
  /** The talk is over, to its last word. */
  ended(who: string): void { const p = this.people.find((q) => q.place.who === who && q.it.visible), g = PEOPLE[who]?.gift, gives = !!p && !!g && !p.given && this.world.did(g.talk), c = gives ? g!.clip : PEOPLE[who]?.ends; if (p && gives) p.given = true; if (p && c) { p.clip = c; p.t = 0; } }
  /** Somebody was given something. */
  took(who: string): void { const p = this.people.find((q) => q.place.who === who), c = PEOPLE[who]?.takes; if (p && c) { p.clip = c; p.t = 0; } }
  /** Whoever has left for good is not wiped away before the hero's eyes. */
  private inView(it: Thing, look: Look): boolean { const x = it.x - look.eye.x, z = it.z - look.eye.z, d = Math.hypot(x, z), a = look.at.x - look.eye.x, b = look.at.z - look.eye.z; return d < 50 && x * a + z * b > 0.5 * d * Math.hypot(a, b); }
  /** Far off, behind the eye or wholly behind walls nobody is drawn. */
  private shown(p: { it: Thing; place: PersonPlace }, look: Look, dt: number): boolean {
    const { x, y, z } = p.it, dx = x - look.eye.x, dz = z - look.eye.z, d = Math.hypot(dx, dz); if (d > 60 || (d > 5 && dx * (look.at.x - look.eye.x) + dz * (look.at.z - look.eye.z) < 0)) return false;
    return !this.covered({ id: -1 - this.people.findIndex((q) => q.place === p.place), r: 0.5, x, y, z, lift: 0, tall: 1.7 }, d, look, dt);
  }
  /** They sit and stand and breathe, turn to talk, and shrink back when a blade passes close by. */
  private folk(dt: number, look: Look): void {
    const h = this.world.hero, blade = h.busy === 'swing';
    for (const p of this.people) {
      const w = this.world, who = p.place.who; if (w.folk?.gone(who, w.deeds)) { if (this.seenOnce && !p.it.visible) w.unseen.add(who); } else if (w.unseen.has(who) && (!this.seenOnce || !this.inView(p.it, look))) w.unseen.delete(who);
      const it = p.it, of = PEOPLE[p.place.who], there = (this.world.there(p.place) && (!of || this.shown(p, look, dt))) || (it.visible && this.seenOnce && this.inView(it, look)); if (it.visible !== there) it.visible = there;
      if (of && !p.man && this.near.has([of.model])) { if (of.hung) { this.chain.men(it, true, this.speaker === who, dt); continue; } p.man = this.stage.add(of.model, { parent: it }); p.walks = of.strolls ? { ...FIRST, chain: this.chain.short(p.man) } : undefined; } const man = p.man; if (of?.strolls && man?.clips.length) this.strolls(p, man, of.strolls, dt); if (!there || !man?.clips.length) continue;
      if (of?.strolls) continue;
      const far = Math.hypot(it.x - h.x, it.z - h.z), b = of?.bears; if (b && !p.given && !p.clip && w.did(b.after) && Math.abs(it.y - h.y) < 1.5 && (this.speaker === who || (far < 7 && this.inView(it, look)))) { p.given = true; p.clip = b.clip; p.t = 0; }
      if (!p.clip && blade && !(b && p.given) && h.t < 0.3 && Math.hypot(it.x - h.x, it.z - h.z) < 2.6 && Math.abs(it.y - h.y) < 1.5) { p.clip = 'flinch'; p.t = 0; }
      if (this.speaker === p.place.who && p.clip === of?.now?.[0]) p.clip = '';
      if (of?.now && !p.clip) { p.idle = this.speaker === p.place.who ? 0 : (p.idle ?? 0) + dt; if (p.idle > of.now[1]) { p.idle = 0; p.clip = of.now[0]; p.t = 0; } }
      if (p.clip && (p.t += dt) > (ONCE[p.clip] ?? 2.4)) p.clip = '';
      const clip = p.clip || (of?.rises && w.did(of.rises) ? 'stand' : this.speaker === p.place.who ? 'talk' : b && p.given ? 'holds' : 'stay') + (p.given && !(b && this.speaker !== p.place.who) ? '2' : ''), name = man.clips.includes(clip) ? clip : 'stay'; const up = !!of?.rises && name === 'stand', first = up && !p.up; p.up = up;
      // He gets up once and is left on his feet. Whoever comes back later finds him standing.
      if (!(up && man.clip === name && man.time >= UP)) man.play(name, { loop: !p.clip && !up, fade: 0.25 }); if (first && this.speaker !== p.place.who) man.time = UP;
      const g = of?.gift; if (g) man.show(g.mesh, p.clip === g.clip && p.t > g.seen[0] && p.t < g.seen[1]);
      if (b) { const up = !!p.given && (p.clip !== b.clip || p.t >= b.at); man.show(b.block, !up); man.show(b.load, up); }
    }
  }
  /** Up and down a straight way between two x, one metre a second, with a rest at each end. They stand while he is close or talks to them, and he talks to them wherever they are. */
  private strolls(p: Scene['people'][number], man: Thing, [from, to]: readonly [number, number], dt: number): void {
    const g = p.walks, it = p.it, h = this.world.hero; if (!g) return; const far = Math.hypot(it.x - h.x, it.z - h.z) + Math.abs(it.y - h.y) * 2;
    g.halt = this.speaker === p.place.who || far < (g.halt ? 4.5 : 3); g.talks = far < (g.talks ? 9 : 8); const turn = (((g.way * 90 - it.ry) % 360) + 540) % 360 - 180, still = g.halt || g.rest > 0, turns = !still && Math.abs(turn) > 1;
    if (!g.halt && g.rest > 0) g.rest -= dt; g.pace = still ? 0 : Math.min(turns ? 0.6 : 1, g.pace + dt * 2);
    if (turns) it.ry += Math.sign(turn) * Math.min(Math.abs(turn), 90 * dt);
    else if (!still) { it.x += g.way * g.pace * dt; if (g.way > 0 ? it.x >= to : it.x <= from) { it.x = g.way > 0 ? to : from; g.way = -g.way; g.rest = 5; } p.place.at[0] = it.x; }
    man.speed = still ? 1 : Math.max(0.4, g.pace); man.play(still ? 'stand' : g.talks ? 'walk-talk' : 'walk', { loop: true, fade: 0.3 }); g.chain(!still);
  }
  /** Not in the first moment of a play or after waking: nobody has seen them there yet. */
  private seenOnce = false;
  /** What was thrown flies as a small dark lump. */
  private topples: { slope: Thing; wall: Thing; id: string; t: number; dx: number; dz: number; whole: boolean; turn: number; mid: V; wide: number }[] = [];
  /** The wall with the same door as the floor `f` turns over its foot towards it, and then the floor lies there instead. */
  private leans(a: Area, f: Floor, slope: Thing, name: string): void {
    const q = a.walls.find((o) => o.door === f.door); if (!q) return; const s = this.stage, n = f.p.length, mid = [0, 1, 2].map((i) => f.p.reduce((t, c) => t + c[i], 0) / n), x = (q.a[0] + q.b[0]) / 2, z = (q.a[1] + q.b[1]) / 2, along = Math.abs(q.a[0] - q.b[0]) > Math.abs(q.a[1] - q.b[1]);
    const ys = f.p.map((c) => c[2]), foot = Math.max(...ys), p = upright(q) as Part & { at: V }, xs = f.p.map((c) => c[along ? 1 : 0]), dx = along ? 0 : Math.sign(mid[0] - x), dz = along ? Math.sign(mid[1] - z) : 0;
    // The painted wall stays when it lies: its face is what one walks on. Its back is where it falls to.
    const part = KITS[kitOf(a)]?.gable, whole = !!part && !!MODELS[part]; if (whole) s.model(name + '-wall', [{ kind: 'glb', name: part, at: [dx * 0.2, 0, dz * 0.2], turn: [0, Math.atan2(-dx, -dz) * DEG, 0] }], { image: sheetOf(kitOf(a), part), fit: 'file' });
    else s.model(name + '-wall', [{ ...p, at: [p.at[0] - x, p.at[1] - foot, p.at[2] - z] }]); this.topples.push({ slope, wall: s.add(name + '-wall', { x, y: foot, z }), id: f.door!, t: this.world.did(f.door!) ? 1 : 0, dx, dz, whole, turn: 90 + Math.atan2(foot - Math.min(...ys), Math.max(...xs) - Math.min(...xs)) * DEG, mid: [mid[0], mid[2], mid[1]], wide: Math.hypot(q.a[0] - q.b[0], q.a[1] - q.b[1]) });
  }
  private let: { it: Thing; id: string }[] = []; private thrown: Thing[] = []; private pools: { it: Thing; x: number; z: number }[] = []; private warmths: { it: Thing; x: number; z: number; boss: string; wide: number; long: number; /** 0 to 1: how far it has come. */ k: number }[] = []; private swaps: Swap[] = []; private loose: Loose[] = [];
  /** A board that broke is away at once; a floor of a boss's room is seen to go down, unless it was gone when he came. */
  private stays(b: { it: Thing; floor: Floor; fell?: number }, gone: boolean, dt: number): void {
    if (gone && b.floor.layer && b.fell !== undefined && b.fell < DOWN) { b.fell += dt; b.it.y = -9 * b.fell * b.fell; gone = b.fell >= DOWN; } else { b.fell = gone ? DOWN : 0; if (!gone && b.it.y) b.it.y = 0; }
    if (b.it.visible === gone) b.it.visible = !gone;
  }
  private toss(): void { const l = (this.world.parts.flying() as readonly Shot[]).filter((q) => q.what !== 'casting-spike' && q.what !== 'noose'); for (let i = 0; i < Math.max(l.length, this.thrown.length); i++) { const it = this.thrown[i] ??= this.stage.add('chip', { scale: 1.3 }), q = l[i]; it.visible = !!q; if (q) { it.x = q.x; it.y = q.y; it.z = q.z; it.rx = q.y * 400; } } }
  /** What comes down from above: its shadow grows for three seconds, in the last one the thing itself is seen falling. Pillows lie where they were thrown. */
  private falling: { dark: Thing; it: Thing }[] = []; private soft: Thing[] = [];
  private rain(): void {
    const w = this.world, l = w.falls, on = (t: Thing, v: boolean): void => { if (t.visible !== v) t.visible = v; };
    for (let i = 0; i < Math.max(l.length, this.falling.length); i++) {
      const q = l[i], t = this.falling[i] ??= { dark: this.stage.add('shade'), it: this.stage.add(MODELS['p-wardrobe'] ? 'junk-falls' : 'junk') }, left = q ? q.at - w.now : 9, at = q && w.areas.flatMap((a) => a.falls ?? []).find((f) => f.at[0] === q.x && f.at[2] === q.z)?.at; on(t.dark, !!at); on(t.it, !!at && left < 1); if (!q || !at) continue;
      t.dark.x = q.x; t.dark.y = at[1] + 0.05; t.dark.z = q.z; t.dark.scale(q.r * (0.25 + 0.75 * Math.max(0, 1 - left / 3)));
      // As fast as anything falls after so long a way.
      t.it.x = q.x; t.it.z = q.z; t.it.y = at[1] + left * 34 + 0.4; t.it.scale(q.r * 0.8); t.it.rx = left * 160; t.it.rz = 20 + left * 90;
    }
    const p = this.near.has(['held-pillow']) ? w.parts.pads() : []; for (let i = 0; i < Math.max(p.length, this.soft.length); i++) { const it = this.soft[i] ??= MODELS['held-pillow'] ? solid(this.stage.add('held-pillow'), 'held-pillow') : this.stage.add('pillow'), q = p[i]; on(it, !!q); if (q) { it.x = q.x; it.y = q.y + 0.09; it.z = q.z; } }
  }
  /** Coming down from a height is seen in the knees. */
  landed(b: Body): void { const p = b === this.world.hero ? this.hero : this.bodies.get(b.id); if (p instanceof Figure) p.show('land'); }
  /** Metres from where it is up to the ceiling, 0 where there is none within its reach. As the foes themselves count it (foes/pack.ts). */
  private roof(b: Body): number { const k = this.world.ground.ray({ x: b.x, y: b.y + 1.6, z: b.z }, { x: b.x, y: b.y + 6, z: b.z }), h = 1.6 + 4.4 * k; return k >= 1 || h > 4.2 ? 0 : h; }
  /** A foe that swells or shrinks does so before the eye, within a second. */
  private sizes = new Map<number, number>();
  private swell(b: Body, p: Puppet | BoxFoe | Figure | Family, dt: number): void {
    const to = b.grown ?? 1, was = this.sizes.get(b.id); if (was === undefined && to === 1) return;
    const k = to + ((was ?? to) - to) * Math.exp(-5 * dt), now = Math.abs(k - to) < 0.002 ? to : k; if (now === was) return; if (now === 1) this.sizes.delete(b.id); else this.sizes.set(b.id, now);
    if (p instanceof Figure) p.grow(now); else if (p instanceof BoxFoe) p.root.scale(now);
  }
  /** He takes the shadow off the scale (lift-down.ts). */
  lift: LiftDown | null = null;
  /** The hero does this once, if he is left the time. */
  shows(clip: 'take' | 'push' | 'wake' | 'lay' | 'try' | 'shove' | 'receive' | 'kindle' | 'haul', up = 0, bottle = false): void { if (this.hero instanceof Figure) { this.hero.given = bottle; this.hero.show(clip, up); } }
  /** What is still seen as it was until his hand is there (grasp.ts). */
  grasp: { has(id: string): boolean } = { has: () => false };
  seat(): void { if (this.hero instanceof Figure) this.hero.seat(); }
  /** How far it is to the wall before him and to the one behind, breast-high, at most two metres. */
  private room(h: Body): readonly [number, number] { const x = Math.sin(h.face / DEG) * 2, z = Math.cos(h.face / DEG) * 2, y = h.y + 1.1, far = (k: number): number => this.world.ground.ray({ x: h.x, y, z: h.z }, { x: h.x + x * k, y, z: h.z + z * k }) * 2; return [far(1), far(-1)]; }
  drag(on: boolean): void { if (this.hero instanceof Figure) this.hero.dragged = on; }
  private puppet(b: Body): Puppet | BoxFoe | Figure | Family {
    let p = this.bodies.get(b.id);
    if (!p) { const i = this.spare.findIndex((q) => q.sort === b.sort && (!FIGURES[b.sort]?.twin || !(q instanceof Figure) || q.other === (b.id % 2 > 0))); p = i >= 0 ? this.spare.splice(i, 1)[0] : this.make(b.sort, b.tall, b.id % 2 > 0); p.wear(b); p.visible = true; this.bodies.set(b.id, p); this.sizes.delete(b.id); if (p instanceof Figure) p.grow(1); else if (p instanceof BoxFoe) p.root.scale(1); }
    return p;
  }
  /** Farther off, whoever stands wholly behind walls is neither posed nor drawn. A rim around him is asked for, so that he is there before he comes into view. */
  private cover = new Map<number, { wait: number; hid: boolean }>();
  /** Whether it stands or hangs so close before the eye that it covers the hero. */
  private hides(f: Body, look: Look, shown: boolean): boolean {
    const h = this.world.hero, e = look.eye, dx = h.x - e.x, dz = h.z - e.z, long = Math.hypot(dx, dz); if (long < 1.2) return false;
    const u = ((f.x - e.x) * dx + (f.z - e.z) * dz) / long, off = Math.abs((f.x - e.x) * dz - (f.z - e.z) * dx) / long, more = shown ? 0 : 0.2; if (u < 0 || u > Math.min(long - f.r - 0.5, 2.6) + more || off > f.r * 0.7 + more) return false;
    const y = e.y + (h.y + 1 - e.y) * u / long; return y > f.y + f.lift - 0.2 && y < f.y + f.lift + f.tall + 0.2;
  }
  /** Whether something upright at x, z, from y0 to y1 and `r` wide, is between the eye and him or whom he has his eyes on. */
  private before(look: Look, target: Body | null, x: number, z: number, y0: number, y1: number, r: number, far = Infinity): boolean {
    const e = look.eye, h = this.world.hero; if (Math.hypot(x - e.x, z - e.z) > far) return false;
    return [h, target].some((b) => {
      if (!b) return false; const dx = b.x - e.x, dz = b.z - e.z, long = Math.hypot(dx, dz) || 1, u = ((x - e.x) * dx + (z - e.z) * dz) / long; if (u < 0 || u > long - b.r - 0.3 || Math.abs((x - e.x) * dz - (z - e.z) * dx) / long > r + b.r * 0.6) return false;
      const k = u / long; return y1 > e.y + (b.y - e.y) * k && y0 < e.y + (b.y + b.tall - e.y) * k;
    });
  }
  /** Leaves out the narrow things between the eye and him, and what it stands in itself. */
  private clear(look: Look, target: Body | null, dt: number): void {
    for (const g of this.loose) {
      const there = !g.swap?.plain; let gone = false;
      if (there && g.own.fine.visible) for (const q of g.pieces) { const d = Math.hypot(q.x - look.eye.x, q.z - look.eye.z); if (d < 9 && ((d < q.r + 0.35 && look.eye.y > q.y0 - 0.3 && look.eye.y < q.y1 + 0.3) || this.before(look, target, q.x, q.z, q.y0, q.y1, q.r + (q.off > 0 ? 0.15 : 0)))) q.off = 0.3; else q.off -= dt; if (q.off > 0) gone = true; }
      const whole = there && !gone; if (g.it.visible !== whole) g.it.visible = whole;
      g.each.forEach((it, i) => { const on = there && gone && g.pieces[i].off <= 0; if (it.visible !== on) it.visible = on; });
    }
  }
  /** Whether it belongs to an area of which only the rock is shown. */
  private away(f: Body): boolean { const place = this.world.place(f); if (!place) return false; for (const b of this.built.values()) if (!b.fine.visible && b.area.foes.includes(place)) return true; return false; }
  private covered(f: Pick<Body, 'id' | 'r' | 'x' | 'y' | 'z' | 'lift' | 'tall'>, d: number, look: Look, dt: number): boolean {
    let c = this.cover.get(f.id); if (!c) this.cover.set(f.id, c = { wait: 0, hid: false }); if (d < 9) return c.hid = false;
    if ((c.wait -= dt) > 0) return c.hid; c.wait = 0.08 + Math.random() * 0.04;
    const side = f.r + 1, nx = (f.z - look.eye.z) / d * side, nz = -(f.x - look.eye.x) / d * side;
    return c.hid = [-1, 0, 1].every((k) => [0.4, f.tall + 0.5].every((y) => this.world.ground.ray(look.eye, { x: f.x + nx * k, y: f.y + f.lift + y, z: f.z + nz * k }, 0, false, true) < 1));
  }
  /** The great scale far off comes to this step: slowly, once he stands up again, or at once. */
  turn(step: number, slow: boolean): void { this.far.turn(step, slow); }
  /** The ways between the areas that are built, and the scales that carry him from one into the other: found once, until an area comes or goes. */
  private paths: { ways: { of: string; q: NonNullable<Area['seams']>[number] }[]; scales: { of: string; l: Area['links'][number] }[] } | null = null;
  private linkOf(id: string): Area['links'][number] | undefined { for (const a of this.world.areas) for (const q of a.links) if (q.id === id) return q; return undefined; }
  update(dt: number, look: Look, room: number, target: Body | null, show: Record<string, string>, real = dt): void {
    const w = this.world, s = this.stage; this.time += dt; if (this.going.length) this.sweep(this.going[0], 4);
    s.view.fov = look.fov; s.view.look(look.eye, look.at); const open = w.here === 'field', buried = look.eye.y < BURIED; const pit = w.here === 'low' && look.eye.x > 150; if (this.slope && this.slope.visible !== pit) this.slope.visible = pit; const mist = pit ? BOWL : w.here === 'street' ? MORNING : w.here === 'gate' ? GORGE : w.here === 'pillar' && Math.abs(look.eye.x) < 35 && Math.abs(look.eye.z) < 35 ? WELL.find((q) => look.eye.y > q.from) ?? null : null; if (this.mist !== mist) { /* The pan's rim stands or is gone at once; elsewhere it changes while one walks. */ const slow = mist !== BOWL && this.mist !== BOWL; this.mist = mist; s.mood({ sky: SKY, fog: { ...FOG, ...mist }, tint: TINT }, slow ? 4 : 0); } this.far.inside(pit); this.far.hazy(mist === GORGE); this.far.alone(open || buried); this.far.buried(buried); this.far.on(w.here === 'beam'); this.far.rises(open, look.eye); this.far.gate(w.here === 'high' && look.eye.z < -70); this.far.step(dt); if (this.pan) { const k = PAN, { it, at } = this.pan; if (it.visible !== open) it.visible = open; it.x = look.eye.x + (at[0] - look.eye.x) * k; it.y = look.eye.y + (at[1] - look.eye.y) * k; it.z = look.eye.z + (at[2] - look.eye.z) * k; } this.far.update(look.eye, w.here === 'field' || w.has('pillar'), Object.keys(SHUT).some((id) => this.built.has(id) && shutIn(id, look.eye.x, look.eye.z)) || w.here === 'high' && (look.eye.x < -249.5 || look.eye.z < 5));
    const on = (it: Thing, v: boolean): void => { if (it.visible !== v) it.visible = v; };
    this.toss(); this.rain(); this.leads.update(w, dt, this.step > 0);
    // A hot iron smokes a little, beside his right thigh.
    if (w.hot && this.arms.right === 'smoothing-iron' && w.hero.stance !== 'dead' && (this.steam -= dt) <= 0) { this.steam = 0.45; const h = w.hero, q = h.face / DEG; this.burst('dust', { x: h.x + Math.cos(q) * 0.35, y: h.y + 0.75, z: h.z - Math.sin(q) * 0.35 }, 1, 0.5, 1.1, 0.7); }
    // Of the other areas only ground and rock, except close to the way that leads there.
    const den = Object.keys(SHUT).find((id) => this.built.has(id) && shutIn(id, look.eye.x, look.eye.z)), hall = den && SHUT[den], home = den ?? w.here, inside = !!hall && (look.eye.y < hall.window[0] || look.eye.y > hall.window[1]) && !(hall.gap && through(look, hall.gap));
    // A way between two areas may be written down in either of them.
    const { ways, scales } = this.paths ??= { ways: [...this.built.values()].flatMap((b) => (b.area.seams ?? []).filter((q) => this.built.has(q.to)).map((q) => ({ of: b.area.id, q }))), scales: [...this.built.values()].flatMap((b) => b.area.links.filter((l) => l.self && l.to && this.built.has(l.to)).map((l) => ({ of: b.area.id, l }))) };
    // The scale that carries him from one into the other, and the hole it goes through, are written down in two areas: on the way both are there, and at its foot what lies ready to take him up again.
    const rides = new Set(scales.flatMap(({ of, l }) => ((w.walk.ride?.link === l || (w.here === l.to && Math.hypot(l.low[0] - look.eye.x, l.low[1] - look.eye.y, l.low[2] - look.eye.z) < 30)) ? [of, l.to!] : [])));
    for (const [id, b] of this.built) {
      const near = id === home || rides.has(id) || ways.some(({ of, q }) => (of === id || q.to === id) && Math.hypot((q.a[0] + q.b[0]) / 2 - look.eye.x, Math.max(0, Math.abs(q.y0 + 1 - look.eye.y) - LEVEL) * 3, (q.a[1] + q.b[1]) / 2 - look.eye.z) < (q.near ?? SEAM) + (b.fine.visible ? 2 : -2));
      on(b.fine, near && !!b.whole); on(b.shell, !near && !inside && buried === (id === 'mud') && (!hall || id === hall.sees) && !!b.whole);
    }
    // Far off the pool of light draws in and is gone, so that it costs nothing.
    for (const q of this.pools) { const k = Math.max(0, Math.min(1, (34 - Math.hypot(q.x - look.eye.x, q.z - look.eye.z)) / 8)); on(q.it, k > 0); if (k > 0) q.it.scale(k / 0.6); }
    // What the lamp outside throws into a boss's room comes slowly when the fight is over, and draws in again from afar.
    for (const q of this.warmths) { if (q.k < 1 && w.did(q.boss)) q.k = Math.min(1, q.k + dt / 3); const k = Math.min(q.k * q.k * (3 - 2 * q.k), Math.max(0, (56 - Math.hypot(q.x - look.eye.x, q.z - look.eye.z)) / 8)); on(q.it, k > 0); if (k > 0) q.it.scale(k * q.wide, k * q.long, 1); }
    // Hundreds of cells, every frame: counted once for each strip, not once for each of its cells.
    const { swaps } = this, { x: ex, z: ez } = look.eye; for (let i = 0; i < swaps.length; i++) { const q = swaps[i]; if (q.wide) q.wide.plain = q.wide.gone = true; }
    for (let i = 0; i < swaps.length; i++) { const q = swaps[i], dx = q.x - ex, dz = q.z - ez, dy = q.y === undefined ? 0 : Math.max(0, Math.abs(q.y - look.eye.y) - LINK / 2) * 4, d = Math.sqrt(dx * dx + dz * dz + dy * dy); const m = q.alone ? q.alone - 6 + (q.plain ? 0 : 1.5) : 0; /* What stands alone may lie in a corner, far from the middle: never the simple form of the piece one is in. */ q.plain = d > q.from + (q.plain ? -2 : 2) && !(Math.abs(dx) < m && Math.abs(dz) < m); q.gone = d > q.to; if (q.wide) { if (!q.plain || q.edge && Math.max(Math.abs(dx), Math.abs(dz)) < q.edge || q.alone && Math.abs(dx) < q.alone && Math.abs(dz) < q.alone) q.wide.plain = false; if (!q.gone) q.wide.gone = false; } }
    for (let i = 0; i < swaps.length; i++) { const q = swaps[i], all = !!q.wide && !!q.wide.plain; on(q.near, !q.plain); on(q.far, q.plain && !all && !q.gone); if (q.wide) on(q.wide.it, all && !q.wide.gone); }
    this.clear(look, target, real); for (const b of this.boards) if (b.set) { const all = b.set.of.every((f) => !w.gone.has(f)); if (b.set.it.visible !== all) b.set.it.visible = all; this.stays(b, all || w.gone.has(b.floor), dt); } else this.stays(b, w.gone.has(b.floor) || (!!b.mat && (1 - (w.lifts.get(b.mat.id) ?? 0)) * (b.mat.high[1] - b.mat.low[1]) < LID), dt);
    for (const q of this.topples) {
      if (w.did(q.id) && q.t < 1) { q.t = Math.min(1, q.t + dt / TOPPLE); if (q.t === 1) for (const u of [-0.4, -0.15, 0.15, 0.4]) this.burst('dust', { x: q.mid[0] + q.dz * u * q.wide, y: q.mid[1] + 0.3, z: q.mid[2] + q.dx * u * q.wide }, 1, 2, 3); }
      const lies = q.t === 1; on(q.slope, lies && !q.whole); on(q.wall, !lies || q.whole); if (!lies || q.whole) { const k = q.t * q.t * q.turn; q.wall.rx = q.dz * k; q.wall.rz = -q.dx * k; }
    }
    for (const d of this.hung) turn(d, w.did(d.id), dt, w.hero.x, w.hero.z, Math.hypot(d.x - look.eye.x, d.z - look.eye.z), look.eye.x, look.eye.z);
    for (const d of this.doors) on(d.it, !w.did(d.id) && (!d.near || Math.hypot(d.near[0] - look.eye.x, d.near[1] - look.eye.z) < 36)); for (const d of this.let) on(d.it, w.did(d.id));
    // What the eye itself runs into is left out.
    for (const i of this.items) {
      const d = Math.hypot(i.it.x - look.eye.x, i.it.y + 0.3 - look.eye.y, i.it.z - look.eye.z); on(i.it, (!i.near || !w.did(i.id) || this.grasp.has(i.id)) && d > 0.8 && d < 62); if (!i.near || !i.it.visible) continue;
      if (i.far) { const far = d > SMALL + (i.far.visible ? -1 : 1); on(i.near, !far); on(i.far, far && d < 25); }
      if (i.turn && d < 40) { i.turn = false; i.it.ry = this.open(i.it); }
    }
    this.folk(dt, look); this.guide.update(real, w, look, this.speaker === 'guide', (b, d) => this.covered(b, d, look, real)); this.seenOnce = !w.dead;
    // A light that walls hide wholly is not drawn.
    this.lamps.forEach((l, i) => { const [x, y, z] = l.at; on(l.it, w.deeds.lit.includes(l.id) && !this.grasp.has(l.id) && !this.covered({ id: -600 - i, r: 0.4, x, y, z, lift: 1.1, tall: 0.6 }, Math.hypot(x - look.eye.x, z - look.eye.z), look, dt)); });
    for (const m of this.mists) on(m.it, w.room?.id === m.id);
    for (const c of this.cables) { const l = this.linkOf(c.id), e = look.eye, near = (q: readonly number[]): boolean => Math.hypot(q[0] - e.x, q[1] - e.y, q[2] - e.z) < 45; on(c.it, !!l && (w.walk.ride?.link === l || near(l.low) || near(l.high))); }
    // The rope a lift is called with, from within reach at the lower end up to the wheel; it goes down with his hand.
    for (const a of w.areas) for (const l of a.links) if (roped(l)) { const x = l.low[0] - look.eye.x, z = l.low[2] - look.eye.z, y = Math.max(l.low[1] - look.eye.y, look.eye.y - l.high[1] - 5, 0), near = Math.hypot(x, z, y) < 18; let q = this.pulls.get(l.id); if (!q) { if (!near) continue; const c = cord(w.ground, l); this.pulls.set(l.id, q = s.add('rope', c)); } on(q, near); if (!near) continue; const mine = Math.hypot(q.x - w.hero.x, q.z - w.hero.z) < 1.2 && this.hero instanceof Figure ? this.hero.pulls : 0; q.y = l.low[1] + 0.92 - mine; q.scale(0.55, l.high[1] + 4.6 - q.y, 0.55); }
    for (const id of this.pulls.keys()) if (!w.areas.some((a) => a.links.some((l) => l.id === id))) { this.pulls.get(id)!.remove(); this.pulls.delete(id); }
    this.lifts.forEach((l, i) => { const k = w.lifts.get(l.id) ?? 0; const cable = this.cables.find((c) => c.id === l.id); on(l.it, l.id !== this.leadOf && (!cable || cable.it.visible)); for (const a of w.areas) for (const q of a.links) if (q.id === l.id) { l.it.x = q.low[0] + (q.high[0] - q.low[0]) * k; l.it.y = q.low[1] + (q.high[1] - q.low[1]) * k + (q.floats ? 0.05 : 0.02); l.it.z = q.low[2] + (q.high[2] - q.low[2]) * k; const rope = this.ropes[i], { x, y, z } = l.it; if (rope) rope.scale(1, Math.max(0.05, q.high[1] + 4.6 - y - 4), 1); if (rope && l.id !== this.leadOf) { const h = w.hero, rides = Math.hypot(h.x - x, h.z - z) < 1.6 && Math.abs(h.y - y) < 1; on(l.it, rides || !this.before(look, target, x, z, y, y + 4, 0.9, 5)); on(rope, !this.before(look, target, x, z, y + 4, q.high[1] + 4.6, 0.1)); } } });
    if (this.leadOf || this.lead) {
      const l = this.linkOf(this.leadOf);
      this.lead ??= { it: s.add('plummet'), rope: s.add('rope') };
      const { it, rope } = this.lead; on(it, !!l); on(rope, !!l);
      if (l) { const [x, z] = [l.low[0], l.low[2]]; it.x = rope.x = x; it.z = rope.z = z; it.y = l.low[1] + (l.high[1] - l.low[1]) * this.leadAt - 0.25; rope.y = it.y + 0.94; rope.scale(1, Math.max(0.1, l.high[1] + 6 - rope.y), 1); } else { it.remove(); rope.remove(); this.lead = null; }
    }
    // Carried off, it rides on somebody's back, and its light is seen from afar.
    const h = w.deeds.drop, c = w.bearer; const come = this.grasp.has('heap') ? 0 : this.falls(real, h); on(this.heap, !!h && come > 0); if (h) { if (come !== this.heapCome) this.heapGlow.scale(0.42 * Math.max(0.01, this.heapCome = come)); this.heap.x = c ? c.x - Math.sin(c.face / DEG) * c.r * 0.7 : h.at[0]; this.heap.y = c ? c.y + this.high(c) + c.tall * 0.62 : h.at[1]; this.heap.z = c ? c.z - Math.cos(c.face / DEG) * c.r * 0.7 : h.at[2]; this.heap.scale((0.8 + Math.min(1, h.weight / 60)) * (0.4 + 0.6 * Math.min(1, come / 0.4))); }
    // A weapon whose file is still on its way: he keeps the one he has in his hand until it is there.
    this.near.update(real, this.all, w.hero, heldOf([show.right, show.left, this.arms.right, this.arms.left, w.deeds.bag.pillow || w.parts.pads().length ? 'pillow' : '', w.parts.flask?.of(w.deeds) ? 'flask' : '', ...this.leads.needs(w)]).concat(wearOf(show), wearOf(this.clothes)), w.ground);
    for (const side of ['right', 'left'] as const) { const n = show[side] ?? ''; if (this.near.has(heldOf([n]))) { if (side === 'right' && this.arms.right !== n) void this.learn(movesOf(n)); this.arms[side] = n; } } this.hero.hold(w.parts.post(w.hero) || this.lift ? '' : this.arms.right, this.lift ? '' : this.arms.left); if (this.hero instanceof Figure) { this.hero.down = this.lift; for (const n of ['head', 'body', 'arms', 'legs']) { const id = show[n] ?? ''; if (this.near.has(wearOf({ [n]: id }))) this.clothes[n] = id; } this.hero.dress(this.clothes); this.hero.bottle(w.parts.flask?.of(w.deeds) && this.near.has(heldOf(['flask'])) ? w.hero.drinks > 0 : null); this.hero.tend(w.parts.ladleful(w.hero), w.hot, this.cut(w.hero), w.parts.printed(w.hero)); if (w.hero.stance === 'act') this.hero.walls = this.room(w.hero); } this.step = stepAt(room, this.step); if (this.hero instanceof Figure) this.hero.faint(this.step); else on(this.hero.root, this.step < 3); this.hero.update(w.hero.way === 'still' ? real : dt, this.cut(w.hero), w.hero.busy);
    if (this.hero instanceof Figure) { const l = w.hero.way === 'lift' ? w.walk.ride?.link : undefined; this.hero.perch = l && !(w.walk.ride!.step && w.hero.wayT < w.walk.ride!.step.long) && MODELS['p-ropechair'] && glides(l) ? SEAT : 0; }
    const here = new Set(w.foes.map((f) => f.id));
    for (const [id, p] of this.bodies) if (!here.has(id)) { p.visible = false; this.bodies.delete(id); this.spare.push(p); }
    // Of those who are seen for the first time one is made in a frame: two together would halt it.
    let born = 0;
    for (const f of w.foes) {
      if (!this.near.has(filesOf(f.sort)) || !this.bodies.has(f.id) && !this.spare.some((q) => q.sort === f.sort) && born++) continue; const p = this.puppet(f), d = Math.hypot(f.x - look.eye.x, f.z - look.eye.z); this.swell(f, p, dt);
      // Behind the eye nobody is posed.
      if (d > 5 && (f.x - look.eye.x) * (look.at.x - look.eye.x) + (f.z - look.eye.z) * (look.at.z - look.eye.z) < 0) { p.visible = false; continue; }
      if (d > 26 && this.away(f)) { p.visible = false; continue; }
      if (this.covered(f, d, look, dt)) { p.visible = false; continue; }
      // Whoever stands in front of the eye itself is left out, and comes back a little further off.
      const near = f !== target || d < f.r + 0.5 ? f.r + (p.visible ? 0.55 : 0.85) : 0; if (d < near && look.eye.y < f.y + f.lift + f.tall + 0.3) { p.visible = false; continue; }
      if (f !== target && this.hides(f, look, p.visible)) { p.visible = false; continue; }
      if (!(f.stance === 'dead' && f.t > 4)) p.visible = true;
      const mood = { phase: w.parts.phase(f), awake: w.parts.awake(f), pose: w.place(f)?.pose, home: w.place(f)?.yaw, shed: w.parts.shed(f), now: w.now, roof: FIGURES[f.sort]?.foe?.ceils ? this.roof(f) : 0, hauls: w.rope?.held === f && w.rope.since < 0.3 };
      if (f.tall > 3) this.spout(f, dt);
      if (p instanceof Family) { p.holds = w.hero.stance === 'hurt' && w.hero.move === 'caught'; p.update(dt, this.cut(f), mood); } else if (p instanceof BoxFoe) p.update(dt, this.cut(f), mood); else if (p instanceof Figure) { p.holds = w.hero.stance === 'hurt' && w.hero.move === 'caught'; if (FIGURES[f.sort]?.ink) { p.copies(this.arms.right); p.down = this.lift?.it === f ? this.lift : null; } p.update(this.lift ? Math.max(dt, real) : dt, this.cut(f), 'swing', mood); } else p.update(dt, this.cut(f), f.stance === 'act' ? 'swing' : '');
    }
    this.bare(look, dt);
    this.swish.update(dt, [w.hero, ...w.foes], this.cut); this.lines.update(w.foes, w.ground); this.chain.update(dt, w); this.cords.update(dt, w, look.eye); this.breeze.update(dt, w.here ?? '', look.eye); this.nooses.update(w, this.arms.right === 'rope-spool');
    const aim = target && this.bodies.get(target.id), sits = aim instanceof Figure && aim.marked(true); if (this.aim !== aim) { if (this.aim instanceof Figure) this.aim.marked(false); this.aim = aim ?? null; }
    on(this.lock, !!target && !sits); if (target && !sits) { this.lock.scale(this.ctx.input?.device === 'touch' ? 1.8 : 1); this.lock.x = target.x; this.lock.y = target.y + this.high(target) + target.tall * 0.62; this.lock.z = target.z; }
    this.sparks = this.sparks.filter((q) => {
      q.t += dt; const k = q.t / q.long; if (k >= 1) { q.it.visible = false; this.pool[(q as Spark & { model: string }).model].push(q); return false; }
      q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt; if (!q.grow) q.vy -= 9 * dt; q.it.x = q.x; q.it.y = q.y; q.it.z = q.z; q.it.scale(Math.max(0.01, q.size * (q.grow ? 1 + q.grow * k : 1 - k * k))); return true;
    });
  }
}
