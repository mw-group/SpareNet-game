// The three endings, five pictures each (docs/SHOTS.md, docs/ENDING.md): the eye stands still, a picture has at most two looks, and one goes over
// into the next as ink comes loose in water. No button, no cursor, no bars; the only words are those at the table.
//
//   const reel = new Reel(stand, 'given', seen);   // after the game is kept: the reel moves the hero and sends the foes away
//   reel.update(dt);                               // every frame in place of the world; not called, everything stands still (the pause)
//   reel.skip();                                   // only for an ending that was seen before, else nothing happens
//   reel.done                                      // all are over: the receipt comes next
//
// Not in the game yet: play.ts has to hold it (10), the slip of the pause is 09's.

import type { Actor, Ctx } from '../../../engine/api/core';
import { paint, type PixelData } from '../../../engine/api/paint';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import type { Part, Stage3D, Thing } from '../../../engine/api/stage3d';
import type { Look } from './camera';
import { houses } from './houses';
import { INK, L, PAPER, type Screen } from './kit';
import { Figure } from './figure';
import { FIGURES, KITS, MODELS, PEOPLE, sheetOf } from './models';
import type { Scene } from './scene';
import { Slip } from './slips';
import { SHOT_FILES, Shots, type End } from './sound/shots';
import { DEG, type Deeds } from './types';
import type { Underfoot } from './underfoot';
import type { World } from './world';

type V = [x: number, y: number, z: number];
type Words = readonly [en: string, ja: string, zh: string];
/** What the reel is shown on. */
export interface Stand {
  ctx: Ctx; s: Screen; world: World; scene: Scene;
  /** An area is fetched and built as it is with these marks set or, with a `!` before them, not set; false if it did not come. And taken away again. */
  bring(id: string, marks: string[]): Promise<boolean>; part(id: string): void;
  /** The one question of the whole game: over when it is answered and the answer has been read. */
  ask?(): Promise<void>;
  /** The last words of content/people.ts. */
  ends: Record<string, Words>;
  /** The next frame as it is drawn, so large. Without it the engine is asked; where it cannot be read, paper lies between two pictures for a moment. */
  still?(width: number, height: number): Promise<PixelData | null>;
}

// ───────── The pictures ─────────
/** Who sits where: metres from the table, along it and across it (she sits at 0, -0.62), and which way he looks. */
interface Sitter { who: string; at: [along: number, across: number]; turn: number; clips?: string[]; /** Meshes of his file that are not shown. */ less?: string[] }
interface Bowl { at: [along: number, across: number]; over?: boolean; steams?: boolean }
/** Things that are only in the picture: made when it comes, moved by `move` with its seconds. */
interface Extra { things: Thing[]; move?(t: number): void }
/** Her place in the land and which way she looks; `up`: metres her toes are above the ground; `out`: neither her lamp nor the one on the post burns; `cord`: tied to the post, or hanging from it, its end on the ground. */
interface Keeper { file: 'guide' | 'guide-out' | 'guide-up'; at: [x: number, z: number]; yaw: number; clip: string; up?: number; out?: boolean; cord?: 'tied' | 'empty' }
interface Side {
  long: number; /** The ink takes the picture in three pieces, the left one first, a second apart. */ sweep?: boolean; asks?: boolean; extra?(stage: Stage3D, world: World): Extra; /** The area is as it is with these marks besides those of the shot. */ marks?: string[];
  /** People who stand somewhere: the place in the land. */ cast?: { who: string; at: V; yaw: number; clip: string; /** Stays in the clip at this second. */ holds?: number; less?: string[] }[]; /** The hero is seen, and sits at the table; `washes`: he turns over the last bowl. */ hero?: [along: number, across: number, turn: number]; washes?: boolean; /** The hero is seen, and stands somewhere in the land. */ stands?: [...at: V, yaw: number];
  /** The lamplighter, only in the last picture of an ending (the user's yes, 12-27): she says nothing, and nothing is said of her. */ keeper?: Keeper;
  bowls?: Bowl[]; sit?: (d: Deeds) => Sitter[]; /** The great scale far off. */ scale?: 'level' | 'cut' | 'stood';
  /** From this second on nothing steams any more. */ cools?: number;
  /** What is said, from the second second on. */ says?: string;
}
interface Shot { area: string; marks?: string[]; /** Painted parts its extras are made of. */ parts?: string[]; /** Painted parts its area leaves out. */ without?: string[]; /** Its houses have the doors without the small scale beside them: the picture hangs its own there. */ bare?: boolean; /** Nothing that is written up stands in it. */ noBoards?: boolean; /** Her table stands another way than in the land. */ table?: number; eye: V; yaw: number; pitch: number; fov: number; sides: Side[] }

