// A body from a file (assets.models): it plays the clips of 07 to the clock of the rules. The rules decide when a blow bites; the clip is
// stretched between its own marks so that the edge passes exactly then. It is used like Puppet and BoxFoe.

import { doing, FIRST } from './chores';
import { entry, Fall } from './fall';
import { after } from './camera';
import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import { TOOLS, inked, type Cut } from './puppet';
import { flown } from './noose';
import type { Mood } from './boxfoe';
import type { LiftDown } from './lift-down';
import { Faint } from './faint';
import { MODELS, sheetOf, type Shape } from './models';
import { DEG, type Body, type Ground } from './types';
import { Underfoot } from './underfoot';

const CALM: Mood = { phase: 0, awake: true, shed: 0 };

/** When the blow of a clip begins and ends to bite, and how long it is. docs/FIGURES.md. */
export const MARKS: Record<string, [hit: number, miss: number, long: number]> = {
  light: [0.33, 0.45, 0.9], light1: [0.28, 0.38, 0.86], light2: [0.24, 0.34, 0.84], light3: [0.4, 0.5, 1.08], heavy: [0.6, 0.72, 1.3], 'run-hit': [0.3, 0.42, 0.98], 'roll-hit': [0.2, 0.3, 0.78],
  'fall-hit': [0.02, 0.1, 0.9], kill: [0.6, 0.6, 1.6], backstab: [0.55, 0.55, 1.5],
  // These are lent to others of their kind, whose blows have other times.
  'maul-light1': [0.54, 0.72, 1.45], 'maul-light2': [0.5, 0.68, 1.5], 'maul-heavy': [0.82, 0.92, 1.85], 'maul-run-hit': [0.56, 0.72, 1.5], 'maul-roll-hit': [0.44, 0.58, 1.3], 'maul-fall-hit': [0.02, 0.12, 1.3],
  'pole-light1': [0.32, 0.44, 0.88], 'pole-light2': [0.26, 0.38, 0.92], 'pole-poke': [0.36, 0.48, 0.94], 'pole-heavy': [0.56, 0.86, 1.42], 'pole-run-hit': [0.3, 0.56, 1.1], 'pole-roll-hit': [0.24, 0.36, 0.86], 'pole-fall-hit': [0.02, 0.1, 1],
  'axe-light1': [0.38, 0.5, 1.02], 'axe-light2': [0.36, 0.48, 1.04], 'axe-light3': [0.52, 0.62, 1.28], 'axe-heavy': [0.66, 0.76, 1.46], 'axe-run-hit': [0.36, 0.48, 1.1], 'axe-roll-hit': [0.26, 0.38, 0.9], 'axe-fall-hit': [0.02, 0.1, 1],
};
/** In these he lies still for a moment and is up again within two pictures. Second of the roll, second of the clip: he gets up over some more of them, and the whole takes as long as before. */
const EVEN: Record<string, readonly (readonly [number, number])[]> = {
  'roll-light': [[0, 0], [0.383, 0.39], [0.467, 0.437], [0.55, 0.55]], roll: [[0, 0], [0.383, 0.383], [0.467, 0.45], [0.62, 0.62]], 'roll-heavy': [[0, 0], [0.45, 0.45], [0.467, 0.53], [0.583, 0.6], [0.78, 0.78]],
};
const evened = (clip: string, t: number): number => { const q = EVEN[clip]; if (!q) return t; const i = q.findIndex((e) => t < e[0]); if (i < 1) return t; const [a, c] = q[i - 1], [b, d] = q[i]; return c + (t - a) / (b - a) * (d - c); };
/** The roll of every load, how long its clip is, and how long the rules let it take (content/blows.ts, grades): with far too much on him it is shorter than its clip, and has to be over in time. With something long in his hands there is one clip for every load. */
const ROLLS = ['roll-light', 'roll', 'roll-heavy'], LONG: Record<string, number> = { 'roll-light': 0.55, roll: 0.62, 'roll-heavy': 0.78 }, GRADES = [0.55, 0.62, 0.78, 0.6];
/** Metres from his ankle to the ball of the foot. */
const TOE = 0.13;
/** Metres a second at which the feet of a clip do not slide. */
const PACE: Record<string, number> = { walk: 1.6, jog: 4.4, run: 6.6, strafeL: 2.2, strafeR: 2.2, back: 2, 'guard-walk': 2.2, jogL: 4.7, jogR: 4.7, 'jog-back': 4.7 };
/** How long the clips are that are seen through once while nothing else is done; `land` is left a little early. */
const ONCE: Record<string, number> = { land: 0.65, take: 0.9, push: 1.8, wake: 2.6, notice: 0.9, shed: 1.1, lay: 0.85, try: 1, shove: 1.3, 'get-up': 0.75, receive: 1.3, kindle: 1.2, haul: 1.3, 'form-low': 0.9, 'form-tall': 0.9, 'form-long': 0.9, fallen: 1.3 };
/** What he does with the moments of another clip: puts down what he else picks up, tries a door that does not give way, pushes one that swings away from him, gets up again. */
const FROM: Record<string, [clip: string, at: (t: number) => number]> = {
  lay: ['take', (t) => (t < 0.42 ? 0.88 - t * 1.12 : Math.max(0, 0.41 - (t - 0.42)))], try: ['push', (t) => (t < 0.55 ? t : t < 0.7 ? 0.55 + (t - 0.55) * 6.4 : 0.81 + t)], shove: ['push', (t) => (t < 0.85 ? t : t < 1 ? 0.85 + (t - 0.85) * 4.4 : t + 0.51)],
  'get-up': ['sit-down', (t) => { const k = Math.min(1, t / 0.7); return 1.4 * (1 - k * k * (3 - 2 * k)); }],
};
/** The hand of `take` on its way down: how high it is, and when. What lies on a shelf or in a box is taken from there. */
const STOOPS = [[1.11, 0.07], [1, 0.15], [0.63, 0.22], [0.27, 0.3]], HOLDS = 0.16;
/** Seconds it takes to sit down, seconds and metres of one round of climbing. */
const SIT = 1.4, ROUND = 0.9, RISE = 0.72;
/** What to show instead while a clip is not made yet. */
const ELSE: Record<string, string> = {
  light1: 'light', light2: 'light', light3: 'light', 'run-hit': 'light', 'roll-hit': 'light', poke: 'light', toss: 'light3', take: 'ready', push: 'ready', wake: 'ready', dragged: 'caught', 'sit-down': 'rest', 'fall-hit': 'heavy', kill: 'heavy', backstab: 'heavy', 'roll-light': 'roll', 'roll-heavy': 'roll', backstep: 'hurt',
  'hurt-big': 'hurt', killed: 'down', stabbed: 'down', clang: 'bounce', caught: 'hurt-big', down: 'hurt', rise: 'hurt', die: 'down', 'guard-hit': 'guard', 'guard-broken': 'hurt', bounce: 'hurt', parry: 'guard', drink: 'ready', fall: 'ready', glide: 'guard', ward: 'guard', land: 'ready', rest: 'ready', climb: 'fall',
  idle: 'ready', walk: 'jog', jog: 'run', strafeL: 'walk', strafeR: 'walk', back: 'walk', jogL: 'strafeL', jogR: 'strafeR', 'jog-back': 'back', guard: 'ready', 'guard-walk': 'walk', lifts: 'take',
};
/** Hands that hold something the file has itself: the item and the name of its mesh. */
const OWN: Record<string, string> = { sword: 'sword' };
/** The weapons that are in the shadow's file of weapons. */
const INKED = ['sword', 'hook', 'pole', 'maul', 'shears', 'pendulum', 'coat-stand', 'rule', 'minute-hand', 'plumb', 'ladle', 'casting-spike', 'hand-scale', 'hand-scale-swung', 'smoothing-iron', 'prop-post', 'push-board', 'rope-spool', 'rust-knife', 'lead-cutter', 'kindling-axe'];

