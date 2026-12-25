// Bramblepost, what stands on the land: trees, rocks, houses, walls, and the places where something happens. The rules
// bump into the solids listed here, scene.ts draws the pieces, make-world.mjs darkens the ground below them.

import type { Line } from './words';
import { FIELDS, hash, inField, PADS, roadAt, useShape, type Ground, type LandShape } from './land';
import { COAST } from './shapes3';
import { HIGH_PASS } from './shapes4';
import { HEART } from './shapes5';
import type { Blow, Wish } from './hero';
import type { Foe } from './foes';
import type { News, World } from './world';

/** Something one cannot walk through. `y1` is its flat top; with `ridge` it is a roof that falls from there to y1 at its long sides. */
export interface Solid { round: boolean; x: number; z: number; /** radius, or half sizes */ a: number; b: number; ry: number; y0: number; y1: number; ridge?: number; /** Cannot be climbed. */ slick?: boolean; /** Leaves round a trunk: radius, from, to. Only the eye minds them. */ leaf?: [number, number, number]; /** Taken away by the game, as a door that opens. */ id?: string; gone?: boolean }
/** One piece of scenery: a model at a place. */
export interface Piece { model: string; x: number; y: number; z: number; ry: number; size: number }

/** A 'ridge' is a roof whose ridge runs from front to back instead of from side to side. */
type Shape = [kind: 'box' | 'round' | 'roof' | 'ridge', u: number, v: number, a: number, b: number, y0: number, y1: number, ridge?: number];
/** The solids of every model, in its own space: box and roof have half sizes, round has a radius. */
export const SHAPES: Record<string, Shape[]> = {
  'house-a': [['box', 0, 0, 3.5, 2.7, -1, 2.9], ['roof', 0, 0, 3.9, 3.2, 2.7, 2.75, 5.7]],
  'house-b': [['box', 0, 0, 2.8, 2.5, -1, 4.3], ['roof', 0, 0, 3.2, 3, 4.1, 4.15, 6.9]],
  'house-c': [['box', 0, 0, 4.4, 2.6, -1, 2.6], ['roof', 0, 0, 4.8, 3.1, 2.4, 2.45, 5.2]],
  station: [['box', 0, 0, 4, 2.8, -1, 3], ['roof', 0, 0, 4.5, 3.4, 2.8, 2.85, 6], ['round', 4.6, 3.6, 0.13, 0, -1, 3], ['round', -4.6, 3.6, 0.13, 0, -1, 3]],
  // Two feet of every hoop, as they stand in blender/things.py; placed files are mirrored in x.
  briar: [[0, 0, 7.5, 17, 0.2], [3, 2, 5.5, 12, 1.3], [-4, -1, 6, 14, 2.3], [6, -2, 4, 8, 0.7], [-7, 2, 3.5, 7, 2.8]].flatMap(([x, z, r, h, a], i) => [1, -1].map((q): Shape => ['round', -(x + q * r * Math.cos(a)), z + q * (r * Math.sin(a) + 1.2 * Math.sin(i)), 0.4 + 0.04 * h, 0, -3, 4])),
  mill: [['round', 0, 0, 3.1, 0, -1, 8.2]],
  tower: [['box', 0, 0, 4, 4, -2, 7], ['box', 0, 0, 3, 3, 7, 14], ['box', 0, 0, 2.05, 2.05, 14, 20.4]],
  light: [['round', 0, 0, 2.7, 0, -1, 5], ['round', 0, 0, 1.7, 0, 5, 12]],
  'wall-long': [['box', 0, 0, 3, 0.5, -1, 3.4]], 'wall-low': [['box', 0, 0, 2.5, 0.5, -1, 1.5]], 'wall-end': [['box', 0, 0, 1.6, 0.5, -1, 4.6]],
  pillar: [['round', 0, 0, 0.62, 0, -1, 4.4]], stub: [['round', 0, 0, 0.62, 0, -1, 1.6]], plinth: [['box', 0, 0, 1.5, 1.5, -1, 1.1]],
  hall: [['box', -4.5, 0, 0.6, 5, -1, 5], ['box', 4.5, 0, 0.6, 5, -1, 5], ['box', 0, 5, 5.1, 0.6, -1, 5], ['box', -3.05, -5, 2.05, 0.6, -1, 5], ['box', 3.05, -5, 2.05, 0.6, -1, 5]],
  'hall-roof': [['box', 0, 0, 5.1, 5.6, 5, 5.6]],
  menhir: [['round', 0, 0, 0.75, 0, -1, 3.1]],
  well: [['round', 0, 0, 1.05, 0, -1, 0.95]], cart: [['box', 0, 0, 0.9, 1.6, -0.5, 1.15]], stall: [['box', 0, 0, 1.5, 0.8, -0.5, 1.05]],
  fence: [['box', 0, 0, 1.5, 0.12, -0.5, 1]], hut: [['round', 0, 0, 2.3, 0, -1, 2.6]], crate: [['box', 0, 0, 0.5, 0.5, -0.5, 1]], hay: [['round', 0, 0, 0.8, 0, -0.5, 1.3]],
  letterbox: [['round', 0, 0, 0.34, 0, -0.5, 1.5]], sign: [['round', 0, 0, 0.15, 0, -0.5, 2]], bridge: [['box', 0, 0, 1.5, 7.5, 1.2, 1.75]], pier: [['box', 0, 0, 1.2, 5, -2, 0.9]],
  oak: [['round', 0, 0, 0.42, 0, -1, 4.5]], pine: [['round', 0, 0, 0.36, 0, -1, 7]], birch: [['round', 0, 0, 0.26, 0, -1, 5]], old: [['round', 0, 0, 1.3, 0, -1, 9]],
  'rock-a': [['round', 0, 0, 1.25, 0, -1, 1.25]], 'rock-b': [['round', 0, 0, 0.85, 0, -1, 0.8]], 'rock-c': [['round', 0, 0, 2.1, 0, -1, 3]],
  snag: [['round', 0, 0, 1.5, 0, -1, 1.7]],
  // Slatemoor: worked out beside the models, blender/region2.md.
  'm2-house-a': [['box', 0, 0, 3.65, 2.65, -1, 2.5], ['roof', 0, 0, 3.9, 3.05, 2.4, 2.45, 5], ['box', -3.95, -0.5, 0.28, 1, -0.5, 0.9]],
  'm2-house-b': [['box', 0, 0, 5.05, 2.75, -1, 2.5], ['roof', 0, 0, 5.3, 3.15, 2.4, 2.45, 5.2], ['box', -5.35, -0.5, 0.28, 1, -0.5, 0.9]],
  // Three steps with ledges of 1.3 and 1.2 m; the top is 4.6 x 4.6 m, only the lamp post stands in its corner.
  'm2-winder': [['box', 0, 0, 4.2, 3.9, -1, 5.32], ['box', 0, 0, 2.95, 2.95, 5.3, 11.4], ['box', 0, 0, 3.2, 3.2, 11.4, 11.61], ['box', 0, 0, 2.05, 2.05, 11.6, 17.3], ['box', 0, 0, 2.3, 2.3, 17.3, 17.51], ['round', 1.75, -1.75, 0.15, 0, 17.5, 20.5],
    ['round', 5.4, 4.8, 0.3, 0, -1, 1.5], ['round', -5.4, 4.8, 0.3, 0, -1, 1.5], ['round', 5.4, -4.8, 0.3, 0, -1, 1.5], ['round', -5.4, -4.8, 0.3, 0, -1, 1.5]],
  'm2-mouth': [['box', 3, -1.6, 1.4, 2.1, -1, 4], ['box', -3, -1.8, 1.4, 2.1, -1, 4.6], ['box', 0, -2, 2.6, 1.9, 3.5, 5.4], ['box', -0.6, -2.6, 1.5, 1.3, 5.4, 6.3], ['box', 0, -0.9, 1.6, 0.15, -1, 3.6], ['box', 4.6, 0, 1, 1.4, -1, 1.7], ['box', -4.7, -0.2, 1, 1.4, -1, 1.9]],
  'm2-tub': [['box', 0, 0, 0.68, 1, -0.2, 1.27]], 'm2-tub-full': [['box', 0, 0, 0.68, 1, -0.2, 1.5]],
  'm2-crane': [['box', 0, 0, 1, 1, -1, 0.35], ['round', 0, 0, 0.18, 0, 0, 4.9]], 'm2-saw': [['box', 0, 0, 1.4, 0.55, -0.3, 1.2]],
  // One box for each metre of the bridge, 0.33 m is the highest step between two; then the two parapets.
  'm2-arch': Array.from({ length: 12 }, (_, i) => i - 5.5).flatMap((z): Shape[] => { const y = 1.98 - (z / 6) ** 2, low = Math.abs(z) < 3.6 ? y - 0.6 : -1.3; return [['box', 0, z, 1.25, 0.5, low, y], ['box', 1.42, z, 0.18, 0.5, low, y + 0.55], ['box', -1.42, z, 0.18, 0.5, low, y + 0.55]]; }),
  'm2-gatepost': [['box', 1.5, 0, 0.35, 0.65, -1, 4.4], ['box', -1.5, 0, 0.35, 0.65, -1, 4.4], ['box', 0, 0, 2.3, 0.75, 4.35, 4.95]],
  'm2-slab-a': [['box', -0.06, -0.93, 0.82, 0.33, -0.5, 3.95], ['box', 0.40, -0.31, 1.05, 0.33, -0.5, 2.99], ['box', -0.27, 0.31, 1.05, 0.33, -0.5, 4.20], ['box', -0.17, 0.93, 0.82, 0.33, -0.5, 3.25]],
  'm2-slab-b': [['box', 0.08, -0.62, 0.61, 0.33, -0.5, 2.12], ['box', -0.27, 0.00, 0.77, 0.33, -0.5, 2.20], ['box', 0.15, 0.62, 0.61, 0.33, -0.5, 1.75]],
  'm2-slab-c': [['box', 0.39, -1.55, 1.03, 0.33, -0.5, 5.99], ['box', -0.73, -0.93, 1.45, 0.33, -0.5, 5.03], ['box', 0.21, -0.31, 1.86, 0.33, -0.5, 6.60], ['box', 0.55, 0.31, 1.86, 0.33, -0.5, 6.60], ['box', -0.67, 0.93, 1.45, 0.33, -0.5, 6.16], ['box', 0.01, 1.55, 1.03, 0.33, -0.5, 6.11]],
  'm2-heap': [['round', 0, 0, 3.7, 0, -0.6, 0.6], ['round', 0, 0, 2.6, 0, 0.6, 1.4], ['round', 0, 0, 1.4, 0, 1.4, 2.3]], 'm2-peat': [['round', 0, 0, 0.78, 0, -0.3, 1.1]],
  'm2-lamp': [['box', 0, 0, 0.4, 0.4, -0.5, 0.3], ['round', 0, 0, 0.1, 0, 0.3, 2.6]], 'm2-gorse': [['round', 0, 0, 0.8, 0, -0.3, 0.9]], 'm2-bent': [['round', 0, 0, 0.22, 0, -0.4, 1.6]],
  'm2-wall-long': [['box', 0, 0, 3.05, 0.55, -1, 3.2]], 'm2-wall-low': [['box', 0, 0, 2.55, 0.55, -1, 1.3]], 'm2-wall-end': [['box', 0, 0, 1.65, 0.55, -1, 4.4]], 'm2-pier': [['box', 0, 0, 0.55, 0.55, -1, 4.4]],
  'm2-trough': [['box', 0, 0, 0.87, 3, -0.2, 0.3], ['box', 1.05, 0, 0.18, 3, -0.2, 0.95], ['box', -1.05, 0, 0.18, 3, -0.2, 0.95]],
  'm2-sluice': [['box', 1.1, 0, 0.18, 0.25, -0.2, 3.2], ['box', -1.1, 0, 0.18, 0.25, -0.2, 3.2], ['box', 0, 0, 1.5, 0.28, 2.82, 3.18], ['box', -1.55, 0.35, 0.25, 0.15, 0, 2.2]], 'm2-board': [['box', 0, 0, 0.9, 0.1, 0.15, 1.65]],
  'm2-pump': [['box', 0, 0, 1.7, 2.7, -0.5, 0.9], ['round', 0, 1.5, 1.1, 0, 0.9, 2.8], ['round', 0, -1.9, 0.55, 0, 0.9, 2.2], ['box', 0, -0.1, 0.7, 0.2, 0.9, 4.4]],
  ...COAST, ...HIGH_PASS, ...HEART,
};

