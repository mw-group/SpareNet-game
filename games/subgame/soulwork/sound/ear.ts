// What the game sounds like: hears the news of a step, looks at the bodies, and plays. play.ts only calls tell() and update().
// Which name means what stands in README.md; the sounds themselves are made by fight.py and world.py.
//
// The news of a blow comes when it lands, but its air is heard before: blows are put on the clock of the body
// that strikes, so that a frozen or a quickened body stays in time with its sound.

import type { Ctx, Loop } from '../../../../engine/api/core';
import { hear, MUSIC, soundless, SOUNDS } from '../sounds';
import type { Area, Body, Deeds, Field, Link, News, Spot } from '../types';
import { doing, FIRST } from '../chores';
import { floats } from '../guide';
import { Lastings } from './lasting';
import { sill } from '../street';

/** What of the world is looked at. World in world.ts has all of it. */
export interface Heard extends Field { areas: Area[]; deeds: Deeds; boss: Body | null; /** Where the lamplighter floats, if she is there. */ guest?: readonly number[] | null; /** The movement she makes just now (lamplighter.ts); without it her sounds come by their own clock. */ guestDoes?: string; parts?: { phase(b: Body): number; awake?(b: Body): boolean }; lifts: Map<string, number>; /** The rope he is caught in. */ rope?: { taut: boolean; hauls: unknown } | null; /** The area the hero is in. */ here?: string }
/** A place inside an area that sounds of its own: an air, 'doors' (they knock when a gust passes) or 'home' (a room without walls). */
export interface Air { air: string; at: [number, number, number]; r: number }
interface Mv { hit: number; reach: number; force?: number; shape?: string; free?: number }
interface Due { b: Body; move: string; at: number; name: string; volume: number; rate: number; hit: number }

const mvOf = (b: Body): Mv | null => (b.fight as { mv?: Mv | null } | undefined)?.mv ?? null;
/** What is heard of a foe's move: name, how long before the blow it begins, volume, rate. 9 is: with the move itself. */
export const SAYS: Record<string, [name: string, before: number, volume?: number, rate?: number][]> = {
  stonefall: [['tied-windup', 0.69], ['tied-stone', 0.04]], ropewhirl: [['tied-drag', 0.44], ['tied-stone', -0.02, 0.6]],
  haul: [['laden-windup', 1.0], ['laden-blow', 0.02]], heave: [['heave-knees', 9], ['laden-windup', 1.0], ['laden-blow', 0.02]], backfall: [['laden-windup', 9, 0.8, 1.25], ['laden-blow', 0.02]],
  topple: [['laden-topple', 9, 1, 1.2]], shove: [['shove-windup', 0.44], ['swing-heavy', 0.15, 0.8]],
  cast: [['hook-windup', 0.88], ['hook-throw', 0.12]], reap: [['reap-windup', 0.49], ['hook-throw', 0.12, 1, 0.85]], rake: [['rake-windup', 0.35], ['hook-throw', 0.12, 0.8, 1.15]], rake2: [['rake-windup', 0.35], ['hook-throw', 0.12, 0.8, 1.2]],
  bellyfall: [['belly-windup', 1.29], ['gate-slam', 0.03]], stamp: [['stamp-windup', 0.64], ['gate-slam', 0.03, 0.8, 1.15]], armsweep: [['gate-swipe', 0.33]], armback: [['gate-swipe', 0.33]],
  spew: [['spew-windup', 1.29], ['gate-spill', 0.02, 0.8]], retch: [['laden-windup', 9, 1, 0.75], ['gate-spill', 2.6], ['gate-spill', 1.2]],
  swoop: [['swoop-windup', 0.74], ['slap', 0.1, 1, 0.8]], billow: [['billow-windup', 0.79], ['slap', 0.1, 1, 0.75]],
  slap: [['slap-windup', 0.44], ['slap', 0.1]], slap2: [['slap-windup', 0.44], ['slap', 0.1]], slap3: [['slap-last', 0.79], ['slap', 0.1, 1, 0.9]],
};
/** The same, for the kinds whose moves share their names with those of others; looked up first. A negative `before` comes after the blow. */
const COPIES: Record<string, [name: string, before: number, volume?: number, rate?: number][]> = { line: [['copy-dips', 0.83], ['copy-line', 0.02]], stroke: [['copy-draws', 0.64], ['copy-stroke', 0.03]], stroke2: [['copy-draws', 0.55, 0.9, 1.17], ['copy-stroke', 0.03, 1, 1.06]], dries: [['copy-blows', 0.05]] };
const SHADES: [name: string, before: number, volume?: number, rate?: number][] = [['shade-draws', 9], ['shade-cuts', 0.03]];
/** These last as long as the drawing back does, however long that is today: seconds from their beginning to their loudest. */
const FITS: Record<string, number> = { 'shade-draws': 0.61, 'shade-raises': 0.94 };
export const OWN: Record<string, Record<string, [name: string, before: number, volume?: number, rate?: number][]>> = {
  swallower: { gulp: [['gulp-windup', 1.09]], drop: [['drop-windup', 1.39], ['gate-slam', 0.03, 0.9, 1.1]] },
  shutin: {
    gulp: [['shut-opens', 1.1], ['shut-closes', -1.15]], slam: [['shut-slams', 0.55], ['shut-closes', -0.8]], tip: [['shut-leans', 1.25], ['shut-falls', 0.02]],
    fall: [['shut-falls', 0.02]], whirl: [['shut-whirls', 0.7], ['shut-closes', -0.95]],
  },
  catcher: { catch: [['catch-opens', 1.0]], missed: [['catch-misses', 9]], crush: [['catch-holds', 9]], sweep: [['catch-sweep', 0.72]] },
  rummager: {
    throw3: [['rummage-throws', 0.85], ['rummage-lands', 0.01]], throw5: [['rummage-throws', 0.85], ['rummage-lands', 0.01]], throw7: [['rummage-throws', 0.85], ['rummage-lands', 0.01]],
    swing: [['rummage-swing', 0.62]], swing2: [['rummage-swing', 0.62, 1, 0.75]], scatter: [['rummage-spills', 9]],
  },
  household: {
    lurch: [['house-leans', 1.25], ['house-rushes', 0]], kick: [['house-lifts', 0.85], ['house-stamps', 0.02]], kick2: [['house-lifts', 0.85, 1, 1.1], ['house-stamps', 0.02]],
    grab: [['house-door', 1.3]], sit: [['house-rises', 1.5], ['house-sits', 0.02]], catch: [['house-builds', 9]], collapse: [['house-opens', 9]],
    ring: [['ring-winds', 0.95], ['ring-swings', -0.1]], ringback: [['ring-winds', 0.95, 0.9, 1.2], ['ring-swings', -0.1]], close: [['ring-closes', 1.15], ['house-stamps', 0.02, 0.6, 1.3]],
    fling: [['ring-lets-go', 0.8], ['ring-swings', 0, 0.8, 1.15]], relink: [['ring-breaks', 9]],
    // Six feet one after another; where the seventh is missing, a chair moves, and then nothing until they reach out.
    count2: [...[1, 2, 3, 4, 5, 6].map((k): [string, number] => [`tread-${k}`, 3 - 0.35 * k]), ['count-missing', 0.85]],
  },
  leaner: { lean: [['lean-sets', 1.1]], slump: [['lean-wall', 9]], press: [['lean-shove', 0.7]], turn: [['lean-turns', 0.62]] },
  recarver: {
    chisel: [['carve-line', 1.4], ['carve-lifts', 0.55], ['carve-strikes', 0.02]], cross: [['carve-line', 1.4], ['carve-lifts', 0.55], ['carve-strikes', 0.02], ['carve-strikes', -0.38, 1, 1.05]],
    drop: [['carve-rope', 9]], peck: [['carve-lifts', 0.55], ['carve-strikes', 0.02, 0.8, 1.1]],
  },
  caller: { call: [['call-breath', 1.6], ['call-1', 0]] },
  straightener: {
    rule: [['ruler-line', 1.5], ['ruler-hangs', 0.6], ['ruler-falls', 0.02]], rule2: [['ruler-line', 1.6], ['ruler-hangs', 0.6], ['ruler-falls', 0.02], ['ruler-falls', -0.43]],
    rule3: [['ruler-line', 1.7], ['ruler-hangs', 0.6], ['ruler-falls', 0.02], ['ruler-falls', -0.43], ['ruler-falls', -0.88]],
    level: [['ruler-levels', 1.0, 1, 1.06], ['ruler-sweeps', 0]], level2: [['ruler-levels', 1.0, 1, 1.06], ['ruler-sweeps', 0]], plumb: [['ruler-points', 0.75], ['ruler-sweeps', 0.05, 0.6, 1.4]],
    brace: [['ruler-braces', 0.9], ['ruler-presses', 0.02]], brace2: [['ruler-braces', 0.9], ['ruler-presses', 0.02]], stand: [['ruler-straight', 9]],
    look1: [['ruler-counts', 4], ['ruler-counts', 2.8], ['ruler-counts', 1.6]], look2: [['ruler-counts', 2.5], ['ruler-counts', 1.3]], look3: [['ruler-counts', 1.2]],
  },
  // The two of them are told apart by ear: phase 0 has the high hammer, phase 1 the low one. What both do in one moment is played by one.
  // What stands near each other in one area is bent apart: the same creak from two of them told nobody who begins.
  striker: {
    first: [['strike-lifts', 0.8], ['strike-falls-high', 0.35], ['strike-high', 0.02]], 'first.1': [['strike-lifts', 0.8], ['strike-falls-low', 0.35], ['strike-low', 0.02]], second: [['strike-falls-low', 0.35], ['strike-low', 0.02]],
    again: [['strike-lifts', 0.9, 0.8], ['strike-falls-high', 0.35], ['strike-high', 0.02]], 'again.1': [['strike-lifts', 0.9, 0.8], ['strike-falls-low', 0.35], ['strike-low', 0.02]],
    ring: [['strike-both', 1.3, 1, 1.15], ['strike-ring', 0.02]], 'ring.1': [], amiss: [['strike-amiss', 9]], 'amiss.1': [],
    alone: [['strike-lifts', 0.8, 0.85], ['strike-falls-high', 0.35], ['strike-alone', 0.02]], 'alone.1': [['strike-lifts', 0.8, 0.85], ['strike-falls-low', 0.35], ['strike-alone', 0.02, 1, 0.9]],
  },
  ladler: { pour: [['ladle-back', 1.1], ['ladle-pours', 0.02]], scoop: [['ladle-over', 0.8], ['ladle-strikes', 0.02]], fill: [['ladle-fills', 9]] },
  miscast: {
    pounce: [['mis-low', 0.85], ['mis-hit-low', 0.02]], snap: [['mis-snaps', 0.5], ['mis-hit-low', 0.02, 0.8, 1.25]], topple: [['mis-high', 1.25, 1, 1.15], ['mis-hit-high', 0.02]], stamp: [['mis-lifts', 0.9], ['mis-hit-high', 0.02, 0.85, 1.2]],
    sweep: [['mis-long', 0.95], ['mis-hit-long', 0]], lash: [['mis-folds', 0.75], ['mis-hit-long', 0.08, 0.9, 1.25]],
  },
  // Whichever end of its beam goes up, the other one comes down: a falling line for the front, a rising one for the back.
  weigher: {
    weigh: [['weigh-puts', 9]], nod: [['weigh-nods', 9]], bend: [['weigh-bends', 9]], dip: [['weigh-dips', 0.9], ['weigh-lands-pan', 0.02]], tail: [['weigh-tips', 0.9], ['weigh-lands-weight', 0.02]],
    round: [['weigh-turns', 0.8, 1, 1.15], ['weigh-sweeps', 0.02]], kick: [['weigh-draws', 0.6], ['weigh-lands-pan', 0.02, 0.7, 1.2]],
  },
  underfloor: { clutch: [['under-lifts', 0.75], ['under-misses', -0.2]] },
  hungout: { drop: [['hung-fills', 0.9], ['hung-covers', 0.02, 0.8]], slap: [['hung-sleeve', 0.65], ['hung-slaps', 0.02]] },
  paving: { tremble: [['pave-trembles', 9, 1, 1.18]], heave: [['pave-heaves', 0.05]], pinned: [['pave-pinned', 9]], slab: [['pave-raises', 1.2], ['pave-slams', 0.02]], edge: [['pave-turns', 0.75], ['pave-edge', 0.02]], shell: [['pave-lies', 0.6]] },
  turntaker: {
    bump: [['turn-hitches', 0.8], ['turn-bumps', 0.02]], bump2: [['turn-hitches', 0.8], ['turn-bumps', 0.02, 1, 0.94]], swing: [['turn-lifts', 0.9, 1, 1.2], ['turn-sweeps', 0]], swing2: [['turn-lifts', 0.9, 1, 1.2], ['turn-sweeps', 0, 1, 0.94]],
    kneel: [['turn-changes', 9]], sag: [['turn-sags', 0.9], ['turn-lands', 0.02]],
  },
  allbearer: {
    // His charges arrive a little after the blow has begun.
    shoulder: [['bear-dips', 1.1], ['bear-rams', -0.28]], stub: [['bear-stubs', 9]], sway: [['bear-twists', 1.2], ['bear-sways', 0]], shed: [['bear-sheds', 0.7]], knee: [['bear-kneels', 1.3], ['bear-knee', 0.02]],
    press: [['bear-hand', 1.1], ['bear-presses', 0.02]], spare: [['bear-hand', 1.1], ['bear-spares', 0.02]], sit: [['bear-leans', 0.95], ['bear-sits', 0.02]],
    offer: [['bear-offers', 1.6]], empty: [['bear-offers', 1.6]], hoist: [['bear-hoists', 9]], gaze: [['bear-empty', 9]], stoop: [['bear-stoops', 9]], sink: [['bear-sinks', 1.7]],
    quake: [['bear-raises', 1.2], ['bear-quakes', 0.02], ['bear-quakes', -0.78, 0.9]], crawl: [['bear-looks', 1.4], ['bear-crushes', -0.3]],
  },
  inverted: { drop: [['invert-drops', 0.95]], leap: [['invert-leaps', 0.9]], cling: [['invert-clings', 9]], climb: [['invert-climbs', 9]] },
  // Its push lasts almost a second, then the board has to come back.
  sweeper: { bow: [['sweep-morning', 9]], sweep: [['sweep-sets', 1.05], ['sweep-pushes', 0], ['sweep-draws', -0.95]], nudge: [['sweep-handle', 0.7], ['swing', 0.07, 0.9]] },
  knotter: { noose: [['knot-winds', 1.0], ['knot-throws', 0.02]], slap: [['knot-reaches', 0.6], ['swing', 0.07, 0.8]] },
  gatherer: {
    noose: [['gather-winds', 1.25], ['gather-throws', 0.02]], tether: [['gather-winds', 1.25, 1, 1.25], ['gather-throws', 0.02, 1, 1.12]], press: [['gather-bends', 0.95], ['gather-presses', 0.02]],
    spool: [['gather-reels', 1.15], ['gather-spools', 0]], spool2: [['gather-reels', 1.15, 1, 1.06], ['gather-spools', 0, 1, 0.94]], lash: [['gather-draws', 1.2], ['gather-lashes', 0.02]], unwind: [['gather-loosens', 1.25], ['gather-unwinds', 0.02]],
    // The rope he drew at is cut; or somebody else's is, and he forgets everything else.
    snapped: [['gather-lets', 9]], grasp: [['gather-reaches', 9]], glance: [['gather-reaches', 9, 0.4, 1.3]], gather: [['gather-all', 9]],
    // Six ends, one ring after the other.
    ties: [6, 5, 4, 3, 2, 1].map((k): [string, number] => ['gather-ties', k]),
  },
  sunk: { reach: [['sunk-rises', 0.6]], pull: [['sunk-pulls', 0.4]], hauled: [['sunk-hauled', 9]] },
  listener: { knock: [['listen-lifts', 1.4], ['listen-strikes', 0.8], ['rust-runs', 0.8], ['rust-leaps', 0.02]] },
  linked: { reach: [['linked-reaches', 1.1]], clap: [['linked-opens', 0.85], ['linked-claps', 0.02]], torn: [['linked-parts', 9]], pulled: [['linked-parts', 9, 1, 0.9]] },
  'linked-one': { clutch: [['linked-hand', 0.8]] },
  scraper: { scrape: [['scrape-cuts', 0.55, 0.9, 1.04]], scrape2: [['scrape-cuts', 0.52, 1, 1.12]], plane: [['scrape-raises', 0.95], ['scrape-planes', 0.02]], puff: [['powder-flies', 0.15]], burst: [['sack-bursts', 9]] },
  // Below, and up in the Pillar.
  unsettled: { hugs: [['rest-sits', 0.98]], settles: [['rest-settles', 1.55]] },
  planted: { mows: [['plant-reaches', 1.33], ['plant-mows', 0.02]], mows2: [['plant-reaches', 1.33, 1, 1.03], ['plant-mows', 0.02, 1, 0.95]], beats: [['plant-lifts', 0.98], ['plant-beats', 0.005]], settles: [['plant-sinks', 9]] },
  copyist: COPIES, 'copyist-still': COPIES,
  // He himself: his own blows, drawn longer. What it does without a weapon in its hands is not heard at all.
  shadow: { light1: SHADES, light2: SHADES, light3: SHADES, 'run-hit': SHADES, 'roll-hit': SHADES, heavy: [['shade-raises', 9], ['shade-cuts', 0.03, 1, 0.86]], ward: [['shade-wards', 0.35]], asks: [], 'goes-down': [], waits: [] },
  trimmer: { clip: [['trim-opens', 0.62], ['trim-cuts', 0.02]], clip2: [['trim-opens', 0.62, 1, 1.4], ['trim-cuts', 0.02]], snip: [['trim-opens', 0.62], ['trim-cuts', 0.02]], tidy: [['trim-sweeps', 9]] },
};
/** What one hears of this kind's move; `move.phase` where it is another in that phase. */
export const saysOf = (kind: string, move: string, phase = 0): (typeof SAYS)[string] | undefined => OWN[kind]?.[`${move}.${phase}`] ?? OWN[kind]?.[move] ?? SAYS[move];
/** How the hero's weapon is heard when it bites: a plain blow, a strong one, then the pitch of a turned blow and of the finishing thrust. */
const BITES: Record<string, { plain: [name: string, volume: number, rate: number]; strong: [name: string, volume: number, rate: number]; ring: number; end: number }> = {
  sword: { plain: ['hit', 1, 1], strong: ['hit-heavy', 0.9, 1.08], ring: 1, end: 1 },
  maul: { plain: ['maul-bite', 0.85, 1], strong: ['maul-bite', 1, 0.9], ring: 0.92, end: 0.92 },
  pole: { plain: ['pole-bite', 0.9, 1.03], strong: ['pole-bite', 1, 0.95], ring: 1.05, end: 1.05 },
  // The disc is heavy but rings a little, the iron stand is thin, the ruler long and dull, the lead small and dead.
  pendulum: { plain: ['hit-heavy', 0.7, 1.04], strong: ['hit-heavy', 0.95, 0.94], ring: 0.95, end: 0.96 },
  'coat-stand': { plain: ['pole-bite', 0.9, 1.1], strong: ['pole-bite', 1, 1.02], ring: 1.08, end: 1.03 },
  // The hand of a clock, as long as he is tall.
  'minute-hand': { plain: ['hit-great', 0.8, 1.1], strong: ['hit-great', 0.95, 1], ring: 0.92, end: 0.94 },
  // The other great sword, broader; the axe; the one short knife.
  rule: { plain: ['hit-great', 0.85, 1], strong: ['hit-great', 1, 0.9], ring: 0.86, end: 0.9 },
  hook: { plain: ['hit-axe', 0.8, 1], strong: ['hit-axe', 1, 0.9], ring: 0.95, end: 0.94 },
  // The blade of a cutting bench, the broadest of all; a short axe for kindling, its back wrapped in cloth.
  'lead-cutter': { plain: ['hit-great', 0.85, 0.93], strong: ['hit-great', 1, 0.84], ring: 0.82, end: 0.87 },
  'kindling-axe': { plain: ['hit-axe', 0.75, 1.12], strong: ['hit-axe', 0.95, 1.02], ring: 1.02, end: 1 },
  shears: { plain: ['hit', 0.85, 1.12], strong: ['hit', 1, 1.02], ring: 1.1, end: 1.08 },
  plumb: { plain: ['hit-plumb', 0.85, 1], strong: ['hit-plumb', 1, 0.92], ring: 1.02, end: 1.02 },
  // An iron spoon, a small spike of lead, a thin pan, a flat iron, a timber.
  ladle: { plain: ['hit-ladle', 0.75, 1], strong: ['hit-ladle', 0.95, 0.94], ring: 0.93, end: 0.98 },
  'casting-spike': { plain: ['hit-spike', 0.75, 1], strong: ['hit-spike', 0.9, 0.93], ring: 1.1, end: 1.08 },
  'hand-scale': { plain: ['hit-pan', 0.8, 1], strong: ['hit-pan', 0.95, 0.94], ring: 1.14, end: 1.08 },
  'smoothing-iron': { plain: ['hit-flat', 0.65, 1], strong: ['hit-flat', 0.85, 0.92], ring: 0.96, end: 0.94 },
  'prop-post': { plain: ['hit-post', 0.65, 1], strong: ['hit-post', 0.85, 0.92], ring: 0.88, end: 0.88 },
  // A board like a door leaf, a spool with its rope, a scraper for rust.
  'push-board': { plain: ['hit-board', 0.7, 1], strong: ['hit-board', 0.95, 0.9], ring: 0.9, end: 0.9 },
  'rope-spool': { plain: ['hit-spool', 0.9, 1], strong: ['hit-spool', 1, 0.94], ring: 1.04, end: 1.04 },
  'rust-knife': { plain: ['hit-rust', 0.7, 1], strong: ['hit-rust', 0.9, 0.93], ring: 1.12, end: 1.1 },
};
/** Files that came out louder than their like in the first three areas, measured over their loudest fifth of a second: a foe goes down no louder than about -18, a blow no louder than about -13. */
const LEVEL: Record<string, number> = {
  // On the way from the first lamp to the foundry these stood out of what was round them (measured with art-tool/build/p08/way.mjs): what comes in the silence after a great fight, what is far away, what falls and slams.
  'scale-moves': 0.45, 'house-sits': 0.55, 'house-opens': 0.7, 'gate-slam': 0.78, 'shut-falls': 0.7, parry: 0.75, 'drop-far': 0.4, horn: 0.6, 'drop-bed': 0.8, 'drop-wardrobe': 0.8, 'ruler-straight': 0.8, riposte: 0.85,
  'strike-dies': 0.54, 'ladle-dies': 0.6, 'mis-dies': 0.54, 'trim-dies': 0.85, 'hung-dies': 0.56, 'mis-scatters': 0.55, 'strike-ring': 0.72, 'strike-amiss': 0.85, 'ladle-pours': 0.8, 'mis-hit-high': 0.85, 'pave-slams': 0.58, 'invert-drops': 0.8, 'listen-strikes': 0.8,
  'bear-knee': 0.8, 'floor-goes': 0.85, 'bear-sinks': 0.85, 'bear-lump': 0.85, 'bear-crushes': 0.9, 'weigh-returns': 0.8, 'weigh-lands-pan': 0.85,
  // In the Mud Bed the blow that felled it covered its fall, and wading was no louder than grass.
  'plant-falls': 1.6,
  // His steps against the airs, measured over their loudest tenth of a second in all ten areas (art-tool/build/p08/ten.py): most floors were no louder than the wind, the plate of the chain fifteen decibels above the others. A run and a load as at a walk.
  'step-stone': 1.5, 'step-slate': 1.5, 'step-chalk': 1.4, 'step-wood': 1.55, 'step-iron': 1.33, 'step-link': 0.52, 'step-water': 1.6, 'step-straw': 0.7, 'step-felt': 0.57, 'step-earth': 1.7, 'step-mud': 1.65, 'step-rope': 1.7, 'step-paper': 1.7 };
