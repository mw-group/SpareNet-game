// What the parts of the game agree on: bodies, wishes, blows, news, the land, the save. Only shapes, no code.
// docs/CONTRACT.md says in words who fills in what. Owner: thread 10; tell the others before changing a line.
//
// Metres, seconds, degrees. x east, y up, z north; yaw 0 looks north (+z), 90 looks east (+x). One set of coordinates for the whole world.
// The rules run in fixed steps of STEP seconds and know nothing of pictures, so every check can play them alone.

export interface Spot { x: number; y: number; z: number }

// ───────── The land (written by 06 in content/areas, see map/ground.ts) ─────────

/** A convex, flat slab: its corners in order, each [x, z, y]. Slanted is allowed, bent is not (use two). `thick` is measured downwards. */
export interface Floor { p: [number, number, number][]; look: string; thick?: number }
/** An upright slab from a to b, t thick, between the heights y0 and y1. With `door` it is gone once that door is open. */
export interface Wall { a: [number, number]; b: [number, number]; y0: number; y1: number; t: number; look: string; door?: string }
interface Placed { id: string; at: [number, number, number]; yaw?: number }
export type Rest = Placed;
export interface FoePlace extends Placed {
  kind: string; patrol?: [number, number, number][];
  /** The room of a boss, which it never leaves. Whatever has a room stays dead. */
  room?: string;
  /** Stays dead once killed, without being a boss. */
  once?: boolean;
  /** How it waits for the hero: 'sleep', 'hang', 'kneel'... a clip of its own, see the foe's sheet. */
  pose?: string;
}
export interface ItemPlace extends Placed { item: string; count?: number; /** Lies in something that is opened. */ chest?: boolean }
export interface PersonPlace extends Placed { who: string; /** Stands here only while this stage of its story is reached. */ stage?: string }
/** `side`: the point of the side it can be opened from; without it from both. `key`: an item one must carry. */
export interface Door { id: string; at: [number, number, number]; yaw: number; wide: number; side?: [number, number, number]; key?: string }
/** A ladder or a lift between two places. `first`: the end at which it must be set going once ('low' or 'high'); without it, it works at once. */
export interface Link { id: string; kind: 'ladder' | 'lift'; low: [number, number, number]; high: [number, number, number]; yaw: number; first?: 'low' | 'high' }
/** Where a boss waits: the ground it keeps to, and the mist that closes behind the hero. */
export interface Room { id: string; boss: string; p: [number, number][]; y0: number; y1: number; mist: { a: [number, number]; b: [number, number]; y0: number; y1: number }[] }
export interface Area {
  id: string;
  /** Areas that must be there while the hero is in this one: whatever is seen or stepped into from here. */
  next: string[];
  floors: Floor[]; walls: Wall[];
  rests: Rest[]; foes: FoePlace[]; items: ItemPlace[]; people: PersonPlace[];
  doors: Door[]; links: Link[]; rooms: Room[];
  /** Only for the eye, never in the way: model, place, turn, size. */
  props: { model: string; at: [number, number, number]; yaw?: number; scale?: number }[];
  lamps: { at: [number, number, number]; color?: string; radius: number }[];
  sights: { from: [number, number, number]; to: [number, number, number]; what: string }[];
}

/** What 06 makes of the areas that are loaded. No pictures, no state of its own beyond open doors and closed mists. */
export interface Ground {
  /** Height of the highest floor one can stand on with the feet at y (up to 0.5 m higher), or null over nothing. */
  floorAt(x: number, z: number, y: number): number | null;
  /** Whether a body of radius r and the given height (1.8) would stand in a wall, a ledge or a ceiling. */
  blocked(x: number, z: number, y: number, r: number, tall?: number): boolean;
  /** Where a step ends that slides along what is in the way. Never steps over an edge deeper than `drop` (default: any). */
  move(x: number, z: number, y: number, dx: number, dz: number, r: number, drop?: number): { x: number; z: number };
  /** How far one sees from a to b: 1 all the way, 0.4 when something stands at two fifths. `r` keeps that far from what is hit. */
  ray(a: Spot, b: Spot, r?: number): number;
  open(door: string): void;
  mist(room: string, closed: boolean): void;
}

// ───────── Bodies ─────────

/**
 * What a body is doing. The first line belongs to the fight (01), the second to the walk (10): whoever owns the mode moves the clock on
 * and ends it. 'free' is the common ground: standing, walking, running, with or without the guard up.
 */
export type Mode =
  | 'free' | 'blow' | 'roll' | 'parry' | 'hurt' | 'open' | 'down' | 'drink' | 'caught' | 'dead'
  | 'fall' | 'land' | 'climb' | 'door' | 'sit' | 'talk';