/** The crowns of the trees: radius, from, to. */
const LEAVES: Record<string, [number, number, number]> = { oak: [2.1, 2.6, 6], pine: [1.9, 1.3, 7], birch: [1.4, 2.8, 6], 'm2-bent': [1.4, 2.8, 5], 'm3-pine': [2.3, 4.4, 5.8], 'm4-fir': [1.4, 1, 6], 'm5-tree': [1.4, 2.6, 5.4] };
export const T = Math.PI / 180;
export function solidsOf(model: string, x: number, y: number, z: number, ry: number, size = 1, id?: string): Solid[] {
  const c = Math.cos(ry * T), s = Math.sin(ry * T);
  return (SHAPES[model] ?? []).map(([kind, u, v, a, b, y0, y1, ridge]) => ({
    round: kind === 'round', x: x + (u * c + v * s) * size, z: z + (v * c - u * s) * size, a: (kind === 'ridge' ? b : a) * size, b: (kind === 'ridge' ? a : b || a) * size, ry: kind === 'ridge' ? ry + 90 : ry, y0: y + y0 * size, y1: y + y1 * size,
    ...(ridge !== undefined ? { ridge: y + ridge * size } : {}), ...(model.startsWith('m5-root') || model === 'm5-oldest' || model === 'snag' || model === 'briar' ? { slick: true } : {}), ...(LEAVES[model] ? { leaf: [LEAVES[model][0] * size, y + LEAVES[model][1] * size, y + LEAVES[model][2] * size] as [number, number, number] } : {}), ...(id ? { id } : {}),
  }));
}