const level = (name: string): number => LEVEL[name] ?? LEVEL[name.replace(/^(step-\w+)-(run|laden)$/, '$1')] ?? 1;
/** What answers when his weapon bites: stone, wood, lead, iron; everybody else is cloth and body. A figure of lead that is still soft is told by its phase (`made`). */
const MADE: Record<string, string> = { leadback: 'lead', striker: 'lead', shutin: 'wood', household: 'wood', paving: 'stone' };
/** The same for what stands in the way, by the look of the wall; what is not here is stone. */
const WALLS: Record<string, string> = { door: 'wood', chair: 'wood', chairs: 'wood', crate: 'wood', counter: 'wood', wardrobe: 'wood', leaf: 'wood', bed: 'wood', table: 'wood', clock: 'wood', heap: 'wood', wood: 'wood', beam: 'wood', shelf: 'wood', window: 'wood', lead: 'lead', rail: 'iron', iron: 'iron', needle: 'iron', bell: 'iron', horn: 'iron', rope: 'soft', sheet: 'soft', earth: 'soft', 'earth-back': 'soft' };
/** How much of the weapon's own bite is left beside that answer: the great ones would cover it, and then all things would sound the same. */
const OWNED: Record<string, number> = { 'hit-great': 0.3, 'hit-axe': 0.5 }, BESIDE = 0.8;
/** The air of a weapon that is not swung like the others: name, how long before the blow it begins, and the only shape of blow it is for, if it is not for all. */
const AIRY: Record<string, [name: string, before: number, only?: string]> = { pole: ['pole-air', 0.1, 'thrust'], 'coat-stand': ['pole-air', 0.1, 'thrust'], ladle: ['pole-air', 0.1, 'thrust'], maul: ['maul-air', 0.5], pendulum: ['maul-air', 0.5], 'push-board': ['maul-air', 0.5], 'prop-post': ['maul-air', 0.5],
  'hand-scale': ['small-hammer-air', 0.14], 'smoothing-iron': ['small-hammer-air', 0.14], 'rope-spool': ['small-hammer-air', 0.14], rule: ['great-swing', 0.26], hook: ['axe-swing', 0.13], 'minute-hand': ['great-swing', 0.24], 'lead-cutter': ['great-swing', 0.26], 'kindling-axe': ['axe-swing', 0.13], plumb: ['plumb-swing', 0.18] };
/** Seconds into the strong blow of the kindling axe at which the palm comes down on its back (content/blows.ts). */
const PALM = 0.78;
/** One blow after the other never sounds the same: how each lies against the first in pitch, in the air and in the bite, and how loud. The strong one is by far the lowest, and there is always a dull weight under it. */
const STROKES: Record<string, [air: number, bite: number, loud: number]> = { light1: [1, 1, 0.88], light2: [1.13, 1.1, 0.88], light3: [0.91, 0.92, 0.94], 'run-hit': [0.94, 0.95, 1], 'roll-hit': [1.18, 1.12, 0.85], 'fall-hit': [0.85, 0.88, 1], poke: [1.08, 1.06, 0.85], heavy: [0.76, 0.86, 1] }, EVEN: [number, number, number] = [1, 1, 1];
const UNDERNEATH: [name: string, volume: number, rate: number] = ['hit-heavy', 0.6, 0.72], DULL = new Set(['hit-heavy', 'hit-great', 'hit-post', 'maul-bite']);
/** Kills and finishing thrusts have a sound of their own. */
const MUTE = new Set(['kill', 'backstab']);
const DIES: Record<string, string> = { tethered: 'tied-dies', leadback: 'laden-dies', hookarm: 'hook-dies', swallower: 'gate-dies',
  shutin: 'shut-dies', catcher: 'catch-dies', rummager: 'rummage-dies', household: 'house-ends', leaner: 'lean-dies', recarver: 'carve-dies', caller: 'call-dies', straightener: 'ruler-dies',
  striker: 'strike-dies', ladler: 'ladle-dies', miscast: 'mis-dies', trimmer: 'trim-dies', paving: 'pave-dies', turntaker: 'turn-dies', sunk: 'sunk-dies', weigher: 'weigh-dies', underfloor: 'under-dies', hungout: 'hung-dies', allbearer: 'bear-falls',
  unsettled: 'rest-lies', planted: 'plant-falls', copyist: 'copy-falls', 'copyist-still': 'copy-falls',
  inverted: 'invert-lies', sweeper: 'sweep-falls', knotter: 'knot-falls', gatherer: 'gather-rests', listener: 'listen-falls', linked: 'linked-parts', 'linked-one': 'linked-lets', scraper: 'scrape-falls' };
/** From the fourth area on they are heard at what one sees them do while they know of nobody (figure.ts, chores.ts), stroke by stroke, so that it is over the moment they look up: that silence is the sign.
 *  The clip, how long one round of it is, and at which seconds of the round what is heard. `pauses`: a short round is silent every third time. `strolls`: also while it moves. `not`: an area where it is heard otherwise. */
export const DOES: Record<string, { clip: string; long: number; at: [second: number, name: string, volume?: number][]; pauses?: boolean; strolls?: boolean; not?: string }> = {
  leadback: { clip: 'heave', long: 8.4, at: [[6.45, 'do-hitches'], [7.95, 'do-settles']] }, leaner: { clip: 'press', long: 8.2, at: [[6.3, 'do-leans'], [7.6, 'do-leans', 0.7]] },
  ladler: { clip: 'fill', long: 7.833, at: [[5.75, 'do-dips'], [7, 'do-drips']] }, trimmer: { clip: 'snips', long: 1.6, at: [[0.28, 'do-snips'], [0.98, 'do-snips', 0.8]], pauses: true },
  // In the foundry two of them strike together, and that is heard from far away (HAMMERS).
  striker: { clip: 'work', long: 3.8, at: [[2.18, 'do-strikes']], not: 'foundry-' }, miscast: { clip: 'melt01', long: 7.143, at: [[4.5, 'do-stretches'], [6, 'do-stretches', 0.7]] },
  turntaker: { clip: 'bump', long: 7.4, at: [[6.15, 'do-heaves'], [7, 'do-heaves', 0.7]] }, weigher: { clip: 'bend', long: 8.25, at: [[4.15, 'do-bends'], [5.3, 'do-taps'], [5.8, 'do-taps', 0.8], [6.55, 'do-taps', 0.6], [7.6, 'do-bends', 0.8]] },
  sweeper: { clip: 'nudge', long: 3.375, at: [[2.25, 'do-sweeps'], [3.05, 'do-sweeps', 0.7]] }, knotter: { clip: 'knots', long: 3, at: [[0.12, 'do-tugs', 0.8], [1.25, 'do-tugs'], [1.9, 'do-tugs', 0.6]] },
  inverted: { clip: 'clings', long: 3.6, at: [[1.8, 'do-clings'], [3, 'do-clings', 0.7]] }, listener: { clip: 'listens', long: 4, at: [[0.9, 'do-feels'], [2.9, 'do-feels', 0.8]] }, linked: { clip: 'hangs', long: 5, at: [[0.2, 'do-sways'], [2.8, 'do-sways', 0.8]] },
  scraper: { clip: 'scrapes', long: 2.2, at: [[0.02, 'do-scrapes'], [0.98, 'do-scrapes', 0.85]], pauses: true }, unsettled: { clip: 'lies', long: 5, at: [[2.2, 'do-turns']] }, planted: { clip: 'settles', long: 13, at: [[6.6, 'do-pats'], [8.2, 'do-pats', 0.8], [9.9, 'do-pats', 0.7]] },
  copyist: { clip: 'dries', long: 6.5, at: [[3.52, 'do-papers'], [4, 'do-papers', 0.6], [6.15, 'do-papers', 0.8]] }, 'copyist-still': { clip: 'writes', long: 3.2, at: [[0.75, 'do-writes'], [1.75, 'do-writes'], [2.95, 'do-writes', 0.8]], pauses: true },
  underfloor: { clip: 'listens', long: 4, at: [[0.4, 'do-boards'], [3.1, 'do-boards', 0.8]], pauses: true }, hungout: { clip: 'hangs', long: 5, at: [[0.5, 'do-flutters'], [2.4, 'do-flutters', 0.8]], strolls: true },
};
/** From how near one hears them, in metres. */
const BUSY = 20;
/** What only this kind of foe is heard with: its area fetches it and lets it go again. All other sounds are always there. */
export const VOICES: Record<string, string[]> = {
  tethered: ['tied-near', 'tied-windup', 'tied-stone', 'tied-drag', 'tied-dies'],
  leadback: ['laden-step', 'laden-windup', 'laden-blow', 'heave-knees', 'shove-windup', 'laden-dies'],
  hookarm: ['hook-windup', 'hook-throw', 'hook-caught', 'hook-dies', 'reap-windup', 'rake-windup'],
  swallower: ['gate-voice', 'gate-step', 'gate-slam', 'gate-swipe', 'gate-spill', 'gate-drift', 'gate-dies', 'gulp-windup', 'laden-windup', 'swoop-windup', 'drop-windup', 'billow-windup', 'slap-windup', 'slap', 'slap-last', 'stamp-windup', 'belly-windup', 'spew-windup'],
  shutin: ['shut-near', 'shut-walks', 'shut-opens', 'shut-slams', 'shut-leans', 'shut-falls', 'shut-whirls', 'shut-closes', 'shut-dies'],
  catcher: ['catch-near', 'catch-listens', 'catch-opens', 'catch-holds', 'catch-misses', 'catch-sweep', 'catch-dies'],
  rummager: ['rummage', 'rummage-runs', 'rummage-throws', 'rummage-lands', 'rummage-swing', 'rummage-spills', 'rummage-dies'],
  household: ['count-', 'count-missing', 'tread-', 'house-walks', 'house-leans', 'house-rushes', 'house-lifts', 'house-stamps', 'house-door', 'house-rises', 'house-sits', 'house-leg', 'house-builds', 'house-opens', 'ring-winds', 'ring-swings', 'ring-closes', 'ring-lets-go', 'ring-breaks', 'house-ends'],
  leaner: ['lean-near', 'lean-sets', 'lean-rush', 'lean-wall', 'lean-shove', 'lean-turns', 'lean-over', 'lean-dies'],
  recarver: ['carve-near', 'carve-line', 'carve-lifts', 'carve-strikes', 'carve-rope', 'carve-dies'],
  caller: ['call-near', 'call-breath', 'call-', 'call-cut', 'call-dies'],
  straightener: ['ruler-steps', 'ruler-line', 'ruler-hangs', 'ruler-falls', 'ruler-levels', 'ruler-sweeps', 'ruler-points', 'ruler-braces', 'ruler-presses', 'ruler-counts', 'ruler-straight', 'ruler-dies'],
  striker: ['strike-lifts', 'strike-falls-high', 'strike-falls-low', 'strike-high', 'strike-low', 'strike-both', 'strike-ring', 'strike-amiss', 'strike-alone', 'strike-dies'],
  // Its pouring and filling are always there: he may carry a ladle himself.
  ladler: ['ladle-back', 'ladle-over', 'ladle-strikes', 'ladle-walks', 'ladle-near', 'ladle-dies'],
  miscast: ['mis-low', 'mis-snaps', 'mis-high', 'mis-lifts', 'mis-long', 'mis-folds', 'mis-hit-low', 'mis-hit-high', 'mis-hit-long', 'mis-scatters', 'mis-heart', 'mis-gathers', 'mis-steps-low', 'mis-steps-high', 'mis-steps-long', 'mis-near', 'mis-dies'],
  weigher: ['weigh-puts', 'weigh-nods', 'weigh-bends', 'weigh-dips', 'weigh-tips', 'weigh-turns', 'weigh-draws', 'weigh-lands-pan', 'weigh-lands-weight', 'weigh-sweeps', 'weigh-takes', 'weigh-returns', 'weigh-walks', 'weigh-near', 'weigh-dies'],
  underfloor: ['under-lifts', 'under-grabs', 'under-misses', 'under-near', 'under-dies'],
  hungout: ['hung-fills', 'hung-sleeve', 'hung-covers', 'hung-slaps', 'hung-slides', 'hung-near', 'hung-dies'],
  paving: ['pave-trembles', 'pave-heaves', 'pave-pinned', 'pave-raises', 'pave-slams', 'pave-turns', 'pave-edge', 'pave-lies', 'pave-walks', 'pave-dies'],
  turntaker: ['turn-hitches', 'turn-bumps', 'turn-lifts', 'turn-sweeps', 'turn-changes', 'turn-sags', 'turn-lands', 'turn-walks', 'turn-near', 'turn-dies'],
  allbearer: ['bear-walks', 'bear-props', 'bear-drags', 'bear-dips', 'bear-rams', 'bear-stubs', 'bear-twists', 'bear-sways', 'bear-sheds', 'bear-lump', 'bear-kneels', 'bear-knee', 'bear-hand', 'bear-presses', 'bear-leans', 'bear-sits', 'bear-offers', 'bear-takes', 'bear-hoists', 'bear-empty', 'bear-stoops', 'bear-sinks', 'floor-goes', 'bear-raises', 'bear-quakes', 'bear-looks', 'bear-crushes', 'bear-spares', 'bear-shifts', 'bear-falls'],
  inverted: ['invert-walks', 'invert-near', 'invert-holds', 'invert-lies', 'invert-drops', 'invert-leaps', 'invert-clings', 'invert-climbs'],
  sweeper: ['sweep-walks', 'sweep-morning', 'sweep-pushes', 'sweep-shoves', 'sweep-draws', 'sweep-falls', 'sweep-sets', 'sweep-handle'],
  knotter: ['knot-near', 'knot-walks', 'knot-winds', 'knot-throws', 'knot-reaches', 'knot-falls'],
  gatherer: ['gather-near', 'gather-throws', 'gather-hauls', 'gather-lets', 'gather-reaches', 'gather-all', 'gather-gives', 'gather-ties', 'gather-rests', 'ropes-slacken', 'gather-winds', 'gather-bends', 'gather-reels', 'gather-draws', 'gather-loosens', 'gather-presses', 'gather-spools', 'gather-lashes', 'gather-unwinds'],
  listener: ['listen-near', 'listen-lifts', 'listen-strikes', 'rust-runs', 'rust-leaps', 'listen-falls'],
  linked: ['linked-sways', 'linked-holds', 'linked-parts', 'linked-reaches', 'linked-opens', 'linked-claps', 'linked-hand', 'linked-lets'],
  'linked-one': ['linked-hand', 'linked-lets'],
  scraper: ['scrape-near', 'scrape-walks', 'scrape-cuts', 'scrape-raises', 'scrape-planes', 'powder-flies', 'sack-bursts', 'scrape-falls'],
  unsettled: ['rest-near', 'rest-walks', 'rest-sits', 'rest-holds', 'rest-settles', 'rest-lies', 'rest-rises', 'earth-takes'],
  planted: ['plant-near', 'plant-reaches', 'plant-mows', 'plant-lifts', 'plant-beats', 'plant-sinks', 'plant-falls', 'earth-takes'],
  copyist: ['copy-near', 'copy-walks', 'copy-dips', 'copy-line', 'copy-draws', 'copy-stroke', 'copy-blows', 'copy-falls', 'ink-slips'],
  'copyist-still': ['copy-near', 'copy-walks', 'copy-dips', 'copy-line', 'copy-draws', 'copy-stroke', 'copy-blows', 'copy-falls', 'ink-slips'],
  shadow: ['shade-draws', 'shade-raises', 'shade-cuts', 'shade-wards', 'shade-lifted', 'pan-last'],
  sunk: ['sunk-moves', 'sunk-rises', 'sunk-grabs', 'sunk-pulls', 'sunk-hauled', 'sunk-dies'],
  trimmer: ['trim-opens', 'trim-cuts', 'trim-shield', 'trim-circles', 'trim-lead', 'trim-sweeps', 'trim-near', 'trim-dies'],
};
/** The files of a kind of foe, with all their variants. */
export function voices(kind: string): string[] { const of = [...(VOICES[kind] ?? []), ...(DOES[kind]?.at.map((q) => q[1]) ?? [])]; return Object.keys(SOUNDS).filter((n) => of.includes(n) || of.includes(n.replace(/\d+$/, ''))); }
/** The long ones, by far the biggest: each is fetched when it begins and let go RESTS seconds after it was last heard. */
/** Seconds between two looks whether everything has come; milliseconds after which a song may have failed (the base engine tries three times more, two seconds apart). */
const ASKS = 15, LATE = 4000;
const LONG = [...Object.keys(MUSIC), ...Object.keys(SOUNDS).filter((n) => n.startsWith('air-') || n === 'lift' || n === 'needle' || n === 'tower' || n === 'clocks' || n === 'street-behind' || n === 'hole-wind' || n === 'guide-cloth' || n === 'guide-flame' || n === 'strike-far' || n === 'lead-runs' || n === 'grind' || n === 'rope-down' || n === 'two-chain' || n === 'mat-goes' || n === 'gather-hauls' || n === 'cable-slide' || /^home-[a-f]$/.test(n))], RESTS = 10;
/** What is only heard in one area: fetched when the area comes, let go when it goes. */
const PLACES: Record<string, string[]> = { field: ['gust', 'gust-doors', 'home-in', 'home-out', 'drop-loose', 'drop-fall', 'drop-wardrobe', 'drop-bed', 'drop-chairs', 'drop-mattress', 'drop-clock', 'junk-breaks', 'step-junk', 'step-mud', 'bolt-soft', 'anchor-rope', 'home-cup', 'home-chair', 'home-page', 'drop-far', 'far-chain', 'far-fall'],
  pillar: ['far-chain', 'far-fall', 'above', 'below', 'props-creak', 'plumb-falls', 'bowl-wood'],
  gate: ['far-chain', 'far-fall', 'far-rope', 'paper', 'scale-small', 'step-mud', 'step-rope'],
  foundry: ['lead-step', 'lead-clings', 'lead-cracks', 'lead-drips', 'shelf-1', 'shelf-3', 'shelf-5', 'bucket-pull', 'bucket-pours', 'bucket-sets', 'cast-breaks'],
  street: ['home-stops', 'home-again', 'street-far', 'bell-morning', 'horn', 'door-scale', 'house-sinks', 'house-lighter', 'hand-out', 'hand-takes', 'hand-gives', 'window-shuts', 'grind-stop', 'chute-slide', 'step-slate'],
  low: ['lead-step', 'lead-clings', 'lead-cracks', 'press-far', 'below-lives', 'street-sinks', 'folk-far', 'shutter-far'],
  high: ['noose-lands', 'noose-tight', 'noose-parts', 'noose-slack', 'knife-slides', 'above-walks', 'rope-hums', 'morning', 'morning-light', 'morning-lost', 'robe-rises', 'mat-stops', 'load-swept', 'step-chalk', 'step-rope'],
  mud: ['step-water', 'step-grass', 'land-grass', 'bed-water', 'far-iron'], beam: ['step-paper', 'step-chalk'],
  chain: ['step-felt', 'step-straw', 'land-felt', 'chain-bears', 'chain-drags', 'joint-padded', 'joint-bare', 'step-link', 'land-link', 'roll-link', 'wall-knock', 'wall-answer', 'crumb-rings', 'two-parted', 'two-freed'] };