export interface Body {
  id: number;
  /** 'hero', or the kind of a foe. */
  kind: string;
  /** Its id in the area, '' for the hero and for what was called up in a fight. */
  key: string;
  x: number; y: number; z: number; yaw: number;
  /** Radius and height. */
  r: number; tall: number;
  mode: Mode;
  /** Seconds in this mode. */
  t: number;
  /** What it wants to do on the ground in this step, metres per second. Set by the fight, carried out by the walk, which knows walls and edges. */
  vx: number; vz: number;
  /** Falling speed, and the height it fell from. */
  vy: number; from: number;
  /** The clip that shows it. For a blow it is the blow's; the picture fits its length to the rules, see CONTRACT.md. */
  clip: string;
  hp: number; hpMax: number;
  stamina: number; staminaMax: number;
  /** Balance left before it staggers. */
  poise: number; poiseMax: number;
  /** The blow it is in: a name in the blows of its weapon or of its kind. */
  blow: string;
  guard: boolean;
  running: boolean;
  /** Whom it keeps in view. */
  target: Body | null;
  /** Anything a part needs to remember about it. Nobody else reads it. */
  fight?: unknown; mind?: unknown;
}

/** What the player, or a stand-in, wants in this step. x and z are already turned by the eye; length at most 1. Presses are true for one step. */
export interface Wish {
  x: number; z: number; run: boolean;
  light: boolean; heavy: boolean; heavyHold: boolean;
  /** The guard button went down in this step (a parry when the blow comes just then), and is held. */
  guardPress: boolean; guard: boolean;
  roll: boolean; drink: boolean; use: boolean;
  target: Body | null;
}

/** What a foe has decided for this step (02). The fight carries it out by the same rules as the hero's wish. */
export interface Order {
  /** Where to, at which part of its speed (1 walk, more than 1 run), as a direction of length up to 1. */
  x: number; z: number; pace: number;
  /** Where to look. */
  yaw: number;
  /** A blow of its kind to begin now, '' for none. */
  blow: string;
  guard?: boolean; roll?: boolean;
  /** Clip while it waits, instead of standing. */
  pose?: string;
}

// ───────── What happens ─────────

/** Told once, in the step it happens: pictures, sounds, bars, hints and checks listen to it. */
export type News =
  | { t: 'step' | 'roll' | 'tired' | 'drank' | 'empty' | 'guard-broken'; who: Body }
  | { t: 'windup' | 'swing'; who: Body; blow: string }
  | { t: 'hit'; who: Body; by: Body | null; damage: number; heavy: boolean; at: Spot }
  | { t: 'guarded' | 'parried' | 'dodged' | 'staggered' | 'backstab' | 'riposte' | 'caught'; who: Body; by: Body; at: Spot }
  | { t: 'died'; who: Body; by: Body | null }
  | { t: 'notice' | 'lost'; who: Body }
  | { t: 'thrown'; who: Body; what: string }
  | { t: 'fell' | 'landed'; who: Body; deep: number }
  | { t: 'souls'; count: number }
  | { t: 'dropped' | 'picked-up' | 'souls-lost'; count: number }
  | { t: 'rested' | 'lit'; rest: string }
  | { t: 'opened' | 'locked' | 'other-side'; id: string }
  | { t: 'found'; item: string; count: number }
  | { t: 'talk'; who: string }
  | { t: 'room' | 'won'; room: string; boss: Body }
  | { t: 'area'; id: string }
  | { t: 'woke' };

/** What every part may see and do. world.ts makes it; the parts get it handed in and keep nothing of it. */
export interface Field {
  now: number;
  hero: Body;
  /** Only the foes that are near: the others stand still and cost nothing. */
  foes: Body[];
  ground: Ground;
  /** The same numbers in every run of a check. 0 to 1. */
  rnd(): number;
  tell(n: News): void;
  /** Bring a foe or a thrown thing into the fight. */
  call(kind: string, at: Spot, yaw: number): Body;
  /** The place of a foe in the area, with its round and its room; null for what was called up. */
  place(foe: Body): FoePlace | null;
}

// ───────── The save ─────────

/** Everything that outlives a death or a closed window. Plain data under the key 'deeds'. */
export interface Deeds {
  version: 1;
  /** The rest point where the hero wakes. */
  rest: string;
  /** Rest points that were lit. */
  lit: string[];
  /** Where the hero stands when the game is closed in the middle of the way; null wakes it at the rest point. */
  at: [x: number, y: number, z: number, yaw: number] | null;
  hp: number; drinks: number;
  souls: number;
  /** What lies where the hero died last. */
  drop: { souls: number; at: [number, number, number] } | null;
  /** Level by attribute, numbers and names by 05. */
  stats: Record<string, number>;
  /** Item ids with their count, and the strength of what was improved. */
  bag: Record<string, number>; up: Record<string, number>;
  /** Slot to item id: right, left, head, body, arms, legs, ring1, ring2. */
  worn: Record<string, string>;
  /** Doors opened, links set going, things taken, foes and bosses that stay dead: their ids in the areas. */
  done: string[];
  /** The stage each person's story stands at. */
  people: Record<string, string>;
  deaths: number; time: number;
}

export const STEP = 1 / 60;
export const DEG = 180 / Math.PI;
