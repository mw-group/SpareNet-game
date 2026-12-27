// What the parts of the game agree on: bodies, wishes, blows, news, the land, the save. Only shapes, no code.
// docs/CONTRACT.md says in words who fills in what. Owner: thread 10; tell the others before changing a line.
//
// Metres, seconds, degrees. x east, y up, z north; 0 looks north (+z), 90 looks east (+x). One set of coordinates for the whole world.
// The rules run in fixed steps of STEP seconds and know nothing of pictures, so every check can play them alone.

import type { Lump, Move, Pool } from './fight/types';

export interface Spot { x: number; y: number; z: number }

// ───────── The land (written by 06 in content/areas, see map/ground.ts) ─────────

/** A rope that is a chain. With the mark `ground` any blade parts it at one blow; else it takes `blows` of the strongest kind. Or nobody cuts it: who stands at `at`, no
 *  farther off than `r`, with a load of at least `needs`, for `secs` seconds, presses the edge down, and it slips off where it is caught. That leaves the mark `slips`; one of the two happens, never both. */
export interface Iron { ground: string; blows: number; slips: string; at: [number, number, number]; r: number; needs: number; secs: number }
/** A convex, flat slab: its corners in order, each [x, z, y]. Slanted is allowed, bent is not (use two). `thick` is measured downwards. */
/** Only while this holds, see borders.ts: steps of the great scale (0 to 3), any of them, and marks in the deeds, all of them, or with a `!` before it not. */
interface Timed { when?: (number | string)[] }
export interface Floor extends Timed { p: [number, number, number][]; look: string; thick?: number;
  /** Only for the feet: what one sees there is a mesh of its own (Area.lays). */
  felt?: true;
  /** A bridge or board: gives way under a hero more laden than this (0 to 3). */
  bears?: number;
  /** In the room of a boss that breaks through: the first or the second floor that goes (Order.sinks). */
  layer?: 1 | 2;
  /** Is there only once this door is open: a wall that fell over and lies as a slope. */
  door?: string }
/** An upright slab from a to b, t thick, between the heights y0 and y1. With `door` it is gone once that door is open; 'left-<who>' opens when that person has gone for good. */
export interface Wall extends Timed { a: [number, number]; b: [number, number]; y0: number; y1: number; t: number; look: string; door?: string }
interface Placed extends Timed { id: string; at: [number, number, number]; yaw?: number }
/** `guide`: where the lamplighter stands beside it, x, y, z, and where she looks (docs/GUIDE.md). */
export interface Rest extends Placed { guide?: [x: number, y: number, z: number, yaw: number] }
export interface FoePlace extends Placed {
  kind: string; patrol?: [number, number, number][];
  /** The room of a boss, which it never leaves. Whatever has a room stays dead. */
  room?: string;
  /** Where its grab sets down whom it caught; without it at its feet. */
  carry?: [number, number, number];
  /** Stays dead once killed, without being a boss. */
  once?: boolean;
  /** How it waits for the hero: 'sleep', 'hang', 'kneel'... a clip of its own, see the foe's sheet. */
  pose?: string;
  /** Whom its call reaches (their keys); without it everybody near by on the storey above. `watch`: where one that was called looks, the head of the stairs. */
  calls?: string[]; watch?: number;
  /** Things that lie in its room, x and z: it takes care not to step on them. */
  things?: [number, number][];
}
export interface ItemPlace extends Placed { item: string; count?: number; /** Lies in something that is opened. */ chest?: boolean }
export interface PersonPlace extends Placed { who: string; /** Stands here only while this stage of its story is reached. */ stage?: string }
/** `side`: the point of the side it can be opened from; without it from both. `key`: an item one must carry. */
export interface Door extends Timed { id: string; at: [number, number, number]; yaw: number; wide: number; side?: [number, number, number]; key?: string; /** The area behind it: it opens only once that is there. */ to?: string }
/** A ladder or a lift between two places. `first`: the end at which it must be set going once ('low' or 'high'); without it, it works at once. */
export interface Link extends Timed { id: string; kind: 'ladder' | 'lift'; low: [number, number, number]; high: [number, number, number]; yaw: number; first?: 'low' | 'high';
  /** A lift that goes down only under a hero at least this laden (0 to 3), or with a heap left on it that is. */
  needs?: number;
  /** With `needs`, the other way round: it rests at its lower end and carries up only who is less laden than that (docs/HIGHPAN.md, part three). */
  floats?: true;
  /** With `needs`: nobody lets it go. It sinks by itself under whoever stands on it and is laden enough, and lifts him up again once he is not; empty it goes back up when he has left. */
  self?: true;
  /** The first time it goes down by itself, and who let it go stays where he is. After that it is a lift like others. */
  alone?: true;
  /** Where the plumb of the first use falls in the open beside it, x and z. */
  falls?: [number, number];
  /** The area at its other end: it goes only once that is there. */
  to?: string;
  /** It goes this one way: at the other end it stays, and nobody calls it back. */
  one?: true;
  /** A ladder that is none: `holes` cut into the rock, close together below, farther and farther apart above. */
  look?: 'holes';
  /** It comes out behind this door: while the door is shut, nobody gets on at either end. */
  door?: string }