const every = (of: string[]): string[] => Object.keys(SOUNDS).filter((n) => of.includes(n) || of.includes(n.replace(/(-run|-laden)?\d+$/, ''))), local = (id: string): string[] => every(PLACES[id] ?? []);
/** For check-ear.mjs: what an area fetches. */
export const placed = local;
/** What only one thing he wears is heard with: fetched when he puts it on, and kept from then on. */
const GREATS = ['great-swing', 'hit-great', 'great-falls'], ITEMS: Record<string, string[]> = { rule: GREATS, 'minute-hand': GREATS, 'lead-cutter': GREATS, hook: ['axe-swing', 'hit-axe', 'axe-pulls'], 'kindling-axe': ['axe-swing', 'hit-axe'], plumb: ['plumb-swing', 'hit-plumb'], ladle: ['pole-air', 'hit-ladle'], maul: ['maul-air', 'maul-bite'], pole: ['pole-air', 'pole-bite'], 'casting-spike': ['spike-thrown', 'hit-spike', 'spike-holds', 'spike-springs', 'spikes-back'], 'hand-scale': ['small-hammer-air', 'hit-pan', 'pan-takes'], 'smoothing-iron': ['small-hammer-air', 'hit-flat'], 'prop-post': ['maul-air', 'hit-post', 'post-stands', 'post-struck', 'post-falls', 'post-out'], 'push-board': ['maul-air', 'hit-board'], 'rope-spool': ['small-hammer-air', 'hit-spool'], 'rust-knife': ['hit-rust'],
  pendulum: ['maul-air', 'beat'], 'coat-stand': ['pole-air', 'pole-bite', 'hooks-catch'], umbrella: ['umbrella-opens', 'umbrella-falls'], casement: ['shattered'], 'half-mold': ['mold-prints'], quilt: ['quilt-takes'], doorbell: ['doorbell'], 'ear-tube': ['tube-hears'] };
/** The great scale moves twice in a whole game: fetched when a great fight begins. */
const SCALE = ['scale-moves', 'scale-greater'];
/** What is not fetched at the start of the game. */
export const VOICED = [...new Set(Object.keys(VOICES).flatMap(voices))], LATER_HEARD = [...LONG, ...VOICED, ...new Set(Object.keys(PLACES).flatMap(local)), ...new Set(Object.values(ITEMS).flatMap(every)), ...SCALE, ...Object.keys(SOUNDS).filter((n) => n.startsWith('end-'))];
/** What is heard everywhere. On a slow line it would take the first seconds away from what has to be seen, so the engine does not send for it by itself: the sheets' own sounds come with the title, the others as soon as he can walk. */
export const PLAIN = Object.keys(SOUNDS).filter((n) => !LATER_HEARD.includes(n) && !soundless(n)), SHEETS_HEARD = PLAIN.filter((n) => n.startsWith('ui-'));
/** What a thing that comes down sounds like: by the name of its place, else always the same one for the same place. */
const DOWN = ['drop-wardrobe', 'drop-bed', 'drop-chairs'], WHISTLE = 1.2;
/** Of what a floor is made; everything else is stone. What is drawn there counts (GROUND and LAND in models.ts), and a roof is drawn as something else in most areas: see ROOFS. */
const UNDER: Record<string, string> = { mud: 'earth', earth: 'earth', cord: 'earth', mat: 'earth', lead: 'earth', planks: 'wood', wood: 'wood', crate: 'wood', roof: 'wood', beam: 'wood', junk: 'junk', pan: 'iron', rail: 'iron', iron: 'iron', ironstairs: 'iron', bright: 'iron', water: 'water', felt: 'felt', quilt: 'felt', straw: 'straw', grass: 'grass' };
/** Slates in the street, old stone in the foundry and on the beam, paving on the low pan, white plaster on the high one, iron on the chain. */
const ROOFS: Record<string, string> = { street: 'stone', foundry: 'stone', low: 'stone', high: 'stone', chain: 'iron', beam: 'stone' };
/** Floors with a step of their own where such sounds are there and the area has fetched them (PLACES), and how he goes: at a run, or laden. Without them it is the step above. */
const FINER: Record<string, Record<string, string>> = { '': { mud: 'mud', cord: 'rope' }, street: { roof: 'slate' }, high: { roof: 'chalk', stone: 'chalk', ledge: 'chalk', steps: 'chalk', worn: 'chalk' }, mud: { mud: 'grass', bank: 'grass' }, beam: { paper: 'paper', page: 'paper', worn: 'chalk' } };
/** Every sound by its name without the number of its variant. */
const HAVE = new Set(Object.keys(SOUNDS).map((n) => n.replace(/\d+$/, '')));
/** How far a kind of place is heard, and how loud. */
const AIR: Record<string, number> = { 'air-pit': 0.95, 'air-gate': 0.45, 'air-hall': 0.7, 'air-cliff': 0.36, 'air-field': 1, 'air-heap-top': 0.75, 'air-heap-in': 1, 'air-below-pan': 1, 'air-shaft': 0.72, 'air-stairs': 0.85, 'air-foundry': 0.62, 'air-outside': 0.65, 'air-leadway': 0.68, 'air-press': 0.6, 'air-porch': 0.65, 'air-old': 1, 'air-street': 0.65, 'air-under': 0.56, 'air-well': 0.65, 'air-turn': 0.52,
  'air-float': 0.75, 'air-rooms': 0.85, 'air-court': 0.65, 'air-dome': 0.68, 'air-ropes': 0.64, 'air-link': 0.7, 'air-padded': 0.9, 'air-gap': 0.6, 'air-bed': 1, 'air-paper': 1, 'air-beam': 1 };
/** What answers a sound there: stone, a well, iron, a small room, mist. Levels measured with his own steps and blows (docs/ECHO.md). */
const ECHO = { hall: { seconds: 2, bright: 3500, level: 0.55 }, well: { seconds: 3, bright: 2200, level: 0.5, wait: 0.06 }, iron: { seconds: 1.4, bright: 6000, level: 0.6 }, room: { seconds: 0.4, bright: 3500, level: 0.9 }, mist: { seconds: 0.25, bright: 1200, level: 0.55 } };
/** Where that is. A place that is not here does not answer: under the open sky, on felt and straw, between paper. */
const ANSWERS: Record<string, keyof typeof ECHO> = { 'air-hall': 'hall', 'air-stairs': 'hall', 'air-dome': 'hall', 'air-press': 'hall', 'air-old': 'hall', 'air-leadway': 'hall', 'air-pit': 'well', 'air-shaft': 'well', 'air-well': 'well', 'air-ropes': 'well', 'air-foundry': 'iron', 'air-link': 'iron', 'air-porch': 'room', 'air-under': 'room', 'air-rooms': 'room', 'air-heap-in': 'room', 'air-bed': 'mist', 'air-beam': 'mist' };
/** The pieces of a great fight; it goes from one to the next and never back to the first. All of one fight have the same bars. */
const SONGS: Record<string, string[]> = { swallower: ['boss1', 'boss2', 'boss3'], household: ['house1', 'house2'], straightener: ['ruler1', 'ruler2'], allbearer: ['bear1', 'bear2', 'bear3'], gatherer: ['gather1', 'gather2'], shadow: ['shade1', 'shade2'] }, GREAT = new Set(Object.values(SONGS).flat());
/** Some have one piece more, heard once when they are down: seconds until it begins, its length. */
const ENDS: Record<string, [name: string, wait: number, long: number]> = { allbearer: ['bear-end', 7.6, 15.9], gatherer: ['gather-end', 8, 17.9] };
/** How loud they are: quiet enough that every warning stands above them. */
/** The house marches in fours and whirls in sevens: its second piece begins at its beginning. */
const JOINLESS = new Set(['house1', 'house2']);
const BATTLE = 0.42;
/** What a foe is heard with while it knows of nobody: name, the shortest wait, how much longer it may be, how far it is heard. */
const NEAR: Record<string, [name: string, least: number, more: number, far?: number]> = { shutin: ['shut-near', 6, 6, 14], catcher: ['catch-near', 5, 4, 18], rummager: ['rummage', 1, 1, 34], leaner: ['lean-near', 3, 3], recarver: ['carve-near', 3, 2.5, 40], caller: ['call-near', 4, 3], ladler: ['ladle-near', 5, 4], miscast: ['mis-near', 5, 5], trimmer: ['trim-near', 3, 3], turntaker: ['turn-near', 5, 5], weigher: ['weigh-near', 6, 5], underfloor: ['under-near', 7, 7, 13], hungout: ['hung-near', 6, 7, 12],
  inverted: ['invert-near', 4, 4, 16], sweeper: ['sweep-morning', 9, 9, 30], knotter: ['knot-near', 3, 3], listener: ['listen-near', 5, 4], linked: ['linked-sways', 3.5, 3], scraper: ['scrape-near', 3, 2.5, 34], unsettled: ['rest-near', 7, 7, 12], planted: ['plant-near', 6, 6, 18], copyist: ['copy-near', 4, 3, 20], 'copyist-still': ['copy-near', 4, 3, 20] };
/** Feet of their own: name, metres from one step to the next. */
const FEET: Record<string, [name: string, far: number]> = { shutin: ['shut-walks', 0.55], rummager: ['rummage-runs', 0.9], household: ['house-walks', 1.3], straightener: ['ruler-steps', 1.5],
  'ladler.1': ['ladle-walks', 0.95], 'miscast.0': ['mis-steps-low', 0.6], 'miscast.1': ['mis-steps-high', 1.1], 'miscast.2': ['mis-steps-long', 0.85], 'paving.1': ['pave-walks', 0.7], turntaker: ['turn-walks', 0.7], sunk: ['sunk-moves', 1.4], weigher: ['weigh-walks', 1], 'allbearer.0': ['bear-walks', 1.4], 'allbearer.1': ['bear-props', 1.2], 'allbearer.2': ['bear-drags', 1], hungout: ['hung-slides', 1],
  inverted: ['invert-walks', 0.7], sweeper: ['sweep-walks', 0.95], knotter: ['knot-walks', 0.6], scraper: ['scrape-walks', 0.9], unsettled: ['rest-walks', 0.6], copyist: ['copy-walks', 0.75], 'copyist-still': ['copy-walks', 0.75], shadow: ['', 99] };
/** The two hammers are heard from so far, as long as they strike only their lead. */
const HAMMERS = 45;
/** These say by themselves that they have seen him, or never say it. */
const SILENT = new Set(['swallower', 'household', 'straightener', 'shutin', 'caller', 'paving', 'sunk', 'weigher', 'underfloor', 'hungout', 'allbearer', 'unsettled', 'planted', 'copyist-still', 'shadow']);
/** The Household sits round its table and counts itself: the first knock, from one to the next, and the whole round, in seconds. */
const KNOCK = [0.5, 0.6, 6];
/** Signs that are heard near by: the rope that holds the city, the nine clocks, the bowl on its chip of wood. How near. */
const ROPE = 24, CLOCKS = 16, BOWL = 3.2, BELL = 9;
/** The gate at the top of the pillar that nobody opens today: people live behind it. Heard from so near, and only once its keeper is no more. */
const STREET = { at: [0, 96, 20.6], near: 9, full: 2, after: 'pillar-straightener' };
/** The round and oval openings in the iron of the Chain: the wind outside is heard from so near, nearly whole at `full`; with his back to it `back` of that is left,
 *  and `wall` where iron stands between. The part of the map gives the sill, the middle of the opening is `up` above it. */