/** How a shield sits on the left hand, as turns in degrees: before a raised arm, along the leg on a hanging one, upright on a bent one. */
const RAISED = [45, 0, 0], HANGING = [-90, 90, 0], BENT = [0, 0, -45], OVER = [-45, 0, 0], BACK_OF_ARM = [63, 90, 0];
/** While he drinks it is pushed up on the back of his forearm, so that the fingers are free: metres from the grip. The large ones go lower; the umbrella is put away. */
const PUSHED: Record<string, number[]> = { 'paving-shield': [0.125, -0.219, -0.429], casement: [0.125, -0.246, -0.483] }, PUSH = [0.095, -0.155, -0.305];
/** The bottle on its cord behind his left hip, and in his fingers between these seconds of the drink (art-tool/models/sw-flask/belt). */
const BELT = { x: 0.125, y: 0.0789, z: 0.0526, rx: 176 }, FINGERS = { y: 0.0059, z: 0.0116, rx: -27 }, SIP = [0.26, 0.97];
const BEARING: Record<string, number[]> = { ...Object.fromEntries(['slab-down', 'slab-lie', 'slab-hit', 'slab-up'].map((n) => [n, [0, 0, 0]])), glide: OVER, guard: RAISED, 'guard-walk': RAISED, 'guard-hit': RAISED, poke: RAISED, drink: BACK_OF_ARM, roll: RAISED, 'roll-light': RAISED, 'roll-heavy': RAISED, idle: HANGING, walk: HANGING, jog: HANGING, run: HANGING };

/** What is thrown out of a heap of furniture, how large; when it is taken up, let go and down, and how high the hands are then. */
export const JUNK: [part: string, size: number][] = [['p-chair', 0.42], ['p-clock', 0.24]]; const LAIN = 0.7, TAKEN = 0.3, GONE = 0.62, DOWN = 0.9, HANDS = 1.49;

/** Whose clips a weapon has where it has none of its own: those of its kind (docs/ARMS.md). A sword's are without a name before them. */
const KIN: Record<string, string> = { rule: 'great', 'minute-hand': 'great', 'lead-cutter': 'great', hook: 'axe', 'kindling-axe': 'axe', pendulum: 'maul', plumb: 'maul', 'smoothing-iron': 'maul', 'hand-scale': 'maul', 'push-board': 'maul', 'rope-spool': 'maul', 'coat-stand': 'pole', 'prop-post': 'pole', ladle: 'pole' };
/** What is small and hangs in one hand is carried like the sword, however it strikes. */
const SMALL = Object.fromEntries(['drink', 'idle', 'ready', 'walk', 'jog', 'run', 'strafeL', 'strafeR', 'back', 'jogL', 'jogR', 'jog-back', 'guard', 'guard-walk', 'toss', 'roll', 'roll-light', 'roll-heavy'].map((n) => [n, n]));
/** Blows that go another way than those of their kind, and the clip that goes theirs. */
const LENT: Record<string, Record<string, string>> = {
  plumb: SMALL,
  ladle: { light1: 'maul-light1', light2: 'maul-light2', light3: 'maul-heavy', heavy: 'pole-light1', 'run-hit': 'maul-light1' }, 'prop-post': { jog: 'maul-jog', run: 'maul-run', light1: 'maul-light1', light2: 'maul-light2', heavy: 'maul-heavy' },
  'hand-scale': { ...SMALL, light3: 'maul-light1', 'run-hit': 'maul-light1' }, 'smoothing-iron': { ...SMALL, light1: 'axe-light1' },
  'push-board': { light1: 'pole-light1', heavy: 'pole-poke', 'run-hit': 'pole-run-hit' }, 'rope-spool': { ...SMALL, light1: 'axe-light1', light3: 'axe-light3', heavy: 'axe-light3', 'run-hit': 'axe-run-hit', 'roll-hit': 'axe-roll-hit' },
};

/** The hero's motions with other weapons may lie in files of their own (art/hero-split.mjs): one for each kind, and one for the rest. While his file holds all of them there are none. */
export const MOVES = Object.keys(MODELS).filter((n) => /^hero-/.test(n) && n !== 'hero-far');
/** Those he needs with this weapon in his hand. */
export const movesOf = (weapon?: string | null): string[] => { if (!weapon || OWN[weapon]) return []; const of = new Set([MODELS['hero-' + weapon] ? weapon : KIN[weapon] ?? 'more', ...Object.values(LENT[weapon] ?? {}).map((c) => c.split('-')[0])]); return MOVES.filter((n) => of.has(n.slice(5))); };

/** The places he wears something, and what each shows without it. */
const COVERS = [['head', 'part-head'], ['body', 'part-body'], ['arms', 'part-hands'], ['legs', 'part-legs']] as const;

/** Clips whose ground is the ceiling. */
const UPSIDE = new Set(['clings', 'crawls', 'notice', 'drop', 'drop-hold', 'hurt', 'arrives']);
/** Houses and weights: nothing in them moves like a body. */
const CHESTLESS = new Set(['household', 'plumb']);
/** Bodies whose middle has another name. */
const CHEST: Record<string, string> = { gatherer: 'eye', linked: 'dchest', miscast: 'core', turntaker: 'a-chest' };

/** A foe's file has one walk, straight on. Going aside it turns its body so many degrees at most into the way it goes, a broad one less, and backwards the clip runs backwards. */
const ASIDE = 50, BROAD = 20;
/** Where in a round of steps the left foot is furthest ahead, as a share of the clip: from walking to running the feet go on from where they are. */
const AHEAD: Record<string, number> = { walk: 0.02, 'guard-walk': 0.99, jog: 0.9, run: 0.86, back: 0.52, jogL: 0.9, jogR: 0.9, 'jog-back': 0.9 };
/** Steps to the side and back are made for walking; he goes so at twice their pace as well, and quicker steps look better than sliding ones. */
const QUICK = ['strafeL', 'strafeR', 'back', 'jogL', 'jogR', 'jog-back'];
/** Faster than this he jogs to the side and back. */
const JOGS = 3.4;
/** Turning on the spot faster than this (degrees a second) it takes steps, and for so long after. */
const PIVOT = 40, STEPS = 0.3;
/** The hero has steps to the side and back; between them he turns so far, and less behind his shield. */
const BETWEEN = 45, SHIELDED = 20;

const way = (from: number, to: number): number => ((((to - from) % 360) + 540) % 360) - 180;

export class Figure {
  root: Thing; body: Body | null = null; readonly sort: string; readonly high = 0;
  private stage: Stage3D; private man: Thing; readonly shadow: Underfoot; private size: number; private known = new Map<string, string>(); private parts: Set<string>;
  private face = 0; private y = 0; private lift = 0; private sink = 0; private nod = 0; private nodTo = 0; private bent = 0; private nodBack = 14; private last = ''; private lastT = 0; private calm = 9; private once = ''; private onceT = 0;
  private tool: Record<string, Thing | null> = { right: null, left: null }; private held: Record<string, string> = { right: '-', left: '-' };

  private shape: Shape; private phase = -1; private woke = true; private shed = 0; private sit = -1;
  /** He takes the shadow off the scale: on him and on it. */
  down: LiftDown | null = null;
  /** The shadow has whatever he holds: its motions, and the thing itself in ink (art/inkarms.mjs). Of a weapon that is not among them it has the motions alone. */
  copies(name: string): void {
    if (this.held.right === name) return; this.held.right = name; this.known.clear(); const files = this.shape.arms; if (!files) return;
    const arm = this.tool.right ??= this.stage.add(files[0], { parent: this.man.joint('gripR') }), line = this.line; for (const n of INKED) arm.show('ink-' + n, n === name); arm.visible = true;
    if (name === 'plumb') this.line ??= this.stage.add(files[1], { parent: this.root, visible: false }); else if (line) { line.remove(); this.line = null; }
  }
  /** How much of its weapon is there, 0 to 1. While it lifts up its hands they are empty: the weapon has run out like ink, and comes back as they go down. */
  private armed = 0;
  private bares(b: Body, dt: number, cut: Cut | null): void {
    const arm = this.tool.right; if (!arm) return;
    const bare = !!this.down || b.stance === 'dead' || (b.stance === 'act' && (b.move === 'asks' ? b.t < 4.2 : b.move === 'goes-down' || b.move === 'waits')), k = this.armed = Math.max(0, Math.min(1, this.armed + (bare ? -dt : dt) / 0.4));
    arm.scale(Math.max(0.001, k), Math.max(0.001, k * (2 - k)), Math.max(0.001, k));
    if (this.held.right === 'hand-scale') { const out = b.stance === 'act' && !!cut && cut.reach > 0 && b.t > cut.hit - 0.04 && b.t < cut.hit + 0.08; arm.show('ink-hand-scale-swung', out); arm.show('ink-hand-scale', !out); }
  }
  /** Takes the motions out of a file that has nothing but motions, for the same bones. Until then he moves as with the sword. */
  learns(file: string): void { this.man.learn(file); this.known.clear(); }
  /** Caught by a hook it is pulled over the ground, else held. */
  dragged = false;
  /** Its blow has got somebody and holds him. */
  holds = false;
  /** Metres to the wall before him and to the one behind him, looked up only while he strikes. */
  walls: readonly [number, number] = [9, 9]; private away = 0;
  /** It is the mirrored one of two. */
  get other(): boolean { return this.shape.model === this.shape.twin; }
  /** Nothing gives it away yet. */
  get still(): boolean { return !!this.shape.foe?.hides && !this.woke && !!this.body && this.body.stance === 'idle'; }
  /** How high it is drawn above the ground it belongs to. */
  get above(): number { return this.shape.foe?.rises || this.shape.foe?.ceils ? this.body?.lift ?? 0 : this.lift; }
  /** It died on its rope, and stays there. */
  private get hung(): boolean { return !!this.shape.foe?.hangs && this.phase <= 0; }
  /** It lies on the ground. */
  get flat(): boolean { const b = this.body, f = this.shape.foe?.flat, t = b ? f?.[b.stance === 'open' ? 'open' : b.move] : undefined; return !!b && b.stance !== 'idle' && t !== undefined && b.t >= t; }