/** Where a boss waits: the ground it keeps to, and the mist that closes behind the hero. */
export interface Room { id: string; boss: string; /** Warm light that lies on the ground there once the boss is down, from a lamp one does not see from inside: the middle x, y, z, and how wide along x and along z. */ glow?: [number, number, number, number, number][]; /** Item the hero holds once the boss is down. */ gives?: string; p: [number, number][]; y0: number; y1: number; mist: { a: [number, number]; b: [number, number]; y0: number; y1: number }[] }
export interface Area {
  /** Floors that are not there at this step of the scale (borders.ts, asOf); never in the content. */
  bygone?: Floor[];
  id: string;
  /** Areas that must be there while the hero is in this one: whatever is seen or stepped into from here. */
  next: string[];
  /** Neighbours that can be seen from in here, and are there all the time. Without it all are. Of the others only the one is there whose way in is nearest: a graphics card has no room for four. */
  sees?: string[];
  /** At which steps of the scale it can be reached at all; before that it hangs elsewhere, is only seen from afar and is never fetched. */
  when?: number[];
  /** Whose painted parts it is built from (KITS in models.ts), if not its own. */
  kit?: string;
  /** Across every open way into another area: nobody passes while that one is not there yet. */
  /** `one`: a slide that is only gone down. true: from here, false: here one arrives. */
  seams?: ({ to: string; a: [number, number]; b: [number, number]; y0: number; y1: number; one?: boolean; /** Metres from it at which the other area is shown whole, where the way has bends and one sees nothing of it before; else SEAM in scene.ts. */ near?: number; when?: (number | string)[] } & Timed)[];
  /** Iron rings in the ground, for who throws ropes; and the ropes that stand up from some of them, somebody floating at the other end, `high` metres up: a blow cuts them. In a boss's room they are there again with him; anywhere else a cut one stays cut, and its id opens what it held shut, like a door's. */
  rings?: [number, number, number][]; ropes?: { id: string; at: [number, number, number]; high: number; iron?: Iron; /** Where the robe at its end slides to under the ceiling before it can rise. */ out?: [number, number]; /** A ceiling with no way out: cut, the robe stays under it and the rest of the rope hangs down. */ lid?: true }[];
  /** Lines across the middle of a porch: whoever steps over one goes on in the porch `at` of the area `to`, which has just the same shape and may lie anywhere (docs/SCALE.md, part two). `a` and `b` are the same two corners in both. */
  joins?: { id: string; to: string; at: string; a: [number, number]; b: [number, number]; y0: number; when?: (number | string)[] }[];
  /** Where a new journey begins, in the first area. */
  start?: [x: number, y: number, z: number, face: number];
  floors: Floor[]; walls: Wall[];
  rests: Rest[]; foes: FoePlace[]; items: ItemPlace[]; people: PersonPlace[];
  doors: Door[]; links: Link[]; rooms: Room[];
  /** Where a way leads into a neighbour that only the neighbour writes down: the lower end of its lift, say. */
  ways?: ({ to: string; at: [number, number, number] } & Timed)[];
  /** Boards and things that say something when looked at: the id is the one in content/places.ts. */
  signs?: Placed[];
  /** Sills a hand sells over, at the height of the hand (street.ts), and lit windows people are heard behind, by the name of what they say. */
  shops?: Placed[]; windows?: Placed[];
  /** Where things fall from above: the middle of the spot on the ground and how far its shadow reaches. `first`: falls at once when one comes here, where nobody stands. */
  falls?: { id: string; at: [number, number, number]; r: number; first?: boolean }[];
  /** Air of its own at a place: its name in sound/ear.ts, the middle and how far it reaches. */
  airs?: { air: string; at: [number, number, number]; r: number }[];
  /** Only for the eye, never in the way: model, place, turn, size. */
  props: { when?: (number | string)[]; model: string; at: [number, number, number]; yaw?: number; scale?: number | [number, number, number]; /** Fallen over sideways, in degrees. */ lean?: number; /** The colour of a part that is painted pale so that it can take one. */ tint?: string }[];
  /** Grass that stands in tufts, for the eye only: which of the two (a or b), x, y, z, turn, size. */
  tufts?: [kind: string, x: number, y: number, z: number, yaw: number, size: number][];
  /** Painted over the ground, half to be seen through, a finger above it: a part (its picture has the same name without the p-), where it lies, how it is turned, how large it is. */
  lays?: { model: string; at: [number, number, number]; turn: [number, number, number]; size: [number, number, number] }[];
  lamps: { when?: (number | string)[]; at: [number, number, number]; color?: string; radius: number }[];
  sights: { from: [number, number, number]; to: [number, number, number]; what: string; /** Only at these steps of the scale. */ when?: number[] }[];
}