const HOLES = { parts: ['p-round', 'p-oval'], near: 15, full: 2.5, up: 2.1, back: 0.35, wall: 0.45, loud: 0.55 };
/** The homes round the Low Pan: seconds until the first is heard, between two of them, how loud beneath the open sky and under a roof, how often it is voices. */
const FOLK = { first: 14, waits: [32, 45], open: 0.5, roof: 0.28, talk: 0.6 };
/** The lamplighter: how near one hears her dress, her small lamp, her cord; how near she turns to him (lamplighter.ts); the seconds between two pulls at the cord. */
const GUIDE = { cloth: 8, flame: 5, cord: 7, turns: 5, waits: [16, 26] };
/** Her movements that are heard: so many seconds after each begins, what, and how loud. */
const MOVES: Record<string, [at: number, name: string, volume: number][]> = {
  up: [[0, 'guide-turns', 0.8]], cord: [[0, 'guide-cord', 1]], sway: [[0.3, 'guide-sways', 1]], raise: [[0.2, 'guide-lifts', 1]], talk2: [[0.25, 'guide-turns', 0.5], [6.2, 'guide-turns', 0.4]], talk3: [[5.85, 'guide-turns', 0.5], [7.85, 'guide-turns', 0.4]],
};
/** Those that hide until somebody comes near. */
const HIDE = new Set(['shutin', 'catcher', 'tethered', 'leaner', 'recarver', 'paving', 'sunk', 'underfloor', 'hungout']);
/** The Cold Foundry: the shelves of its storeys by height and how near one hears them, the slope of lead under the chute, seconds between two drops. */
const SHELVES: [above: number, name: string][] = [[0, 'shelf-1'], [-20, 'shelf-3'], [-99, 'shelf-5']], SHELF = 5.5, SLOPE = { at: [80.6, 8.3, 52], near: 13 }, DRIP = [8, 12];
/** Early Scale Street: a house falls silent when he is as near as this, and goes on so many seconds after he is farther than that; how far it is heard; at most so many at once. */
const HOMES = { near: 5.2, far: 6.8, waits: [0.4, 0.9], heard: 16, most: 3 }, STOPS: Record<string, number> = { a: 1, b: 2, c: 1, d: 1, e: 2, f: 3 };
/** What else the street has: seconds between two strokes of the bell and two carts in the mist; how near the horn clears its throat, the pan at a door swings, the grinder is heard and stops for him. */
const LANE = { bell: [80, 70], cart: [35, 40], horn: 9, scale: 3, grind: 12, stops: 3 };
/** The Mud Bed: seconds until water is heard again, and iron from very far, as from another world; how long he is there before the tune of the title is played, whole for once, and how long it lasts. */
const BED = { water: [9, 12], iron: [45, 50], whole: 20, long: 82 };
/** The High Pan and the Chain: seconds until the next one and how much longer it may be. A rope takes up its load, somebody walks overhead, the whole Chain bears, a chain is dragged one link ahead. */
const HANGS = { rope: [14, 16], walks: [11, 13], bears: [26, 8], drags: [38, 34] };
/** Signs with a tone that never stops: name, how near, and whose fall it waits for. */
const HELD: Record<string, [name: string, near: number, after?: string]> = { 'look-tautrope': ['rope-down', 14, 'gatherer'], 'look-thin': ['two-chain', 12] };
/** Places in the `airs` of these areas that say one thing when he comes in: `true` every time, `false` only once in all. */
const SAID: Record<string, boolean> = { morning: true, 'morning-light': false, 'morning-lost': false, 'joint-padded': true, 'joint-bare': true };
/** From link to link the wind sounds a little higher; a link rises so many metres. */
const LINK = { high: 23.7, up: 0.035 };
/** Who knocks on the iron of the Chain is answered from overhead, but only in two of the links: in the second with one knock more than his, in the fourth with as many; everywhere else with nothing (docs/CHAIN.md). `foot`: where the first link begins; seconds of quiet before the answer, from one knock of it to the next, and how many of his are counted. */
const KNOCKS = { foot: 5, rise: 23.8, more: { 2: 1, 4: 0 } as Record<number, number>, waits: 1.9, gap: 0.62, most: 5 };
/** The lifts: how far off one is heard, how loud its rope is at either end, metres in a second beyond which it was put there and did not go, seconds it may stand on its way, metres from its end at which it has arrived when it stands, and how near he comes before its sound is fetched. */
const LIFTS = { far: 34, rope: 0.16, fastest: 60, halts: 0.2, lands: 0.4, ready: 12 };
/** The cable down to the street is a lift by its rule; and what the ear-tube brings is four seconds long. */
const CABLE = 'chain-cable', TUBE = 4.2;
/** The path to the small door, one person wide: everything draws back from it, and one treads softly. */
const PATH = { x: [-174, -72], z: [-114.5, -109.5] };
/** How crooked the tower is, by height; its tone rises with it against that of the needle, which is always right. */
const CROOKED: [y: number, degrees: number][] = [[24, 0], [46, 1.5], [62, 2.5], [84, 4]], OFF = 0.0025;
/** The stronger sound swallows the weaker one of the same moment. */
const OVER: Record<string, (n: string) => boolean> = { parry: (n) => n === 'block' || n === 'block-heavy' || n === 'hit-iron' || n.startsWith('on-'), 'guard-break': (n) => n === 'block' || n === 'block-heavy', riposte: (n) => n === 'hit' || n.startsWith('hit-') || n.startsWith('on-') };
/** Where two or more fight him, the sign before a blow goes first: so long after it begins everything else is this much softer, but for the blows themselves and what he must know at once. A sign is what begins so many seconds before the blow. */
const SIGN = { before: 0.25, long: 0.35, softer: 0.6, lifts: 1.15 }, OWN_NEWS = /^(hurt|parry|guard-break|riposte|stagger|lamp|flask-|drink)/;
/** So much volume at once is heard as it is. What comes again within so many seconds is a little higher or lower each time, by at most so much. Not what has a pitch or a beat to keep. */
const ONCE = 0.2, CROWD = 2.2, AGAIN = 3, BENDS = 0.05, KEEPS = /^(count-|tread-|beat|call-|morning|guide-|flask-|ui-|way-|lamp|rest|wake|grow|bell|horn|shade-|great-swing|strike-|spike-holds|weight)/;

/** At which step the great scale stands. */
const stage = (d: Deeds): number => d.done.includes('low-bearer') ? 2 : d.done.includes('gate-swallower') ? 1 : 0;

export class Ear {
  private ctx: Ctx; private w: Heard;
  private due: Due[] = []; private now = new Map<string, { volume: number; rate: number }>(); private later: { in: number; name: string; volume: number }[] = [];
  private air = ''; private airNext = ''; private airFor = 0; private airT = 0; private wind: Loop | null = null; private old: { l: Loop; v: number; name: string; t: number; long: number }[] = [];
  private airLoading = ''; private land = ''; private turn = { t: 1, long: 1 }; private airV = 0;
  private flame: Loop | null = null; private lift: Loop | null = null;
  private song = ''; private resting = false; private steps = 0; private sip = false; private creaks = false; private load = -1;
  private walks = new Map<number, { does: number; round: number; x: number; z: number; far: number; t: number }>();
  private got = new Set<string>(); private home = false; private gustT = 9; private gusts = 0; private doorsIn = -1;
  private toned: '' | 'coming' | 'there' = ''; private second = false; private rush: Loop | null = null; private needle: Loop | null = null; private tower: Loop | null = null; private aware = new Set<number>();
  private clock: Loop | null = null; private cloth: Loop | null = null; private stays = 0; private rung = new Set<string>(); private ropeIn = 5; private hush = false;
  private count = { id: -1, t: 0 }; private aboveT = 20; private belowT = 90; private propsT = 4;
  /** Seconds since the last gust began, for the grass and the cloth; it is upon the hero at 2.5 and gone at 6. */
  gust = 99;
  private coming = new Map<string, number>();
  private hole: Loop | null = null; private holeV = 0; private folkT = FOLK.first;
  private farT = 25; private ropeT = 12; private voiceT = 3;

  /** Seconds since each long one was last heard; one that has been let go is not on it. */
  private idle = new Map<string, number>(LONG.map((n) => [n, 0])); private idleT = 0;

  private long: Lastings;
  /** What was asked for and did not come, because the network was gone: seconds until all that is needed now is asked for once more. What is there costs nothing. */
  private askT = ASKS; private lost = false; private songV = 0.5;
  private asks(dt: number): void {
    if ((this.askT -= dt) > 0) return; this.askT = ASKS; if (typeof navigator !== 'undefined' && navigator.onLine === false) return;
    void this.ctx.load([...new Set([...PLAIN, ...[...this.got].flatMap(local), ...[...this.worn].flatMap((it) => every(ITEMS[it])), ...new Set(this.w.areas.flatMap((q) => q.foes ?? []).flatMap((f) => voices(f.kind)))])]);
    if (this.lost && this.song) this.sure(this.song, true);
  }
  /** The engine does not say that a song did not come. One that took long may be missing: it is fetched again, and once it is there it begins, or goes on where it is. */
  private sure(name: string, again = false): void {
    const from = performance.now(); this.lost = false;
    void this.ctx.load([name]).then(() => { if (this.over || this.song !== name) return; if (performance.now() - from > LATE) this.lost = true; else if (again) this.ctx.audio.music(name, { volume: this.songV, fade: 1.5, join: true }); });
  }

  /** The song of the title ends here. */
  constructor(ctx: Ctx, w: Heard) { this.long = new Lastings(ctx); this.ctx = ctx; this.w = w; this.scale = stage(w.deeds); ctx.audio.music(null, { fade: 1.5 }); }

  private at = ''; private paid = -1; private sunk = 0;
  private did = ''; private didT = 0;
  private stone: Loop | null = null; private stoneV = 0; private stoneT = 0; private bellT = 25; private cartT = 12;
  /** `endBy`: the same end by the clock on the wall, since a halted or slow game must not let the tune begin again. */
  private endT = 0; private endBy = 0; private end = ENDS.allbearer; private scale: number;
  private lived = new Map<string, { air: string; loop: Loop | null; v: number; wait: number; tried: boolean }>();
  private creep: Loop | null = null; private dripT = 5; private beamT = 12; private livesT = 20;
  private lies: { b: Body; t: number; heart: Loop | null }[] = []; private snips = 2; private beats: Loop | null = null; private beatsV = 0;
  private linen: Loop | null = null; private wick: Loop | null = null; private guideV = [0, 0]; private pull = 8; private turnT = 0; private facing = false; private lowers = 0;
  private street: Loop | null = null; private streetV = 0;
  private over = false;
  private reel: Loop | null = null; private hold = new Map<string, Loop>(); private bed = { water: 5, iron: 25, whole: 0 }; private drums = false; private void = false; private laid = new Set<number>(); private hangT = { rope: 6, walks: 5, bears: 12, drags: 22 };
  /** Everything running ends: the scene is left. */
  stop(): void { this.over = true; this.long.end(); this.echoAt = ''; this.rings(0.3); for (const l of [this.wind, this.flame, this.lift, this.rush, this.needle, this.tower, this.clock, this.cloth, this.street, this.hole, this.linen, this.wick, this.beats, this.creep, this.stone, ...[...this.lived.values()].map((q) => q.loop), ...this.lies.map((q) => q.heart), ...this.hold.values(), this.reel]) l?.stop(0.4); this.hold.clear(); this.reel = null; for (const o of this.old) o.l.stop(0.2); this.wind = this.flame = this.lift = this.rush = this.needle = this.tower = this.clock = this.cloth = this.hole = null; this.old = []; this.due = []; this.later = []; this.music('', 0.8); }

  // ───────── One moment ─────────
  private loud(at: Spot, far = 26): number { const h = this.w.hero, d = Math.hypot(at.x - h.x, (at.y - h.y) * 1.6, at.z - h.z); return Math.max(0, 1 - d / far) ** 1.4; }
  /** `at` says from where; without it, it is close to the body. The same name sounds once in a moment, as loud as its loudest. */
  play(name: string, at: Spot | null = null, volume = 1, rate = 1, far = 26): void {
    const v = volume * (at ? this.loud(at, far) : 1); if (v < 0.03) return;
    const old = this.now.get(name); if (!old || old.volume < v) this.now.set(name, { volume: v, rate });
  }
  /** The things whose sounds are there. */
  private worn = new Set<string>();
  /** When each name was heard last, by a clock that only runs here. */
  private heard = new Map<string, number>(); private clockT = 0; private crowd = 0;
  /** The signs that begin in this moment, the blows of foes, and how long the others still wait on the last one. */
  private signs = new Set<string>(); private signT = 0; private falls = new Set<string>();
  private lately: number[] = [];
  /** Of what somebody is made just now, and what stands at a place where a blade stopped. */
  private made(b: Body): string { return b.sort === 'miscast' ? (this.phase(b) > 0 ? 'lead' : 'soft') : b.sort === 'household' && this.second ? 'soft' : MADE[b.sort] ?? 'soft'; }
  private wall(at: Spot): string { return WALLS[this.look(at)] ?? 'stone'; }
  private look(at: Spot): string {
    let best = 0.6, look = ''; for (const a of this.w.areas) for (const q of a.walls ?? []) {
      if (at.y < (q.y0 ?? -Infinity) - 0.3 || at.y > (q.y1 ?? Infinity) + 0.3) continue; const [x, z] = q.a, X = q.b[0] - x, Z = q.b[1] - z, k = Math.max(0, Math.min(1, ((at.x - x) * X + (at.z - z) * Z) / (X * X + Z * Z || 1))), d = Math.hypot(at.x - x - X * k, at.z - z - Z * k); if (d < best) { best = d; look = q.look ?? ''; }
    } return look;
  }
  /** He knocks on a wall of the Chain while nobody is after him: hollow, instead of the iron of a blow. In a fight a wall is a wall. */
  private knocks(at: Spot): boolean {
    const w = this.w; if (w.here !== 'chain' || !this.got.has('chain') || this.song || this.look(at) !== 'iron' || this.hunted()) return false;
    const link = Math.floor((w.hero.y - KNOCKS.foot + 0.5) / KNOCKS.rise) + 1; if (link !== this.knock.link) this.knock = { link, n: 0, t: 0 };
    this.knock.n++; this.knock.t = KNOCKS.waits; this.play('wall-knock', at, 0.9); return true;
  }
  private knock = { link: 0, n: 0, t: 0 };
  private hunted(): boolean { return this.w.foes.some((f) => f.stance !== 'dead' && (f.stance === 'act' || this.aware.has(f.id))); }
  /** When he has stopped, somebody knocks back; nobody does while he fights. */
  private answers(dt: number): void {
    const k = this.knock; if (!k.n || (k.t -= dt) > 0) return; const more = KNOCKS.more[k.link];
    if (more !== undefined && this.w.here === 'chain' && !this.hunted()) for (let i = 0; i < Math.min(KNOCKS.most, k.n) + more; i++) this.after(i * KNOCKS.gap, 'wall-answer', 0.8); k.n = 0;
  }
  private tubeT = 0;
  /** What he left lying goes along before a broom. Nobody tells it: it is seen by its place, and it scrapes once for as long as it is pushed. */
  private swept(dt: number): void {
    const d = this.w.deeds.drop, l = this.load0; l.t -= dt; const x = d ? d.at[0] : NaN, z = d ? d.at[2] : NaN, far = Math.hypot(x - l.x, z - l.z); l.x = x; l.z = z;
    if (d && far > 0.005 && far < 0.5 && l.t <= 0 && this.got.has('high')) { l.t = 2.4; this.play('load-swept', { x, y: d.at[1], z }, 0.9); }
  }
  private load0 = { x: NaN, z: NaN, t: 0 };
  /** His weapon and what it strikes, in one moment. */
  private bites(on: string, at: Spot, strong: boolean): void {
    const [name, volume, rate] = this.bite[strong ? 'strong' : 'plain'], [, bends, loud] = this.stroke; for (const n of [name, 'on-' + on]) this.kept.add(n);
    this.play(name, at, volume * (OWNED[name] ?? BESIDE) * loud, rate * bends); this.play('on-' + on, at, (strong ? 1 : 0.8) * loud, this.bite.ring * (strong ? 0.94 : 1) * Math.sqrt(bends));
    if (this.w.hero.move === 'heavy' && !DULL.has(name)) { this.kept.add(UNDERNEATH[0]); this.play(UNDERNEATH[0], at, UNDERNEATH[1], UNDERNEATH[2]); }
  }
  /** The kindling axe is in already, and the palm drives it on: the second bite of its strong blow is the smaller one. */
  private get driven(): boolean { const h = this.w.hero; return h.move === 'heavy' && this.w.deeds.worn.right === 'kindling-axe' && h.t > PALM - 0.1; }
  /** The blow he is at. Some weapons have only one or two light ones: the third in a row is counted, not named. */
  private stroke = EVEN; private row = 0; private rowT = -9;
  private counted(move: string, long: number): void { if (/^light/.test(move)) { this.row = move === 'light3' ? 3 : this.clockT < this.rowT ? this.row % 3 + 1 : 1; this.rowT = this.clockT + long + 0.4; move = 'light' + this.row; } this.stroke = STROKES[move] ?? EVEN; }
  /** What has its own pitch in this moment and is not bent. */
  private kept = new Set<string>();
  /** Whoever rolls or lands in the shallow water strikes it with more than a foot, and it falls back. */
  private splashes(): void { this.play('step-water', null, 1, 0.72); this.after(0.28, 'step-water', 0.8); }
  private after(seconds: number, name: string, volume = 1): void { this.later.push({ in: seconds, name, volume }); }
  private music(name: string, fade: number, volume = 0.5): void { if (this.song === name) return; const join = name !== '' && !JOINLESS.has(name) && Object.values(SONGS).some((l) => l.includes(name) && l.includes(this.song)); this.song = name; if (name) this.idle.set(name, 0); this.songV = volume; this.ctx.audio.music(name || null, { volume, fade, join }); if (name) this.sure(name);
    // Of a great fight's pieces only the next one is fetched beside the one that is heard: a minute and a half takes 37 MB of memory.
    const q = Object.values(SONGS).find((l) => l.includes(name)), next = q?.[q.indexOf(name) + 1]; if (next) { this.idle.set(next, 0); void this.ctx.load([next]); } }
  private get bite(): (typeof BITES)[string] { return BITES[this.w.deeds.worn.right ?? ''] ?? BITES.sword; }
  /** The iron of the Chain rings through the whole link. */
  private floor(b: Body): string { const look = this.w.ground.under?.(b.x, b.z, b.y + 0.1)?.floor.look ?? '', here = this.w.here; if (look === 'iron' && here === 'chain' && this.got.has('chain')) return 'link'; return (look === 'roof' && here && ROOFS[here]) || (UNDER[look] ?? 'stone'); }