  private dot: Thing | null = null;
  /** The red dot of the one he has his eye on. It lies before the chest, on the side one looks from, and goes wherever that goes. False: this one has no chest. */
  marked(v: boolean): boolean {
    if (CHESTLESS.has(this.shape.model)) return false; if (v && !this.dot) { this.dot = this.stage.add(null, { parent: this.man.joint(CHEST[this.shape.model] ?? 'chest'), face: 'viewer', scale: 1 / this.size }); this.stage.add('mark', { parent: this.dot, z: -((this.body?.r ?? 0.4) * 0.8 + 0.2) }); }
    if (this.dot && this.dot.visible !== v) this.dot.visible = v; return true;
  }

  constructor(stage: Stage3D, sort: string, shape: Shape, tall: number) {
    const { model, parts } = shape; this.shape = shape; this.stage = stage; this.sort = sort; this.size = shape.tall ? tall / shape.tall : 1; this.parts = new Set(parts);
    this.root = stage.add(null); this.root.scale(this.size); this.man = stage.add(model, { parent: this.root, y: shape.foe?.hung ?? 0 }); this.whole = new Faint(this.man, model); for (const q of shape.foe?.unseen ?? []) this.man.show(q, false); this.torn(false);
    if (shape.foe?.tosses) this.junk = JUNK.filter(([part]) => MODELS[part]).map(([part, size]) => {
      stage.model('junk-' + part, [{ kind: 'glb', name: part }], { image: sheetOf('field', part), fit: 'file' });
      return [stage.add('junk-' + part, { parent: this.man.joint('handR'), scale: size / this.size, visible: false }), stage.add('junk-' + part, { scale: size, visible: false })];
    });
    this.shadow = new Underfoot(stage);
  }
  /** What it throws: each thing once in its hand and once in the air. */
  private junk: [Thing, Thing][] = []; private next = 0; private lastToss = 9;
  private tossing(b: Body): void {
    const far = b.stance === 'act' && this.root.visible ? this.shape.foe?.tosses?.[b.move] : undefined, t = far ? b.t : -1; if (far && t < this.lastToss) this.next = (this.next + 1) % this.junk.length; this.lastToss = far ? t : 9;
    this.junk.forEach(([hand, air], i) => {
      const mine = i === this.next && t >= TAKEN, up = mine && t < GONE, flies = mine && !up && t < DOWN; if (hand.visible !== up) hand.visible = up; if (air.visible !== flies) air.visible = flies; if (!flies) return;
      const q = (t - GONE) / (DOWN - GONE), back = 0.3 + (far! - 0.3) * q; air.x = b.x - Math.sin(b.face / DEG) * back; air.z = b.z - Math.cos(b.face / DEG) * back; air.y = this.y + HANDS + 4.6 * q * (1 - q) - (HANDS - 0.1) * q; air.rx = q * 400; air.ry = b.face;
    });
  }
  private tear = false; private without = false;
  /** What it carries lies about in rags. */
  /** How far he has lain down under his slab, 0 to 1. */
  private prone = 0; private lowers = false;
  /** His feet stand on the steps and slopes that are there: `floor` gives the height at a place, near that height. */
  onGround(floor: (x: number, z: number, y: number) => number | null): void {
    this.man.feet({ legs: [['legL', 'shinL', 'footL'], ['legR', 'shinR', 'footR']], hips: 'hips', reach: 0.8, floor: (x, z) => {
      const b = this.body, y = !b || b.way !== 'ground' || b.stance === 'dead' || b.stance === 'down' ? null : floor(x, z, b.y + 0.6); if (!b || y === null) return null;
      // The toes stand before the ankle: uphill the ground is higher there, and the foot goes by them.
      const a = this.root.ry / DEG, toe = floor(x + Math.sin(a) * TOE, z + Math.cos(a) * TOE, b.y + 0.6); return toe === null ? y : y + Math.max(0, Math.min(TOE, toe - y));
    } });
  }
  /** What a foe lies down on when it dies. */
  ground: Ground | null = null; private readonly fall = new Fall(); private stabbed = false;
  /** So many times as large as it came. */
  grow(k: number): void { this.root.scale(this.size * k); }
  /** The bones of the lower legs, for what sticks to them. */
  shins(): Thing[] { return ['shinL', 'shinR'].map((n) => this.man.joint(n)); }
  private torn(on: boolean): void { const q = this.shape.foe?.swaps; if (!q) return; this.tear = on; this.man.show(q.shows, on); if (q.hides) this.man.show(q.hides, !on); }
  set visible(v: boolean) { if (this.root.visible !== v) { this.root.visible = v; this.shadow.visible = v; if (!v) for (const [, air] of this.junk) air.visible = false; } }
  get visible(): boolean { return this.root.visible; }
  wear(b: Body): void { this.body = b; this.face = b.face; this.y = b.y; this.stood = NaN; this.lift = this.shape.foe?.rises ? 0 : b.lift; this.sink = 0; if (this.shape.foe?.rises) { this.man.show(this.shape.foe.rises, true); this.root.scale(this.size); } this.last = ''; this.clasp = this.loose = this.anew = -1; this.rested = false; this.fall.clear(); this.lain = this.ran = false; this.turns = this.pivot = 0; this.once = ''; this.nod = this.bent = this.aside = 0; this.phase = -1; this.woke = false; this.shed = -1; this.top = this.hop = this.ahead = 0; this.wasTop = false; this.armed = 0; if (this.shape.foe?.falls) this.show(this.shape.foe.falls); }
  /** Struck, it leans that way by so many degrees, stays so while the blow holds both, and comes up again at the rate `back`. */
  nudge(to: number, by: number, back = 14): void { this.nod = by; this.nodTo = to; this.nodBack = back; }
  /** A clip that is seen through once as long as it does nothing else: coming down from a height, picking something up. */
  show(clip: string, up = 0): void { if (!this.man.clips.includes(FROM[clip]?.[0] ?? clip)) return; this.once = clip; this.onceT = 0; this.stoop = 9; if (clip !== 'take' || up < 0.35) return; const i = Math.max(1, STOOPS.findIndex(([y]) => y <= up)), a = STOOPS[i - 1], b = STOOPS[i]; this.stoop = a[1] + (b[1] - a[1]) * Math.max(0, Math.min(1, (a[0] - up) / (a[0] - b[0]))); }
  /** How far his hand has pulled down the rope. */
  get pulls(): number { const t = this.once === 'haul' ? this.onceT : 0; return 0.84 * Math.max(0, Math.min(1, t < 0.86 ? (t - 0.36) / 0.42 : (1.2 - t) / 0.34)); }
  /** Up to this moment the hand goes down, and back the same way. */
  private stoop = 9;
  private seen(t: number): { name: string; at: number } { const f = FROM[this.once], h = this.stoop; return f ? { name: f[0], at: f[1](t) } : { name: this.once, at: h > 1 || t < h ? t : t < h + HOLDS ? h : Math.max(0, h * 2 + HOLDS - t) }; }
  /** Down at a rest point: it stays so until it may walk again. */
  seat(): void { this.sit = 0; }
  /** The height of a seat he rides on, over what he stands on; 0: none. */
  perch = 0;
  // What is in its hand is an area's model: going only along with the body, it would count as still there in this frame, and the area could not let the model go.
  remove(): void { for (const pair of this.junk) for (const it of pair) it.remove(); if (this.shape.arms) { this.tool.right?.remove(); this.line?.remove(); this.line = this.tool.right = null; } for (const q of Object.values(this.garb)) q?.it.remove(); this.garb = {}; /* By name: what only goes with its parent stays on the stage's list for a long while, with all its motions. */ this.man.remove(); this.root.remove(); this.shadow.remove(); }