/** Kinds every land knows: letterbox, chest, stray, vent, bell, heart, gate, door, person, horn, dummy, read. Any other kind belongs to the rules of a land. */
export type SpotKind = string;
/** A place where something happens. It stands on the ground, or at the height `y`. */
export interface Spot { id: string; kind: SpotKind; x: number; z: number; y?: number; ry?: number; what?: string; /** Of people and letterboxes: their model, if it is not the usual one. Of things to read: what stands there, if BUILT does not have it already. The id is the key in talk.ts, `what` the heading in words.ts. */ model?: string }
export type FoeKind = 'thornling' | 'stump' | 'crab' | 'lantern' | 'pincer' | 'gull' | 'boar' | 'owl';
export interface Nest { id: string; x: number; z: number; foes: [FoeKind, number, number][]; /** They are there only after this was done. */ after?: string }
/** What a land does that others do not; moor.ts is the example. `w.own` holds whatever its rules have to remember until one leaves. */
export interface Rules {
  /** Whom the letters of this land are for: they lie in its chest with `what: 'post'`. */
  letters: string[];
  /** What people ask for: the heart to break. Their words are then <id>-early, -letter, -ask, -thanks and -after. */
  favours: Record<string, string>;
  /** What has to be done before the horn opens a gate. */
  needs: Record<string, string>;
  /** Music round a pad: the first that fits. */
  songs: [pad: string, radius: number, song: string][];
  /** The line that leads on, a key of words.ts, and the spot it leads to; null when only letters or nothing is left. */
  goal(w: World): { key: string; spot: string | null } | null;
  /** The words somebody has now, a key of the land's talk; null for the usual ones. */
  says?(w: World, id: string): string | null;
  /** Somebody has spoken; `key` is what they said. */
  told?(w: World, id: string, key: string): void;
  /** Whether this person sharpens the blade now. */
  smith?(w: World, id: string): boolean;
  /** At the end of the making of the world, just before the courier is put down: solids of spots of its own, height of the sea, `w.own`. */
  begin?(w: World): void;
  /** After every step; `dt` is short while time stands still. */
  step?(w: World, dt: number): void;
  /** Instead of the courier's own step: true if that is done with (in a boat, in a cabin). */
  move?(w: World, dt: number, wish: Wish): boolean;
  /** The courier was put down somewhere else: by post or after a fall. */
  moved?(w: World): void;
  /** The courier was hurt. */
  struck?(w: World): void;
  /** Whether this foe keeps still now and sees nobody. */
  quiet?(w: World, f: Foe): boolean;
  /** Whether a spot is out of sight and out of reach now. */
  hides?(w: World, s: Spot): boolean;
  /** Things for the hand that are not in SPOTS, such as a boat. Their `y` must be given. */
  also?(w: World): Spot[];
  /** Whether the hand may use a spot of a kind of its own now; a number says from how far, 2.3 m is usual. Asked in every state of the courier. */
  reach?(w: World, s: Spot): boolean | number;
  /** What the hand would do there, a key of words.ts; null if the kind itself is the key. */
  hand?(w: World, s: Spot): string | null;
  use?(w: World, s: Spot): boolean;
  /** The horn sounds; `before` tells whether a place lies before the courier, not farther than `far`, not more than `wide` degrees aside. */
  horn?(w: World, before: (x: number, z: number, far: number, wide: number) => boolean): void;
  /** The blade is where it can meet something; `id` counts the blows, so that each thing is met once by each, `power` is what it would take from a foe. */
  cut?(w: World, blow: Blow, id: number, power: number): void;
  /** Places the blade turns to as it does to foes. */
  aims?(w: World): { x: number; z: number }[];
  /** What the eye keeps in view in a fight that has no foes of the usual kind; null: there is none. The music follows it too. */
  focus?(w: World): { x: number; z: number } | null;
  /** Bars over things that are struck, `k` from 0 to 1. */
  bars?(w: World): { x: number; y: number; z: number; k: number }[];
  /** How thick the fog lies at a place, 0 to 1. */
  fog?(w: World, x: number, z: number): number;
  /** A bar beside the courier, 0 to 1; 0 hides it. */
  bar?(w: World): number;
}
/** What happens in a land and what is said there, as the platform hands it out (content/lands.ts). */
export interface Story {
  /** Every key is one meeting or one thing to read, every line one page of it. says() in world.ts chooses the key. */
  talk: Record<string, Line[]>;
  /** Goals, names of letterboxes, the end of the land; they join words.ts. */
  words: Record<string, Line>;
  spots: Spot[]; nests: Nest[];
  /** The last land: the scene after the fight (who speaks, '' is the teller), and what those write who got a letter. */
  home?: [who: 'odila' | 'jorun' | '', en: string, ja: string, zh: string][];
  answers?: Record<string, Line>;
}
/** The shape of one land and what its places do. */
export interface Land extends LandShape {
  id: number; built: Piece[]; rules: Rules;
  /** Colour of the water, with its thickness; what red, green and blue of the daylight are multiplied by; where letters nobody caught turn in the sky. */
  sea?: string; cast?: [r: number, g: number, b: number]; flock?: [x: number, z: number];
  /** Trees, rocks and bushes: the same every time. */
  nature(g: Ground, put: Put, free: (x: number, z: number, room: number) => boolean): void;
  /** Pieces whose height is their own and not that of the ground below. */
  own?: RegExp;
  /** Where one arrives for the first time. */
  start: { x: number; y: number; z: number; yaw: number };
  /** Ways into other lands: whoever stands there goes on to `to`, to the place `at`. */
  exits: { x: number; z: number; r: number; to: number; at: { x: number; y: number; z: number; yaw: number } }[];
  /** The high brambles of a heart: place and turn. */
  briars: Record<string, [x: number, z: number, ry: number]>;
}
/** Everything that belongs to one land. */
export type Region = Land & Story;
export type Put = (model: string, x: number, z: number, ry: number, size: number, dy?: number) => void;
let now: Region;
export let SPOTS: Spot[] = [], NESTS: Nest[] = [];
export function useRegion(r: Region): void { now = r; useShape(r); SPOTS = r.spots; NESTS = r.nests; }
export const region = (): Region => now;
/** What grows and lies about. */
export function nature(g: Ground): Piece[] {
  const out: Piece[] = [], put: Put = (model, x, z, ry, size, dy = 0) => { out.push({ model, x, y: g.at(x, z) + dy, z, ry, size }); };
  now.nature(g, put, (x, z, room) => {
    if (roadAt(x, z) < room) return false;
    for (const k of Object.keys(PADS)) { const p = PADS[k]; if (Math.hypot(x - p.x, z - p.z) < p.r + 1.5 + room * 0.5) return false; }
    for (const f of FIELDS) if (inField(f, x, z, room)) return false;
    for (const s of SPOTS) if (Math.hypot(x - s.x, z - s.z) < room + 2) return false;
    return true;
  });
  return out;
}
/** What people built, set on the ground where no height is given. */
export function built(g: Ground): Piece[] { return now.built.map((p) => (p.y ? p : { ...p, y: now.own?.test(p.model) ? 0 : g.at(p.x, p.z) })); }
/** The middle of a place, with everything around it told from there. */
export const from = (pads: LandShape['pads'], pad: string, list: [model: string, dx: number, dz: number, ry: number, size?: number][]): Piece[] => list.map(([model, dx, dz, ry, size]) => ({ model, x: pads[pad].x + dx, y: pads[pad].y, z: pads[pad].z + dz, ry, size: size ?? 1 }));