/** What 06 makes of the areas that are loaded. No pictures, no state of its own beyond open doors and closed mists. */
export interface Ground {
  /** Height of the highest floor one can stand on with the feet at y (up to 0.5 m higher), or null over nothing. */
  floorAt(x: number, z: number, y: number): number | null;
  /** Whether a body of radius r and the given height (1.8) would stand in a wall, a ledge or a ceiling. */
  blocked(x: number, z: number, y: number, r: number, tall?: number): boolean;
  /** Where a step ends that slides along what is in the way. Never steps over an edge deeper than `drop` (default: any). */
  move(x: number, z: number, y: number, dx: number, dz: number, r: number, drop?: number): { x: number; z: number };
  /** How far one sees from a to b: 1 all the way, 0.4 when something stands at two fifths. `r` keeps that far from what is hit. `past`: narrow things (map/ground.ts, slim) do not count.
   * `any`: only whether it is less than 1 matters, not where; that takes much less time. */
  ray(a: Spot, b: Spot, r?: number, past?: boolean, any?: boolean): number;
  open(door: string): void;
  /** The slab one stands on with the feet at y. */
  /** This slab is gone until the areas are laid anew. */
  fall?(floor: Floor): void;
  under?(x: number, z: number, y: number): { floor: Floor; y: number } | null;
  mist(room: string, closed: boolean): void;
}

// ───────── Bodies ─────────

/** What the fight does with a body (01). 'idle' stands, walks, runs or guards. */
export type Stance = 'idle' | 'act' | 'hurt' | 'open' | 'down' | 'dead';
/** What the ground does with it (10). Not 'ground': the fight waits, only what is told by the walk happens. 'still': busy with a door, a rest point, a talk. */
export type Way = 'ground' | 'fall' | 'climb' | 'lift' | 'still';