/** When the last bowl leaves his hand and lies there (07: 3.6 its rim is down, 3.7 it is let go). */
const LET_GO = 3.7;
/** How the bowl lies in his left hand (07's notes.md): its foot, and its turn. */
const IN_HAND = { x: -0.0241, y: 0.0968, z: 0.0676, rx: -136.77, ry: -148.4, rz: -64.34 };
/** Seconds the ink takes to come loose; after which a slip comes, and how long it stays. */
const RUN = 2, SAID = 2, STAYS = 5;
/** So much later than the picture itself begins what moves in it, and so much longer it stays: by then one sees it through the ink. */
const LATE = 0.8;
/** How often a land is asked for, a second apart, before its picture is left out. */
const TRIES = 12;
/** Her table beside the first lamp: its middle, and the way she looks over it. The map has her at 12, -136. */
const TABLE = { x: 11.69, y: 0, z: -136.537, yaw: 210, top: 0.36 };
const HER: Sitter = { who: 'bowls', at: [0, -0.62], turn: 0, less: ['table'] };
/** Seven, as every day. */
const SEVEN: Bowl[] = [-0.35, -0.2, -0.02, 0.17, 0.31, 0.46, 0.67].map((v) => ({ at: [v, -0.07] }));
/** Where the others sit, in the order he met them. The side nearest the eye stays free. */
const SEATS: [along: number, across: number, turn: number][] = [[1.25, 0, -90], [-1.25, 0, 90], [0.95, -0.95, -40], [-0.95, -0.95, 40]];
/** Who may sit there: by the mark of their first talk. Whoever lived on the pan is gone with it. */
const GUESTS: [mark: string, who: string][] = [['ahead-first', 'ahead-field'], ['keeper-first', 'keeper'], ['scribe-first', 'scribe'], ['boaster-first', 'boaster'], ['measurer-first', 'measurer-street'], ['measurer-field-first', 'measurer-street'], ['measurer-street-first', 'measurer-street'], ['grinder-first', 'grinder']];
/** What they work with stays where they work. */
const LESS: Record<string, string[]> = { scribe: ['desk', 'brush'], keeper: ['parcel'], grinder: ['knife', 'stone', 'blades', 'box'], 'ahead-field': ['sword'] };
function met(d: Deeds): Sitter[] {
  const all: string[] = []; for (const m of d.done) { const g = GUESTS.find(([mark]) => mark === m); if (g && !all.includes(g[1])) all.push(g[1]); }
  return all.slice(0, SEATS.length).map((who, i) => ({ who, at: [SEATS[i][0], SEATS[i][1]], turn: SEATS[i][2], less: LESS[who] }));
}
/** She, her lamp and the post are all to be seen past the table; with guests around it from a little further to the side, else one of them hides her. */
const table = (sides: Side[], guests = false): Shot => ({ area: 'gate', parts: ['p-lamp-out'], ...(guests ? { eye: [13.9, 1.55, -133.7] as V, yaw: 211, table: 55 } : { eye: [10.9, 1.5, -133.4] as V, yaw: 186, table: 30 }), pitch: -12, fov: 45, sides });

/** A painted part by itself, on the sheet of this land. */
function part(s: Stage3D, land: string, name: string, at: { x: number; y: number; z: number; rx?: number; ry?: number; rz?: number }, twoSided = false): Thing { s.model('end-' + name, [{ kind: 'glb', name }], { image: sheetOf(land, name), fit: 'file', twoSided }); return s.add('end-' + name, at); }
/** The fifth shelf of the foundry: its six blocks, and what stood on the first. */
const shelf = (six: string) => (s: Stage3D): Extra => ({ things: [part(s, 'foundry', six, { x: 152, y: -38.95, z: 47, ry: 180 })] });
/** One bare foot, once. */
const foot = (at: V, yaw: number) => (s: Stage3D): Extra => {
  const ink = '#2a262070', flat = (x: number, z: number, a: number, b: number): { kind: 'sphere'; radius: number; scale: V; at: V; color: string; bright: true } => ({ kind: 'sphere', radius: 1, scale: [a, 0.002, b], at: [x, 0, z], color: ink, bright: true });
  s.model('end-foot', [flat(0, -0.085, 0.031, 0.036), flat(0.014, -0.01, 0.02, 0.06), flat(0.004, 0.065, 0.042, 0.036), flat(-0.027, 0.121, 0.013, 0.017), flat(-0.004, 0.126, 0.009, 0.012), flat(0.014, 0.121, 0.008, 0.011), flat(0.029, 0.111, 0.007, 0.01), flat(0.041, 0.098, 0.006, 0.008)], 'clear'); return { things: [s.add('end-foot', { x: at[0], y: at[1], z: at[2], ry: yaw })] };
};
/** More hollows on the slope, each lying its own way: pressed into the grass and empty, or a little raised, with grass on them. The wide one of the map and the shallow one beside it stay as they are. */
const NEST: [x: number, z: number, wide: number, long: number, yaw: number][] = [[-7.4, -109.6, 0.75, 1.5, 70], [-3.2, -105.4, 0.85, 1.7, 330], [-17.2, -112.4, 0.7, 1.6, 200], [-11.6, -115.6, 0.9, 1.4, 110], [-4.6, -116.8, 0.75, 1.7, 20], [2.4, -111.2, 0.8, 1.6, 145], [-15.2, -121.5, 0.8, 1.6, 290]];
const nests = (full: boolean) => (s: Stage3D, world: World): Extra => {
  if (!full) s.card('end-nest', { image: 'pressed', height: 3.2, width: 3.2, origin: 'middle', paint: 'clear' });
  // Each lies as the slope lies under it. An empty one is only its skin, flat, and a hand above the grass: the slope is not, and would cut through it.
  return { things: NEST.map(([x, z, wide, long, yaw]) => {
    const h = (a: number, b: number): number => world.ground.floorAt(x + a, z + b, -200) ?? -207, gx = (h(0.8, 0) - h(-0.8, 0)) / 1.6, gz = (h(0, 0.8) - h(0, -0.8)) / 1.6, n = Math.sin(yaw / DEG), c = Math.cos(yaw / DEG);
    const at = { x, y: h(0, 0) + (full ? -0.02 : 0.12), z, rx: -Math.atan(gx * n + gz * c) * DEG, ry: yaw, rz: Math.atan(gx * c - gz * n) * DEG }, it = full ? part(s, 'mud', 'p-mound', at) : s.add(null, at); if (!full) s.add('end-nest', { parent: it, rx: -90 });
    if (full) it.scale(wide * 1.35, 1, long); else it.scale(long / 1.6); return it;
  }) };
};
/** The greatest chain, out of the underside of the beam below its nail: tight as a plumb line, or slack; and the bright hole where the nail was. */
const NAIL: V = [296.75, 254, 0], BIG = 5.5, STEP = 0.5 * BIG, SLACK = [8, -30, 34, -28, 24, -18, 12, -8, 4, -2];
const chain = (loose: boolean) => (s: Stage3D): Extra => {
  s.model('end-links', [{ kind: 'glb', name: 'end-link' }], { image: sheetOf('foundry', 'p-chain'), fit: 'file' });
  s.model('end-hole', [{ kind: 'cylinder', radius: 0.34, height: 0.03, sides: 24, color: '#3a352e' }, { kind: 'cylinder', radius: 0.26, height: 0.04, sides: 24, color: '#f4efe2', bright: true }], 'solid');
  const things: Thing[] = [s.add('end-hole', { x: NAIL[0], y: NAIL[1] + 0.01, z: NAIL[2] })]; let [x, y, z] = NAIL; x -= 0.6; y -= 2;
  // He has just come up inside it: a link is wider than he is tall, and only a few of them go into the picture. Link by link, so that a slack chain bends where it is seen.
  for (let i = 0; i < 24; i++) {
    const lean = loose ? SLACK[i] ?? 0 : 0, dy = Math.cos(lean / DEG) * STEP, dz = Math.sin(lean / DEG) * STEP, it = s.add('end-links', { x, y: y - dy / 2, z: z - dz / 2, ...(i % 2 ? { ry: 90, rz: lean } : { rx: lean }) }); it.scale(BIG);
    things.push(it); y -= dy; z -= dz;
  }
  return { things };
};
/**
 * The low pan with all its lamps, as the street sees it. The haze would swallow it where it is: like the far scale it is drawn smaller and nearer by the same share, and the
 * share grows as it goes down, until the haze has it. `falls`: straight down, and the lamps go out ring by ring from the edge.
 */
