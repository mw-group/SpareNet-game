// The words of the fight: what a blow, a shield and somebody who fights are made of. The data in content/ is written in them.
//
// Seconds, metres, degrees, as in ../types.ts. Inside a blow a positive angle lies to the right of the one who strikes.

import type { Body } from '../types';

/** How hard a blow lands: a tap, a real blow, a crushing one. It interrupts whoever stands less firmly than that. */
export type Force = 1 | 2 | 3;

/** What touches, during `hit` to `miss` of its blow. A blow with several of them gives each its own time. */
export interface Edge {
  /** arc: everything in front at once. sweep: an edge that turns along `path`. thrust: a point that shoots forward. burst: a ring that grows. */
  shape?: 'arc' | 'sweep' | 'thrust' | 'burst';
  /** How far it reaches, measured from the middle of the body, and from where on. */
  reach: number; inner?: number;
  /** arc: degrees to each side. */
  arc?: number;
  /** sweep: the angle of the edge at the beginning and at the end. */
  path?: readonly [number, number];
  /** thrust: half its width. */
  wide?: number;
  /** Where it starts, seen from the body: to the right, ahead. */
  at?: readonly [side: number, ahead: number];
  /** What it touches above the feet; without it 0 to 2.2. */
  band?: readonly [number, number];
}