  /** The step of this floor: the finer kind of it and of his gait, as far as there are sounds for it. */
  private step(b: Body, gait = ''): string {
    const plain = this.floor(b), look = this.w.ground.under?.(b.x, b.z, b.y + 0.1)?.floor.look ?? '', here = this.w.here ?? '', finer = FINER[here]?.[look] ?? FINER[''][look], on = finer && HAVE.has('step-' + finer) && PLACES[here]?.includes('step-' + finer) ? finer : plain;
    return 'step-' + on + (gait && HAVE.has(`step-${on}-${gait}`) ? '-' + gait : '');
  }

  tell(n: News): void {
    const w = this.w, h = w.hero;
    switch (n.t) {
      case 'step': this.void = false; if (h.mired === 2) { this.play('lead-step', null, h.running ? 0.8 : 0.6); break; } this.play(this.step(h, h.load >= 2 ? 'laden' : h.running ? 'run' : ''), null, (h.running ? 0.6 : 0.38) * (this.hush ? 0.55 : 1)); if (h.load >= 2 && ++this.steps % 2) this.play('gear', null, h.running ? 0.5 : 0.35); break;
      case 'roll': { const on = this.floor(h); this.play(h.load >= 2 ? 'roll-heavy' : 'roll', null, on === 'felt' || on === 'straw' || on === 'water' ? 0.6 : 0.9); if (on === 'link') this.play('roll-link', null, 0.7); if (on === 'water') this.splashes(); break; }
      case 'tired': this.play('spent'); break;
      case 'empty': this.play('empty'); break;
      case 'spilled': this.play('empty', null, 0.8, 0.85); break;
      case 'windup': this.begins(n.who, n.move); break;
      case 'hit':
        if (n.who === h && n.by?.sort === 'sweeper') { this.play('sweep-shoves'); break; }
        if (n.who.sort === 'gatherer') this.play('gather-gives', n.at, 0.6);
        if (n.who === h) { this.play('hurt', null, n.heavy ? 1 : 0.85, n.heavy ? 0.92 : 1); break; }
        // What is thrown or falls has no weight of a weapon.
        if (n.by !== h || h.stance !== 'act' || !mvOf(h)) { this.play(n.heavy ? 'hit-heavy' : 'hit', n.at); break; }
        { this.bites(this.made(n.who), n.at, (n.heavy || h.move === 'heavy') && !this.driven); if (h.move === 'heavy' && w.deeds.worn.right === 'hook') this.after(0.16, 'axe-pulls', 0.9); } break;
      case 'guarded': if (n.who === h && w.deeds.worn.left === 'quilt') this.play('quilt-takes', n.at, (mvOf(n.by)?.force ?? 1) >= 3 ? 1 : 0.8); else if (n.by.sort === 'trimmer') this.play('trim-shield', n.at); else this.play((mvOf(n.by)?.force ?? 1) >= 3 ? 'block-heavy' : 'block', n.at); break;
      case 'guard-broken': this.play('guard-break'); break;
      case 'parried': if (h.move === 'heavy' && h.stance === 'act' && w.deeds.worn.right === 'coat-stand') this.play('hooks-catch', n.at, 0.5); else this.play('parry', n.at, 1, this.bite.ring); break;
      case 'riposte': case 'backstab': this.play('riposte', n.at, 1, this.bite.end); break;
      case 'caught': if (n.by.sort === 'hookarm') this.play('hook-caught'); else if (n.by.sort === 'sunk') this.play('sunk-grabs'); else if (n.by.sort === 'allbearer') this.play('bear-takes'); else if (n.by.sort === 'unsettled') this.play('rest-holds'); else if (n.by.sort === 'inverted') this.play('invert-holds'); else if (n.by.sort === 'linked') this.play('linked-holds'); else if (n.by.sort === 'underfloor') { this.due = this.due.filter((d) => d.name !== 'under-misses'); this.play('under-grabs'); } break;
      // A rope lies on him; at its end it is taut and gives its one low tone; a knife slides off it while it is slack.
      case 'roped': this.play('noose-lands', n.at); break;
      case 'taut': this.play('noose-tight', n.at); break;
      case 'rope-slid': this.play('knife-slides', n.at); break;
      case 'rope-cut': this.play('noose-parts', n.at); break;
      case 'rope-loose': this.play('noose-slack', n.at, 0.8); break;
      case 'bound': this.play('noose-lands', n.at); break;
      case 'unbound': this.play('noose-slack', n.at, 0.8); break;
      case 'dazed': this.play('stagger', n.at, 1, 0.8); break;
      // Somebody else's: the rope breaks as dully as his own, and the robe goes up.
      case 'cord-cut': this.play('noose-parts', n.at); if (this.got.has('high')) this.after(0.35, 'robe-rises', this.loud(n.at)); break;
      case 'robbed': this.play('weigh-takes', null, 0.9); break;
      case 'repaid': this.after(0.5, 'weigh-returns'); break;
      case 'mired': if (n.who === h) this.play('lead-clings', null, 0.9); break;
      // Whoever cuts off all that sticks out has cut it off his leg.
      case 'cracked': if (n.who === h) this.play(w.foes.some((f) => f.sort === 'trimmer' && f.stance === 'act' && f.move !== 'tidy' && Math.hypot(f.x - h.x, f.z - h.z) < 3) ? 'trim-lead' : 'lead-cracks', null, 0.9); break;
      // What his own weapons do. A foe that pours is heard by its move.
      case 'poured': if (n.who === h) this.play('ladle-pours', n.at, 0.8); break;
      case 'filled': this.play('ladle-fills', null, 0.55); break;
      case 'cast': this.play('spike-thrown', null, 0.9); break;
      // Each one more sits a little higher: at the fifth it is full.
      case 'stuck': this.play('spike-holds', n.at, 0.8, 0.94 + 0.06 * n.count); break;
      case 'glanced': this.play('spike-springs', n.at, 0.8); break;
      case 'fetched': this.play('spikes-back', null, 0.8); break;
      case 'printed': this.play('mold-prints', n.at, 0.8); break;
      case 'skimmed': this.play('pan-takes', null, 0.7); break;
      case 'planted': this.play('post-stands', n.at); break;
      case 'post-hit': this.play('post-struck', n.at, 0.9); break;
      case 'toppled': this.play('post-falls', n.at, 0.9); break;
      case 'pulled': this.play('post-out', null, 0.8); break;
      // The point on the wall: what the wall is made of, lightly.
      // The small chain between the two at the seventh link: a blow that bites rings out, one too light only knocks.
      case 'chain-held': this.play('on-iron', n.at, n.bit ? 1 : 0.4, n.bit ? 0.9 : 1.15); break;
      case 'chain-tips': this.play('chain-bears', null, 0.8, 1.2); break;
      case 'chain-cut': this.play('two-parted', null, 0.9); break;
      case 'chain-freed': this.play('two-freed', null, 0.9); break;
      case 'scraped': if (!this.knocks(n.at)) this.play('on-' + this.wall(n.at), n.at, h.move === 'heavy' ? 0.6 : 0.45, this.bite.ring * 1.1); break;
      case 'no-weapon': this.play('empty', null, 0.6); break;
      case 'clang': { const at = n.at ?? n.who, on = this.wall(at); if (n.who !== h) this.play('on-' + on, at, 0.8); else if (!this.knocks(at)) this.bites(on, at, h.move === 'heavy' && !this.driven); break; }
      // The tube at his ear: somebody walks behind the wall, fainter the farther off. One hearing ends before the next begins.
      case 'overheard': if (this.clockT >= this.tubeT) { this.tubeT = this.clockT + TUBE; this.play('tube-hears', null, Math.max(0.35, 0.9 - n.far * 0.045)); } break;
      // A crumb of lead he threw comes down on the iron of the Chain.
      case 'lead-fell': if (w.here === 'chain' && this.got.has('chain') && w.ground.under?.(n.at.x, n.at.z, n.at.y + 0.3)?.floor.look === 'iron') this.play('crumb-rings', n.at, 0.9, 1, 40); break;
      // The blade comes back: iron in his hand, and what threw it back under it.
      case 'bounced': { const at = n.at ?? n.who; this.play('hit-iron', at); const by = n.who === h ? w.foes.reduce<Body | null>((a, b) => !a || Math.hypot(b.x - at.x, b.z - at.z) < Math.hypot(a.x - at.x, a.z - at.z) ? b : a, null) : null; if (by) { const on = this.made(by); if (on !== 'soft') this.play('on-' + on, at, 0.7, this.bite.ring); } break; }
      case 'opened-up': if (n.who.sort === 'miscast') { this.play('mis-scatters', n.who); this.lies.push({ b: n.who, t: 0, heart: null }); } else if (n.who !== h) { this.play('opened', n.who); if (n.who.sort === 'household' && !this.second) this.play('house-leg', n.who); } break;
      case 'staggered': this.play('stagger', n.who === h ? null : n.at, 0.9); break;
      case 'thrown': this.play('thrown-lead', n.who); break;
      case 'lost-weight': this.after(2.6, 'weight-lost', 0.9); break;
      case 'shed': if (n.who.sort === 'swallower') this.play('gate-spill', n.who); break;
      case 'lost': this.aware.delete(n.who.id); break;
      case 'notice': this.aware.add(n.who.id); if (n.who.sort === 'catcher') this.play('catch-listens', n.who); else if (!SILENT.has(n.who.sort)) this.play('notice', n.who, 0.8, n.who.sort === 'tethered' ? 1.15 : n.who.sort === 'leadback' ? 0.8 : 1); break;
      case 'died':
        // The shadow is lifted down, and the pan is heard then; it does not fall.
        this.due = this.due.filter((d) => d.b !== n.who);
        if (n.who === h) { this.due = []; this.play('death'); this.music('', 1.5); } else { if (n.who.sort === 'shadow') break; /* The linked have been heard as they let go. */ if (n.who.sort === 'linked' && !n.by && (n.who.move === 'torn' || n.who.move === 'pulled')) break; const name = DIES[n.who.sort] ?? 'foe-down'; if (h.move === 'kill' || h.move === 'backstab') this.after(0.6 / this.bite.end, name, this.loud(n.who)); else this.play(name, n.who); if (n.who.sort === 'gatherer') this.after(2, 'ropes-slacken'); }
        break;
      case 'fell': if (n.who.sort === 'leaner' && n.who.loose) this.play('lean-over', n.who); break;
      case 'landed': if (n.deep < 30 && n.who === h && this.floor(h) === 'water') this.splashes(); if (n.deep < 30) this.play({ link: 'land-link', felt: 'land-felt', straw: 'land-felt', grass: 'land-grass', water: 'land-grass' }[this.floor(n.who)] ?? 'land', n.who === h ? null : n.who, Math.min(1, 0.4 + n.deep * 0.12)); break;
      case 'weight': this.after(0.6, 'weight'); break;
      case 'dropped': this.after(0.66, 'weight-left', 0.22); this.after(0.96, 'weight-left', 0.16); this.after(1.6, 'weight-left', 0.8); break;
      case 'laid-down': this.play('weight-left'); break;
      case 'picked-up': this.play('weight-back'); break;
      case 'lit': this.play('lamp-lit'); if (w.deeds.lit.length > 1) this.lowers = 3; break;
      case 'rested': this.after(this.now.has('lamp-lit') ? 1.6 : 0, 'rest', 0.9); this.resting = true; this.music('lamp', 2.5, 0.5); this.moves(2.5);
        for (const a of w.areas) for (const q of a.shops ?? []) if (w.deeds.done.includes(q.id + '-3') && !this.rung.has('risen ' + q.id)) { this.rung.add('risen ' + q.id); this.after(4, 'house-lighter', 0.8); } break;
      // The flask passes into his hand; what makes it hold more is a small clear thing, what makes it better goes into the body. Each step sits a little higher.
      case 'flask-given': this.play('flask-passes'); break;
      case 'flask-raised': n.what === 'more' ? this.play('flask-holds-more', null, 0.9, 0.94 + 0.015 * n.level) : this.play('flask-does-more', null, 0.9, 0.94 + 0.015 * n.level); break;
      // The flame takes him away and he breathes at another one.
      case 'travelled': this.play('way-goes', null, 0.9); this.due = []; this.going.clear(); break;
      case 'arrived': this.echoAt = this.shape(); this.rings(0.3); this.play('way-comes', null, 0.9); this.moves(4); this.walks.clear(); this.aware.clear(); break;
      case 'woke': this.echoAt = this.shape(); this.rings(0.3); this.play('wake'); this.moves(4); this.walks.clear(); this.aware.clear(); break;
      case 'opened': { if (n.id === 'pillar-plumb') { this.play('plumb-falls'); break; }
        // A wall that turns over and lies as a slope lands after a little more than a second.
        if (w.areas.some((a) => a.floors.some((f) => f.door === n.id))) { this.play('drop-loose'); this.after(1.1, 'drop-wardrobe'); break; }
        if (w.areas.some((a) => a.links.some((l) => l.id === n.id && l.kind === 'ladder' && l.look !== 'holes'))) { this.play('ladder-down'); break; }
        const d = w.areas.flatMap((a) => a.doors).find((q) => q.id === n.id); this.play(d && !d.side ? 'door-turns' : 'bar'); if (d?.side) this.after(0.9, 'door-turns', 0.8); break; }
      case 'locked': case 'other-side': this.play('door-shut'); break;
      case 'too-light': this.play('too-light'); break;
      case 'too-heavy': this.play('too-heavy'); break;
      case 'moved': { const l = w.areas.flatMap((a) => a.links).find((q) => q.id === n.id); if (l?.self) { if (w.here !== 'high') this.play('street-sinks'); } else if (l && h.way !== 'lift') this.play('rope-pull'); /* He calls it: the rope is all he has of it here. */ break; }
      case 'found': this.after(this.now.has('house-ends') ? 9.2 : this.now.has('bear-falls') ? 24 : this.now.has('gate-dies') || this.now.has('ruler-dies') ? 4.6 : 0, 'found', 0.8); break;
      case 'crashed': this.play(w.boss?.sort === 'allbearer' || w.here === 'low' ? 'bear-lump' : this.what(n.at), n.at, 1, 1, 60); break;
      case 'sunk-in': this.play('floor-goes'); break;
      case 'carried-off': this.play('weight-back', n.who, 0.7, 0.8); break;
      case 'set-down': this.play('weight-left', n.who); break;
      case 'broke': if (this.got.has('field')) this.play('junk-breaks'); else this.play('laden-topple', null, 0.9, 1.5); break;
      case 'settled': this.play('earth-takes', n.who, 0.7); break;
      case 'slid': this.play('ink-slips', null, 0.9); break;
      // He lifts it down, the empty pan rings once, and then nothing is heard at all, no air either, until he takes a step.
      case 'lifted': this.drums = false; this.music('', 0.5); this.after(2.6, 'shade-lifted'); this.after(5.6, 'pan-last'); this.void = true; break;
      case 'beat': this.play('beat' + Math.max(1, Math.min(3, n.row)), null, 0.8); break;
      case 'shattered': this.play('shattered'); break;
      case 'burst': this.play('burst'); break;
      case 'room': { const own = SONGS[n.boss.sort] ?? SONGS.swallower; this.play('mist'); this.voiceT = 2; this.second = false; this.drums = n.boss.sort === 'shadow'; this.music(own[0], 1.2, BATTLE); void this.ctx.load(SCALE); break; }
      // The Household counts itself once more, to the empty place; nothing may cover that.
      case 'won': this.music('', 2.5); if (n.boss.sort === 'shadow') { this.drums = false; break; } if (ENDS[n.boss.sort]) { const [name, wait] = this.end = ENDS[n.boss.sort]; this.endT = wait; void this.ctx.load([name]); this.idle.set(name, 0); break; } if (n.boss.sort !== 'swallower') this.after(n.boss.sort === 'household' ? 11 : 7.5, 'scale-moves'); break;
      default: break;
    }
  }

  private phase(b: Body): number { return this.w.parts?.phase(b) ?? 0; }
  /** A move begins: everything one will hear of it, by the clock of the body. */
  private begins(b: Body, move: string): void {
    this.due = this.due.filter((d) => d.b !== b); const mv = mvOf(b); if (!mv || MUTE.has(move)) return;
    const put = (name: string, before: number, volume = 1, rate = 1): void => { this.due.push({ b, move, at: before === 9 ? 0 : Math.max(0, mv.hit - before / rate), name, volume, rate, hit: mv.hit }); };
    if (b === this.w.hero) this.counted(move, mv.free ?? 1);
    if (move === 'collapse' || move === 'stand') this.second = true;
    const says = b === this.w.hero ? undefined : saysOf(b.sort, move, this.phase(b)); if (says) for (const s of says) put(...s);
    else if (b === this.w.hero && mv.reach > 0 && AIRY[this.w.deeds.worn.right ?? ''] && [undefined, mv.shape].includes(AIRY[this.w.deeds.worn.right as string][2])) { const [name, before] = AIRY[this.w.deeds.worn.right as string], strong = (mv.force ?? 1) >= 3, [bends, , loud] = this.stroke; put(name, before, (move === 'heavy' ? 1 : strong ? 0.9 : 0.8) * loud, move === 'heavy' ? bends : bends * (strong ? 0.94 : 1));
      // The great sword does not stop in what it strikes: its strong blow ends on the ground.
      if (name === 'great-swing' && move === 'heavy') this.due.push({ b, move, at: mv.hit + 0.08, name: 'great-falls', volume: 0.9, rate: 1, hit: mv.hit });
      // The palm on the cloth at the back of the axe.
      if (move === 'heavy' && this.w.deeds.worn.right === 'kindling-axe') this.due.push({ b, move, at: PALM, name: 'on-soft', volume: 0.7, rate: 1.15, hit: mv.hit }); }
    else if (mv.reach > 0) { const own = b === this.w.hero, [bends, , loud] = own ? this.stroke : EVEN; (mv.force ?? 1) >= 2 || own && move === 'heavy' ? put('swing-heavy', 0.15, own && move !== 'heavy' ? loud * 0.75 : loud, bends) : put('swing', 0.07, 0.9 * loud, bends); }
  }