  /** What he wears, slot by slot: a piece that has a file of its own (art/wear.py) hangs on his bones in place of what his body is made with there. */
  private clad: Record<string, string> = {}; private garb: Record<string, Faint | null> = {};
  /** The files must be there. The new piece comes and the old one goes in the same frame. */
  dress(worn: Record<string, string>): void {
    for (const [slot, own] of COVERS) {
      const file = MODELS['wear-' + worn[slot]] ? 'wear-' + worn[slot] : ''; if (this.clad[slot] === file) continue; this.clad[slot] = file;
      const old = this.garb[slot]; this.garb[slot] = file ? this.faded(this.stage.add(file, { on: this.man }), file) : null; old?.it.remove(); this.whole.show(own, !file);
    }
  }

  /** The same things as their files know them: they grow faint together when the eye is close behind him. */
  private whole: Faint; private in: Record<string, Faint | null> = { right: null, left: null }; private thrown: Faint | null = null; private step = 0;
  private faded(it: Thing, model: string): Faint { const f = new Faint(it, model); f.at(this.step); return f; }
  faint(step: number): void { if (step === this.step) return; this.step = step; for (const f of [this.whole, this.in.right, this.in.left, this.thrown, this.flask?.belt, this.flask?.hand, ...Object.values(this.garb)]) f?.at(step); }

  hold(right: string, left: string): void {
    for (const [side, name] of [['right', right], ['left', left]] as const) {
      if (this.held[side] === name) continue; this.held[side] = name; if (side === 'right') { this.known.clear(); this.line?.remove(); this.line = null; } this.tool[side]?.remove(); this.tool[side] = null; this.in[side] = null; if (side === 'left') this.plate = null;
      const mesh = side === 'right' ? 'sword' : 'shield', own = OWN[name] === mesh && this.parts.has(mesh); if (this.parts.has(mesh)) this.whole.show(mesh, own);
      const blocks = TOOLS[name] ?? []; if (own || (!blocks.length && !MODELS['held-' + name])) continue;
      // In the hand the blade runs along the bone's y. The painted weapons are made that way, the blocks point along z.
      const tool = MODELS['held-' + name] ? 'held-' + name : 'tool-' + name; if (tool.startsWith('tool-')) this.stage.model(tool, inked(blocks));
      if (side === 'right') this.tool.right = this.stage.add(tool, { parent: this.man.joint('gripR'), rx: tool.startsWith('held-') ? 0 : -90 }), this.in.right = this.faded(this.tool.right, tool), this.string(tool);
      else { const hung = this.tool.left = this.stage.add(null, { parent: this.man.joint('gripL') }); this.plate = this.stage.add(tool, { parent: hung }); this.in.left = this.faded(this.plate, tool); this.bear(); this.spread(false, true); if (name === 'casement') this.in.left.show('shards', false); }
    }
  }

  /** The bob on its line, thrown: a second one that hangs on the root of the body and plays the clip of the same name. In between it is wound up in the hand. */
  private line: Thing | null = null;
  private string(tool: string): void { const hand = this.in.right; this.thrown = null; if (tool !== 'held-plumb' || !hand) return; hand.show('line', false); hand.show('bob', false); const l = this.line = this.stage.add(tool, { parent: this.root, visible: false }); this.thrown = this.faded(l, tool); this.thrown.show('held', false); }
  private swing(clip: string, t: number, anew: boolean): void {
    const l = this.line; if (!l) return; const flies = l.clips.includes(clip); if (l.visible !== flies) { l.visible = flies; this.tool.right!.visible = !flies; }
    if (flies) { l.play(clip, { loop: false, fade: 0, restart: anew, flow: false }); l.speed = 0; l.time = t; }
  }

  /** What his weapon shows of its state: whether there is lead in the ladle, whether the iron is hot, whether the noose is on the spool, whether the mould has the print of a blow, and the pan of the scale, which stands out straight while it strikes. */
  tend(full: boolean, hot: boolean, cut: Cut | null, printed = false): void {
    if (this.held.left === 'half-mold' && MODELS['held-half-mold']) this.in.left?.show('print', printed);
    const t = this.in.right, b = this.body; if (!t || !b || !MODELS['held-' + this.held.right]) return;
    if (this.held.right === 'ladle') t.show('lead', full);
    if (this.held.right === 'smoothing-iron') t.show('sole', hot);
    if (this.held.right === 'rope-spool') t.show('end', !(b.stance === 'act' && b.move === 'heavy' && flown(b.t) >= 0));
    if (this.held.right === 'hand-scale') { const out = b.stance === 'act' && !!cut && cut.reach > 0 && b.t > cut.hit - 0.04 && b.t < cut.hit + 0.08; t.show('swung', out); t.show('still', !out); }
  }
  /** An umbrella is open only while he holds it up. */
  private wide = false;
  private spread(on: boolean, anew = false): void { if (this.held.left !== 'umbrella' || !this.in.left || (on === this.wide && !anew)) return; this.wide = on; this.in.left.show('open', on); this.in.left.show('closed', !on); }

  /** Whether the file has a clip for each of these moves, in one of its phases. */
  can(moves: string[]): boolean { const has = this.man.clips, heads = ['', ...(this.shape.foe?.phases ?? []).map((p) => p.prefix)]; const q = this.shape.foe; return moves.every((m) => q?.never?.includes(m) || heads.some((h) => has.includes(h + (q?.as?.[m] ?? m)))); }

  /** From which second of its move on it sets down whom it has carried off; -1 as long as it has carried nobody. */
  private hauls = -1;
  /** The move it has just been in. */
  private cut = '';
  /** It has become another one, and still has to come up as that. */
  private forms = false;
  /** It lay on the ground before it died. */
  private lain = false;
  private flask: { belt: Faint; hand: Faint } | null = null;
  /** It is the bottle that he is given just now. */
  given = false;
  /** What hangs at his belt: a bottle with something in it, an empty one, or null as long as he has none. */
  bottle(full: boolean | null): void {
    if (full === null) { if (this.flask) { this.flask.belt.it.remove(); this.flask.hand.it.remove(); this.flask = null; } return; }
    const add = (joint: string, at: object): Faint => this.faded(this.stage.add('held-flask', { parent: this.man.joint(joint), ...at }), 'held-flask'), f = this.flask ??= { belt: add('skirtB', BELT), hand: add('gripL', FINGERS) };
    const b = this.body, sips = !!b && b.stance === 'act' && b.move === 'drink' && b.t > SIP[0] && b.t < SIP[1], gets = this.once === 'receive' && this.given, held = sips || (gets && this.onceT > 0.6 && this.onceT < 1.1);
    // The last sip is still in it until it is back at the belt.
    const wet = full || (!!b && b.stance === 'act' && b.move === 'drink');
    for (const [q, cord, on] of [[f.belt, '-cord', !held && !(gets && this.onceT <= 0.6)], [f.hand, '', held]] as const) { q.it.visible = on; for (const c of ['', '-cord']) { q.show('full' + c, c === cord && wet); q.show('dry' + c, c === cord && !wet); } }
  }
  private pushed = 0; private bears = [...BENT]; private plate: Thing | null = null;
  private bear(): void { const t = this.tool.left, b = this.bears; if (t && this.plate) { t.rx = b[0]; t.rz = b[2]; this.plate.ry = b[1]; const at = PUSHED[this.held.left] ?? PUSH, k = this.pushed; t.x = at[0] * k; t.y = at[1] * k; t.z = at[2] * k; } }