/** One blow. The hero's and the foes' are the same thing. */
export interface Move extends Edge {
  id: string;
  /** Name of the animation, when it is not the id. */
  pose?: string;
  /** Seconds from its beginning: it touches from `hit` to `miss`, everything is over at `free`. */
  hit: number; miss: number; free: number;
  /** Earliest moment for the next blow, for a roll, and for the guard. Without them: `free`. */
  next?: number; roll?: number; block?: number;
  /** More edges in the same blow, each with its own time and its share of the damage. */
  more?: readonly (Edge & { hit: number; miss: number; share?: number })[];
  /** Damage, what it takes off the balance, stamina a guard loses to it, stamina it costs. */
  damage: number; push: number; guard: number; cost?: number;
  force: Force;
  /** Can be turned aside. */
  parry: boolean;
  /** Takes hold: neither guard nor parry helps. `hold`: seconds until the held one falls down. */
  grab?: boolean; hold?: number;
  /** Not stopped by a raised guard, but it can still be turned aside. */
  pierce?: boolean;
  /** Degrees a second it turns after the other one, until `lock`. */
  turn: number; lock: number;
  /** Metres forward (or back) between these two moments; `steps` when it is more than one. */
  step?: number; from?: number; to?: number;
  steps?: readonly (readonly [from: number, to: number, metres: number])[];
  /** Draws the other one to this distance: when it strikes, or from the moment `drags` on, once it has struck. */
  pull?: number; drags?: number;
  /** How its way through the air is drawn: one stroke down, leaning so many degrees to the right, or none at all. Without it as its edge goes; a foe's broad thrust comes down as well. */
  stroke?: number | 'none';
  /** Damage it takes meanwhile, against 1; and whether an execution is possible meanwhile. */
  taken?: number; open?: boolean;
  /** Between these moments it is so much firmer than usual. */
  armour?: readonly [from: number, to: number, firmer: number];
  /** The hero: which blow follows on which button. */
  then?: { light?: string; heavy?: string };
  /** The guard stays up until this moment. */
  cover?: number;
  /** Holding the button at `at` keeps it back for up to `most` seconds; then damage and push are `times` as much. */
  charge?: { at: number; most: number; times: number };
  /** Thrown back by a shield or plate at least this hard; `through` never is, nor by a wall. */
  hard?: number; through?: boolean;
  /** More damage against somebody who is about to strike. */
  counter?: number;
  /** Nearer than this only the shaft hits: little damage. */
  tip?: number;
  /** From this far on it is the very point that hits: so many times the damage. */
  point?: { from: number; times: number };
  /** Seconds both stand still when it lands, metres it drives the other one back. */
  stop: number; shove: number;
  /** `taken` and `open` count from here on; without it from the beginning. */
  soft?: number;
  /** Too high above the ground to be touched between these moments. */
  aloft?: readonly [from: number, to: number];
  /** Whom it grabs is carried to `carry` of its place in the area and set down there; without one, at its feet. */
  carry?: boolean;
  /** It stays where it is and lifts him straight up and over to that place, unhurt; he stands there afterwards. Whoever carries more than the second grade is only held. */
  hoists?: boolean;
  /** While it holds him: so much breath a second. */
  drains?: number;
  /** Between these moments its plate does not count: it has to open up to strike. */
  bare?: readonly [from: number, to: number];
  /** It strikes whoever is in the way, its own kind as well. Taking hold of one of those only hurts and throws it down. */
  wild?: boolean;
  /** It has a beat of its own: whoever asks for the next blow within `wide` seconds of `next` goes along with it, and the row goes on. Otherwise it begins anew; asked for too early, that one does only `rash` (a weapon may say otherwise, see Build.early). */
  beat?: { wide: number; rash: number };
  /** Between these moments it takes hold of a blow from the front that could be turned aside, and wrings it away; it takes `turns` off the balance. */
  catches?: { from: number; to: number; turns: number };
  /** Between these moments it minds no edge: it goes over it, if there is one. */
  heedless?: readonly [from: number, to: number];
  /** Behind the raised shield he is driven back by it, the less the more he carries. */
  heft?: boolean;
  /** What it drives back goes straight and no faster than one can see, and stops at the first thing in the way: nobody slides along a railing to the gap in it. */
  straight?: boolean;
  /** It runs through iron: it touches only whoever stands on the same sheet, with nothing soft in between. */
  iron?: boolean;
  /** An axe: at least this share of its damage goes through a plate, and the balance behind it suffers in full. */
  splits?: number;
  /** It goes round what is held in front: a hard front does not stop it. */
  round?: boolean;
  /** Lets something fly at `hit` instead of touching by itself: at the chest of whom it is meant for. `speed` in metres a second, `r` half its width. */
  lob?: { what: string; speed: number; r: number };
  /** At `hit` a strip of cold lead stays before whoever strikes: metres, and seconds until it is gone. */
  pours?: { long: number; wide: number; secs: number; /** Wet ink: it does not cling, but whoever runs or rolls onto it slides on the way he was going. */ what?: 'ink' };
  /** The weapon itself leaves the hand at `hit`: so many metres a second, so far without an aim. What it costs and does stands in Build.thrown. */
  throws?: { speed: number; far: number };
  /** Whom it strikes past his guard loses so much of the weight he carries, all of it with 99999 (content cannot hold Infinity): at every so-many-th blow that lands, at most so many times. It is his again once the other one is dead, has forgotten him, or he rests. */
  takes?: { weight: number; every?: number; most?: number };
  /** The weapon stays in the ground before him at `hit`: so far ahead, `r` half as thick (Build.stands). */
  plants?: { ahead: number; r: number };
  /** Cuts off the lead that has set on his legs, through a guard as well. */
  trims?: boolean;
  /** What it lets fly is a noose: no guard keeps it off. Its other end is at the nearest ring of iron within `long` metres of him, without one at whoever threw it. After `stays` seconds it comes loose by itself. `hauls`: it is drawn tight at once, held so for `after` seconds, and then draws him near at `speed`. */
  ropes?: { long: number; stays: number; hauls?: { after: number; speed: number } };
  /** Goes through a rope whether that is taut or not, and with any blow. */
  cuts?: boolean;
  /** Its `steps` take him past whoever is before him, on that one's right, `beyond` metres farther than it stands; what is too large he does not pass. Then he turns round to it between `from` and `to`. */
  passes?: { beyond: number; from: number; to: number };
}
/** Cold lead on the ground: a strip that begins at x, z and runs `long` metres towards `face`. `own`: he poured it himself. `left` of `secs` until it is gone. */
export interface Pool { id: number; x: number; y: number; z: number; face: number; long: number; wide: number; secs: number; left: number; own: boolean; what?: 'ink'; /** The id of whoever poured it. */ by: number }

/** A block of lead that comes down and stays. `left` of `secs` until it is there; `down`: it lies there and is in the way. `by`: whose it is. */
export interface Lump { id: number; x: number; y: number; z: number; r: number; secs: number; left: number; down: boolean; damage: number; push: number; by: Body }