export interface Body {
  id: number;
  /** 'hero', or the kind of a foe. */
  sort: string;
  /** Its id in the area, '' for the hero and for what was called up in a fight. */
  key: string;
  x: number; y: number; z: number; face: number;
  /** Radius and height. */
  r: number; tall: number;
  stance: Stance;
  /** Seconds in this stance. */
  t: number;
  way: Way;
  /** Seconds in this way. */
  wayT: number;
  /** Climbing over the top of a ladder: seconds into it. */
  over?: number;
  /** The move it is in: a name, '' for none. */
  move: string;
  /** What became of this move so far. */
  landed: '' | 'hit' | 'guarded' | 'parried' | 'dodged';
  /** What it wants to do on the ground in this step, metres per second. Written by the fight, carried out by the walk, which knows walls and edges. */
  vx: number; vz: number;
  /** Falling speed (downwards), and the height it fell from. Written by the walk. */
  vy: number; from: number;
  hp: number; hpMax: number;
  /** Cold lead: 2 it stands in it, 1 it has set on the legs of the hero, 0 or nothing none. He is one grade heavier for it; a foe is slower. */
  mired?: 0 | 1 | 2;
  /** Under the ground: no blow finds it and it is in nobody's way. The weight it has taken off the hero and carries. */
  hidden?: boolean; holds?: number;
  /** What he has already taken of the weight it would leave. */
  eased?: number;
  /** Written by the fight, read by the walk: a blow does not send him over an edge just now. */
  clings?: boolean;
  /** He lies flat under his shield. */
  lying?: boolean;
  /** So many times as large as it is written: its blows reach so much further and do so much more. Without it 1. */
  grown?: number;
  /** Balance left before it staggers. */
  poise: number; poiseMax: number;
  /** How laden it is, by the four marks of the beam (docs/NUMBERS.md): 0 light, 1 steady, 2 heavy, 3 pressed down (over the limit). Rolls, falls, lifts and bridges go by it. */
  load: 0 | 1 | 2 | 3;
  /** How fast its own clock runs: 1 as written, more for a boss that gets lighter. */
  pace: number;
  /** Seconds it still stands frozen because a blow has just met: t does not go on, nor does the clip. */
  stop: number;
  /** Metres the feet are shown above y. Only for the eye: y stays the ground, and nothing is judged by it. */
  lift: number;
  running: boolean; guard: boolean;
  /** Whom it keeps in view. */
  target: Body | null;
  /** Anything a part needs to remember about it. Nobody else reads it. */
  fight?: unknown; mind?: unknown;
  /** It rushes on and minds no edge just now. Written by the fight, read by the walk. */
  loose?: boolean;
}

export interface HeroBody extends Body {
  stamina: number; staminaMax: number;
  drinks: number;
  /** How often he has swallowed lead with the flask empty since he last rested or woke: each time costs twice as much as the one before. */
  gulps?: number;
  /** What it is busy with, for the foes to see and answer. */
  busy: 'free' | 'swing' | 'roll' | 'guard' | 'parry' | 'drink' | 'hurt' | 'down';
}

/** What the player, or a stand-in, wants in this step. x and z are already turned by the eye; length at most 1. Presses are true for one step. */
export interface Wish {
  x: number; z: number; run: boolean;
  light: boolean; heavy: boolean; heavyHold: boolean;
  /** The guard button went down in this step (a parry when the blow comes just then), and is held. */
  guardPress: boolean; guard: boolean;
  roll: boolean; drink: boolean; use: boolean;
  /** Throw one of these out of the bag; at the target, else at `aim`, else some way ahead. */
  toss?: string; aim?: Spot | null;
  target: Body | null;
}