const PAN: V = [215, -75, 0], RINGS = 6, DEEP = 7, NEAR = 0.12;
/** A house of the low pan (art/concepts/lowpan.jpg): dark walls, and one slope of slate that comes down towards the middle of the pan and stands out over the walls. */
const house = (x: number, z: number, yaw: number, wide: number, high: number, i: number): Part[] => {
  // Its outline from the side, the way out of the pan to the right.
  const d = DEEP / 2, e = d + 1, low = high - 1.6, up = high + 1.6, over = 3.2 / DEEP, side = (points: [number, number][], long: number, color: string): Part => ({ kind: 'plate', points, depth: long, at: [x, 0, z], turn: [0, yaw, 0], color });
  return [side([[-d, 0], [d, 0], [d, up], [-d, low]], wide - 1.4, ['#2b2722', '#231f1b', '#302c26'][i % 3]), side([[-e, low - over], [e, up + over], [e, up + over + 0.7], [-e, low - over + 0.7]], wide, ['#6b645a', '#5f584f', '#777064', '#544e45'][(i * 3) % 4])];
};
const pan = (falls: boolean) => (s: Stage3D): Extra => {
  const [ex, ey, ez] = CORNER.eye, root = s.add(null), lamps: { it: Thing; ring: number }[] = [], dark = '#1b1815', town: Part[] = [];
  s.model('end-lamp', [{ kind: 'sphere', radius: 1, detail: 6, color: '#ffb850', bright: true }], 'shine');
  for (let ring = 0; ring < RINGS; ring++) for (let i = 0, n = 7 + ring * 8; i < n; i++) {
    const a = (i + (ring % 2) * 0.5) / n * Math.PI * 2, r = 10.5 + ring * 13.6 + Math.sin(i * 3.1 + ring * 2) * 1.3, x = Math.cos(a) * r, z = Math.sin(a) * r, wide = 2 * Math.PI * r / n * (0.8 + 0.12 * Math.sin(i * 2.3 + ring));
    town.push(...house(x, z, -a * DEG, wide, 4.2 + 1.5 * Math.sin(i * 5 + ring), i + ring)); const near = 1 - (DEEP / 2 + 0.5) / r; lamps.push({ ring, it: s.add('end-lamp', { parent: root, x: x * near, y: 1.7, z: z * near, scale: 1.1 }) });
  }
  s.model('end-pan', [{ kind: 'cylinder', radius: 86, height: 5, sides: 48, at: [0, -2.5, 0], color: dark }, { kind: 'ring', radius: 86, thick: 1.6, sides: 48, color: '#4a453d' }, ...town], 'solid'); s.add('end-pan', { parent: root });
  const at = (down: number, share: number): void => { root.x = ex + (PAN[0] - ex) * share; root.y = ey + (PAN[1] - down - ey) * share; root.z = ez + (PAN[2] - ez) * share; root.scale(share); };
  at(0, NEAR); return { things: [root], move(t) { if (!falls) return; const k = Math.max(0, t - 0.6); at(2.8 * k * k, NEAR + (0.92 - NEAR) * Math.min(1, k / 5.4) ** 1.8); for (const l of lamps) l.it.visible = k < (l === lamps[0] ? 5.5 : 0.7 + (RINGS - 1 - l.ring) * 0.85); } };
};
/**
 * The small scale beside every door of the street, each finding its balance all the time. Then they hang straight and still, one after the other, the nearest first.
 * Hung from its pin, 1.1 to the right of the middle of the door and 1.79 up.
 */