/** Finds solids near a point quickly. */
export class Solids {
  private cells = new Map<number, Solid[]>();
  readonly all: Solid[] = [];
  static readonly SIZE = 10;
  private static none: Solid[] = [];
  private key(i: number, j: number): number { return (i + 500) * 1000 + j + 500; }
  /** The cells a solid touches: from and to, in x and z. */
  private range(s: Solid): [number, number, number, number] { const S = Solids.SIZE, r = Math.max(s.leaf?.[0] ?? 0, s.round ? s.a : Math.hypot(s.a, s.b)) + 1; return [Math.floor((s.x - r) / S), Math.floor((s.x + r) / S), Math.floor((s.z - r) / S), Math.floor((s.z + r) / S)]; }
  private put(s: Solid): void { const [a, b, c, d] = this.range(s); for (let i = a; i <= b; i++) for (let j = c; j <= d; j++) { const k = this.key(i, j), q = this.cells.get(k); if (q) q.push(s); else this.cells.set(k, [s]); } }
  add(list: Solid[]): void { for (const s of list) { this.all.push(s); this.put(s); } }
  /** Moves solids that were added before: cabins, boats. */
  shift(list: Solid[], dx: number, dy: number, dz: number): void {
    for (const s of list) {
      const old = this.range(s); s.x += dx; s.z += dz; s.y0 += dy; s.y1 += dy; if (s.ridge !== undefined) s.ridge += dy;
      const now = this.range(s); if (old.every((v, i) => v === now[i])) continue;
      for (let i = old[0]; i <= old[1]; i++) for (let j = old[2]; j <= old[3]; j++) { const c = this.cells.get(this.key(i, j))!; c.splice(c.indexOf(s), 1); }
      this.put(s);
    }
  }
  near(x: number, z: number): readonly Solid[] { return this.cells.get(this.key(Math.floor(x / Solids.SIZE), Math.floor(z / Solids.SIZE))) ?? Solids.none; }
  open(id: string, gone = true): void { for (const s of this.all) if (s.id === id) s.gone = gone; }
}
/** Where a point lies in the space of a solid. */
export function inside(s: Solid, x: number, z: number): [u: number, v: number] { const dx = x - s.x, dz = z - s.z; if (s.round || !s.ry) return [dx, dz]; const a = s.ry * T, c = Math.cos(a), q = Math.sin(a); return [dx * c - dz * q, dx * q + dz * c]; }
/** Height of its top above a point that lies over it. */
export function topOf(s: Solid, v: number): number { return s.ridge === undefined ? s.y1 : s.ridge + (s.y1 - s.ridge) * Math.min(1, Math.abs(v) / s.b); }