/** What a foe has decided for this step (02). The fight carries it out by the same rules as the hero's wish. */
export interface Order {
  vx: number; vz: number;
  /** Where to look, and how fast it turns there, degrees per second. */
  face: number; turn: number;
  /** A move to begin now. During 'act' only after its hit, to go on with the next. */
  begin?: string;
  /** Speed of its clock from now on, and metres of its feet above the ground: written into the body by the fight. */
  pace?: number; lift?: number;
  /** So many pieces fall off it. */
  drop?: number;
  /** Life that comes back in this step. */
  heal?: number;
  /** During a move, until its `lock`: turn to these degrees and not to the hero. For one that cannot see him. */
  aim?: number;
  /** It stands at the heap the hero left and takes it on its back; when it dies the heap lies there again. */
  take?: boolean;
  /** From now on until the next one: what counts instead of the `taken` and the `plate` of its sort (null: none), and whether it is under the ground, where nobody touches it. */
  shell?: { taken?: number; plate?: { back: number; taken: number; front?: number } | null; hidden?: boolean };
  /** From the next blow on, until the next one: every length of its blows and their damage so many times as much. */
  grown?: number;
  /** A block of lead comes down there: a shadow for `secs`, then it strikes whoever has not rolled away and stays in his way. At most three; the oldest goes first. */
  lump?: { x: number; z: number; r: number; secs: number; damage: number; push: number };
  /** The one with this id is gone; -1: all of them. */
  breaks?: number;
  /** It pushes the heap the hero left before it: here it lies after this step. Never over an edge, and never far at once. */
  sweeps?: { x: number; z: number };
  /** A cloud of rust hangs there from now on: it hurts nobody, but nobody sees through it. */
  dust?: { x: number; z: number; r: number; secs: number };
  /** It takes the hero's heap before it into its arms: that weight is gone, and it never comes back after the next rest. */
  settles?: true;
  /** The ink it has poured out is dry. */
  dries?: true;
  /** Struck down it stands up once more, whole. It leaves its weight only the first time. */
  again?: true;
  /** It lets go of the blow it is in the middle of: that one hurts nobody any more. */
  halts?: true;
  /** It has come to an end by itself, as if struck down. */
  ends?: true;
  /** In this step it breaks through the floors of its room that are marked so; everybody comes down one storey, and nobody is hurt by it. */
  sinks?: 1 | 2;
}

// ───────── What happens ─────────