const scales = (from: V, every: number) => (s: Stage3D, world: World): Extra => {
  const land = world.areas.find((a) => a.id === 'street'), kit = KITS.street.houses, all: { it: Thing; still: number; wide: number; pace: number; at: number }[] = []; if (!land || !kit || !MODELS['p-housescale']) return { things: [] };
  for (const _ of houses(land, kit, (name, x, y, z, turn, scale) => {
    if (name !== kit.door && name !== kit.fresh) return; const a = turn / DEG, u = 1.1 * scale[0], q = { x: x + Math.cos(a) * u, y: y + 1.79 * scale[1], z: z + Math.sin(a) * u }, far = Math.hypot(q.x - from[0], q.z - from[2]), n = all.length;
    if (far < 60) all.push({ it: part(s, 'street', 'p-housescale', { ...q, ry: turn }), still: far, wide: 5 + 4 * ((n * 0.37) % 1), pace: 1.5 + 0.7 * ((n * 0.61) % 1), at: n * 2.1 });
  }));
  all.sort((p, q) => p.still - q.still).forEach((q, i) => { q.still = 1.2 + i * every; });
  return { things: all.map((q) => q.it), move(t) { for (const q of all) { const k = Math.min(1, Math.max(0, (q.still - t) / 0.9)); q.it.rz = q.wide * k * Math.sin(t * q.pace + q.at); } } };
};
/** The pointer of the great scale, a hair beside the middle of its yoke. It goes to the middle, and stops. Beside it the horn. */
const pointer = (s: Stage3D): Extra => {
  // The eye looks at the side the sun does not reach, where all of it would be one black shape: here it has the light that is painted on it, and more of the same on top (`more`: how much), for the iron is painted dark.
  type Glb = Extract<Part, { kind: 'glb' }>; const lit = (name: string, parts: Glb[], x: number, y: number, z: number, more: string, ry = 0): Thing => { for (const paint of ['shine', 'glow'] as const) s.model(name + paint, parts.map((q) => ({ ...q, bright: true, color: paint === 'glow' ? more : '#ffffff' })), { image: sheetOf('beam', parts[0].name), fit: 'file', twoSided: true, paint }); const it = s.add(name + 'shine', { x, y, z, ry }); s.add(name + 'glow', { parent: it, scale: 1.002 }); return it; };
  // Its yoke: the rim of the pan once more, upright at both sides and across the top.
  const yoke = /* Its dark side to the front: the other one was washed for the pan. */ ([[-0.79, 2.2, 90, 2.42], [0.57, 2.2, 90, 2.42], [0, 4.63, 0, 0.8]] as const).map(([x, y, rz, long]): Glb => ({ kind: 'glb', name: 'p-panrim', at: [x, y, 0], turn: [0, 180, rz], scale: [long, 0.21, 1.1] }));
  const it = lit('end-needle', [{ kind: 'glb', name: 'p-pointer' }], 0, 253.8, -11.9, '#6a6a6a'); return { things: [it, lit('end-yoke', yoke, 0, 253.8, -11.84, '#5a5a5a'), lit('end-horn', [{ kind: 'glb', name: 'p-horn' }], 3, 255.9, -12.3, '#ffffff', 315)], move(t) { const k = Math.min(1, Math.max(0, (t - 1.35) / 1.05)); it.rz = 2.2 * (1 - k * k * (3 - 2 * k)); } };
};
/** What burns behind the four open doors of the empty houses: a lamp that stands on the floor, brightest low down. */
const lit = (s: Stage3D): Extra => {
  const from = [0xf0, 0xd8, 0xaa], to = [0x8c, 0x76, 0x5c], n = 40, h = 1.98 / n;
  s.model('end-lit', Array.from({ length: n }, (_, i) => { const k = Math.abs(i / (n - 1) - 0.25) / 0.75, e = k * k * (3 - 2 * k); return { kind: 'box' as const, size: [0.04, h, 0.94] as V, at: [0, (i + 0.5) * h - 0.99, 0] as V, color: '#' + from.map((c, q) => Math.round(c + (to[q] - c) * e).toString(16).padStart(2, '0')).join(''), bright: true }; }), 'solid');
  return { things: [36.15, 30.05, 25.9, 9.99].map((z) => s.add('end-lit', { x: -44.2, y: 93.03, z })) };
};
const DOORS: V = [-46.9, 94.4, 35.2];
const CORNER = { area: 'street', eye: [50.3, 64.1, -42] as V, yaw: 75.7, pitch: -39, fov: 45 };

/** The order is that of docs/SHOTS.md. `null`: its land is not built yet, the reel goes on without it. */
export const REEL: Record<End, (Shot | null)[]> = {
  given: [
    { area: 'foundry', eye: [150.2, -38.5, 43.6], yaw: 0, pitch: 0, fov: 45, parts: ['p-six-1', 'p-six-5'], without: ['p-six-5'], sides: [{ long: 1.5, extra: shelf('p-six-5') }, { long: 5.4, sweep: true, extra: shelf('p-six-1') }] },
    { area: 'street', eye: [-49.5, 93.8, 40], yaw: 143, pitch: 0, fov: 45, sides: [{ long: 1.8 }, { long: 4.2, marks: ['end-given'], extra: lit }] },
    { area: 'high', eye: [-303.4, 126.5, -62], yaw: 270, pitch: 0, fov: 58, sides: [{ long: 2 }, { long: 4, extra: foot([-304.9, 126.02, -62.1], 250) }] },
    { area: 'mud', noBoards: true, marks: ['!gate-swallower'], eye: [-10.6, -205.4, -96.5], yaw: 184, pitch: -14, fov: 45, parts: ['p-mound'], sides: [{ long: 1.8, extra: nests(false) }, { long: 4.2, extra: nests(true) }] },
    table([
    { long: 7.6, bowls: SEVEN, sit: () => [HER], says: 'given', keeper: { file: 'guide', at: [9.3, -140.4], yaw: 30, clip: 'ground-idle', cord: 'tied' } },
    { long: 6.2, hero: [0, -0.62, 0], washes: true, bowls: [{ at: [0.42, 0], over: true }, { at: [0.24, 0], over: true }, { at: [-0.1, -0.07], over: true }], keeper: { file: 'guide-out', at: [10.2, -139.2], yaw: 20, clip: 'ground-idle', out: true, cord: 'empty' } },
  ])],
  cut: [
    { area: 'beam', marks: ['end-cut'], eye: [287.5, 256.2, -7.5], yaw: 52, pitch: -24, fov: 45, parts: ['end-link', 'p-chain'], sides: [{ long: 1.8, extra: chain(false) }, { long: 4.2, extra: chain(true) }] },
    { ...CORNER, sides: [{ long: 6.4, extra: pan(true) }] },
    { area: 'gate', eye: [-17, 1.7, -108], yaw: 285, pitch: 22, fov: 58, sides: [{ long: 2.2, scale: 'level' }, { long: 3.8, scale: 'cut' }] }, { area: 'street', eye: DOORS, yaw: 145, pitch: 4, fov: 45, bare: true, parts: ['p-housescale'], sides: [{ long: 6.6, extra: scales(DOORS, 0.42) }] }, table([
    { long: 11, bowls: [...SEVEN, { at: [0.02, 0.14], steams: true }], sit: (d) => [HER, ...met(d)], says: 'cut', keeper: { file: 'guide', at: [9.3, -140.4], yaw: 35, clip: 'ground-look', cord: 'tied' } },
  ], true)],
  stood: [
    /* Turned so that the pointer stands behind them. */ { area: 'beam', eye: [-2.2, 255.6, 3.6], yaw: 172, pitch: 0, fov: 45, sides: [{ long: 6, asks: true, stands: [-1.15, 254, 1.75, 178], cast: [{ who: 'ahead-field', at: [-2.25, 254, -2.68], yaw: 358, clip: 'stand', holds: 2, less: ['sword', 'case'] }] }] },
    { area: 'beam', marks: ['end-needle'], eye: [1.4, 255.5, -4.6], yaw: 180, pitch: 8, fov: 45, parts: ['p-horn', 'p-pointer', 'p-panrim'], sides: [{ long: 7.2, extra: pointer }] },
    { ...CORNER, sides: [{ long: 6, extra: pan(false) }] },
    { area: 'gate', eye: [-46, 4, -130], yaw: 330, pitch: 30, fov: 45, sides: [{ long: 6, scale: 'stood' }] }, { area: 'gate', table: 152, eye: [13.4, 1.6, -143], yaw: 323, pitch: -9, fov: 45, sides: [
    // Seen from here the table would show its narrow end and look like a board on edge: it is turned, so that it lies across the picture.
    { long: 11, hero: [-1.25, 0.25, 165], bowls: [...[-0.66, -0.53, -0.39, -0.27, -0.13, 0].map((v): Bowl => ({ at: [v, -0.09] })), { at: [0.34, 0.13], steams: true }], sit: () => [HER], says: 'stood', cools: SAID + STAYS, keeper: { file: 'guide-up', at: [8.3, -138.5], yaw: 320, clip: 'up-ground', cord: 'tied' } },
  ] }],
};