/** The rope he is caught in. `x`, `y`, `z`: its other end; `by`: who threw it. `taut`: he is as far from there as it lets him, and a heavy blow goes through it. `since`: seconds since it was taut last. `drawn`: metres it still has to draw him, null while it does not. */
export interface Rope { x: number; y: number; z: number; long: number; left: number; t: number; by: Body; held: Body | null; taut: boolean; since: number; hauls: { after: number; speed: number } | null; drawn: number | null; ready: boolean }

/** A post he has left standing: nobody walks through it and no blow goes round it. After `left` seconds, or so many blows, it lies there until he takes it up. */
export interface Post { x: number; y: number; z: number; r: number; left: number; blows: number; down: boolean }

export interface Shield {
  /** Share of the damage it keeps away, share of the stamina loss it keeps away. */
  keeps: number; steady: number;
  hard: number;
  /** Seconds after raising it in which it turns a blow aside, and what that takes off the other's balance; null: too heavy for that. */
  parry: readonly [from: number, to: number] | null; turns: number;
  /** The last blow it stopped has left its print: the same one from the same kind of foe is stopped like this. */
  print?: { keeps: number; steady: number };
  /** A point goes right through it. */
  soft?: true;
  /** While it is held up nobody hears him, on iron either. */
  hush?: true;
  /** Held up it also keeps off small things that come down from above. */
  over?: boolean;
  /** Held up he lies flat under it: it keeps off what comes from any side and from above, but he cannot move, and it takes a moment to get down and up again. */
  lies?: true;
  /** Held up while falling it carries whoever is light. */
  floats?: boolean;
  /** The first blow it stops breaks it: the splinters do this to the one who struck, and until the next rest it is only `then`. */
  glass?: { damage: number; push: number; then: Shield };
}

/** How one grade of load moves (the numbers are 05's). */
export interface Grade { metres: number; time: number; safe: number; run: number; back: number; push: number; firm: number }
export type Load = 'light' | 'even' | 'heavy' | 'pressed';

/** The hero as gear and levels make him; gear/ works it out, the fight only reads it. */
export interface Build {
  hp: number; stamina: number;
  /** Stamina that comes back in a second, and the breath before it begins. */
  back: number; breath: number;
  load: Load;
  /** Share of damage that is kept away. */
  absorb: number;
  /** The weapon's blows with their final numbers: light1.., heavy.., run-hit, roll-hit, fall-hit, kill, backstab, and poke when there is one. */
  moves: Record<string, Move>;
  shield: Shield | null;
  drinks: number; heal: number;
  /** With the flask empty he swallows this much of the weight he carries instead. */
  tongue?: number;
  /** A light blow does not spill the drink. */
  sip?: boolean;
  /** Hooks and hands find no hold. */
  slick?: boolean;
  /** Steadier than the load alone makes him. */
  firm?: number;
  /** Extra seconds in which nothing touches a roll. */
  ghost?: number;
  /** Share of the harm of a fall that counts, against 1. */
  falls?: number;
  /** Share of the damage that counts of what is thrown at him or comes down on him. */
  pads?: number;
  /** The blow after a deflect does so many times as much, for three seconds. */
  sting?: number;
  /** Setting weight down carries him one step back, for no breath at all. */
  yields?: boolean;
  /** A weapon that is thrown: the weight each one costs, how many hold in one foe, what each takes off its pace, and off that of a large one. Each comes back to whoever fetches it. */
  thrown?: { price: number; most: number; slow: number; boss: number };
  /** What his weapon pours out: how wide, for how many seconds. */
  pool?: { wide: number; stays: number };
  /** Every blow of his that lands takes so much of what the foe would have left, never more than that. */
  skims?: number;
  /** Seconds and blows a weapon that he plants stays upright. `bare`: he has nothing in the left hand either, so without it he cannot guard. */
  stands?: { stays: number; blows: number; bare?: boolean };
  /** His strong blow drives a foe so many metres straight before it, over an edge as well; one that something stops on the way is dazed for `wall` seconds. */
  sends?: { far: number; wall: number };
  /** His strong blow ties a foe: no farther than `long` metres from there for `stays` seconds. A large one only goes slower by this share. */
  binds?: { long: number; stays: number; boss: number };
  /** Each blow into the same foe within so many seconds does `each` more than the first, at most `most` times. */
  deeper?: { each: number; most: number; within: number };
  /** While he stands still breath comes back so many times as fast. */
  still?: number;
  /** Share of the time that a rope or a pair of arms holds him. */
  wrings?: number;
  /** Standing still he hears so many metres through walls that something is there. */
  ears?: number;
  /** No blow drives him over an edge; pressed down he still rolls, though not far. */
  pegged?: boolean; strapped?: boolean;
  /** Cold lead does not take to him. */
  oiled?: boolean;
  /** What a blow of a weapon with a beat still does when asked for too early, against 1. */
  early?: number;
}