/** Told once, in the step it happens: pictures, sounds, bars, hints and checks listen to it. */
export type News =
  | { t: 'step' | 'roll' | 'tired' | 'drank' | 'empty' | 'guard-broken'; who: Body }
  | { t: 'windup' | 'swing'; who: Body; move: string }
  | { t: 'hit'; who: Body; by: Body | null; damage: number; heavy: boolean; at: Spot }
  | { t: 'guarded' | 'parried' | 'dodged' | 'staggered' | 'backstab' | 'riposte' | 'caught'; who: Body; by: Body; at: Spot }
  /** The blade met a wall; was thrown back by a shield or by lead; the balance is gone and it can be finished; the drink was spilled. */
  | { t: 'clang' | 'bounced' | 'opened-up' | 'spilled'; who: Body; at?: Spot }
  /** The point of the blade met a wall and nothing more came of it. */
  | { t: 'scraped'; who: Body; at: Spot }
  /** He wants to strike and there is nothing in his right hand. */
  | { t: 'no-weapon'; who: Body }
  | { t: 'died'; who: Body; by: Body | null }
  | { t: 'notice' | 'lost'; who: Body }
  | { t: 'thrown'; who: Body; what: string }
  | { t: 'lead-fell'; at: Spot }
  /** Something came down from above, `r` half as wide as it is. */
  | { t: 'crashed'; at: Spot; r: number }
  /** Somebody took the hero's heap on their back; it lies on the ground again. */
  | { t: 'carried-off' | 'set-down'; who: Body }
  | { t: 'fell' | 'landed'; who: Body; deep: number }
  /** The floor of the room has given way. */
  | { t: 'sunk-in'; room: string; layer: 1 | 2 }
  /** Weight taken from the dead; left where the hero fell; taken up again; lost for good; laid down by hand. */
  | { t: 'weight' | 'dropped' | 'picked-up' | 'lost-weight' | 'laid-down'; count: number }
  | { t: 'rested' | 'lit'; rest: string }
  /** She has put the flask into his hand, once in a game; one step better, and how far that is now. */
  | { t: 'flask-given' }
  | { t: 'flask-raised'; what: 'more' | 'better'; level: number }
  /** He goes from one lamp to another: told when it begins; and when he stands there, as after a rest. */
  | { t: 'travelled'; from: string; to: string }
  | { t: 'arrived'; rest: string }
  | { t: 'opened' | 'locked' | 'other-side' | 'too-light' | 'too-heavy' | 'moved'; id: string }
  /** A door that waits for what lies behind it. */
  | { t: 'slow'; id: string }
  | { t: 'found'; item: string; count: number }
  | { t: 'talk'; who: string }
  | { t: 'read'; id: string }
  /** A board gave way under the hero. */
  | { t: 'broke'; at: Spot }
  /** A blow went along with the beat of its weapon, so many in a row; the glass in his hand broke; what lay there broke his fall. */
  | { t: 'beat'; who: Body; row: number }
  | { t: 'shattered'; who: Body; at: Spot }
  | { t: 'burst'; at: Spot }
  /** Cold lead was poured over the ground; somebody stepped into some; what had set on his legs came off. */
  | { t: 'poured'; who: Body; at: Spot }
  | { t: 'mired' | 'cracked'; who: Body }
  /** It has taken so much weight off him; he has it back. */
  | { t: 'robbed'; who: Body; count: number; at: Spot }
  | { t: 'repaid'; who: Body; count: number }
  /** He has taken so much of what it would have left. */
  | { t: 'skimmed'; who: Body; count: number; at: Spot }
  /** His post stands in the ground; it was struck; it lies there; he has it in his hands again. */
  | { t: 'planted' | 'post-hit' | 'toppled' | 'pulled'; at: Spot }
  /** A rope is round him; it is drawn tight; a blow slid off it; it is cut; it came loose by itself. `at`: where on it. */
  | { t: 'roped' | 'taut' | 'rope-slid' | 'rope-cut' | 'rope-loose'; who: Body; at: Spot }
  /** It has the heap he left in its arms and lies down with it for good. */
  | { t: 'settled'; who: Body }
  /** He slides on wet ink. */
  | { t: 'slid'; who: Body }
  /** The last one fights no more and sits there: that is kept, he need not fight it again. */
  | { t: 'sat'; who: Body }
  /** He bends down to the last one and lifts it up. */
  | { t: 'lifted'; who: Body }
  /** He has tied it with a rope of his own; that has come off. */
  | { t: 'bound' | 'unbound'; who: Body; at: Spot }
  /** Standing still he has heard something through a wall, so many metres off. */
  | { t: 'overheard'; at: Spot; far: number }
  /** It was driven against something that stands and does not know where it is. */
  | { t: 'dazed'; who: Body; at: Spot }
  /** Somebody else's rope was cut through; its upper part goes up. */
  | { t: 'cord-cut'; id: string; at: Spot }
  /** A blow met a chain (`Iron`), `force` as in Move; it held, thinner by one blow if `bit`; it is cut. */
  | { t: 'chain-hit'; id: string; force: number; at: Spot }
  | { t: 'chain-held'; id: string; bit: boolean; at: Spot }
  | { t: 'chain-cut' | 'chain-freed'; id: string; at: Spot }
  /** He stands heavy where it is caught: the edge begins to give. */
  | { t: 'chain-tips'; id: string; at: Spot }
  /** His foot, or all of him, rang on a sheet of iron: 1 a step while running, 2 a roll, 3 a landing. */
  | { t: 'rang'; at: Spot; loud: 1 | 2 | 3 }
  /** The ladle is full again. */
  | { t: 'filled'; who: Body }
  /** A weapon was thrown; it holds in somebody, who has so many in him now; it sprang off or fell down; he has fetched so many. */
  | { t: 'cast'; who: Body }
  | { t: 'stuck'; who: Body; count: number; at: Spot }
  | { t: 'glanced'; at: Spot }
  | { t: 'fetched'; count: number }
  /** The blow he stopped was the one his shield has the print of. */
  | { t: 'printed'; who: Body; at: Spot }
  /** Lumps of lead fall out of it. */
  | { t: 'shed'; who: Body; count: number }
  | { t: 'room' | 'won'; room: string; boss: Body }
  | { t: 'area'; id: string }
  /** He has gone through the middle of a porch and is in the other one now: every heading, that of the eye as well, turns by so many degrees, and nobody is kept in view any more. `from`, `at`: where he stood and where he stands. */
  | { t: 'passed'; to: string; turn: number; from: Spot; at: Spot }
  | { t: 'woke' };

/** A cloud of rust in the air. */
export interface Dust { id: number; x: number; y: number; z: number; r: number; secs: number; left: number }

/** Somebody's rope from a ring in the ground straight up. The object stays the same while it is there: `cut` turns true. */
export interface Cord { id: string; x: number; y: number; z: number; cut: boolean; iron?: boolean }