// ───────── Ink ─────────
/** A picture that comes loose in patches with soft edges, some sooner, some later, as ink does when water comes to it. */
class Ink {
  private when: Uint8Array; private p: Pixels; private keep = [0, 1, 2].map(() => new Uint8Array(256)); private sweep = false; private long = RUN; t = RUN + 9;
  readonly cols: number; readonly rows: number;
  constructor(ctx: Ctx, width: number, height: number) {
    const rows = this.rows = 540, cols = this.cols = Math.min(2048, Math.round(rows * width / height)); this.p = pixels(ctx, { x: 0, y: 0, width, height, cols, rows, layer: L.big - 1, smooth: true }); this.p.visible = false;
    // Three sizes of clouds, one in the other, each bending the next a little.
    const seed = Array.from({ length: 4096 }, () => Math.random()), at = (x: number, y: number): number => seed[(((y & 63) << 6) | (x & 63))], soft = (v: number): number => v * v * (3 - 2 * v);
    const cloud = (x: number, y: number): number => { const i = Math.floor(x), j = Math.floor(y), u = soft(x - i), v = soft(y - j); return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v; };
    // Reckoned for every fourth point and laid between: it is soft anyway.
    const w = Math.ceil(cols / 4) + 2, h = Math.ceil(rows / 4) + 2, few = new Float32Array(w * h); let low = 9, high = -9;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const x = i / 34, y = j / 34, b = cloud(x * 2.3 + 9, y * 2.3 + 4), v = cloud(x + b * 0.9, y + b * 0.7) * 0.6 + b * 0.28 + cloud(x * 6 + b * 2, y * 6) * 0.12; few[j * w + i] = v; low = Math.min(low, v); high = Math.max(high, v); }
    this.when = new Uint8Array(cols * rows);
    for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) { const i = x >> 2, j = y >> 2, u = (x & 3) / 4, v = (y & 3) / 4, q = j * w + i, a = few[q] * (1 - u) + few[q + 1] * u, b = few[q + w] * (1 - u) + few[q + w + 1] * u; this.when[y * cols + x] = Math.round((a * (1 - v) + b * v - low) / (high - low) * 255); }
  }
  /** This picture lies over everything, whole. With `sweep` its left third goes first, and each of the others a second later. */
  lay(q: PixelData, sweep = false): void { this.p.data.set(q.data); this.sweep = sweep; this.long = RUN + (sweep ? 2 : 0); this.t = 0; this.wash(0); this.p.visible = true; }
  private wash(t: number): void {
    const edge = 0.55; this.keep.forEach((keep, n) => { const k = Math.max(0, Math.min(1, (t - (this.sweep ? n : 0)) / RUN)); for (let i = 0; i < 256; i++) { const v = Math.max(0, Math.min(1, (k * (1 + edge) - i / 255) / edge)); keep[i] = Math.round(255 * (1 - v * v * (3 - 2 * v))); } });
    const { data } = this.p, { when, keep, cols, rows } = this; let a = 3, i = 0;
    for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++, i++, a += 4) data[a] = keep[x * 3 < cols ? 0 : x * 3 < cols * 2 ? 1 : 2][when[i]]; this.p.paint();
  }
  update(dt: number): void { if (this.t >= this.long) return; this.t += dt; if (this.t >= this.long) this.p.visible = false; else this.wash(this.t); }
  hide(): void { this.t = this.long; this.p.visible = false; }
}