/** What the fight needs to know of a kind of foe. foes/types.ts adds what the head needs. */
export interface Sort {
  hp: number; radius: number; tall?: number; poise: number;
  /** What it leaves when it is struck down. */
  weight?: number;
  /** 0 every blow interrupts it, 1 only real ones, 2 only crushing ones, 3 none. */
  /** Has grown into its wall and listens: it never leaves its place. What it hears is for whoever thinks for it. */
  rings?: object;
  firm: number;
  /** Against 1: how easily it is driven back. 0 stands like a house. */
  mass?: number;
  absorb?: number;
  /** Share of a blow that counts, unless its move says otherwise from `soft` on. */
  taken?: number;
  /** Lead on the back: blows from behind, within so many degrees to each side, do so little and are thrown back. */
  plate?: { back: number; taken: number;
    /** The same in front: whatever comes from within so many degrees to each side of its nose. */
    front?: number };
  /** It leaves its weight only once, and nothing takes any of it before. */
  boss?: unknown;
  /** Cannot be stabbed in the back. */
  wary?: boolean;
  /** Too large to be thrown down or moved about by an execution. */
  big?: boolean;
  /** Nothing strikes it down: one point of life always stays. */
  last?: boolean;
  /** Seconds it stays open. */
  open?: number;
  /** Seconds without a blow until its balance comes back; without it `calm` of everybody. */
  calm?: number;
  moves: Record<string, Move>;
}

/** A length of time in which nothing else can be done. */
export interface Act { time: number; /** From then on: roll, next blow, guard, walking. */ roll?: number; next?: number; block?: number; walk?: number }
/** Numbers that hold for everybody: content/blows.ts. */
export interface Common {
  acts: Record<'hurt' | 'hurt-big' | 'down' | 'rise' | 'guard-hit' | 'guard-broken' | 'bounce' | 'clang' | 'drink' | 'kill' | 'killed' | 'backstab' | 'stabbed' | 'backstep' | 'roll' | 'hard-landing' | 'caught' | 'toss', Act>;
  grades: Record<Load, Grade>;
  speed: { walk: number; jog: number; run: number; guard: number; drink: number };
  cost: { roll: number; backstep: number; run: number; parry: number };
  /** Metres of a step back, seconds of it in which nothing touches. */
  backstep: { metres: number; safe: number };
  /** Seconds a press is remembered; seconds the guard must be down before it can turn a blow aside again. */
  buffer: number; fresh: number;
  /** Seconds without a blow until balance comes back, and share of it that comes back in a second. */
  calm: number; whole: number;
  /** The moment of an execution, of a stab and of the drink that counts. */
  bite: { kill: number; backstab: number }; gulp: number;
  open: number;
  /** A small thing thrown: when it leaves the hand, metres it goes without an aim, metres a second, damage. */
  toss: { at: number; far: number; speed: number; damage: number;
    /** What flies otherwise than a crumb. `lies`: it stays where it comes down and breaks one fall. */
    things?: Record<string, { far: number; speed: number; damage: number; lies?: boolean }> };
}

/** Wished besides the rest of Wish: throw this thing (only when there is one in the bag), towards this spot if nobody is kept in view. */
export interface Toss { toss?: string; aim?: { x: number; y: number; z: number } | null }
/** Something in the air: where it is, where it was a step ago, and how fast it goes. */
export interface Shot { id: number; what: string; x: number; y: number; z: number; was: { x: number; y: number; z: number }; vx: number; vy: number; vz: number; t: number;
  /** Thrown by a foe, with this move: it is meant for the hero. */
  by?: Body; mv?: Move;
  /** A weapon he has thrown, with this move. */
  nail?: Move }