  // ───────── All the time ─────────
  /** Once a frame, after the news. `still`: a sheet lies on the screen and the world stands. */
  update(dt: number, still: boolean): void {
    const w = this.w, h = w.hero; this.long.update(dt); this.asks(dt);
    for (const l of this.later) if ((l.in -= dt) <= 0) this.play(l.name, null, l.volume); this.later = this.later.filter((l) => l.in > 0);
    if (!still) {
      if (this.resting) { this.resting = false; this.music('', 3); }
      const many = w.foes.filter((f) => f.stance !== 'dead' && (f.stance === 'act' || this.aware.has(f.id)) && Math.hypot(f.x - h.x, f.z - h.z) < 12).length > 1, sign = (d: Due): void => { if (many && d.b !== h && d.hit - d.at >= SIGN.before) { this.signs.add(d.name); this.signT = SIGN.long; } else if (d.b !== h) this.falls.add(d.name); };
      for (const d of this.due) if (d.b.move !== d.move || d.b.stance !== 'act') { d.at = -1; if (d.name === 'call-1') this.play('call-cut', d.b); }
      else if (FITS[d.name]) { const left = (d.hit - d.b.t) / d.b.pace; if (left <= FITS[d.name] / 0.7) { sign(d); this.play(d.name, d.b, d.volume, Math.min(2, FITS[d.name] / Math.max(0.1, left)), 60); d.at = -1; } }
      else if (d.b.t >= d.at) { sign(d); this.play(d.name, d.b === h ? null : d.b, d.volume, d.b !== h && d.b.pace < 1 && d.b.pace > 0.6 && d.at < (mvOf(d.b)?.hit ?? 0) - 0.05 ? d.rate * d.b.pace : d.rate, d.name === 'call-1' || d.b === w.boss ? 60 : 26); if (d.b === h) this.kept.add(d.name); d.at = -1; if (d.name === 'call-1') for (const [k, wait] of [[2, 0.9], [3, 1.6], [4, 2.3]]) this.after(wait, `call-${k}`, this.loud(d.b, 60)); }
      this.due = this.due.filter((d) => d.at >= 0);
      // The swallow comes 0.45 s after the stopper, and the life with it.
      const sips = h.stance === 'act' && h.move === 'drink'; if (sips && !this.sip && h.t >= 0.17) { this.sip = true; this.play('drink'); } else if (!sips) this.sip = false;
      const u = h.way === 'ground' ? w.ground.under?.(h.x, h.z, h.y) : null, creaks = !!u && u.floor.bears !== undefined && h.load > u.floor.bears; if (creaks && !this.creaks) this.play('too-heavy'); this.creaks = creaks;
      // The mark of the beam he stands at; a load lost by dying needs no word more.
      if (h.load !== this.load) { if (this.load >= 0 && h.stance !== 'dead') this.after(0.9, h.load > this.load ? 'heavier' : 'lighter'); this.load = h.load; }
      this.goes(dt); this.counts(dt); this.runs(); this.cast(dt); this.small(dt); this.fight(dt); this.lifts(dt); this.hangs(dt); this.far(dt);
    }
    this.place(dt); this.fetch(); this.tones(dt); this.inside(dt); this.above(); this.blows(dt, still); this.rests(dt);
    for (const [name, weaker] of Object.entries(OVER)) if (this.now.has(name)) for (const q of [...this.now.keys()]) if (weaker(q)) this.now.delete(q);
    this.clockT += dt; this.crowd *= Math.exp(-dt * 5);
    for (const [name, o] of this.now) {
      // One wide blow through three of them and into the wall: each is bitten, but what they are made of, how they lose their balance and what they spill, is told once.
      const once = name.startsWith('on-') ? 'on-' : name === 'stagger' || name.endsWith('-spills') ? name : ''; if (once) { if (this.clockT - (this.heard.get('once ' + once) ?? -9) < ONCE) continue; this.heard.set('once ' + once, this.clockT); }
      const soon = this.clockT - (this.heard.get(name) ?? -99) < AGAIN && !KEEPS.test(name) && !this.kept.has(name); this.heard.set(name, this.clockT);
      // Many at once are each a little softer, else the sum breaks.
      // More than seven in a quarter of a second no ear can tell apart: what was heard a moment ago is left out then, unless it is a sign or his own.
      this.lately = this.lately.filter((t) => this.clockT - t < 0.25); if (this.lately.length >= 5 && soon && !this.signs.has(name) && !OWN_NEWS.test(name)) continue; this.lately.push(this.clockT);
      const first = this.signs.has(name), v = Math.min(1, o.volume * level(name) * (first ? SIGN.lifts : this.signT > 0 && !OWN_NEWS.test(name) && !this.falls.has(name) ? SIGN.softer : 1)), room = first ? 1 : Math.max(0.65, Math.min(1, CROWD / (this.crowd + v))); this.crowd += v;
      hear(this.ctx, name, { volume: v * room, rate: soon ? o.rate * (1 + (Math.random() * 2 - 1) * BENDS) : o.rate });
    }
    this.now.clear(); this.signs.clear(); this.falls.clear(); this.kept.clear(); this.signT -= dt;
  }

