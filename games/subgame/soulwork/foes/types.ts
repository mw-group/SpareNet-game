// The foes' side of docs/CONTRACT.md. foes/ only thinks (bodies and orders are in ../types.ts): where to stand, where to look, when to begin which move and
// whose turn it is. What a blow does to anybody is fight/'s business. Metres, seconds, degrees; a facing of 0 looks along +z.

import type { Move as Blow, Sort as Kind } from '../fight/types';

/** A blow is the same thing as the hero's (fight/types.ts); a foe needs a few words more. */
export interface Move extends Blow {
  /** From here on `taken` and `open` hold; without it from the beginning. */
  soft?: number;
  /** Too high above the ground to be touched between these two times. */
  aloft?: readonly [from: number, to: number];
  /** Whom it grabs is carried to the side of the room he came in by, and set down there. */
  carry?: boolean;
  /** Between these moments it minds no edge: it goes over it, if there is one. */
  heedless?: readonly [from: number, to: number];
  /** How far it shoves him depends on what he carries: the heavier, the less. */
  heft?: boolean;
  /** Whom it grabs goes up with it, to the storey above, if he is light enough, and is set down on his feet. */
  hoists?: boolean;
  /** Calls to the storey above at `hit`. */
  calls?: boolean;
  /** Between these moments its shell stands open: `plate` does not count. */
  bare?: readonly [from: number, to: number];
  /** At `hit` a strip of cold lead stays before it: metres, and seconds until it is gone. Whoever stands on it is one grade heavier. */
  pours?: { long: number; wide: number; secs: number; what?: 'ink' };
  /** Cuts off the lead that has set on his legs. */
  trims?: boolean;
  /** Reaches its own comrades as well; whom it grabs among them is hurt and thrown down. */
  wild?: boolean;
}

/** What comes after a move, decided when `at` is reached. The first that fits is taken. */
export interface Link {
  after: string; do: string; at: number;
  /** blocked: it runs and does not get on, and it is not the hero who stands in its way. */
  when: 'blocked' | 'always' | 'any' | 'missed' | 'hit' | 'guarded' | 'greedy' | 'near';
  chance: number;
  /** Only when he is at least, or at most, so laden (0 to 3). */
  load?: [least: number, most: number];
  /** Only when it has weighed him and he may pass, or may not. */
  passes?: boolean;
  /** greedy: so many blows since its move began. */
  struck?: number;
  /** Only in this phase. */
  phase?: number;
}

/** When a foe may think of a move by itself. Gap is from skin to skin. */
export interface Choice {
  do: string;
  gap: [number, number];
  /** Degrees off its nose at which the hero must stand; missing: ahead. */
  side?: [number, number];
  /** Only when he stands to its right (1) or to its left (-1). */
  flank?: 1 | -1;
  weight: number;
  /** Seconds until it may come again. */
  cool: number;
  phase?: number;
  /** Counts this many times as much when the hero drinks. */
  thirst?: number;
  /** While the hero fights somebody else, only from within this many degrees of that one, as he sees them: it must be in the picture. */
  seen?: number;
  /** Only with nothing between it and him: what is thrown does not go through walls. */
  open?: boolean;
  /** Only while he holds something up, while he strikes, or while he does neither. */
  when?: 'guard' | 'swing' | 'still';
  /** Not while he still reels from the blow before. */
  waits?: boolean;
  /** Not while another of its kind runs at him with this from much the same side: they would be in each other's body. In degrees, seen from him. */
  lane?: number;
}

export interface Phase {
  /** Begins when life falls to this share. */
  below: number;
  /** Walking, metres a second, and the distance it likes to keep. */
  speed: number; keep: [number, number];
  /** Rest between its moves. */
  wait: [number, number];
  /** All its moves run this much faster at the start and at the end of the phase: life decides. */
  pace: [number, number];
  /** Played once on entering. */
  enter?: string;
  /** Metres its feet are above the ground. */
  lift: number;
  /** Its size from now on, and how much less for every piece that is gone (`sheds`). */
  radius?: number; less?: number;
  /** Its size towards whoever stands straight before it, where head and arms reach out farther than the rest: from there to its sides it grows less. */
  front?: number;
  /** How tall it is from now on. */
  tall?: number;
}

/** What he does: comes running, strikes from close by, lightly, strongly, turns aside. */
export type Kin = 'far' | 'near' | 'light' | 'heavy' | 'parry';