// ───────── The table ─────────
/** Three soft puffs over a hot bowl, one after the other. */
class Steam {
  private puffs: Thing[]; private t = 0; force = 1;
  constructor(private stage: Scene['stage'], private at: V) { stage.card('steam', { image: 'halo', height: 1, width: 1, origin: 'middle', paint: 'clear', color: '#fffffff0' }); this.puffs = [0, 1, 2, 3, 4].map(() => stage.add('steam', { face: 'viewer', x: at[0], y: at[1], z: at[2], scale: 0.01 })); }
  update(dt: number): void { this.t += dt; this.puffs.forEach((p, i) => { const k = (this.t / 3.2 + i / 5) % 1, s = Math.sin(Math.PI * k) * this.force; p.x = this.at[0] + Math.sin(this.t * 0.7 + i * 2) * 0.03 * k; p.y = this.at[1] + 0.06 + k * 0.42; p.scale(Math.max(0.001, s * (0.13 + 0.2 * k)), Math.max(0.001, s * (0.24 + 0.26 * k)), 1); }); }
  remove(): void { for (const p of this.puffs) p.remove(); }
}
/** She, her shadow and her cord. She rises and sinks a little as long as anything lifts her, as at her lamps (lamplighter.ts). */
const LAMP = 'gate-lamp', POST = { x: 8, y: 1.02, z: -140 }, WAIST = 1.08, LIES = [0.85, -0.3];
function keeper(s: Stage3D, ground: World['ground'], k: Keeper): Extra {
  const [x, z] = k.at, y = ground.floorAt(x, z, 1) ?? 0, up = k.up ?? 0, it = s.add(k.file, { x, y: y + up, z, ry: k.yaw }), shade = s.add('shadow', { x, y: y + 0.03, z }), things = [it, shade]; shade.scale(0.34 - 0.8 * up, 1, 0.34 - 0.8 * up);
  it.play(k.clip, { loop: true, fade: 0 }); if (!k.out) s.add('glow', { parent: it.joint('flame'), scale: 0.13 });
  if (k.out) things.push(part(s, 'gate', 'p-lamp-out', { x: POST.x, y, z: POST.z, ry: 200 }, true));
  let tie = (_: number, __: number): void => undefined;
  if (k.cord) {
    const root = s.add(null), bent = s.add('guide-cord', { parent: root }); things.push(root); root.x = POST.x; root.y = y + POST.y; root.z = POST.z;
    tie = (h, t) => { const own = k.cord === 'tied', dx = own ? x - POST.x : LIES[0], dz = own ? z - POST.z : LIES[1], dy = own ? h + WAIST - POST.y : 0.02 - POST.y, flat = Math.hypot(dx, dz), way = Math.hypot(flat, dy); root.ry = Math.atan2(dx, dz) * DEG; root.rx = -Math.atan2(dy, flat) * DEG; bent.rz = own ? 14 * Math.sin(t * 0.74 - 0.9) : 0; bent.scale(1, (own ? Math.sqrt(0.064 * way) : 0.2) / 0.25, way); };
  }
  const move = (t: number): void => { const h = up ? up + 0.04 * Math.sin(t * 1.2) : 0; it.y = y + h; tie(h, t); }; move(0); return { things, move };
}
/** From the table's own measure to the land's. */
const spot = (yaw: number, along: number, across: number, y = 0): V => { const a = yaw / DEG; return [TABLE.x + Math.cos(a) * along + Math.sin(a) * across, TABLE.y + y, TABLE.z - Math.sin(a) * along + Math.cos(a) * across]; };

interface Body { man: Thing; shadow: Underfoot; remove(): void }
/** What the reel reaches for past what the scene shows to others. */
/** The painted scale stands before the eye smaller and nearer than it is, by this share (far.ts). Where it is what one looks at, it comes nearer still: just as large, but the haze no longer lies on its ink. */
const SHARE = 0.42, CLOSE = 0.14;
interface Inner { people: { it: Thing }[]; lamps: { it: Thing; id: string; post?: Thing }[]; pools: { it: Thing; x: number; z: number }[]; hero: { visible: boolean }; heap: Thing; items: { it: Thing }[]; guide: { root: Thing; shade: Thing; cord: Thing }; far: { root: Thing; lead?: Thing; last?(kind: string | null): void } }

export class Reel {
  done = false; readonly end: End; readonly seen: boolean;
  private q: Stand; private in: Inner; private sound: Shots; private still: NonNullable<Stand['still']>; private ink: Ink; private paper: Actor; private paperTo = 0; private over = false;
  private look: Look | null = null; private side: Side | null = null; private t = 0; private dt = 0; private waits: { left: number; then: () => void }[] = [];
  private set: Thing[] = []; private man: Body | null = null; private last: Thing | null = null; private inHand: Thing | null = null; private steam: Steam[] = []; private slip: Slip | null = null; private mine = new Set<string>();

  constructor(q: Stand, end: End, seen: boolean) {
    this.q = q; this.end = end; this.seen = seen; this.in = q.scene as unknown as Inner; this.sound = new Shots(q.ctx); const { full } = q.ctx.screen; this.still = q.still ?? ((w, h) => paint(q.ctx).screen(w, h)); this.ink = new Ink(q.ctx, full.width, full.height);
    this.paper = q.s.box(0, 0, full.width * 1.5, full.height * 1.5, PAPER, L.big - 1); this.paper.alpha = 0; void this.run();
  }
  /** Straight to the receipt, if this ending is known. */
  skip(): boolean { if (!this.seen || this.done) return false; this.close(); return true; }
  /** Everything of it goes. */
  stop(): void { this.close(); if (this.gone) return; this.gone = true; this.clear(); this.in.far.root.scale(SHARE); this.ink.hide(); this.paper.kill(); this.q.ctx.release([...this.mine]); }
  private gone = false;
  /** The reel is over. Its last picture stays as it is, for the receipt to come down on. */
  private close(): void { if (this.over) return; this.over = this.done = true; Object.assign(KITS, this.kits); this.sound.stop(); this.slip?.go(); this.slip = null; }