  /** The feet of the foes: heavy ones are heard at every step, light ones hardly ever. */
  private goes(dt: number): void {
    for (const f of this.w.foes) {
      let q = this.walks.get(f.id); if (!q) this.walks.set(f.id, q = { does: -1, round: f.id, x: f.x, z: f.z, far: 0, t: 1 + (f.id % 5) });
      const d = Math.hypot(f.x - q.x, f.z - q.z); q.x = f.x; q.z = f.z; if (f.sort === 'unsettled') { if (f.stance === 'dead') this.laid.add(f.id); else if (this.laid.delete(f.id)) this.play('rest-rises', f); } if (f.stance === 'dead' || d > 1) continue; q.t -= dt;
      if (f.sort === 'tethered') { if (q.t <= 0) { q.t = 4 + Math.random() * 4; if (f.stance === 'idle') this.play('tied-near', f, 0.9); } continue; }
      const c = FIRST.test(f.key) || DOES[f.sort]?.not && f.key.startsWith(DOES[f.sort].not!) ? undefined : DOES[f.sort]; if (c) this.does(f, c, q, d, dt);
      const near = c ? undefined : NEAR[f.sort]; if (near && q.t <= 0) { q.t = near[1] + Math.random() * near[2]; if (f.stance === 'idle' && (f.sort === 'rummager' ? d < 0.01 : !this.aware.has(f.id))) this.play(near[0], f, 0.9, 1, near[3]); }
      if (f.stance !== 'idle') continue; q.far += d;
      const feet = f.sort === 'household' && this.second ? undefined : FEET[f.sort] ?? FEET[`${f.sort}.${this.phase(f)}`]; if (feet) { if (q.far > feet[1]) { q.far = 0; this.play(feet[0], f, 0.9); } continue; }
      const big = f.sort === 'swallower'; if (big && f.lift > 0.3) { if (q.far > 6) { q.far = 0; this.play('gate-drift', f, 0.6); } continue; }
      if (q.far > (big ? 1.7 : f.sort === 'leadback' ? 0.95 : 1.3)) { q.far = 0; big ? this.play('gate-step', f) : f.sort === 'leadback' ? this.play('laden-step', f, 0.9) : f.mired === 2 ? this.play('lead-step', f, 0.7) : this.play(this.step(f), f, 0.7); }
    }
  }
  /** One that knows of nobody, at its small occupation: by what is drawn of it, or by a clock of its own while a wall or his back hides it. On its way it is heard with the first of its sounds now and then. */
  private does(f: Body, c: (typeof DOES)[string], q: { does: number; round: number; t: number }, d: number, dt: number): void {
    const seen = doing.get(f), was = q.does, moves = dt > 0 && d / dt > 0.3; doing.delete(f);
    if (f.stance !== 'idle' || this.aware.has(f.id) || this.w.parts?.awake?.(f)) { q.does = -1; return; }
    if (moves && !c.strolls) { q.does = -1; if (q.t <= 0) { q.t = 4 + Math.random() * 4; this.play(c.at[0][1], f, 0.9, 1, BUSY); } return; }
    let now = seen?.clip === c.clip ? seen.t % c.long : was < 0 ? (f.id * 0.382) % 1 * c.long : was + dt; if (now >= c.long) now -= c.long; q.does = now; if (was < 0) return;
    // It went on, not somewhere else: a figure that comes into sight again may be at another moment.
    const on = (now - was + c.long) % c.long; if (on > 0.25) return; if (now < was) q.round++; if (c.pauses && q.round % 3 === 2) return;
    for (const [at, name, volume = 1] of c.at) if ((at - was + c.long) % c.long < on) this.play(name, f, volume, 1, BUSY);
  }
  /** The Household at its table, until somebody comes in: six knocks, and nothing where the seventh sits. */
  private counts(dt: number): void {
    const f = this.w.foes.find((q) => q.sort === 'household'), c = this.count; if (!f || f.stance !== 'idle' || GREAT.has(this.song)) { c.id = -1; return; }
    if (c.id !== f.id) { c.id = f.id; c.t = 0; } const [first, gap, round] = KNOCK, was = c.t; c.t += dt;
    for (let k = 0; k < 7; k++) { const at = first + gap * k; if (was < at && c.t >= at) this.play(k < 6 ? `count-${k + 1}` : 'count-missing', f, 1, 1, 60); }
    if (c.t >= round) c.t -= round;
  }
  /** The one that cannot stop is heard for as long as it runs. */
  private runs(): void {
    const f = this.w.foes.find((q) => q.sort === 'leaner' && q.stance === 'act' && q.move === 'lean' && !!q.loose);
    if (f) { this.rush ??= this.long.loop('lean-rush', { volume: 0 }); this.rush.volume = this.loud(f); } else if (this.rush) { this.rush.stop(0.08); this.rush = null; }
  }
  /** The Cold Foundry: what lies in pieces and hums in the middle, shears that find nothing to cut, two hammers far away. */
  private cast(dt: number): void {
    for (const q of this.lies) {
      q.t += dt; if (q.b.stance === 'open') { if (q.t > 0.25 && !q.heart) q.heart = this.long.loop('mis-heart', { volume: 0 }); if (q.heart) q.heart.volume = this.loud(q.b); continue; }
      q.heart?.stop(0.12); if (q.b.stance !== 'dead') this.play('mis-gathers', q.b); q.t = -1;
    }
    this.lies = this.lies.filter((q) => q.t >= 0); let hammers = 0, busy = false;
    for (const f of this.w.foes) {
      if (f.sort === 'striker' && f.key.startsWith(DOES.striker.not!)) { if (f.stance !== 'idle' || this.aware.has(f.id)) busy ||= f.stance !== 'dead'; else hammers = Math.max(hammers, this.loud(f, HAMMERS)); }
      if (f.sort === 'trimmer' && f.stance === 'idle' && this.aware.has(f.id) && (this.snips -= dt) <= 0) { this.snips = 2.2 + Math.random() * 2.2; this.play('trim-circles', f, 0.8); }
    }
    if (busy) hammers = 0; if (hammers > 0.03 && !this.beats) { this.idle.set('strike-far', 0); this.beats = this.long.loop('strike-far', { volume: 0 }); this.beatsV = 0; }
    if (this.beats) { this.beatsV += (hammers - this.beatsV) * Math.min(1, dt * (busy ? 8 : 1.5)); this.beats.volume = this.beatsV; if (hammers <= 0.03 && this.beatsV < 0.03) { this.beats.stop(0.2); this.beats = null; } }
  }
  /** What one only notices when nothing else happens: a sign near by, the neighbours, a bell in the pocket. */
  private small(dt: number): void {
    const w = this.w, h = w.hero, sign = (id: string): number => { for (const a of w.areas) for (const q of a.signs ?? []) if (q.id === id && Math.abs(q.at[1] - h.y) < 6) return Math.hypot(q.at[0] - h.x, q.at[2] - h.z); return Infinity; };
    this.hush = w.here === 'field' && h.x > PATH.x[0] && h.x < PATH.x[1] && h.z > PATH.z[0] && h.z < PATH.z[1];
    // Beneath the open umbrella.
    const hangs = h.way === 'fall' && h.guard && w.deeds.worn.left === 'umbrella'; if (hangs && !this.cloth) { this.play('umbrella-opens', null, 0.4); this.cloth = this.long.loop('umbrella-falls', { volume: 0.7 }); } else if (!hangs && this.cloth) { this.cloth.stop(0.12); this.cloth = null; }
    const ticks = this.got.has('field') ? Math.max(0, 1 - sign('look-clocks') / CLOCKS) ** 1.2 * 0.8 : 0;
    if (ticks > 0.02) { if (!this.clock) { this.idle.set('clocks', 0); this.clock = this.long.loop('clocks', { volume: 0 }); } this.clock.volume = ticks; } else if (this.clock) { this.clock.stop(0.3); this.clock = null; }
    this.lamplighter(dt);
    const [sx, sy, sz] = STREET.at, far = w.here === 'pillar' && w.deeds.done.includes(STREET.after) && !GREAT.has(this.song) && Math.abs(h.y - sy) < 4 ? Math.hypot(h.x - sx, h.z - sz) : Infinity, lives = Math.max(0, Math.min(1, (STREET.near - far) / (STREET.near - STREET.full))) ** 1.5 * 0.9;
    if (lives > 0 && !this.street) { this.idle.set('street-behind', 0); this.street = this.long.loop('street-behind', { volume: 0 }); this.streetV = 0; }
    if (this.street) { this.streetV += (lives - this.streetV) * Math.min(1, dt * 1.5); this.street.volume = this.streetV; if (!lives && this.streetV < 0.01) { this.street.stop(0.3); this.street = null; } }
    if (Object.values(w.deeds.worn).includes('doorbell')) for (const f of w.foes) {
      const key = `bell ${f.id}`; if (f.stance === 'idle' && HIDE.has(f.sort) && !this.aware.has(f.id) && !this.rung.has(key) && Math.hypot(f.x - h.x, f.z - h.z) < BELL && Math.abs(f.y - h.y) < 4) { this.rung.add(key); this.play('doorbell', null, 0.4); }
    }
    this.sinks(dt); this.outside(dt); this.sells(); this.houses(dt); this.lane(dt); if (this.song) return;
    if (this.got.has('field')) {
      if ((this.ropeIn -= dt) <= 0) { const d = sign('look-rope'); this.ropeIn = d < ROPE ? 28 + Math.random() * 30 : 3; if (d < ROPE) this.play('anchor-rope', null, 1 - d / ROPE * 0.5); }
      // Each home has its neighbours once: a cup, a chair, a page.
      const home = this.home ? this.spot((a) => a === 'home') : undefined; this.stays = home ? this.stays + dt : 0;
      if (home) for (const [i, name] of ['home-cup', 'home-chair', 'home-page'].entries()) { const key = `${name} ${home.at.join(' ')}`; if (this.stays > 6 + i * 9 && !this.rung.has(key)) { this.rung.add(key); this.play(name, null, 0.7); } }
    }
    if (this.got.has('pillar') && !this.rung.has('bowl') && sign('look-wedges') < BOWL) { this.rung.add('bowl'); this.play('bowl-wood', null, 0.8); }
  }
  /** The lamplighter, when she is there: nothing but cloth, a small flame and a cord, and all of it grows and goes slowly. */
  private lamplighter(dt: number): void {
    const w = this.w, h = w.hero, g = w.guest; if (!g && !this.linen) { this.facing = false; this.lowers = Math.max(0, this.lowers - dt); return; }
    const far = g && Math.abs(g[1] - h.y) < 4 && !GREAT.has(this.song) ? Math.hypot(g[0] - h.x, g[2] - h.z) : Infinity, up = floats(w.deeds), near = (m: number): number => Math.max(0, 1 - far / m);
    const to = [near(GUIDE.cloth) ** 1.2, near(GUIDE.flame) ** 1.2]; if (to[0] > 0 && !this.linen) { for (const n of ['guide-cloth', 'guide-flame']) this.idle.set(n, 0); this.linen = this.long.loop('guide-cloth', { volume: 0 }); this.wick = this.long.loop('guide-flame', { volume: 0 }); this.guideV = [0, 0]; }
    if (this.linen && this.wick) { for (const i of [0, 1]) this.guideV[i] += (to[i] - this.guideV[i]) * Math.min(1, dt * 1.2); this.linen.volume = this.guideV[0]; this.wick.volume = this.guideV[1]; if (!to[0] && this.guideV[0] < 0.01) { this.linen.stop(0.3); this.wick.stop(0.3); this.linen = this.wick = null; } }
    // The wind pulls at her as long as she floats.
    const does = w.guestDoes; if (does !== undefined) {
      if (does !== this.did) { this.did = does; this.didT = 0; } const was = this.didT; this.didT += dt;
      for (const [at, name, volume] of MOVES[does] ?? []) if (was <= at && this.didT > at) this.play(name, null, volume * (name === 'guide-cord' ? near(GUIDE.cord) ** 0.7 * (0.5 + up * 5) : near(GUIDE.cloth) ** 0.5));
    } else if (far < GUIDE.cord && (this.pull -= dt) <= 0) { this.pull = GUIDE.waits[0] + Math.random() * GUIDE.waits[1]; if (up > 0.02) this.play('guide-cord', null, near(GUIDE.cord) ** 0.7 * (0.5 + up * 5)); }
    // Her sleeve follows as she turns to him.
    this.turnT -= dt; const looks = far < GUIDE.turns && does === undefined; if (looks && !this.facing && this.turnT <= 0) { this.turnT = 12; this.play('guide-turns', null, 0.8); } this.facing = looks;
    // One lamp more has been lit, and she comes down a little; with the last one she touches the ground.
    if (this.lowers > 0 && (this.lowers -= dt) <= 0 && far < GUIDE.cloth) this.play(up > 0 ? 'guide-slack' : 'guide-toe', null, 0.9);
  }
  /** The two regions far down: the slow clock of the foundry, its shelves, the creeping slope; the weight over the buried streets and those who live beneath. */
  private sinks(dt: number): void {
    const w = this.w, h = w.hero, cast = w.here === 'foundry' && this.got.has('foundry'), slope = cast ? Math.max(0, 1 - Math.hypot(h.x - SLOPE.at[0], (h.y - SLOPE.at[1]) * 2, h.z - SLOPE.at[2]) / SLOPE.near) ** 1.3 * 0.8 : 0;
    if (slope > 0.02) { if (!this.creep) { this.idle.set('lead-runs', 0); this.creep = this.long.loop('lead-runs', { volume: 0 }); } this.creep.volume = slope; } else if (this.creep) { this.creep.stop(0.3); this.creep = null; }
    if (this.song) return;
    if (cast) {
      if ((this.dripT -= dt) <= 0) { this.dripT = DRIP[0] + Math.random() * DRIP[1]; this.play('lead-drips', null, this.air === 'air-outside' ? 0.25 : 0.7); }
      for (const a of w.areas) if (a.id === 'foundry') for (const q of a.walls) {
        if (q.look !== 'shelf' || Math.abs((q.y0 ?? 0) - h.y) > 2) continue; const key = `shelf ${q.a.join(' ')}`; if (this.rung.has(key) || Math.hypot((q.a[0] + q.b[0]) / 2 - h.x, (q.a[1] + q.b[1]) / 2 - h.z) > SHELF) continue;
        this.rung.add(key); this.play(SHELVES.find(([above]) => (q.y0 ?? 0) > above)![1], null, 0.8);
      }
    }
    if (w.here === 'low' && this.got.has('low')) {
      if ((this.beamT -= dt) <= 0) { this.beamT = 22 + Math.random() * 26; this.play('press-far', null, 0.8); }
      if ((this.livesT -= dt) <= 0) { this.livesT = 35 + Math.random() * 40; this.play('below-lives', null, 0.6); }
      // The ring of homes round it, far off: a bit of talk, or a window put shut. Never while anybody is after him, and not down in the buried streets.
      if (h.y > -114 && !w.foes.some((f) => f.stance !== 'idle' && f.stance !== 'dead') && (this.folkT -= dt) <= 0) { this.folkT = FOLK.waits[0] + Math.random() * FOLK.waits[1]; this.play(Math.random() < FOLK.talk ? 'folk-far' : 'shutter-far', null, this.air === 'air-press' ? FOLK.open : FOLK.roof); }
    }
  }
  /** The wind at the nearest opening of the Chain. It grows as he comes near and sinks when he turns his back to it. */
  private outside(dt: number): void {
    const w = this.w, h = w.hero; let to = 0;
    if (w.here === 'chain' && !GREAT.has(this.song)) for (const a of w.areas) if (a.id === 'chain') for (const q of (a as { props?: { model: string; at: readonly number[] }[] }).props ?? []) {
      if (!HOLES.parts.includes(q.model)) continue; const x = q.at[0] - h.x, y = q.at[1] + HOLES.up - (h.y + 1.6), z = q.at[2] - h.z, flat = Math.hypot(x, z), d = Math.hypot(x, y * 1.5, z); if (d > HOLES.near) continue;
      // Beside the opening it does not matter much where he looks.
      const near = Math.min(1, (HOLES.near - d) / (HOLES.near - HOLES.full)) ** 1.4, a0 = h.face / 180 * Math.PI, looks = flat < 0.1 ? 1 : (x * Math.sin(a0) + z * Math.cos(a0)) / flat, turned = HOLES.back + (1 - HOLES.back) * (looks + 1) / 2;
      // A little short of the sill, or the wall round the opening itself would count.
      const k = Math.max(0, 1 - 0.8 / Math.max(flat, 0.8)), shut = k > 0 && w.ground.ray({ x: h.x, y: h.y + 1.6, z: h.z }, { x: h.x + x * k, y: h.y + 1.6 + y * k, z: h.z + z * k }) < 1;
      to = Math.max(to, near * turned * (shut ? HOLES.wall : 1));
    }
    to *= HOLES.loud * (this.song ? 0.5 : 1);
    if (to > 0.01 && !this.hole) { this.idle.set('hole-wind', 0); this.hole = this.long.loop('hole-wind', { volume: 0 }); this.holeV = 0; }
    if (this.hole) { this.holeV += (to - this.holeV) * Math.min(1, dt * 2.5); this.hole.volume = this.holeV; if (to <= 0.01 && this.holeV < 0.012) { this.hole.stop(0.4); this.hole = null; } }
  }
  /** The High Pan and the Chain: what stays taut, what is said through a ceiling, what a joint does as he passes it, and what comes from overhead now and then. */
  private hangs(dt: number): void {
    const w = this.w, h = w.hero, id = w.here === 'high' || w.here === 'chain' ? w.here : '', of = id && this.got.has(id) ? w.areas.find((a) => a.id === id) : undefined, far = (at: readonly number[]): number => Math.hypot(at[0] - h.x, (at[1] - h.y) * 1.5, at[2] - h.z);
    this.below(dt); this.answers(dt); this.swept(dt); if (!of && !this.hold.size) return;
    for (const [sign, [name, near, after]] of Object.entries(HELD)) {
      const at = of?.signs?.find((q) => q.id === sign)?.at, there = at && (!after || w.deeds.done.some((d) => d.endsWith(after))) && !(name === 'two-chain' && w.deeds.done.some((d) => d === 'chain-cut' || d === 'chain-pulled')), v = there ? Math.max(0, 1 - far(at) / near) ** 1.2 * 0.9 : 0, l = this.hold.get(sign);
      if (v > 0.02) { if (l) l.volume += (v - l.volume) * Math.min(1, dt * 3); else { this.idle.set(name, 0); this.hold.set(sign, this.long.loop(name, { volume: 0 })); } } else if (l) { l.stop(0.4); this.hold.delete(sign); }
    }
    if (!of || GREAT.has(this.song)) return;
    for (const q of (of as { airs?: Air[] }).airs ?? []) {
      const again = SAID[q.air]; if (again === undefined) continue; const key = `${q.air} ${q.at.join(' ')}`, d = far(q.at);
      if (d < q.r && !this.rung.has(key)) { this.rung.add(key); this.play(q.air, null, 0.8); } else if (again && d > q.r + 5) this.rung.delete(key);
    }
    if (this.song || w.foes.some((f) => f.stance === 'act')) return; const t = this.hangT, wait = (n: keyof typeof HANGS): number => HANGS[n][0] + Math.random() * HANGS[n][1];
    if (id === 'high') {
      if ((t.rope -= dt) <= 0) { t.rope = wait('rope'); this.play('rope-hums', null, 0.7); }
      if ((t.walks -= dt) <= 0) { t.walks = wait('walks'); if (this.air === 'air-rooms') this.play('above-walks', null, 0.8); }
    } else {
      if ((t.bears -= dt) <= 0) { t.bears = wait('bears'); this.play('chain-bears', null, 0.8); }
      if ((t.drags -= dt) <= 0) { t.drags = wait('drags'); this.play('chain-drags', null, 0.6); }
    }
  }
  /** The Mud Bed is so quiet that a drop counts. After a while the tune is there, once in a journey, as long as it is. */
  private below(dt: number): void {
    const w = this.w, b = this.bed; if (w.here !== 'mud' || !this.got.has('mud') || this.song || w.foes.some((f) => f.stance === 'act')) return;
    if ((b.water -= dt) <= 0) { b.water = BED.water[0] + Math.random() * BED.water[1]; this.play('bed-water', null, 0.7); }
    if ((b.iron -= dt) <= 0) { b.iron = BED.iron[0] + Math.random() * BED.iron[1]; this.play('far-iron', null, 0.7); }
    if (b.whole >= 0 && this.air === 'air-bed' && (b.whole += dt) > BED.whole) { b.whole = -1; this.end = ['whole', 0, BED.long]; this.music('whole', 0.05, 0.5); this.endT = -BED.long; this.endBy = performance.now() + BED.long * 1000; }
  }
  /** A shop is a window and a hand: it comes out to him, the weight sinks it, what he bought is pushed over the sill; the house goes down by a little, and goes up one night. */
  private deals: { done: readonly string[] | null; long: number; of: string; paid: number; sunk: number } = { done: null, long: 0, of: '', paid: 0, sunk: 0 };
  private sells(): void {
    const w = this.w, h = w.hero; if (w.here !== 'street' || !this.got.has('street')) { this.at = ''; this.paid = -1; return; }
    const at = h.stance === 'dead' ? '' : sill(w.areas, h, this.at); if (at !== this.at) { this.play(at ? 'hand-out' : 'window-shuts', null, at ? 0.7 : 0.4); this.at = at; }
    // Counted anew only when something was done or an area came or went.
    const { done } = w.deeds, c = this.deals; let of = ''; for (const a of w.areas) of += a.id + ' ';
    if (c.done !== done || c.long !== done.length || c.of !== of) { c.done = done; c.long = done.length; c.of = of; c.paid = c.sunk = 0; for (const n of done) { if (n.startsWith('sold-')) c.paid++; for (const a of w.areas) for (const q of a.shops ?? []) if (n.startsWith(q.id + '-')) c.sunk++; } }
    const { paid, sunk } = c;
    if (this.paid >= 0 && paid > this.paid) { this.play('hand-takes', null, 0.9); this.after(0.9, 'hand-gives', 0.9); if (sunk > this.sunk) this.after(2, 'house-sinks', 0.8); }
    this.paid = paid; this.sunk = sunk;
  }
  /** The bell, the carts nobody sees, the horn, the grinder at his stone. */
  private lane(dt: number): void {
    const w = this.w, h = w.hero, on = w.here === 'street' && this.got.has('street'), far = (at: readonly number[]): number => Math.hypot(at[0] - h.x, (at[1] - h.y) * 1.5, at[2] - h.z), of = w.areas.find((a) => a.id === 'street');
    const man = on ? of?.people.find((p) => p.who === 'grinder') : undefined, d = man ? far(man.at) : Infinity, turns = d < LANE.grind && !this.song;
    if (this.stone && (!turns || d < LANE.stops)) { this.stone.stop(turns ? 0.05 : 0.4); this.stone = null; if (turns) this.play('grind-stop', null, 0.7); this.stoneT = 2.5; }
    else if (!this.stone && turns && d > LANE.stops + 1 && (this.stoneT -= dt) <= 0) { this.idle.set('grind', 0); this.stone = this.long.loop('grind', { volume: 0 }); this.stoneV = 0; }
    if (this.stone) { this.stoneV += (Math.max(0, 1 - d / LANE.grind) ** 1.2 * 0.9 - this.stoneV) * Math.min(1, dt * 2.5); this.stone.volume = this.stoneV; }
    if (!on || !of || this.song) return;
    if ((this.bellT -= dt) <= 0) { this.bellT = LANE.bell[0] + Math.random() * LANE.bell[1]; const at = of.walls.find((q) => q.look === 'bell'); this.play('bell-morning', null, at ? Math.max(0.16, 1 - far([(at.a[0] + at.b[0]) / 2, at.y0 ?? 0, (at.a[1] + at.b[1]) / 2]) / 70) ** 1.3 * 0.9 : 0.2); }
    if ((this.cartT -= dt) <= 0) { this.cartT = LANE.cart[0] + Math.random() * LANE.cart[1]; if (this.air === 'air-street') this.play('street-far', null, 0.7); }
    for (const q of of.signs ?? []) { const [near, name] = q.id === 'look-horn' ? [LANE.horn, 'horn'] : q.id === 'look-doorscale' ? [LANE.scale, 'door-scale'] : [0, '']; if (near && !this.rung.has(name) && far(q.at) < near) { this.rung.add(name); this.play(name, null, 0.9); } }
  }
  /** Every house has its day; whoever comes near makes it stop, in the middle of what it does, and it goes on when he has passed. The places are the `home-a` to `home-f` in the airs of the area. */
  private lie: { of: string; all: { key: string; air: string; at: Air['at'] }[] } = { of: '', all: [] };
  /** Where they are: looked up once, until an area comes or goes. */
  private homes(): Ear['lie']['all'] {
    let of = ''; for (const a of this.w.areas) of += a.id + ' ';
    if (of !== this.lie.of) this.lie = { of, all: this.w.areas.flatMap((a) => (a as { airs?: Air[] }).airs ?? []).filter((q) => /^home-[a-f]$/.test(q.air)).map((q) => ({ key: q.at.join(' '), air: q.air, at: q.at })) };
    return this.lie.all;
  }
  private houses(dt: number): void {
    const w = this.w, h = w.hero, on = w.here === 'street' && this.got.has('street') && !this.song, near = new Map<string, { air: string; d: number }>();
    if (on) { const all = this.homes(), by: { key: string; air: string; d: number }[] = []; for (const q of all) { const d = Math.hypot(q.at[0] - h.x, (q.at[1] - h.y) * 1.5, q.at[2] - h.z); if (d < HOMES.heard) by.push({ key: q.key, air: q.air, d }); } by.sort((a, b) => a.d - b.d); for (const q of by.slice(0, HOMES.most)) near.set(q.key, q); }
    for (const [key, q] of near) if (!this.lived.has(key)) this.lived.set(key, { air: q.air, loop: null, v: 0, wait: q.d < HOMES.near ? HOMES.waits[0] : 0, tried: true });
    for (const [key, s] of this.lived) {
      const q = near.get(key); if (!q) { s.v = Math.max(0, s.v - dt); if (s.loop) s.loop.volume = s.v; if (s.v <= 0) { s.loop?.stop(0.1); this.lived.delete(key); } continue; }
      const loud = Math.max(0, 1 - q.d / HOMES.heard) ** 1.1;
      if (q.d < HOMES.near) { if (s.loop) { s.loop.stop(0.05); s.loop = null; s.v = 0; this.play('home-stops' + STOPS[s.air.slice(-1)], null, 0.8 * loud); } s.wait = HOMES.waits[0] + Math.random() * HOMES.waits[1]; s.tried = false; continue; }
      if (!s.loop) {
        if (q.d < HOMES.far) continue; s.wait -= dt; if (!s.tried && s.wait <= 0) { s.tried = true; s.wait = 1.5; this.play('home-again', null, 0.8 * loud); }
        if (s.tried && s.wait <= 0) { this.idle.set(s.air, 0); s.loop = this.long.loop(s.air, { volume: 0 }); s.v = 0; } continue;
      }
      s.v += (loud - s.v) * Math.min(1, dt * 2.5); s.loop.volume = s.v;
    }
  }
  /** The two long tones of the pillar: at its foot they are one. */
  private tones(dt: number): void {
    const on = this.w.here === 'pillar'; if (!on && !this.needle) return;
    if (!this.needle || !this.tower) {
      for (const n of ['needle', 'tower']) this.idle.set(n, 0);
      // Both begin in the same moment, else they would not be one at the foot.
      if (this.toned !== 'there') { if (!this.toned) { this.toned = 'coming'; void this.ctx.load(['needle', 'tower']).then(() => { this.toned = 'there'; }).catch(() => { this.toned = ''; }); } return; }
      this.needle = this.long.loop('needle', { volume: 0 }); this.tower = this.long.loop('tower', { volume: 0 });
    }
    const y = this.w.hero.y; let bent = 0; for (let i = 1; i < CROOKED.length; i++) { const [a, from] = CROOKED[i - 1], [b, to] = CROOKED[i]; if (y > a) bent = from + (to - from) * Math.min(1, (y - a) / (b - a)); }
    const to = on ? (this.song === 'lamp' ? 0.5 : 0.9) : 0; for (const l of [this.needle, this.tower]) l.volume += (to - l.volume) * Math.min(1, dt * 0.6); this.tower.rate = 1 + bent * OFF;
    if (!on && this.needle.volume < 0.01) { this.needle.stop(0.3); this.tower.stop(0.3); this.needle = this.tower = null; this.toned = ''; }
  }
  /** The pillar is lived in above and deep below. */
  private inside(dt: number): void {
    if (this.w.here !== 'pillar' || !this.got.has('pillar') || this.song) return;
    if ((this.aboveT -= dt) <= 0) { this.aboveT = 45 + Math.random() * 45; this.play('above', null, 0.8); }
    if ((this.belowT -= dt) <= 0) { this.belowT = 150 + Math.random() * 150; this.play('below', null, 0.8); }
    if ((this.propsT -= dt) <= 0) { this.propsT = 7 + Math.random() * 9; if (this.spot((a) => a === 'props')) this.play('props-creak', null, 0.7); }
  }
  /** The great scale moves by one step when he sits down or wakes for the first time after one of the two has fallen (docs/SCALE.md). */
  private moves(after: number): void { const now = stage(this.w.deeds); if (now > this.scale) void this.ctx.load(SCALE); if (now > this.scale) this.after(after, now === 2 ? 'scale-greater' : 'scale-moves', 0.9); this.scale = now; }
  /** The shadow holds still. A moment longer than it does, so that no single stroke of the drum falls between two of its stillnesses. */
  private stills = 0;
  /** The music of the great fight gets lighter as he does; in between he mumbles. */
  private fight(dt: number): void {
    // When he has straightened his back, his tune is heard whole, once.
    if (this.endT > 0) { this.endT -= dt; if (this.song === '' && this.endT <= 0) { this.music(this.end[0], 0.05, 0.6); this.endT = -this.end[2]; this.endBy = performance.now() + this.end[2] * 1000; } } else if (this.endT < 0 && (this.endT = performance.now() >= this.endBy ? 0 : Math.min(0, this.endT + dt)) === 0 && this.song === this.end[0]) this.music('', 0.1);
    // As long as he draws somebody in, his drum turns.
    const line = this.w.rope, draws = !!line?.hauls && line.taut && this.w.hero.stance !== 'dead';
    if (draws && !this.reel) { this.reel = this.long.loop('gather-hauls', { volume: 0.8 }); } else if (!draws && this.reel) { this.reel.stop(0.12); this.reel = null; }
    // The drums are his wish to strike. While it holds up its hands, and once it sits, there are none.
    const s = this.w.boss; if (this.drums && s?.sort === 'shadow') { if (s.stance === 'act' && ['asks', 'goes-down', 'waits'].includes(s.move)) this.stills = 0.3; else this.stills -= dt; const calm = this.stills > 0; this.music(calm || this.w.hero.stance === 'dead' ? '' : SONGS.shadow[s.hp / s.hpMax < 0.5 ? 1 : 0], calm ? 0.12 : 0.3, BATTLE); return; }
    const b = this.w.boss; if (!b || b.stance === 'dead' || !GREAT.has(this.song)) return; const own = SONGS[b.sort];
    if (own && ENDS[b.sort]) { this.music(own[this.phase(b)] ?? own[own.length - 1], 2.5, BATTLE); if ((this.voiceT -= dt) <= 0) { this.voiceT = 8 + Math.random() * 7; if (b.stance === 'idle') this.play(b.sort === 'gatherer' ? 'gather-near' : 'bear-shifts', b, 0.8, 1, 60); } return; }
    if (own && b.sort !== 'swallower') { this.music(own[this.second ? 1 : 0], 2.5, BATTLE); return; }
    const left = b.hp / b.hpMax; this.music(b.lift > 0.3 || left < 0.45 ? 'boss3' : left < 0.68 ? 'boss2' : 'boss1', 1.2, BATTLE);
    if ((this.voiceT -= dt) <= 0) { this.voiceT = 7 + Math.random() * 6; if (b.stance === 'idle') this.play('gate-voice', b, 0.9, b.lift > 0.3 ? 1.12 : 1); }
  }
  /** Every lift he has seen, where each stood a moment ago, and those that move: how fast they go against their fastest, and for how long one has stood. */
  private shafts = new Map<string, Link>(); private stood = new Map<string, number>(); private going = new Map<string, { l: Link; top: number; pace: number; still: number }>();
  private liftOf = 'lift'; private liftAt = ''; private ready = new Set<string>(); private readyT = 0;
  private runs1(l: Link): string { return l.id === CABLE ? 'cable-slide' : l.self && l.floats ? 'mat-goes' : 'lift'; }
  /** How loud a lift is where he stands. At either end one hears its rope run, however far off it is itself. */
  private hoist(l: Link, k: number): number {
    const h = this.w.hero, on = (n: 0 | 1 | 2): number => l.low[n] + (l.high[n] - l.low[n]) * k, by = (at: readonly number[]): boolean => Math.hypot(at[0] - h.x, at[2] - h.z) < 3.5 && Math.abs(at[1] - h.y) < 3;
    return Math.max(this.loud({ x: on(0), y: on(1), z: on(2) }, LIFTS.far), !l.self && (by(l.low) || by(l.high)) ? LIFTS.rope : 0);
  }
  /** Told by the lifts themselves, not by who set them going: also one that goes home by itself. It begins, runs and lands in the very frame that shows it. */
  private lifts(dt: number): void {
    const w = this.w, h = w.hero; if (dt <= 0) return; for (const a of w.areas) for (const l of a.links) if (l.kind === 'lift') this.shafts.set(l.id, l);
    for (const [id, at] of w.lifts) {
      const l = this.shafts.get(id), was = this.stood.get(id); this.stood.set(id, at); if (!l || was === undefined) continue;
      const long = Math.hypot(l.high[0] - l.low[0], l.high[1] - l.low[1], l.high[2] - l.low[2]), far = Math.abs(at - was) * long; let q = this.going.get(id);
      // It was put there, not moved.
      if (far > Math.max(3, LIFTS.fastest * dt)) { this.going.delete(id); continue; }
      const name = this.runs1(l);
      if (far > 0) { if (!q) { this.going.set(id, q = { l, top: 0, pace: 0, still: 0 }); if (!l.self) this.play('lift-start', null, this.hoist(l, at)); } q.pace = far / dt; q.top = Math.max(q.top, q.pace); q.still = 0; } else if (q) q.still += dt;
      // Whoever rides gets off in the frame of its last step, and there it stands.
      if (q && (far > 0 ? at === 0 || at === 1 : Math.min(at, 1 - at) * long < LIFTS.lands)) { this.play(name === 'mat-goes' ? 'mat-stops' : 'lift-stop', null, this.hoist(l, at)); this.going.delete(id); } else if (q && q.still > LIFTS.halts) this.going.delete(id);
    }
    let best = '', loudest = 0.02; for (const [id, q] of this.going) { const v = this.hoist(q.l, w.lifts.get(id) ?? 0) * (id === this.liftAt ? 1.4 : 1); if (v > loudest) { best = id; loudest = v; } }
    if (this.lift && best !== this.liftAt) { this.lift.stop(0.12); this.lift = null; } this.liftAt = best;
    if (best) {
      const q = this.going.get(best)!, share = q.top ? q.pace / q.top : 1, base = this.runs1(q.l), to = this.hoist(q.l, w.lifts.get(best) ?? 0) * (base === 'cable-slide' ? 0.75 : base === 'mat-goes' ? 0.7 : q.l.self ? 0.45 : 0.8) * (0.6 + 0.4 * share), rate = (q.l.self && base === 'lift' ? 0.75 : 1) * (0.85 + 0.15 * share);
      if (!this.lift) { this.liftOf = base; this.idle.set(base, 0); this.lift = this.long.loop(base, { volume: to, rate }); } else { this.lift.volume += (to - this.lift.volume) * Math.min(1, dt * 8); this.lift.rate += (rate - this.lift.rate) * Math.min(1, dt * 6); }
    }
    // The long sound is there before he puts his hand to it.
    if ((this.readyT -= dt) <= 0) {
      this.readyT = 0.5; const near = new Set<string>(); for (const a of w.areas) for (const l of a.links) if (l.kind === 'lift' && [l.low, l.high].some((at) => Math.hypot(at[0] - h.x, at[2] - h.z) < LIFTS.ready && Math.abs(at[1] - h.y) < 6)) near.add(this.runs1(l));
      for (const n of near) if (!this.ready.has(n)) { this.idle.set(n, 0); void this.ctx.load([n]); } this.ready = near;
    }
  }