/** What every part may see and do. world.ts makes it; the parts get it handed in and keep nothing of it. */
export interface Field {
  now: number;
  hero: HeroBody;
  /** Only the foes that are near: the others stand still and cost nothing. */
  foes: Body[];
  ground: Ground;
  /** The same numbers in every run of a check. 0 to 1. */
  rnd(): number;
  tell(n: News): void;
  /** The weight carried now, and what lies about it changes with it. */
  weight: number;
  /** How far the foes hear the hero, against 1. */
  loud?: number;
  /** Where the weight lies that the hero dropped or laid down; null while somebody carries it. */
  heap?: Spot | null;
  /** At what `now` he last rose from a rest or woke. Without it: not since the game was opened. */
  rested?: number;
  /** What is about to come down from above: where, how wide, and at what `now`. Known about three seconds before. */
  falls?: readonly { x: number; z: number; r: number; at: number }[];
  /** Strips of cold lead that lie about. */
  pools?: readonly Pool[];
  /** Blocks of lead a foe has thrown down, or that are on their way. */
  lumps?: readonly Lump[];
  /** Rings of iron in the ground, for ropes. */
  rings?: readonly Spot[];
  /** Ropes of others that go up from the ground: while a room is shut only those in it. */
  cords?: readonly Cord[];
  /** The blows of the weapon in his hand. */
  blows?: Readonly<Record<string, Move>>;
  /** Clouds of rust: `left` seconds of `secs` are still to come. */
  dusts?: readonly Dust[];
  /** Where he was last loud on iron, on which sheet, and at what `now`. Whoever listens there hears it. */
  rung?: { x: number; y: number; z: number; plate: number; now: number; loud: 1 | 2 | 3 } | null;
  /** The sheet of iron under a place, by its number; null where it is soft or anything else. */
  plate?(at: Spot): number | null;
  /** Bring a foe or a thrown thing into the fight. */
  call(sort: string, at: Spot, face: number): Body;
  /** The boss's room whose mist is shut. */
  room?: { id: string } | null;
  /** The place of a foe in the area, with its round and its room; null for what was called up. */
  place(foe: Body): FoePlace | null;
}

// ───────── The save ─────────

/** Everything that outlives a death or a closed window. Plain data under the key 'deeds'. */
export interface Deeds {
  version: 1;
  /** The rest point where the hero wakes. */
  rest: string;
  /** The area the hero is in, and the one of his rest point; '' before the first. */
  area: string; restArea: string;
  /** Rest points that were lit. */
  lit: string[];
  /** Where the hero stands when the game is closed in the middle of the way; null wakes it at the rest point. */
  at: [x: number, y: number, z: number, face: number] | null;
  hp: number; drinks: number;
  /** Draughts of lead since the last lamp: see HeroBody. */
  gulps?: number;
  /** How far the flask has come both ways; null: she has not given it to him yet; missing: a game begun before that. */
  flask?: { more: number; better: number } | null;
  /** The weight the hero carries: it is spent like money, slows the roll, sinks lifts and breaks thin bridges. */
  weight: number;
  /** What lies where the hero died last. It still weighs on what is below it. */
  drop: { weight: number; at: [number, number, number] } | null;
  /** Level by attribute, numbers and names by 05. */
  stats: Record<string, number>;
  /** Item ids with their count, and the strength of what was improved. */
  bag: Record<string, number>; up: Record<string, number>;
  /** What was filled with lead or hollowed out; old saves have none. */
  cuts?: Record<string, 'lead' | 'hollow'>;
  /** Slot to item id: right, left, head, body, arms, legs, ring1, ring2. */
  worn: Record<string, string>;
  /** Doors opened, links set going, things taken, foes and bosses that stay dead: their ids in the areas. */
  done: string[];
  /** The stage each person's story stands at. */
  people: Record<string, string>;
  deaths: number; time: number;
  /** Who was struck down since the last rest: whoever comes back in the middle of the way does not find them on their feet around him. */
  down?: string[];
}

export const STEP = 1 / 60;
export const DEG = 180 / Math.PI;