  private clip(name: string): string {
    let c = this.known.get(name); if (c !== undefined) return c;
    // With another weapon first its own clip: maul-light1, pole-guard. Such a clip keeps the times of its move in content/blows.ts by itself.
    c = this.held.right + '-' + name; if (this.man.clips.includes(c)) { this.known.set(name, c); return c; }
    // Then that of its kind. A blow with times of its own is drawn out to them or pressed together, see along().
    c = LENT[this.held.right]?.[name] ?? KIN[this.held.right] + '-' + name; if (this.man.clips.includes(c)) { this.known.set(name, c); return c; }
    if (name.startsWith('roll-') && !LENT[this.held.right]?.[name]) { c = (KIN[this.held.right] ?? this.held.right) + '-roll'; if (this.man.clips.includes(c)) { this.known.set(name, c); return c; } }
    c = name; for (let i = 0; i < 6 && !this.man.clips.includes(c); i++) c = ELSE[c] ?? 'ready';
    if (!this.man.clips.includes(c)) c = this.man.clips[0]; this.known.set(name, c); return c;
  }
  /** Which clip, and at which of its moments; without one it runs by itself at `speed`. */
  private which(b: Body, cut: Cut | null, busy: string, v: number): { name: string; at?: number; speed?: number } {
    if (this.down) { const { t, pace } = this.down; if (b.sort !== 'hero') return this.down.carried?.stands ? { name: 'ready', speed: 1 } : { name: 'waits', at: b.t % 5 }; return t >= 0 ? { name: 'lifts', at: t } : Math.abs(pace) > 0.15 ? { name: pace > 0 ? 'walk' : 'back', speed: Math.abs(pace) / 1.6 } : { name: 'ready', speed: 1 }; }
    if (b.stance === 'dead') return { name: 'die', at: b.t };
    // Flat on the ground under his slab.
    if (this.prone > 0 && this.man.clips.includes('slab-lie')) return this.prone < 1 ? this.lowers ? { name: 'slab-down', at: this.prone * 0.3 } : { name: 'slab-up', at: (1 - this.prone) * 0.3 } : b.move === 'guard-hit' && b.stance !== 'idle' && b.t < 0.35 ? { name: 'slab-hit', at: b.t } : { name: 'slab-lie', speed: 1 };
    if (this.prone > 0) return { name: 'down', at: this.prone * LAIN };
    // Under an umbrella he hangs still.
    if (b.way === 'fall') return b.guard ? { name: 'glide', speed: 0.5 } : { name: 'fall', speed: 1 };
    // Hands and feet go with the rungs, up and down.
    if (b.way === 'climb' && b.over !== undefined && this.man.clips.includes('climb-off')) return { name: 'climb-off', at: b.over };
    if (b.way === 'climb') return { name: 'climb', at: (((b.y / RISE) % 1) + 1) % 1 * ROUND };
    if (this.perch) return { name: 'rest', speed: 1 };
    if (b.way === 'still' && this.sit >= 0) return this.sit < SIT ? { name: 'sit-down', at: this.sit } : { name: 'rest', speed: 1 };
    if (b.way === 'still' && b.move !== 'caught') return { name: 'ready', speed: 1 };
    if (b.stance === 'act') {
      if (busy === 'roll') {
        if (b.move === 'backstep') return { name: 'backstep', at: b.t };
        const name = ROLLS[Math.min(2, b.load)], clip = this.clip(name).endsWith('-roll') ? 'roll' : name; return { name, at: evened(clip, b.t / GRADES[b.load] * LONG[clip]) };
      }
      // The shadow sits on the scale until he lifts it.
      if (b.move === 'waits') return { name: 'waits', at: b.t % 5 };
      return { name: b.move, at: this.along(b.move, b.t, cut) };
    }
    if (b.stance === 'open') return { name: 'guard-broken', at: b.t };
    if (b.stance === 'down') return { name: b.move === 'rise' ? 'rise' : 'down', at: b.t };
    if (b.stance === 'hurt' && b.move === 'caught') return { name: this.dragged ? 'dragged' : 'caught', at: b.t % (this.dragged ? 0.8 : 1.2) };
    if (b.stance === 'hurt') return { name: ELSE[b.move] ? b.move : 'hurt', at: b.t };
    if (v < 0.3) return { name: b.guard ? 'guard' : this.calm > 5 && b.sort === 'hero' ? 'idle' : 'ready', speed: 1 };
    const a = way(b.face, Math.atan2(b.vx, b.vz) * DEG), side = Math.abs(a);
    const jogs = !b.guard && v > JOGS && this.man.clips.includes('jogL'), name = side > 130 ? (jogs ? 'jog-back' : 'back') : side > 50 ? (jogs ? 'jog' : 'strafe') + (a > 0 ? 'R' : 'L') : b.guard ? 'guard-walk' : v < 2.8 ? 'walk' : v < 5.6 ? 'jog' : 'run';
    return { name, speed: v / this.size / (PACE[this.clip(name)] ?? PACE[name] ?? 4.4) };
  }
  /** How far the body is turned off its face into the way it goes, and whether it goes backwards. */
  private aside = 0; private backs = false;
  /** It steps to its right (1) or left (-1) with a clip made for that, `<walk>-right` and `-left`; 0 without one. */
  private flank = 0;
  /** Its feet go with the way it goes, as far as one clip lets them. Gives how much of its speed is along its feet, below 0 for backwards. */
  private gait(b: Body, v: number, dt: number): number {
    const q = this.shape.foe; if (q?.rises) return 1; let to = 0, along = 1;
    if (!q) {
      if (v > 0.3 && b.stance === 'idle' && b.way === 'ground') { const a = way(b.face, Math.atan2(b.vx, b.vz) * DEG), side = Math.abs(a), most = b.guard ? SHIELDED : BETWEEN; to = Math.max(-most, Math.min(most, way(side > 130 ? 180 : side > 50 ? 90 * Math.sign(a) : 0, a))); }
      this.aside += (to - this.aside) * (1 - Math.exp(-(b.stance === 'idle' ? 10 : 20) * dt)); return 1;
    }
    if (v > 0.3 && b.stance === 'idle') {
      const a = way(b.face, Math.atan2(b.vx, b.vz) * DEG), side = Math.abs(a), w = this.treads(b, ''); this.flank = w && q.pace[w + '-left'] && this.man.clips.includes(w + '-left') && side > (this.flank ? 45 : 60) && side < (this.flank ? 140 : 125) ? Math.sign(a) : 0;
      this.backs = !this.flank && side > (this.backs ? 75 : 105); const off = this.flank ? way(90 * this.flank, a) : this.backs ? way(180, a) : a;
      const most = b.r > 0.7 ? BROAD : ASIDE; to = Math.max(-most, Math.min(most, off)); along = Math.max(0.4, Math.cos((off - to) / DEG)) * (this.backs ? -1 : 1);
    } else { this.backs = false; this.flank = 0; }
    // Before a blow it is straight again long before the edge comes.
    this.aside += (to - this.aside) * (1 - Math.exp(-(b.stance === 'idle' ? 4 : 16) * dt)); return along;
  }
  /** Seconds it has held somebody by a clock of its own, seconds since it let go, seconds since it came up again; whether it lies under what was laid before it. All -1 or false when not. */
  private clasp = -1; private loose = -1; private anew = -1; private rested = false; private held2 = '';
  /** What goes on longer than the rules say what it does: a hold, coming up again from the dead, rest. */
  private lasts(b: Body, q: NonNullable<Shape['foe']>, dt: number, v: number): { name: string; at?: number; speed?: number } | null {
    const has = this.man.clips;
    if (b.stance === 'dead') { this.clasp = this.loose = -1; this.anew = has.includes('again') ? 0 : -1; this.rested = false; return null; }
    if (this.anew >= 0) { this.sink = 0; this.anew += dt; if (this.anew < 3 && b.stance !== 'act' && b.stance !== 'hurt' && v < 0.3) return { name: 'again', at: this.anew }; this.anew = -1; }
    if (b.stance === 'act' && b.move === 'settles') this.rested = true; else if (this.rested && b.stance !== 'idle') this.rested = false;
    if (this.rested && b.stance === 'idle') return has.includes('settled') ? { name: 'settled', speed: 1 } : { name: 'settles', at: 99 };
    const c = b.stance === 'act' ? q.clasps?.[b.move] : undefined;
    if (this.clasp < 0 && c && this.holds && b.t >= c[0] - 0.2) { this.clasp = 0; this.held2 = b.move; this.loose = -1; }
    if (this.clasp >= 0) { if (this.holds && (b.stance === 'idle' || (b.stance === 'act' && b.move === this.held2))) { this.clasp += dt; return { name: this.held2 + '-hold', at: this.clasp }; } this.clasp = -1; this.loose = 0; }
    if (this.loose >= 0) { this.loose += dt; const back = this.held2 + '-back', on = has.includes(back), end = on ? 1.8 : 0.6; if (this.loose < end && (b.stance === 'idle' || (b.stance === 'act' && b.move === this.held2)) && v < 0.3) return on ? { name: back, at: this.loose } : { name: this.held2, at: q.clasps![this.held2][1] + this.loose }; this.loose = -1; }
    return null;
  }
  /** How far up the ceiling is, where its root is on the way from the one ground to the other, and how much of that is left. */
  private top = 0; private wasTop = false; private hopFrom = 0; private hopLong = 0.2; private hop = 0; private ahead = 0;
  /** One of the ceiling: what it does up there, and below only because it has to. */
  private climbs(b: Body, v: number): { name: string; at?: number; speed?: number } | null {
    const pace = this.shape.foe!.pace;
    if (b.stance === 'act') return b.move !== 'climb' ? null : b.t < 1 ? { name: 'climb', at: b.t } : { name: 'arrives', at: b.t - 1 };
    if (b.stance === 'down' && b.move !== 'killed' && b.move !== 'stabbed') return { name: 'open', at: 99 };
    if (b.stance === 'hurt' && b.move !== 'killed' && b.move !== 'stabbed') return b.lift < 1 ? { name: 'open', at: b.t } : { name: 'hurt', at: b.t };
    if (b.stance !== 'idle' || b.lift >= 0.6) return b.stance !== 'idle' ? null : v > 0.3 ? { name: 'crawls', speed: v / pace.crawls } : { name: 'clings', speed: 1 };
    return b.lift > 0.1 ? { name: 'cling', speed: 1 } : v > 0.1 ? { name: 'creeps', speed: v / pace.creeps } : { name: 'creeps', at: 0 };
  }
  /** The same for a foe. What it has no clip for yet it does standing. */
  private beast(b: Body, m: Mood, v: number, along: number): { name: string; at?: number; speed?: number; chore?: boolean } {
    const q = this.shape.foe!, list = q.phases; let n = Math.min(m.phase, (list?.length ?? 1) - 1); const a = list?.[n]?.after;
    if (a && b.stance === 'act' && b.move === a[0] && b.t < a[1]) n--;
    if (list && n !== this.phase) { this.forms = this.phase >= 0 && this.man.clips.includes('form' + (list[n].suffix ?? '')); this.phase = n; list.forEach((p, i) => { if (p.show) this.man.show(p.show, i === n); }); }
    const s = list?.[n], own = (c: string): string => { const has = this.man.clips, w = (s?.prefix ?? '') + c + (s?.suffix ?? ''); return has.includes(w) ? w : has.includes(c) ? c : s && has.includes(s.walk) && n ? s.walk : 'idle'; };
    // One that lay already when it died does not stand up first to fall: what flies away is lifted off the ground slowly, the rest goes on from the end of its fall.
    // One with no such clip for the state it is in falls as when it is stabbed.
    if (b.stance === 'dead') return { name: [own('die'), own('killed')].find((c) => /(die|killed)2?$/.test(c)) ?? own('die'), at: b.t + (this.lain && !q.rises ? entry(b, this.stabbed) : 0) }; this.stabbed = b.move === 'killed' || b.move === 'stabbed'; this.lain = b.stance === 'open' || b.stance === 'down' || b.move === 'killed' || b.move === 'stabbed';
    const h = this.holds && b.stance === 'act' ? q.held?.[b.move] : undefined; if (h && b.t >= h[0] && b.t < h[1]) return { name: own(b.move + '-hold'), at: b.t - h[0] };
    // It runs off with whom it has caught in its hands and sets him down where it stops.
    const far = b.stance === 'act' ? q.carries?.[b.move] : undefined, load = own(b.move + '-carry');
    if (!far || b.t < 0.5 || !load.endsWith('-carry')) this.hauls = -1;
    else if (this.holds) { if (v > 1) { this.hauls = b.t; return { name: load, speed: v / far }; } if (this.hauls >= 0) return { name: own(b.move + '-set'), at: 0 }; }
    else if (this.hauls >= 0) { this.hauls = Math.min(this.hauls, b.t); return { name: own(b.move + '-set'), at: b.t - this.hauls }; }
    if (b.stance === 'act') { this.cut = b.move; return { name: own(q.as?.[b.move] ?? b.move), at: b.t }; }
    if (b.stance === 'open') return { name: own('open'), at: b.t };
    const c = q.broken?.[this.cut]; if (c && b.stance === 'hurt' && (!c[1] || b.move === c[1])) return { name: own(c[0]), at: b.t }; if (b.stance === 'idle') this.cut = '';
    if (b.stance === 'hurt' && b.move === 'clang' && this.man.clips.includes('clang')) return { name: 'clang', at: b.t };
    if (b.stance === 'hurt' || b.stance === 'down') return { name: own(b.move === 'stabbed' ? 'killed' : b.move === 'killed' || b.move === 'rise' ? b.move : 'hurt'), at: b.t };
    if (v <= 0.3 && !m.awake && m.pose && this.man.clips.includes(m.pose)) { const long = q.turns?.[m.pose]; return long && m.now !== undefined ? { name: m.pose, at: (m.now + (b.id % 2) * long / 2) % long } : { name: m.pose, speed: 1 }; }
    const small = this.idles >= 0 ? this.small(q.chore!) : null; if (small) return small;
    if (v <= 0.3 && q.hauls && m.hauls) return { name: q.hauls, speed: 1 }; if (v <= 0.3 && q.dozes && !m.awake) return { name: q.dozes[0], speed: 1 }; if (v <= 0.3 && q.aware && m.awake) return { name: q.aware, speed: 1 };
    if (v <= 0.3) return { name: s?.idle ?? q.stands ?? (m.awake ? own('idle') : [m.pose, q.ear, 'weigh', 'wait'].find((c) => c && this.man.clips.includes(c)) ?? own('idle')), speed: 1 };
    const walk = own(q.runs && v >= q.runs[1] ? q.runs[0] : s?.walk ?? 'walk'), aside = walk + (this.flank > 0 ? '-right' : '-left'); if (this.flank && q.pace[aside]) return { name: aside, speed: v / q.pace[aside] * along };
    return { name: walk, speed: v / (q.pace[walk] ?? 1.6) * (walk.endsWith('fly') ? 1 : along) };
  }
  /** How long it has stood and seen nobody, or -1. Only what is seen: the rules go by nothing of it. */
  private idles = -1;
  /** Seconds left in which it leaves its small occupation softly. */
  private leaves = 0;
  /** Its small occupation, when it is time for it: first it stands for a while, then it does it. */
  private small(c: NonNullable<NonNullable<Shape['foe']>['chore']>): { name: string; at: number; chore: true } | null {
    const pace = c.pace ?? 1, long = c.to / pace * (c.back ? 2 : 1), t = this.idles % (c.every + long) - c.every;
    return t < 0 || !this.man.clips.includes(c.does) ? null : { name: c.does, at: c.back ? c.to * Math.sin(t / long * Math.PI) ** 2 : t * pace, chore: true };
  }
  /** How fast it turns on the spot, how long it still takes steps for it, and whether the last clip ran by itself. */
  private swayed = 0; private calms = 0; private turns = 0; private spin = 0; private pivot = 0; private ran = false; private longs = new Map<string, number>();
  /** The clip whose steps it takes while it turns standing, if it stands on feet of its own. */
  private treads(b: Body, name: string): string {
    const q = this.shape.foe; if (!q) return name === 'guard' ? 'guard-walk' : name === 'ready' || name === 'idle' ? 'walk' : '';
    if (q.rises || b.lift > 0.05 || this.hung) return ''; const s = q.phases?.[Math.max(0, this.phase)], c = (s?.prefix ?? '') + (s?.walk ?? 'walk') + (s?.suffix ?? ''), w = this.man.clips.includes(c) ? c : s?.walk ?? 'walk'; return this.man.clips.includes(w) && q.pace[w] ? w : '';
  }
  /** A clip that has just begun to run by itself: steps go on from the last ones, and of those that stand about no two breathe together. */
  private enter(b: Body, name: string, from: string, at: number, still: boolean): void {
    const m = this.man, clip = m.clip; let long = this.longs.get(clip); if (long === undefined) { m.time = 1e3; long = m.time; m.time = 0; this.longs.set(clip, long); }
    const q = this.shape.foe, was = this.longs.get(from) ?? 0, a = q ? 0 : AHEAD[this.last], c = q ? 0 : AHEAD[name];
    if (this.ran && was > 0 && a !== undefined && c !== undefined && (!q || (q.pace[from] && q.pace[clip]))) m.time = (((at / was - a + c) % 1) + 1) % 1 * long;
    else if (q && still) m.time = (b.id * 0.382) % 1 * long;
  }
  /** One that floats lies on the ground in these, and its clips are made so. */
  private lies(b: Body): boolean { return b.stance === 'dead' || b.stance === 'open' || (b.stance === 'down' && b.move !== 'rise') || (b.stance === 'act' && ((b.move === 'drop' && b.t > 1.55) || (b.move === 'retch' && b.t < 2.6))); }
  /** The moment of the clip that belongs to second t of the rules: hit to hit, miss to miss, the rest drawn out if the move is longer. */
  private along(move: string, t: number, cut: Cut | null): number {
    if (move === 'toss' && !this.clip(move).endsWith(move)) return t < 0.3 ? t / 0.3 * 0.4 : t + 0.1;
    const m = MARKS[this.clip(move)]; if (!cut || !m || !(cut.reach > 0)) return t;
    if (t < cut.hit) return t / cut.hit * m[0];
    if (t < cut.miss) return m[0] + (t - cut.hit) / Math.max(0.01, cut.miss - cut.hit) * (m[1] - m[0]);
    // A heavier thing takes longer to come back than the clip.
    return Math.min(m[2], m[1] + (t - cut.miss) * Math.min(1, (m[2] - m[1]) / Math.max(0.01, cut.free - cut.miss)));
  }