  /** Lets the long ones go that nobody hears any more. */
  private rests(dt: number): void {
    if ((this.idleT += dt) < 1) return;
    const used = new Set([this.song, this.wind ? this.air : '', this.airLoading, this.lift ? this.liftOf : '', ...this.ready, ...[...this.hold.keys()].map((id) => HELD[id][0]), ...(this.reel ? ['gather-hauls'] : []), ...(this.needle ? ['needle', 'tower'] : []), ...(this.clock ? ['clocks'] : []), ...(this.street ? ['street-behind'] : []), ...(this.hole ? ['hole-wind'] : []), ...(this.linen ? ['guide-cloth', 'guide-flame'] : []), ...(this.beats ? ['strike-far'] : []), ...(this.creep ? ['lead-runs'] : []), ...(this.stone ? ['grind'] : []), ...[...this.lived.values()].filter((q) => q.loop).map((q) => q.air), ...this.old.map((o) => o.name)]);
    // Of a great fight's pieces the ones before and after the present one stay.
    for (const n of this.idle.keys()) if (used.has(n) || (GREAT.has(n) && GREAT.has(this.song) && Object.values(SONGS).some((q) => q.includes(n) && q.includes(this.song) && Math.abs(q.indexOf(n) - q.indexOf(this.song)) < 2))) this.idle.set(n, 0);
    for (const [n, t] of this.idle) if (t < RESTS) this.idle.set(n, t + this.idleT); else { this.idle.delete(n); this.ctx.release([n]); }
    this.idleT = 0;
  }

  // ───────── The open land ─────────
  /** The sounds of an area come and go with it. */
  private fetch(): void {
    for (const id of Object.keys(PLACES)) {
      const there = this.w.areas.some((a) => a.id === id); if (there === this.got.has(id)) continue;
      if (there) { this.got.add(id); void this.ctx.load(local(id)); } else { this.got.delete(id); const still = new Set([...this.got].flatMap(local)); this.ctx.release(local(id).filter((n) => !still.has(n))); }
    }
    for (const it of Object.values(this.w.deeds.worn)) if (it && ITEMS[it] && !this.worn.has(it)) { this.worn.add(it); void this.ctx.load(every(ITEMS[it])); }
  }
  private what(at: Spot): string {
    const f = this.w.areas.flatMap((a) => a.falls ?? []).find((q) => q.at[0] === at.x && q.at[2] === at.z), id = f?.id ?? '';
    if (id.includes('mattress')) return 'drop-mattress'; if (id.includes('clock')) return 'drop-clock';
    return DOWN[Math.abs(Math.round(at.x * 7 + at.z * 13)) % DOWN.length];
  }
  /** Three seconds before something lands it comes loose, a little over one second before it is heard falling. */
  private above(): void {
    const w = this.w, h = w.hero, here = new Set<string>();
    for (const q of w.falls ?? []) {
      const key = q.x + ' ' + q.z, left = q.at - w.now, stage = this.coming.get(key) ?? 0, at = { x: q.x, y: h.y, z: q.z }; here.add(key);
      if (stage < 1) { this.coming.set(key, 1); this.play('drop-loose', at, 1, 1, 40); }
      if (stage < 2 && left <= WHISTLE) { this.coming.set(key, 2); this.play('drop-fall', at, 0.9, 1, 45); }
    }
    for (const k of this.coming.keys()) if (!here.has(k)) this.coming.delete(k);
  }
  /** The place inside the area he stands in, if it has one of its own. */
  private spot(what: (air: string) => boolean): Air | undefined {
    const h = this.w.hero; return this.w.areas.flatMap((a) => (a as { airs?: Air[] }).airs ?? []).find((q) => what(q.air) && Math.hypot(h.x - q.at[0], h.z - q.at[2]) < q.r && Math.abs(h.y - q.at[1]) < 4);
  }
  /** Wind comes in gusts and really stops in between; in a room without walls one is indoors. */
  private blows(dt: number, still: boolean): void {
    this.gust += dt; const open = this.air === 'air-field' || this.air === 'air-heap-top';
    const home = open && !!this.spot((a) => a === 'home'); if (home !== this.home) { this.home = home; if (!still) this.play(home ? 'home-in' : 'home-out', null, 0.8); }
    if (this.doorsIn >= 0 && (this.doorsIn -= dt) < 0) this.play('gust-doors', null, 0.8);
    if (!open || still || home || this.song || (this.gustT -= dt) > 0) return;
    this.gustT = 15 + Math.random() * 25; this.gust = 0; this.play('gust', null, 0.8);
    if (this.gusts++ % 2 === 0 && this.spot((a) => a === 'doors')) this.doorsIn = 0.4;
  }

  // ───────── The place ─────────
  /** Told by the ground itself, so that every new area sounds by its shape: a roof, an abyss beside one, walls all round. */
  private shape(): string {
    const { ground: g, hero: h } = this.w, eye = { x: h.x, y: h.y + 1.6, z: h.z };
    const own = this.spot((a) => a.startsWith('air-')); if (own) return own.air;
    const field = this.w.here === 'field', roof = g.ray(eye, { x: h.x, y: h.y + 16, z: h.z }) < 1;
    // Under any other roof it is a porch, near and dry; inside the heap there is furniture above.
    if (field && roof && !this.buried()) return 'air-stairs';
    if (field) return roof ? 'air-heap-in' : g.under?.(h.x, h.z, h.y + 0.1)?.floor.look === 'junk' ? 'air-heap-top' : 'air-field';
    if (this.w.here === 'pillar') return roof ? 'air-stairs' : 'air-shaft';
    // A low road through the rock, the storeys round the well, or out on the cliff.
    if (this.w.here === 'foundry') return h.y < -44 && g.ray(eye, { x: h.x, y: h.y + 6, z: h.z }) < 1 ? 'air-leadway' : g.ray(eye, { x: h.x, y: h.y + 60, z: h.z }) < 1 ? 'air-foundry' : 'air-outside';
    if (this.w.here === 'street') return roof ? 'air-under' : 'air-street';
    if (this.w.here === 'mud') return 'air-bed'; if (this.w.here === 'beam') return 'air-beam';
    if (this.w.here === 'high') return roof ? 'air-rooms' : 'air-float';
    // On felt and straw, under quilts, every sound ends where it is made.
    if (this.w.here === 'chain') return ['felt', 'straw'].includes(this.floor(h)) ? 'air-padded' : 'air-link';
    if (this.w.here === 'low') return h.y < -114 ? 'air-old' : roof ? 'air-porch' : 'air-press';
    if (roof) return 'air-hall';
    let shut = 0, open = 0;
    for (let k = 0; k < 8; k++) {
      const x = Math.sin(k * Math.PI / 4), z = Math.cos(k * Math.PI / 4), r = g.ray(eye, { x: h.x + x * 18, y: eye.y, z: h.z + z * 18 }); if (r < 1) shut++;
      if (r * 18 > 6) { const y = g.floorAt(h.x + x * 6, h.z + z * 6, h.y); if (y === null || h.y - y > 12) open++; }
    }
    return shut === 8 ? 'air-pit' : open >= 2 ? 'air-cliff' : 'air-gate';
  }
  /** Another air. Its file may still be on its way: until it is there the old one goes on. From one land into the next it takes longer. */
  private changes(to: string): void {
    if (this.airLoading === to) return; this.airLoading = to; this.idle.set(to, 0);
    void this.ctx.load([to]).then(() => {
      if (this.over || this.airLoading !== to) return; this.airLoading = '';
      const long = !this.air ? 1.5 : this.w.here !== this.land ? 5 : 2.5, was = this.wind;
      if (was) this.old.push({ l: was, v: was.volume, name: this.air, t: 0, long });
      this.air = to; this.land = this.w.here ?? ''; this.airV = was ? this.airV : 0; this.turn = { t: 0, long }; this.idle.set(to, 0); this.wind = this.long.loop(to, { volume: 0 });
    }).catch(() => { if (this.airLoading === to) this.airLoading = ''; });
  }
  /** Is there furniture above his head, or the boards that were laid over it? */
  private buried(): boolean {
    const h = this.w.hero;
    return this.w.areas.some((a) => a.floors.some((f) => {
      if (f.look !== 'junk' && f.look !== 'planks' || Math.min(...f.p.map((c) => c[2])) < h.y + 1.2) return false;
      let left = 0, right = 0; f.p.forEach(([x, z], i) => { const [X, Z] = f.p[(i + 1) % f.p.length], side = (X - x) * (h.z - z) - (Z - z) * (h.x - x); if (side > 0) left++; else if (side < 0) right++; }); return !left || !right;
    }));
  }
  /** The place whose echo it is, and what answers now. */
  private echoAt = ''; private echo = '';
  /** Nothing answers in the silence after the shadow. */
  private rings(fade = 1.5): void { const k = this.void ? undefined : ANSWERS[this.echoAt]; if ((k ?? '') === this.echo) return; this.echo = k ?? ''; this.ctx.audio.echo(k ? ECHO[k] : null, fade); }
  private place(dt: number): void {
    this.rings();
    if ((this.airT -= dt) <= 0) {
      this.airT = 0.7; const s = this.shape();
      // Only a place one stays in changes the air and the echo; the echo has no file to wait for.
      this.airFor = s === this.airNext ? this.airFor + 1 : 0; this.airNext = s;
      if ((this.airFor >= 2 && !GREAT.has(this.song)) || !this.echoAt) this.echoAt = s;
      if (s !== this.air && (this.airFor >= 2 && !GREAT.has(this.song) || !this.air)) this.changes(s);
    }
    const quiet = this.song === '' ? 1 : this.song === 'lamp' ? 0.5 : 0.35, to = (AIR[this.air] ?? 0.5) * quiet * (this.void ? 0 : this.home ? 0.2 : this.hush ? 0.45 : 1), q = this.turn;
    q.t = Math.min(q.long, q.t + dt); this.airV += (to - this.airV) * Math.min(1, dt * (this.void ? 1.6 : 0.9));
    // One rises as the other sinks, so that their sum stays as loud.
    if (this.wind) { this.wind.volume = this.airV * Math.sin(q.t / q.long * Math.PI / 2); if (this.air === 'air-link') { const foot = this.w.areas.find((a) => a.id === 'chain')?.start?.[1] ?? 0, up = 1 + LINK.up * Math.max(0, Math.min(6, (this.w.hero.y - foot) / LINK.high)); this.wind.rate += (up - this.wind.rate) * Math.min(1, dt * 0.5); } }
    for (const o of this.old) { o.t += dt; if (o.t >= o.long) o.l.stop(0.1); else o.l.volume = o.v * Math.cos(o.t / o.long * Math.PI / 2); } this.old = this.old.filter((o) => o.t < o.long);
    let near = 0; for (const a of this.w.areas) for (const l of a.lamps) near = Math.max(near, this.loud({ x: l.at[0], y: l.at[1] - 1.7, z: l.at[2] }, 14));
    const v = near * 0.8; if (v > 0.02) { this.flame ??= this.long.loop('lamp-near', { volume: 0 }); this.flame.volume = v; } else if (this.flame) { this.flame.stop(0.2); this.flame = null; }
  }
  /** Single sounds from far away, when nothing else happens. */
  private far(dt: number): void {
    if (!['gate', 'field', 'pillar'].some((id) => this.got.has(id)) || this.song || this.w.here === 'foundry' || this.w.here === 'low' || this.w.here === 'street' || this.w.here === 'high' || this.w.here === 'chain' || this.w.here === 'mud' || this.w.here === 'beam' || this.w.foes.some((f) => f.stance === 'act')) return;
    const one = (of: string[]): string => of[Math.floor(Math.random() * of.length)], inside = this.air === 'air-hall';
    if ((this.farT -= dt) <= 0) { this.farT = 55 + Math.random() * 65; this.got.has('field') && this.w.here === 'field' ? this.play('drop-far', null, 0.8) : this.play(inside ? 'far-chain' : one(['far-chain', 'far-chain', 'far-fall']), null, inside ? 0.4 : 0.75); }
    if (!this.got.has('gate') || (this.w.here !== 'gate' && this.w.here !== undefined)) return;
    if ((this.ropeT -= dt) <= 0) { this.ropeT = 18 + Math.random() * 28; this.play(this.air === 'air-pit' ? 'far-rope' : inside ? one(['far-rope', 'far-rope', 'paper', 'scale-small']) : one(['far-rope', 'paper']), null, 0.55); }
  }
}