  /** So many seconds of the reel, which stand still with it. */
  private wait(left: number): Promise<void> { return new Promise((then) => { this.waits.push({ left, then }); }); }
  private async run(): Promise<void> {
    const all = REEL[this.end].flatMap((shot, i) => (shot ? [{ shot, n: i + 1 }] : [])), heard = this.q.ctx.load(SHOT_FILES(this.end)).catch(() => undefined);
    let next = this.land(all[0].shot); await heard;
    for (const [i, { shot, n }] of all.entries()) {
      // The picture before stays until everything of this one is there: nobody ever looks at an empty land.
      const there = await next; if (this.over) return; if (!there) { if (all[i + 1]) next = this.land(all[i + 1].shot); continue; }
      for (const side of shot.sides) {
        await this.change(shot, side); if (this.over) return; if (side === shot.sides[0]) { this.sound.show(this.end, n); this.leave([shot.area, all[i + 1]?.shot.area]); if (all[i + 1]) next = this.land(all[i + 1].shot); } else this.sound.turns();
        if (side.says) void this.words(side.says); if (side.asks && this.q.ask) await this.q.ask(); else await this.wait(side.long + LATE); this.leave([shot.area, all[i + 1]?.shot.area]); if (this.over) return;
      }
    }
    this.close();
  }
  /** What the lands are made of outside of these pictures. */
  private kits: typeof KITS = {};
  private async land(shot: Shot): Promise<boolean> {
    const { world, ctx } = this.q, files = this.files(shot); for (const f of files) if (f.startsWith('end-')) this.mine.add(f); const come = ctx.load(files).catch(() => undefined);
    await come;
    const kit = this.kits[shot.area] ??= KITS[shot.area]; if (kit) KITS[shot.area] = { ...kit, ...(shot.without && kit.set ? { set: kit.set.filter((q) => !shot.without!.includes(q[0])) } : {}), ...(shot.bare && kit.houses && MODELS['p-housescale'] ? { houses: { ...kit.houses, door: kit.houses.door + '-bare', fresh: kit.houses.fresh + '-bare' } } : {}) };
    // What is on show just now is not built anew before the eyes: that waits until ink lies over it.
    return this.nowIn === shot.area || this.raise(shot, shot.sides[0]);
  }
  /** The area as this side of the picture has it. False if it does not come in time: the reel goes on without this picture. */
  private async raise(shot: Shot, side: Side): Promise<boolean> {
    const marks = [...(shot.marks ?? []), ...(side.marks ?? [])], as = marks.join() + (shot.bare ? ' bare' : ''), { world, part, bring, ctx } = this.q; if (world.has(shot.area) && (this.built.get(shot.area) ?? '') !== as) part(shot.area);
    this.built.set(shot.area, as); for (let tries = 0; !this.over && !world.has(shot.area); tries++) { if (tries >= TRIES) return false; if (!(await this.boards(!shot.noBoards, () => bring(shot.area, marks)))) await ctx.time.wait(1); } return true;
  }
  /** Brings a land with what is written up in it, or without. */
  private async boards(all: boolean, bring: () => Promise<boolean>): Promise<boolean> {
    if (all) return bring(); const { scene } = this.q, own = scene.bring; scene.bring = (a) => own.call(scene, { ...a, signs: [] }); try { return await bring(); } finally { scene.bring = own; }
  }
  private built = new Map<string, string>(); private nowIn = ''; private extra: Extra | null = null; private her: Extra | null = null;
  private leave(keep: (string | undefined)[]): void { for (const a of this.q.world.areas.map((o) => o.id)) if (!keep.includes(a)) this.q.part(a); }
  private files(shot: Shot): string[] { const near = shot.sides.some((s) => s.bowls); return [...(near ? ['end-table', 'end-bowl'] : []), ...(shot.parts ?? []).filter((n) => MODELS[n]), ...new Set(shot.sides.flatMap((s) => this.sitters(s)))]; }
  private sheets(shot: Shot): string[] { return [...new Set((shot.parts ?? []).flatMap((n) => [sheetOf('foundry', n), ...(MODELS[n] ? [n] : [])]))]; }
  private sitters(side: Side): string[] { return (side.sit?.(this.q.world.deeds) ?? []).concat((side.cast ?? []) as never[]).map((p) => PEOPLE[p.who].model).concat(side.keeper ? [side.keeper.file] : []); }

  /** What was seen last lies over it, the land behind is made ready, and then the ink runs. */
  private async change(shot: Shot, side: Side): Promise<void> {
    const old = await this.still(this.ink.cols, this.ink.rows).catch(() => null); if (this.over) return;
    if (old) this.ink.lay(old, side.sweep); else { this.paperTo = 1; await this.wait(RUN / 2); }
    if (old) this.hold = true; if (this.look && !(await this.raise(shot, side))) { this.hold = false; this.paperTo = 0; return; } if (this.over) return;
    // The scene lets go of its sheets once the land is built; whatever is made of parts needs its own once more, and the parts too.
    const sheets = this.sheets(shot); if (sheets.length) await this.q.ctx.load(sheets).catch(() => undefined); if (this.over) return;
    // A picture that cannot be made is left out rather than waited for.
    try { this.stand(shot, side); await this.ready(side); } catch (e) { console.error(e); } this.q.ctx.release(sheets); this.hold = false; this.paperTo = 0; this.t = 0;
  }
  private hold = false; private wanted: string[] = [];
  /** Everybody in the picture has his file and has taken his place. */
  private async ready(side: Side): Promise<void> {
    // The scene lets go of people's files when the hero is elsewhere. From now on it is told that these are wanted.
    const files = this.sitters(side); if (files.length) await this.q.ctx.load(files).catch(() => undefined); if (this.over) return; this.wanted = files; this.q.scene.near.there(files); this.people(side); for (let i = 0; i < 12; i++) { this.draw(0.1); await this.q.ctx.time.wait(0.01); if (this.over) return; }
  }
  private stand(shot: Shot, side: Side): void {
    this.clear(); this.side = side; this.nowIn = shot.area; const { world: w, scene } = this.q, { eye: [x, y, z] } = shot, a = shot.yaw / DEG, p = shot.pitch / DEG, h = w.hero;
    this.look = { eye: { x, y, z }, at: { x: x + Math.sin(a) * Math.cos(p) * 4, y: y + Math.sin(p) * 4, z: z + Math.cos(a) * Math.cos(p) * 4 }, fov: shot.fov };
    // The land shows itself by where he is: he stands where the eye is, unseen. Who is seen at the table is a second one, who only sits.
    w.foes = []; w.here = shot.area; h.vx = h.vz = 0; h.stance = 'idle'; h.move = ''; h.guard = false; h.lying = false; h.way = 'still'; h.stop = 0;
    h.x = x; h.y = y - 1.6; h.z = z; this.in.hero.visible = false; this.in.far.last?.(side.scale ?? null); this.in.far.root.scale(side.scale ? CLOSE : SHARE); if (this.in.far.lead) this.in.far.lead.visible = shot.eye !== CORNER.eye;
    this.extra = side.extra?.(scene.stage, w) ?? null; if (this.extra) this.set.push(...this.extra.things); this.her = null;
    if (side.stands) { const [x, y, z, yaw] = side.stands; this.shows([x, y, z], yaw, ['idle']); }
    if (!side.bowls) return; const s = scene.stage, lies = this.lies = shot.table ?? TABLE.yaw, at = spot(lies, 0, -0.62); this.set.push(s.add('end-table', { x: at[0], y: at[1], z: at[2], ry: lies }));
    if (side.hero) { const [along, across, turn] = side.hero; this.shows(spot(lies, along, across), lies + turn, ['sit-table', 'rest'], side.washes); }
    for (const b of side.bowls) { const [bx, by, bz] = spot(lies, ...b.at, TABLE.top + (b.over ? 0.07 : 0)); this.set.push(s.add('end-bowl', { x: bx, y: by, z: bz, ry: b.at[0] * 900, rx: b.over ? 180 : 0 })); this.last = this.set[this.set.length - 1]; if (b.steams) this.steam.push(new Steam(s, [bx, by + 0.07, bz])); }
  }
  /** Which way her table stands in this picture. */
  private lies = TABLE.yaw;
  private people(side: Side): void {
    if (side.keeper) { this.her = keeper(this.q.scene.stage, this.q.world.ground, side.keeper); this.set.push(...this.her.things); }
    for (const p of side.sit?.(this.q.world.deeds) ?? []) { const [x, y, z] = spot(this.lies, ...p.at), it = this.q.scene.stage.add(PEOPLE[p.who].model, { x, y, z, ry: this.lies + p.turn }); for (const m of p.less ?? []) { it.show(m, false); } it.play(it.clips.includes('table') ? 'table' : 'stay', { fade: 0 }); this.set.push(it); }
    for (const p of side.cast ?? []) { const it = this.q.scene.stage.add(PEOPLE[p.who].model, { x: p.at[0], y: p.at[1], z: p.at[2], ry: p.yaw }); for (const m of p.less ?? []) it.show(m, false); it.play(p.clip, { loop: p.holds === undefined, fade: 0 }); if (p.holds !== undefined) { it.time = p.holds; it.speed = 0; } this.set.push(it); }
  }
  /** He is in his own clothes and has nothing in his hands; the first of these moves that he has. */
  private shows([x, y, z]: V, yaw: number, clips: string[], washes = false): void {
    const { scene, world } = this.q, f = new Figure(scene.stage, 'hero', FIGURES.hero, world.hero.tall), own = f as unknown as Body, m = own.man; this.man = own; f.hold('', ''); f.dress(scene.clothes);
    f.root.x = x; f.root.y = y; f.root.z = z; f.root.ry = yaw; own.shadow.put(0, x, y, z, 0.45); const turns = washes && m.clips.includes('wash');
    m.play(turns ? 'wash' : clips.find((c) => m.clips.includes(c)) ?? m.clips[0], { loop: !turns, fade: 0 }); if (turns) { this.inHand = scene.stage.add('end-bowl', { parent: m.joint('gripL'), ...IN_HAND }); m.speed = 0; }
  }
  /** The bowl goes with his hand until it lies on the table; his moments are those of the picture. */
  private washing(): void {
    const m = this.man?.man; if (!m || !this.inHand) return; const t = Math.max(0, this.t - LATE); m.time = Math.min(5, t); const held = t < LET_GO; this.inHand.visible = held; if (this.last) this.last.visible = !held;
  }
  private clear(): void { /* By itself and first: what only goes with the hand still counts as shown when its file is let go. */ this.inHand?.remove(); this.man?.remove(); this.man = this.last = this.inHand = null; this.wanted = []; for (const it of this.set) it.remove(); for (const l of this.in.lamps) if (l.post) l.post.visible = true; for (const s of this.steam) s.remove(); this.set = []; this.steam = []; this.extra = this.her = null; this.slip?.go(); this.slip = null; }