export interface Sort extends Kind {
  id: string;
  /** Weight it leaves. */
  weight: number;
  /** Share of a blow's damage that counts, unless its move says otherwise from `soft` on. */
  taken?: number;
  sight: number;
  /** Half of what it can see, in degrees, and how near it hears one who walks: slowly 0.4 of it, running 1.6, rolling or striking twice. */
  view: number; hears: number;
  /** Degrees a second while it walks. */
  turn: number;
  /** Takes part in turns with the others. A boss does not wait for anyone. */
  boss?: boolean;
  /** Prefers a place behind the others. */
  back?: boolean;
  /** Whenever its life falls below one of these shares, a lump of lead falls out of it. */
  sheds?: number[];
  phases: Phase[];
  moves: Record<string, Move>;
  /** Struck so many times without having answered, it does this at once. */
  answer?: { after: number; do: string };
  /** Struck from behind while it stands or walks it falls on its face; not again for so many seconds. */
  fells?: { do: string; cool: number };
  /** Does not see. It goes where it last heard him, and whoever comes down from above near it is caught in the air. */
  blind?: { catch: string; near: number };
  /** Keeps its back to him and has work of its own at the points of its round: when he comes near it goes to another. */
  digs?: boolean;
  /** Carries off the weight he left; its second phase is how it is then. */
  steals?: boolean;
  /** Runs to whatever comes down from above and builds it in: life it gets back, a share of all. */
  gathers?: { do: string; heal: number; speed: number };
  /** Every time its balance is gone a leg breaks; with the last one the next phase begins. A laden hero who strikes into the open door breaks through at once. */
  legs?: number;
  /** Hangs until something thrown hits it; its second phase is on the ground. */
  hangs?: boolean;
  /** Cannot bear that a number changes: when the weight he carries does so by a quarter it stops and looks, each time shorter, and after the last no more. */
  counts?: string[];
  /** Always two, one blow after the other round him as if he were the lead between them. The first does `first`, the second `second` in the
   *  same moment, both go on by their links; `ring` they do together. One turned aside gets the other's hammer on its back, and both do `amiss`.
   *  The phase says which of the two it is. The last one does `alone` at the place where the other stood, until it is touched. */
  pair?: { first: string; second: string; ring: string; amiss: string; alone: string; keep: [number, number]; apart: number };
  /** Its second phase is with an empty ladle: `pour` empties it, `fill` at its pool (the first point of its round, else its place) fills it again.
   *  It does not go farther from the pool than `far`. */
  dips?: { pour: string; fill: string; far: number };
  /** Every phase is another shape. Its balance gone it falls apart; it comes together again as one of the others. */
  shapes?: boolean;
  /** Cannot leave lying what falls down within `far`: it runs there and picks it up. Then not again for `cool` seconds. */
  tidies?: { do: string; far: number; cool: number };
  /** Its first phase is a stone of the road. Whoever steps on it, or stays near for a while, feels `tremble`; a light one is thrown off by `heave`, under one
   *  at least `heavy` laden it does not get up and does `pinned`. Standing it does `shell` when he keeps away, and is a stone again. */
  paves?: { tremble: string; heave: string; pinned: string; shell: string; heavy: number };
  /** It is under the ground and comes along below it, as far as floors of this look go, until it is at his feet. `wakes`: it hears only who is at least so laden. */
  under?: { do: string; look: string; wakes?: number };
  /** Weighs him before anything else. Who carries nothing gets a nod and is let past, until he strikes. Weight that lies about it goes to and weighs, its back to him.
   *  For every time it has taken something off him it is `slower`. */
  weighs?: { weigh: string; nod: string; bend: string; slower: number };
  /** Cannot leave the line it hangs on: from the first to the second point of its round. */
  line?: { above: number };
  /** It takes everybody's weight on its back. `offer` holds out a hand for his, `empty` is the same hand when he has none and goes on with `gaze`; what lies on
   *  the ground it picks up with `stoop`, at most `most` times. Each time it is `more` heavier, twice at the most: every blow reaches farther and does more.
   *  `grown`: the same by its phases. `shed` lets a lump come down on his place; run into one with `rush` it does `stub`. Entering a phase, at the `hit` of that
   *  move, the ground gives way. `spare`, once in the last phase: he stands beside one of the things of its place, and the blow goes past him. */
  bears?: { offer: string; empty: string; gaze: string; stoop: string; most: number; more: number; grown: number[]; shed: string; lump: { r: number; secs: number; damage: number; push: number }; rush: string; stub: string; press: string; spare: string };
  /** It lives on the ceiling, `below` metres under it, and comes along there until it is straight above him: `drop`. Where there is no ceiling it cannot follow;
   *  at the edge it lets itself fall towards him, `leap`, and then holds on to whatever stands there, `cling`. Knocked down it goes up again with `climb`. */
  ceils?: { drop: string; leap: string; cling: string; climb: string; below: number };
  /** Says good morning before anything else: once, when it has seen him. */
  greets?: string;
  /** Weight that lies on the ground within `far` it pushes away from the middle of its round before it minds him: goes round it and does `do`. */
  broom?: { do: string; far: number };
  /** It holds what is tied to it. The noose cut while it draws somebody in: `snapped`. Somebody else's rope in its room cut: it lets go of everything and does `grasp`,
   *  each time shorter by `less` seconds, and after `most` times only `glance`. In its last phase it does `tether` as soon as he is free. Its life down to `last` it turns away
   *  and does `ties`; at the `hit` of that it is over, whether anybody has struck it or not. */
  reels?: { noose: string; tether: string; snapped: string; grasp: string; glance: string; less: number; most: number; ties: string; last: number };
  /** It stands where it is and hears nothing but iron: where he was loud on its own sheet, or something fell on it, there it sends `do`. After `quiet` seconds it has forgotten him. */
  rings?: { do: string; quiet: number };
  /** Several who hold on to each other. Its life down to `below`, or a heavy one in its hands, and it does `torn`: at the `hit` of that it is gone, and `count` of the sort `into` lie
   *  there, a little apart, for so many seconds: `cut` when it was struck through, `pulled` when he pulled it down. */
  joined?: { hands: string; torn: string; pulled: string; below: number; into: string; count: number; lie: { cut: number; pulled: number } };
  /** Throws up rust that hides both: `do`. On its back is the bag it comes out of: `holds` life of its own, struck from behind; then all of it runs out at once, `burst`, and it has none left (its second phase). */
  rusts?: { do: string; burst: string; r: number; secs: number; holds: number };
  /** Weight set down before it, within `near` metres: it takes hold of that, `do`, and at the `hit` is gone for good. Without it, one that has fallen comes up again after `again` seconds and leaves nothing more. */
  sinks?: { do: string; near: number; again?: number };
  /** It lies there and minds nobody who stays farther off than this. */
  rests?: number;
  /** After so many blows it stops and does `do`: what it has poured out is dry then. */
  blows?: { do: string; after: number };
  /** It is he himself: his weight two seconds later, the blows of the weapon in his hand, no quicker than they can be read. `kinds`: what he has done often enough it does as well. `asks`: at these shares
   *  of its life it stops and lifts up its hands, for so many seconds. At the last point of life it goes back to its place, `down`, and `waits`; nothing touches it any more. */
  mirrors?: { grades: { speed: number; pace: number; damage: number; taken: number }[]; harm: { light: number; heavy: number }; /** A slow weapon hurts at most so many times as much; so much quicker than he it is on its feet again after a blow, with weapons up to three metres. */ most: number; back: number; kinds: Record<Kin, string[]>; asks: [below: number, secs: number][]; ask: string; down: string; waits: string;
    /** What it has learnt beyond his blows, 0: nothing. `holds`: so often it stops with the weapon drawn back, so many seconds, before it lets go; `seen`: from then on it is at least so many seconds till the blow lands. `turns`: so often it breaks off a blow he has rolled away from too soon, and goes after him. `leaps`: so often it comes for him when he lifts the flask. `presses`: by this share it waits less after every time it has asked, and goes on more often. */
    tricks?: { holds: number; hold: [number, number]; seen: number; turns: number; leaps: number; presses: number } };
  /** After a piece fell off it. */
  mends?: string;
  /** A boss does not follow beyond this: metres ahead of its place, to the sides, and how near he is fought all the same. */
  edge?: { ahead: number; side: number; near: number };
  /** A boss that does not wake before the mist of its room is shut, whatever it hears outside. */
  stays?: boolean;
  choices: Choice[];
  links: Link[];
}