  private from: readonly [number, number] | null = null; private fromT = 0; private lost = 0; private blocked = 0;
  /** How fast he really gets on, metres a second. One who runs against a wall gets nowhere, and his legs do not run on. Looked at over a tenth of a second: the rules go in steps of their own. */
  private gets(b: Body, v: number, dt: number): number {
    if (this.shape.foe) return v; if (b.way !== 'ground' || b.stance !== 'idle' || v < 0.3) { this.from = null; this.blocked = 0; }
    else if (!this.from) { this.from = [b.x, b.z]; this.fromT = 0; }
    else if ((this.fromT += dt) >= 0.1) { const real = Math.hypot(b.x - this.from[0], b.z - this.from[1]) / this.fromT; this.blocked = real < v * 0.6 ? 1 - real / v : 0; this.from = [b.x, b.z]; this.fromT = 0; }
    this.lost += (this.blocked - this.lost) * (1 - Math.exp(-12 * dt)); return v * (1 - this.lost);
  }
  /** How high the ground under it was a frame ago. */
  private stood = NaN;
  update(dt: number, cut: Cut | null, busy = '', mood: Mood = CALM): void {
    const b = this.body; if (!b) return; const go = b.stop <= 0, v = this.gets(b, Math.hypot(b.vx, b.vz), go ? dt : 0), rolls = busy === 'roll' && b.stance === 'act';
    if (b.stance === 'idle' && !b.target) this.calm += dt; else this.calm = 0;
    // The rules let him cover himself the moment he lies: he goes down before that, as soon as he holds it up.
    this.lowers = !!b.lying || (!!b.guard && this.held.left === 'paving-shield'); this.prone = Math.max(0, Math.min(1, this.prone + (this.lowers ? dt : -dt) / 0.3));
    const along = go ? this.gait(b, v, dt) : 1;
    if (go) {
      const face = rolls && v > 0.5 && b.move !== 'backstep' ? Math.atan2(b.vx, b.vz) * DEG : b.face;
      const by = this.shape.foe?.fixed ? way(this.face, mood.home ?? this.face) : way(this.face, face) * (rolls ? 1 : 1 - Math.exp(-22 * dt)); this.face += by; if (dt > 0) { const k = 1 - Math.exp(-12 * dt); this.turns += (Math.abs(by) / dt - this.turns) * k; this.spin += (by / dt - this.spin) * k; } this.lift += ((this.shape.foe && (this.shape.foe.rises || this.lies(b)) && !this.hung ? 0 : b.lift) - this.lift) * (1 - Math.exp(-(b.move === 'drop' ? 14 : 5) * dt));
      this.y = b.way !== 'ground' || Math.abs(b.y - this.y) > 0.8 ? b.y : after(this.y, this.stood, b.y, 18, dt); this.stood = b.y;
    }
    const over = this.shape.foe?.gone; if (over) { const at = over.from[b.stance === 'dead' ? 'die' : b.stance === 'act' ? b.move : ''], off = at !== undefined && b.t >= at; if (off !== this.without) { this.without = off; this.man.show(over.mesh, !off); } }
    if (this.junk.length) this.tossing(b); const rent = this.shape.foe?.swaps, on = !!rent && b.stance === 'act' && b.move === rent.move && b.t < rent.until; if (rent && on !== this.tear) this.torn(on);
    if (b.way !== 'still') { if (this.sit > SIT && b.way === 'ground' && b.stance === 'idle') this.show('get-up'); this.sit = -1; } else if (this.sit >= 0) this.sit += dt;
    // No two begin together.
    const chore = this.shape.foe?.chore; this.idles = !chore || mood.awake || v > 0.3 || b.stance !== 'idle' || FIRST.test(b.key ?? '') ? -1 : this.idles < 0 ? (b.id * 0.382) % 1 * Math.max(0, chore.every - 1) : this.idles + (go ? dt : 0);
    let w: { name: string; at?: number; speed?: number; chore?: boolean } = this.shape.foe ? this.lasts(b, this.shape.foe, go ? dt : 0, v) ?? (this.shape.foe.ceils ? this.climbs(b, v) : null) ?? this.beast(b, mood, v, along) : this.which(b, cut, busy, v);
    if (this.once && (b.stance !== 'idle' || (b.way !== 'ground' && !(b.way === 'still' && this.sit < 0 && this.once === 'receive')) || (this.stoop < 1 && this.onceT > this.stoop * 2 + HOLDS) || (v > 1 && !this.once.startsWith('form')) || (this.onceT += dt) > (((this.once === 'notice' || this.once === this.shape.foe?.dozes?.[1]) && this.shape.foe?.notice) || ONCE[this.once]))) this.once = '';
    // Whom it sees it turns up its head to, unless it strikes at once.
    if (this.shape.foe) { if (mood.awake && !this.woke && this.man.clips.includes('notice') && b.stance === 'idle' && (w.name !== 'lies' || this.shape.model === 'unsettled') && (!this.shape.foe.ceils || b.lift >= 0.6)) this.show(this.shape.foe.dozes?.[1] ?? 'notice'); else if (this.shed >= 0 && mood.shed > this.shed && !mood.phase) this.show('shed'); this.woke = mood.awake; this.shed = mood.shed; }
    if (this.forms && b.stance === 'idle') { this.forms = false; this.show('form' + (this.shape.foe?.phases?.[this.phase]?.suffix ?? '')); }
    if (this.once) w = this.seen(this.onceT);
    if (this.shape.foe?.ceils) {
      if (mood.roof) this.top = mood.roof; else if (!this.top) this.top = b.lift + 1.1; const up = UPSIDE.has(w.name), leaps = w.name === 'leap', t = w.at ?? 0;
      // Hanging down it is behind its hands and feet: it is drawn so far ahead that it reaches the one below it. The leap begins up there, its hands on the ceiling, and comes down by itself.
      const to = up ? this.top : leaps ? (this.top - 1.31 - 0.64 * Math.min(1, t / 0.3)) * Math.min(1, Math.max(0, (0.95 - t) / 0.33)) : 0, ahead = up ? (w.name === 'drop-hold' ? 0.7 + 0.6 * Math.min(1, t / 0.5) : 0.7) : 0;
      if (up !== this.wasTop) { this.wasTop = up; this.hopFrom = this.lift; this.hopLong = up || leaps ? 0.2 : 0.28; this.hop = this.last ? 1 : 0; }
      this.lift = to + (this.hopFrom - to) * this.hop; this.ahead += (ahead - this.ahead) * (this.last ? 1 - Math.exp(-12 * (go ? dt : 0)) : 1); if (go) this.hop = Math.max(0, this.hop - dt / this.hopLong);
    }
    const foe = !!this.shape.foe, still = v <= 0.3 && b.stance === 'idle' && b.way === 'ground' && w.at === undefined, part = this.shape.foe?.phases?.[Math.max(0, this.phase)], own = foe ? [(part?.prefix ?? '') + 'turn' + (part?.suffix ?? ''), 'turn'].find((c) => this.man.clips.includes(c)) : undefined, foot = !still ? '' : own ?? this.treads(b, w.name); this.pivot = !foot ? 0 : this.turns > PIVOT ? STEPS : Math.max(0, this.pivot - dt);
    // Nobody turns like a top: the feet go along, as fast as the rim of the body does.
    // One that sits has a clip for it, to its left at 60 degrees a second; backwards it is the other way.
    if (this.pivot > 0) w = own ? { name: own, speed: this.spin / 60 } : { name: foot, speed: Math.max(0.5, Math.min(1.1, this.turns / DEG * b.r * 1.5 / ((this.shape.foe?.pace ?? PACE)[foot] ?? 1.6))) };
    const clip = this.shape.foe ? w.name : this.clip(w.name), timed = w.at !== undefined, anew = timed && b.way !== 'climb' && (w.name !== this.last || (!w.chore && !(this.once && this.onceT > 0.03) && (w.at as number) < this.lastT - 0.05));
    const from = this.man.clip, at = this.man.time;
    // Who takes long strides gets into them more slowly while it turns: at full length on the spot they look like the start of a blow.
    // Into a blow it goes at once, as its times ask; out of one, and to what is only seen, it takes its time.
    this.leaves = w.chore ? 0.3 : this.leaves - dt; const fade = w.chore ? 0.35 : this.leaves > 0 && b.stance === 'idle' ? 0.25 : this.hop > 0 ? this.hopLong : b.stance === 'dead' && this.lain ? (this.shape.foe?.rises ? 0.8 : 0.35) : timed ? (b.stance === 'act' && !rolls ? (foe && this.ran ? 0.15 : 0.09) : foe && (this.once || b.stance === 'dead' || b.stance === 'open') || (!foe && this.once && this.once !== 'land') ? 0.14 : w.name === 'climb' ? 0.2 : rolls ? 0.08 : 0.05) : this.pivot > 0 ? (foe ? Math.max(0.6, Math.min(2, (this.shape.foe!.pace[foot] ?? 1) * 0.55)) : 0.6) : still ? 0.3 : foe && !this.ran ? 0.28 : 0.18;
    this.man.play(clip, { loop: !timed, fade, restart: anew, flow: !timed }); if (!timed && clip !== from) this.enter(b, w.name, from, at, still); this.ran = !timed;
    const pace = w.speed ?? 1; this.man.speed = timed || !go ? 0 : Math.max(0.4, Math.min(QUICK.includes(w.name) ? 2 : 1.7, Math.abs(pace))) * (pace < 0 ? -1 : 1);
    if (this.plate) { this.spread(b.guard || (b.stance === 'hurt' && b.move === 'guard-hit')); const to = BEARING[this.shape.foe ? clip : w.name] ?? BENT, k = 1 - Math.exp(-14 * dt); const sips = !this.shape.foe && w.name === 'drink'; this.pushed += ((sips ? 1 : 0) - this.pushed) * k; const away = sips && this.held.left === 'umbrella'; if (this.plate.visible === away) this.plate.visible = !away; this.bears = this.bears.map((q, i) => q + (to[i] - q) * k); this.bear(); }
    if (foe && b.stance === 'idle' && !mood.awake && !this.once) { if (chore && this.idles >= 0) doing.set(b, { clip: chore.does, t: this.idles % (chore.every + chore.to / (chore.pace ?? 1) * (chore.back ? 2 : 1)) }); else if (!timed) doing.set(b, { clip, t: this.man.time }); }
    if (timed) this.man.time = w.at as number; this.swing(timed && !w.chore ? clip : '', w.at ?? 0, anew); this.last = w.name; this.lastT = w.at ?? 0;
    if (b.stance === 'dead' && !this.hung && b.sort !== 'hero' && b.t > (this.shape.foe?.die ?? 2.6)) { const up = this.shape.foe?.rises; if (up && !this.sink) this.man.show(up, false); this.sink = Math.min(1, this.sink + dt * 0.5); if (up) this.root.scale(Math.max(0.01, this.size * (1 - this.sink))); }
    // He leans far into a blow. Close before a wall he is drawn a little further back, so that his head does not go into the stone; the rules know nothing of it.
    const lean = b.stance === 'act' && cut && busy === 'swing' ? Math.max(0, Math.min((b.move === 'heavy' ? 1.1 : 0.85) - this.walls[0], this.walls[1] - 0.4, 0.7)) : 0; if (go) this.away += (lean - this.away) * (1 - Math.exp(-(lean > this.away ? 9 : 5) * dt));
    const r = this.root; r.x = b.x + Math.sin(b.face / DEG) * (this.ahead - this.away); r.z = b.z + Math.cos(b.face / DEG) * (this.ahead - this.away); r.y = this.y + this.perch + this.lift - (this.shape.foe?.rises ? 0 : this.sink * 1.2 * this.size); r.ry = this.face + this.aside;
    if (go) this.nod *= Math.exp(-this.nodBack * dt); this.bent += (this.nod - this.bent) * (1 - Math.exp(-45 * dt)); const push = (this.nodTo - this.face) / DEG; r.rx = this.bent * Math.cos(push); r.rz = -this.bent * Math.sin(push);
    // One whose clip stands like a post sways a little, each in its own time.
    const sways = this.shape.foe?.sways; if (sways) { if (go && b.stance === 'idle') this.swayed += dt; const s = this.swayed + b.id * 1.7; this.calms += ((still ? 1 : 0) - this.calms) * (1 - Math.exp(-4 * dt)); r.rx += Math.sin(s * 1.3) * sways * this.calms; r.rz += Math.sin(s * 0.83 + 1) * sways * this.calms; }
    const fall = b.stance === 'dead' && foe && this.ground && !this.hung ? this.fall : null; if (fall) { fall.update(go ? dt : 0, this.ground!, b, w.at ?? b.t, this.sink); const q = fall.now; r.x += q.x; r.y += q.y; r.z += q.z; r.rx += q.rx; r.rz += q.rz; }
    const mv = cut as (Cut & { aloft?: readonly [number, number] }) | null;
    // What comes down from above shows its place on the ground, larger and larger.
    const up = b.stance === 'act' && mv?.aloft && b.t < mv.hit + 0.05 ? Math.max(0, Math.min(1, b.t / mv.hit)) : -1, q = this.shadow, wide = up >= 0 && mv ? b.r + (mv.reach - b.r) * up : b.r * 1.35; /* his shadow is what one gets out of the way of */ const c = this.shape.ink ? this.down?.carried : null, out = c ? c.out : this.shape.ink && b.stance === 'dead' ? 1 : 0;
    // One that hangs above or drops keeps the hard round one: it is all that tells of it.
    const hard = up >= 0 || b.lift > 0.6 || (b.sort === 'hungout' && b.stance === 'act' && b.move === 'drop' && !!mv && b.t < mv.hit); const shade = fall?.shade; q.put(dt, c ? c.x : b.x - Math.sin(b.face / DEG) * this.away + (shade?.x ?? 0), this.y + (shade?.y ?? 0), c ? c.z : b.z - Math.cos(b.face / DEG) * this.away + (shade?.z ?? 0), wide * (1 - out) * (shade?.k ?? 1) + 0.001, hard);
    const show = this.root.visible && this.sink < 1 && b.way !== 'climb' && b.way !== 'fall' && !this.still && !this.perch; if (q.visible !== show) q.visible = show;
    if (this.sink >= 1) this.visible = false;
    // Carried, it is where his hands are; then it runs out on the ground, and nothing of it stays.
    if (this.shape.arms) this.bares(b, dt, cut);
    if (this.shape.ink) { if (c) { r.x = c.x; r.y = c.y; r.z = c.z; r.ry = c.face; } r.scale(this.size * (1 + 0.25 * out), this.size * Math.max(0.004, 1 - out), this.size * (1 + 0.25 * out)); if (out >= 1) this.visible = false; }
  }
}