  /** Her one line: it comes when one has looked at the picture, stays as long as it takes, and goes by itself. */
  private async words(key: string): Promise<void> {
    await this.wait(SAID); const said = this.q.ends[key]; if (this.over || !said) return; const s = this.q.s, touch = s.touch, size = touch ? 35 : 28;
    const q = this.slip = new Slip(s, 0, 0, 200, size * 2 + 30, -0.4, L.big, [0, -20, 0.8]), b = q.word(0, 0, s.pick(said), size, INK, { at: 1, head: true }), w = b.w + 110; q.drop(b); q.w = w; q.y = s.edge.b + 24 + q.h / 2; q.pic('slip', 0, 0, w, q.h); q.mid(30, 0, w - 60, q.h - 6, s.pick(said), size, INK, { head: true }); q.come(); s.hear('ui-slip', 0.6);
    await this.wait(STAYS); if (this.slip === q) { q.go(); this.slip = null; }
  }

  private draw(dt: number): void {
    const { scene, world } = this.q; if (!this.look) return; scene.update(dt, this.look, 9, null, { ...world.deeds.worn, right: '', left: '' }, dt); if (this.side?.scale) { const { eye } = this.look, r = this.in.far.root, k = 1 - CLOSE; r.x = eye.x * k; r.y = eye.y * k; r.z = eye.z * k; }
    if (this.wanted.length) scene.near.there(this.wanted); this.washing(); this.extra?.move?.(Math.max(0, this.t - LATE)); this.her?.move?.(this.t);
    // Neither the lamplighter nor anybody else who has his place here; whoever is in the picture sits there by himself.
    const { people, items, lamps, pools, heap, guide } = this.in; const k = this.side?.keeper, burns = !!k && !k.out; for (const l of lamps) { const mine = l.id === LAMP; l.it.visible = burns && mine; if (mine && l.post) l.post.visible = !k?.out; } for (const l of pools) l.it.visible = burns && l.x === POST.x && l.z === POST.z; for (const p of [...people, ...items]) p.it.visible = false; heap.visible = guide.root.visible = guide.shade.visible = guide.cord.visible = false;
    const cools = this.side?.cools; for (const s of this.steam) { if (cools !== undefined) s.force = Math.max(0, Math.min(1, 1 - (this.t - cools) / 3)); s.update(dt); }
  }
  update(dt: number): void {
    if (this.over) return; const d = this.paperTo - this.paper.alpha; this.paper.alpha += Math.sign(d) * Math.min(Math.abs(d), dt * 2 / RUN);
    this.sound.update(dt); if (!this.hold) this.ink.update(dt); this.t += dt; if (!this.hold) this.draw(dt);
    const due = this.waits.filter((q) => (q.left -= dt) <= 0); this.waits = this.waits.filter((q) => q.left > 0); for (const q of due) q.then();
  }
}