/** Something heavy comes down from above. `small`: a guard that covers the head keeps it off. */
export interface Falling { r: number; damage: number; push: number; small?: boolean;
  /** A roll goes under it; whom it does not touch. */
  rolled?: boolean; not?: Body }
/** Where it came down, and whom it struck. */
export interface Drop { what: string; at: { x: number; y: number; z: number }; who: Body | null }

/** What the fight remembers about a body between two steps. Nobody else reads it. */
export interface Mind {
  build: Build | null; sort: Sort | null; moves: Record<string, Move>;
  mv: Move | null;
  /** The grade of load at the beginning of this action: it does not change in the middle. */
  grade: Grade;
  /** Seconds a blow was held back, and how many times stronger it is for it. */
  held: number; times: number;
  /** Whom which edge has touched. */
  touched: Set<string>;
  /** Where this wide blow has run along a wall. */
  scraped: { x: number; y: number; z: number } | null;
  /** Who hangs on its hook until it is drawn back. */
  hooked: Body | null;
  /** Whom this blow takes him past, how much of the blow's metres that takes, which way aslant for `leg` metres, and then on towards `to` (Move.passes). */
  past: { foe: Body; x: number; z: number; k: number; leg: number; to: number } | null;
  /** Seconds the guard is up, seconds it was down before, and whether it may turn a blow aside. */
  up: number; off: number; fresh: boolean;
  want: '' | 'light' | 'heavy' | 'roll' | 'drink' | 'toss'; wantT: number; holding: boolean;
  /** Direction of a roll, and whether it is a step back. */
  dx: number; dz: number;
  /** How far it is still pushed, and which way. */
  sx: number; sz: number; left: number; straight: boolean;
  /** Its walking speed now: nobody starts or stops at once. */
  gx: number; gz: number;
  /** Seconds without a blow, without an effort, of running, since a roll. */
  calm: number; rest: number; runT: number; rolledT: number;
  winded: boolean; plunge: boolean; bitten: boolean;
  /** The other one of an execution or a grab. */
  pair: Body | null;
  /** A foe: where it is carrying the hero to. */
  door: { x: number; z: number } | null;
  /** The hero: lifted from there to there, for so long already. */
  lift: { from: readonly [number, number, number]; to: readonly [number, number, number]; t: number } | null;
  /** What he throws and where to; what is in the air; the number of the next one. */
  toss: string; aim: { x: number; y: number; z: number } | null; shots: Shot[]; shot: number;
  /** When in this blow the next one was asked for, -1 not yet; how many in a row went with the beat. */
  tap: number; swing: number;
  /** Seconds the next blow is still keener; the glass in his shield is broken; what lies about and breaks a fall. */
  keen: number; cracked: boolean; pads: { x: number; y: number; z: number }[];
  /** The hero: cold lead that lies about, and seconds until what has set on his legs cracks. */
  pools: Pool[]; coat: number;
  /** The hero: blocks of lead that lie about. */
  lumps: Lump[]; post: Post | null; rope: Rope | null;
  /** The ladle is empty; which blow his shield has the print of; what he has thrown and not fetched yet, and where it lies. A foe: how many are in it. */
  poured: boolean; print: string;
  /** A foe: what counts instead of its sort's shell; how many blows that take have landed, how often they took. */
  shell: { taken?: number; plate?: Sort['plate'] | null } | null; landed: number; took: number;
  out: number; nails: { x: number; y: number; z: number; count: number }[]; stuck: number;
  /** Tied: to where, how far it gets, for how long, and what share of its pace that takes. A push that something stopped leaves it dazed for so long. */
  tied: { x: number; y: number; z: number; long: number; left: number; slow: number } | null; daze: number; wall: number;
  /** The hero: breath a second that goes while he is held; which way he slides on wet ink and for how long still, and whether he has already slid on this piece. */
  drain: number; slip: { x: number; z: number; left: number } | null; slid: boolean;
  /** The hero: into whom he has struck last, how often in a row, how long ago. */
  into: Body | null; deep: number; since: number;
  /** How often it was interrupted in a row. */
  row: number;
}
