// Which bodies come from files. A sort that is not here is still made of blocks (puppet.ts, boxfoe.ts).
// The files are joined by art/join.mjs: one body with all its clips. They are fetched when the play begins, not with the title.

import type { ModelLook } from '../../../engine/api/stage3d';
import type { Kit, Single } from './dress';
import { PICTURES } from './far';
import { HOUSES } from './houses';
import { BEAMS, HEWN, HUT, ROOTS, TREAD, LINKS, SPOKEN, WHITE } from './lands';

/** Files under assets/models. */
export const MODELS: Record<string, string> = {
  'far-sky': 'parts/sky.glb', blot: 'models/blot.glb', 'pool-wide': 'models/pool-wide.glb', 'pool-long': 'models/pool-long.glb', 'pool-ink': 'models/pool-ink.glb', 'cord-bent': 'parts/cord-bent.glb', 'pan-rim': 'parts/pan-rim.glb',
  guide: 'models/guide.glb', 'guide-far': 'models/guide-far.glb', 'guide-out': 'models/guide-out.glb', 'guide-up': 'models/guide-up.glb',
  'end-table': 'models/end-table.glb', 'end-bowl': 'models/end-bowl.glb', 'end-link': 'models/end-link.glb', link: 'models/link.glb', plummet: 'models/plummet.glb', 'lead-coat': 'models/lead-coat.glb', hero: 'models/hero-now.glb', 'hero-great': 'models/hero-great.glb', 'hero-axe': 'models/hero-axe.glb', 'hero-maul': 'models/hero-maul.glb', 'hero-pole': 'models/hero-pole.glb', 'hero-more': 'models/hero-more.glb', gatherer: 'models/gatherer.glb', linked: 'models/linked.glb', linkedone: 'models/linkedone.glb', listener: 'models/listener.glb', scraper: 'models/scraper.glb', inverted: 'models/inverted.glb', sweeper: 'models/sweeper.glb', knotter: 'models/knotter.glb', unsettled: 'models/unsettled.glb', planted: 'models/planted.glb', copyist: 'models/copyist.glb', inkman: 'models/inkman.glb', inkarms: 'models/inkarms.glb', inkline: 'models/inkline.glb', recarver: 'models/recarver.glb', straightener: 'models/straightener.glb', caller: 'models/caller.glb', tape: 'models/tape.glb', leadback: 'models/leadback.glb', striker: 'models/striker.glb', miscast: 'models/miscast.glb', trimmer: 'models/trimmer.glb', grinder: 'models/grinder.glb', claimer: 'models/claimer.glb', pair: 'models/pair.glb', paving: 'models/paving.glb', turntaker: 'models/turntaker.glb', sunk: 'models/sunk.glb', weigher: 'models/weigher.glb', underfloor: 'models/underfloor.glb', hungout: 'models/hungout.glb', allbearer: 'models/allbearer.glb', 'striker-2': 'models/striker-2.glb', ladler: 'models/ladler.glb', swallower: 'models/swallower.glb', 'held-lid': 'models/lid.glb', 'held-maul': 'models/maul.glb', 'held-ladle': 'models/ladle.glb', 'held-casting-spike': 'models/casting-spike.glb', 'held-hand-scale': 'models/hand-scale.glb', 'held-smoothing-iron': 'models/smoothing-iron.glb', 'held-prop-post': 'models/prop-post.glb', 'held-pole': 'models/pole.glb', 'held-lead-cutter': 'models/lead-cutter.glb', 'held-kindling-axe': 'models/kindling-axe.glb', 'held-push-board': 'models/push-board.glb', 'held-rope-spool': 'models/rope-spool.glb', 'held-rust-knife': 'models/rust-knife.glb', 'held-quilt': 'models/quilt.glb', 'held-half-mold': 'models/half-mold.glb', 'held-paving-shield': 'models/paving-shield.glb', 'held-rule': 'models/rule.glb', 'held-minute-hand': 'models/minute-hand.glb', 'held-hook': 'models/hook.glb', 'held-shears': 'models/shears.glb', 'held-dial': 'models/dial.glb', 'held-plumb': 'models/plumb.glb', 'held-pendulum': 'models/pendulum.glb', 'held-coat-stand': 'models/coatstand.glb', 'held-umbrella': 'models/umbrella.glb', 'held-casement': 'models/casement.glb', 'held-pillow': 'models/pillow.glb', 'held-flask': 'models/flask.glb', boaster: 'models/boaster.glb', ahead2: 'models/ahead2.glb', measurer: 'models/measurer.glb', bowls: 'models/bowls.glb', scribe: 'models/scribe.glb', ahead: 'models/ahead.glb', keeper: 'models/keeper.glb', tethered: 'models/tethered.glb', hookarm: 'models/hookarm.glb', shutin: 'models/shutin.glb', leaner: 'models/leaner.glb', catcher: 'models/catcher.glb', rummager: 'models/rummager.glb', household: 'models/household.glb', kin: 'models/kin.glb', 'kin-table': 'models/kin-table.glb',
  // Clothes one by one, put on the hero's bones (figure.ts dress): each is there only while he wears it.
  ...Object.fromEntries(['robe', 'plate', 'coat', 'apron', 'caster', 'bearer'].flatMap((set) => ['head', 'body', 'arms', 'legs'].map((n) => set + '-' + n)).map((n) => ['wear-' + n, `models/wear-${n}.glb`])),
  ...Object.fromEntries('eaves eaves-far sinkfloor sinkfloor-far deadwall deadwall-far crossbeam crossbeam-far firstcast-left firstcast-left-far firstcast-mid firstcast-mid-far firstcast-right firstcast-right-far firstlead firstlead-far plinth-a plinth-b wipe wipe-l wipe-r rub rub-l rub-r footstone footstone-far lampfoot mound mound-far root-fine root-fine-far root-thick root-thick-far sunklead-a sunklead-a-far sunklead-b sunklead-b-far tuft-a tuft-a-far tuft-b tuft-b-far axle axle-far beamend beamend-far beampiece beampiece-far doorpaper doorpaper-far kneelstone kneelstone-far panpin panpin-far panrim panrim-far paperwall paperwall-far pointer pointer-far pressed nestskins mudshores mudclay-0 mudclay-1 mudclay-2 mudclay-3 mudland-0 mudland-1 mudland-2 mudland-3 mudland-4 mudland-5 mudland-6 mudland-7 mudland-8 mudland-9 mudland-10 mudland-11 mudland-12 mudland-13 mudland-14 mudland-15 brokensteps-high brokensteps-low grips ropechair scrapings floatmat floatmat-far knot-slack knot-slack-far knot-taut knot-taut-far lamphook lamphook-far robe-a robe-a-far robe-b robe-b-far window-shut-l window-shut-r bareboards bareboards-far felt felt-far flower flower-far hatch hatch-far hatchleaf hatchleaf-far irongallery irongallery-far ironsteps ironsteps-far pad-a pad-a-far pad-b pad-b-far pad-c pad-c-far strawmat strawmat-far broom broom-far high-door high-door-far higharch higharch-far highround highround-far highblind highblind-far high-leaf high-leaf-far rimgap rimgap-far rimrail rimrail-far ring ring-far ropebasket ropebasket-far winch winch-far bellframe bellframe-far board board-far skydoor skydoor-far chute chute-far greatscale greatscale-far grindstone grindstone-far ringtable ringtable-far hand hand-far hornstand hornstand-far landgate landgate-far lasts lasts-far sheet sheet-far sheet-short sheet-short-far sheet-small sheet-small-far roll underglow rope-up ceiling spill spill-w ridge-a ridge-b heap-m heap-m-far clock-b clock-c clock-d clock-e clock-f clock-g clock-h clock-i shore-a shore-b shore-c shore-a-w shore-b-w shore-c-w shore-big shore-k fold-a fold-b fold-a-w fold-b-w ingot cloth bell horn bar slab band-a band-b band-l band-r band-k shade-a shade-b shade-d shade-e shade-c shade-i fall-a fall-b fall-c fall-k stone-0l-l stone-0l-r stone-0l-b stone-0s-l stone-0s-r stone-1l-l stone-1l-r stone-1l-b stone-1s-l stone-1s-r stone-2l-l stone-2l-r stone-2l-b stone-2s-l stone-2s-r stone-3l-l stone-3l-r stone-3l-b stone-3s-l stone-3s-r stone-4l-l stone-4l-r stone-4l-b stone-4s-l stone-4s-r stone-5l-l stone-5l-r stone-5l-b stone-5s-l stone-5s-r stone-6l-l stone-6l-r stone-6l-b stone-6s-l stone-6s-r arris-a arris-b arris-c knag-a knag-b brow-a brow-b face-0000 face-0001 face-0010 face-0011 face-0100 face-0101 face-0110 face-0111 face-1000 face-1001 face-1010 face-1011 face-1100 face-1101 face-1110 face-1111 chip-corbel chip-toe chip-edge chip-lintel find find-far find-pole find-pole-far find-sword find-sword-far find-lid find-lid-far find-scrap find-scrap-far find-paper find-paper-far find-stud find-stud-far buttress buttress-far buttress-high buttress-high-far breach breach-far net net-far stack stack-far weights weights-far sign sign-far chest chest-far burden burden-far ladder holes holes-far rail rail-far basket pan counter counter-far gateleaf gateleaf-b bridge arch arch-far lamp lamp-far lamp-out pier pier-far road steps steps-far crates crates-far gallery gallery-far hoist hoist-far scale scale-far scale-small scale-small-far wall-mid-a wall-mid-a-far wall-mid-b wall-mid-b-far wall-top wall-top-far earth earth-far earth-top earth-top-far cliff cliff-far cliff-b cliff-b-far cliff-top cliff-top-far low low-far heap heap-far heap-top heap-top-far chairs chairs-far chair chair-far leaf leaf-far gable gable-far mattress mattress-far table table-far mat mat-far mirror mirror-far deck deck-far rope rope-far knot knot-far plot plot-far crate-open crate-open-far marks marks-far line line-far wardrobe wardrobe-far wardrobe-shut wardrobe-shut-far heap-b heap-b-far crest-a crest-a-far crest-b crest-b-far bracing bracing-far parapet parapet-far bed bed-far clock clock-far shaft shaft-far shaft-b shaft-b-far slit slit-far needle needle-far needle-tip needle-tip-far hollow hollow-far prop prop-far splinters splinters-far lamp-hang lamp-hang-far frame frame-far cord cord-far nought nought-far nought-new nought-new-far table-level table-level-far highpan highpan-far corner corner-far pillar pillar-far door door-far pitdoor pitdoor-far oddchair oddchair-far leaf-names leaf-names-far wardrobe-open wardrobe-open-far doormat path path-b feet slivers bricks keepsakes powder ladle ladle-far chain chain-far rack rack-far rack3 rack3-far oval oval-far round round-far six-1 six-1-far six-2 six-2-far six-3 six-3-far six-4 six-4-far six-5 six-5-far six-gap six-gap-far basin basin-far trim trim-far block block-far molds molds-far groove groove-far roof-slates-a roof-slates-a-far roof-slates-b roof-slates-b-far roof-slates-gone roof-slates-gone-far roof-ridge roof-ridge-far roof-eave roof-eave-far roof-verge roof-verge-far roof-weight roof-weight-far roof-beam roof-beam-far roof-edge-a roof-edge-a-far roof-edge-b roof-edge-b-far roof-hang roof-hang-far post post-far tie tie-far window-lit window-lit-far window-head window-head-far window-dark window-dark-far housedoor housedoor-far housedoor-bare housedoor-bare-far housedoor-new-bare housedoor-new-bare-far housescale housedoor-new housedoor-new-far airsteps airsteps-far rope-taut rope-taut-far rope-slack rope-slack-far eave eave-far shopwindow shopwindow-far under under-far halfdoor halfdoor-far lowwindow lowwindow-far brace brace-far pane pane-far pane-clean pane-clean-far pane-dark pane-dark-far lowsign lowsign-far load load-far oldfloor oldfloor-far'.split(' ').map((n) => ['p-' + n, `parts/${n}.glb`])),
};
// From afar all clocks are one.
for (const c of 'bcdefghi') MODELS[`p-clock-${c}-far`] = MODELS['p-clock-far'];
/** The pictures the painted parts share, one for each set (art/parts.mjs). */
export const IMAGES: Record<string, string> = { pools: 'sheets/pools.png', bareplain: 'sheets/bareplain.jpg', masonry: 'sheets/masonry.jpg', odds: 'sheets/odds.jpg', 'masonry-h': 'sheets/masonry-h.png', crag: 'sheets/crag.jpg', 'crag-h': 'sheets/crag-h.png', oldstone: 'sheets/oldstone.jpg', 'oldstone-h': 'sheets/oldstone-h.png', sky: 'far/clouds-small.png', gate: 'sheets/gate.jpg', cast: 'sheets/cast.jpg', black: 'sheets/black.jpg', whitelead: 'sheets/lead.jpg', lane: 'sheets/lane.jpg', meadow: 'sheets/meadow.jpg', mudset: 'sheets/mudset.jpg', beamset: 'sheets/beamset.jpg', panface: 'sheets/panface.jpg', panwall: 'sheets/panwall.png', chainset: 'sheets/chainset.jpg', hightown: 'sheets/high.jpg', /* For the one thing of these areas that is also seen from the next. */ 'hightown-half': 'sheets/high-half.jpg', 'chainset-half': 'sheets/chainset-half.jpg', buried: 'sheets/low.jpg', plaster: 'sheets/plaster.jpg', slates: 'sheets/slates.jpg', white: 'sheets/white.jpg', whitestone: 'sheets/whitestone.jpg', iron: 'sheets/iron.jpg', slabs: 'sheets/slabs.jpg', 'slabs-h': 'sheets/slabs-h.png', 'whitelead-h': 'sheets/lead-h.png', well: 'sheets/well.jpg', 'low-paving': 'sheets/low-paving.jpg', backprint: 'sheets/backprint.png', pressed: 'sheets/hollow.png', shore: 'sheets/shore.png', things: 'sheets/things.jpg', walls: 'sheets/walls.jpg', door: 'sheets/door.jpg', drop: 'sheets/drop.jpg', traces: 'sheets/traces.jpg', shaft: 'sheets/shaft.jpg', highpan: 'sheets/highpan.jpg', wardrobe: 'sheets/shutin.jpg', parts: 'sheets/parts.jpg', lit: 'sheets/lit.png', halo: 'sheets/halo.png', plain: 'sheets/plain.jpg', ledge: 'sheets/ledge.jpg', runs: 'sheets/runs.jpg', 'runs-old': 'sheets/runs-old.jpg', stone: 'sheets/stone.jpg', earth: 'sheets/earth.jpg', rock: 'sheets/rock.jpg', planks: 'sheets/planks.jpg', 'stone-h': 'sheets/stone-h.png', 'rock-h': 'sheets/rock-h.png', 'ledge-h': 'sheets/ledge-h.png',
  ...Object.fromEntries(PICTURES.map((n) => [n, `far/${n.slice(4)}.png`])) };
/** Pictures of which the stage keeps a copy of its own that can repeat, with small versions for the distance: once everything is built the first copy can go. */
export const COPIED = Object.keys(IMAGES).filter((n) => n !== 'lit' && n !== 'halo' && n !== 'backprint' && n !== 'pressed' && n !== 'shore' && !n.startsWith('far-'));
export const LATER = [...Object.keys(MODELS), ...Object.keys(IMAGES)];
export interface Shape {
  model: string;
  /** The same one the other way round, for every second of them. */
  twin?: string;
  /** How high the file is, if the body in the game may have another height; else it is taken as it is. */
  tall?: number;
  /** Its meshes that can be shown and hidden. */
  parts: string[];
  /** The shadow on the scale: a foe made of him, with his own motions (art-tool/shade.mjs). */
  ink?: boolean;
  /** The files with what it holds in its hand and with the line of the plumb (art/inkarms.mjs). */
  arms?: [arms: string, line: string];
  /** A foe: its clips are called as its moves in content/foes.ts and are as long as those. */
  foe?: {
    /** Metres a second at which the feet of each clip do not slide. */
    pace: Record<string, number>;
    /** How long it takes to fall for good, if longer than 2.6 seconds. */
    die?: number;
    /** It hangs in the air by its clips: nothing lifts it besides, and dead it is not drawn into the ground: `rises` is the mesh that goes up and is gone at the end, the rest shrinks away. */
    rises?: string;
    /** In its first phase it hangs on a rope, also when it dies there. */
    hangs?: boolean;
    /** How long it looks up when it notices somebody, if not 0.9 seconds. */
    notice?: number;
    /** Its standing clip hardly moves: it sways by so many degrees besides. */
    sways?: number;
    /** What one that only stands does every so many seconds while it has seen nobody: a motion up to that second or, with `back`, there and back again, `pace` times as fast. Not in the first three areas. */
    chore?: { does: string; to: number; every: number; back?: boolean; pace?: number };
    /** What it does until it wakes. */
    ear?: string;
    /** The clip that goes on from a move which a hit has cut short, and what kind of hit, if not any. */
    broken?: Record<string, [clip: string, by?: string]>;
    /** Until it wakes nothing gives it away: no shadow at its feet, no pale paper behind it. */
    hides?: boolean;
    /** Moves in which it lies on the ground, and from which second on: what is locked on it lies there too. */
    flat?: Record<string, number>;
    /** Between these seconds of a move, and only while it holds somebody, the clip with `-hold` behind its name. */
    held?: Record<string, [from: number, to: number]>;
    /** A hold that goes by a clock of its own, from this second of the move on: `<move>-hold` as long as it has somebody, then `<move>-back`, or without one the move itself from the later second on. */
    clasps?: Record<string, [from: number, on: number]>;
    /** It hangs from something so many metres above the ground it belongs to, and its file counts from there. */
    hung?: number;
    /** A mesh that is gone from such a second of these moves on. */
    gone?: { mesh: string; from: Record<string, number> };
    /** Its standing clip once it has seen him; what it does before, and how it looks up from that. */
    aware?: string; dozes?: [clip: string, up: string];
    /** What it does the moment it is there, out of another one. It is one with the wall behind it and never turns. */
    falls?: string; fixed?: boolean;
    /** It lives on the ceiling: some of its clips count from up there, the others from the ground. `hauls`: what it does while somebody hangs on its rope. */
    ceils?: boolean; hauls?: string;
    /** Moves with which it runs off with somebody, and how fast its feet go in the clip `<move>-carry`; it sets him down in `<move>-set`. */
    carries?: Record<string, number>;
    /** Moves that are the same clip as another one, and moves that never come up and so need none. */
    as?: Record<string, string>; never?: string[];
    /** Poses that two do in turns while they wait, and how long one round is: the second begins half a round later. */
    turns?: Record<string, number>;
    /** What it does where it stands, and the clip it runs with from so many metres a second on. */
    stands?: string; runs?: [clip: string, from: number];
    /** Meshes that are never seen, and one that is seen, in place of another if there is one, until that second of a move. */
    unseen?: string[]; swaps?: { move: string; until: number; shows: string; hides?: string };
    /** Things it throws behind itself: how many metres in which move. */
    tosses?: Record<string, number>;
    /** From phase to phase another body: which mesh, how its clips begin or end, what it walks with. `after`: it is seen from that second of that move on. */
    phases?: { show: string; prefix: string; suffix?: string; walk: string; idle?: string; after?: [move: string, t: number] }[];
  };
}
export const FIGURES: Record<string, Shape> = {
  hero: { model: 'hero', tall: 1.8, parts: ['sword'] }, shadow: { model: 'inkman', tall: 1.8, parts: [], ink: true, arms: ['inkarms', 'inkline'] },
  tethered: { model: 'tethered', parts: ['body', 'stone'], foe: { pace: { walk: 2.4 }, die: 3, rises: 'body' } },
  hookarm: { model: 'hookarm', parts: ['body', 'arm'], foe: { pace: { walk: 2.9, 'walk-left': 1.8, 'walk-right': 1.8 } } },
  leadback: { model: 'leadback', parts: [], foe: { chore: { does: 'heave', to: 0.6, every: 6, back: true, pace: 0.5 }, pace: { walk: 1.5, 'walk-left': 0.85, 'walk-right': 0.85 } } },
  catcher: { model: 'catcher', parts: [], foe: { pace: { walk: 2 }, die: 3, ear: 'listen' } },
  rummager: { model: 'rummager', parts: [], foe: { pace: { walk: 3.5, run: 5 }, die: 3, notice: 0.6, stands: 'rummage', runs: ['run', 3], as: { throw3: 'throw', throw5: 'throw', throw7: 'throw' }, never: ['swing2'], unseen: ['lead'], swaps: { move: 'scatter', until: 2.6, shows: 'rags', hides: 'bundle' }, tosses: { throw3: 3, throw5: 5, throw7: 7 } } },
  shutin: { model: 'shutin', parts: [], foe: { pace: { walk: 1.2, 'walk-left': 0.9, 'walk-right': 0.9 }, die: 3, hides: true, flat: { tip: 1.4, fall: 0.7, open: 0, killed: 0 }, held: { gulp: [1.32, 2.3] } } },
  // It hangs on its rope 1.5 metres up, and once the rope is broken goes on below, with the end of it round its body.
  recarver: { model: 'recarver', parts: ['rope', 'end'], foe: { pace: { walk2: 2 }, die: 3, notice: 0.8, hangs: true, phases: [{ show: 'rope', prefix: '', walk: 'idle' }, { show: 'end', prefix: '', suffix: '2', walk: 'walk2', idle: 'idle2' }] } },
  caller: { model: 'caller', parts: [], foe: { pace: { walk: 1 }, notice: 0.6, broken: { call: ['choke'] } } },
  // First it stands crooked, then straight.
  straightener: { model: 'straightener', parts: [], foe: { pace: { walk: 1.7, walk2: 2, 'walk-left': 0.85, 'walk-right': 0.85, 'walk2-left': 1.2, 'walk2-right': 1.2 }, die: 6, notice: 2.4, broken: { plumb: ['plumb-parried', 'bounce'] }, phases: [{ show: '', prefix: '', walk: 'walk' }, { show: '', prefix: 'up-', walk: 'walk2', idle: 'idle2' }] } },
  leaner: { model: 'leaner', parts: [], foe: { chore: { does: 'press', to: 0.55, every: 6, back: true, pace: 0.5 }, pace: { walk: 1.3, 'walk-left': 0.6, 'walk-right': 0.6 }, die: 2.6, notice: 0.8 } },
  // Two of a kind: asleep it goes on hammering (its pose in the map), alone it keeps the beat.
  striker: { model: 'striker', twin: 'striker-2', parts: [], foe: { chore: { does: 'work', to: 2.6, every: 1.2 }, pace: { trudge: 1.5 }, die: 2.8, turns: { work: 2.6 }, phases: [{ show: '', prefix: '', walk: 'trudge', idle: 'stands' }] } },
  // Empty it runs back to its pool; the lead in its ladle grows and shrinks within the clips.
  ladler: { model: 'ladler', parts: [], foe: { chore: { does: 'fill', to: 1.7, every: 5, pace: 0.6 }, pace: { shuffle: 1, hurries: 2.4, 'shuffle-left': 0.5, 'shuffle-right': 0.5 }, die: 2.8, phases: [{ show: '', prefix: '', walk: 'shuffle', idle: 'holds' }, { show: '', prefix: '', suffix: '-empty', walk: 'hurries', idle: 'hollow' }] } },
  // Runs on its blades with short quick steps; standing it opens and shuts them.
  trimmer: { model: 'trimmer', parts: [], foe: { pace: { scurries: 3.6, 'scurries-left': 2.13, 'scurries-right': 2.13 }, die: 2.4, phases: [{ show: '', prefix: '', walk: 'scurries', idle: 'snips' }] } },
  // Low, tall, long. Fallen apart it lies in one heap, and comes up from there as another one.
  miscast: { model: 'miscast', parts: [], foe: { chore: { does: 'melt01', to: 0.55, every: 4, back: true, pace: 0.35 }, pace: { creeps: 2.9, stalks: 1.5, sways: 1.9, 'creeps-left': 1.6, 'creeps-right': 1.6, 'stalks-left': 1, 'stalks-right': 1, 'sways-left': 1.2, 'sways-right': 1.2 }, die: 3, notice: 0.8, phases: [{ show: '', prefix: '', suffix: '-low', walk: 'creeps', idle: 'crouches' }, { show: '', prefix: '', suffix: '-tall', walk: 'stalks', idle: 'towers' }, { show: '', prefix: '', suffix: '-long', walk: 'sways', idle: 'spreads' }] } },
  // It lies in the road like any other stone until somebody steps on it.
  paving: { model: 'paving', parts: [], foe: { pace: { trudge: 1.5, 'trudge-left': 0.63, 'trudge-right': 0.63 }, die: 3, hides: true, phases: [{ show: '', prefix: '', suffix: '-lies', walk: 'trudge', idle: 'lies' }, { show: '', prefix: '', walk: 'trudge', idle: 'stoops' }] } },
  // One carries the other; after the knee the clips of the second.
  turntaker: { model: 'turntaker', parts: [], foe: { chore: { does: 'bump', to: 0.35, every: 6, back: true, pace: 0.5 }, pace: { walks: 2.1, walks2: 1.6, 'walks-left': 1.04, 'walks-right': 1.04, 'walks2-left': 0.79, 'walks2-right': 0.79 }, die: 3, as: { sag: 'sag2' }, phases: [{ show: '', prefix: '', walk: 'walks', idle: 'carries' }, { show: '', prefix: '', suffix: '2', walk: 'walks2', idle: 'carries2' }] } },
  // All of it is below the lead but a wave.
  sunk: { model: 'sunk', parts: [], foe: { pace: { ripples: 2.5 }, die: 3, hides: true, phases: [{ show: '', prefix: '', walk: 'ripples', idle: 'still' }] } },
  // The early street. A pan before him, a weight behind him, and the beam across his back.
  weigher: { model: 'weigher', parts: [], foe: { chore: { does: 'bend', to: 3.4, every: 4, pace: 0.8 }, pace: { rounds: 2 }, die: 3, notice: 0.9, phases: [{ show: '', prefix: '', walk: 'rounds', idle: 'waits' }] } },
  // Three boards of the road, and the tips of four fingers between them.
  underfloor: { model: 'underfloor', parts: [], foe: { pace: {}, die: 3, notice: 0.6, hides: true, flat: { open: 0.4, killed: 0 }, held: { clutch: [0.85, 1.85] }, phases: [{ show: '', prefix: '', walk: 'drags', idle: 'listens' }] } },
  // A shirt on the line. Its feet never reach the ground, so nothing steps when it turns.
  hungout: { model: 'hungout', parts: [], foe: { pace: {}, die: 4, notice: 0.9, hides: true, held: { drop: [1, 2.1] }, phases: [{ show: '', prefix: '', walk: 'hangs', idle: 'hangs' }] } },
  // Lower from street to street. The lump he has taken is in his hand until it lies with the rest.
  allbearer: { model: 'allbearer', parts: [], foe: { pace: { treads: 1.9, treads2: 1.6, treads3: 1.1, 'treads-left': 0.76, 'treads-right': 0.76, 'treads2-left': 0.64, 'treads2-right': 0.64 }, die: 7, notice: 2.4, swaps: { move: 'hoist', until: 2.2, shows: 'lump' }, phases: [{ show: '', prefix: '', walk: 'treads', idle: 'stoops' }, { show: '', prefix: '', suffix: '2', walk: 'treads2', idle: 'leans' }, { show: '', prefix: 'low-', walk: 'treads3', idle: 'crawls' }] } },
  // Grown together with his winch. Half beaten he has all the ropes in one hand, and other clips to wait in.
  gatherer: { model: 'gatherer', parts: [], foe: { pace: {}, die: 6, notice: 2.4, phases: [{ show: '', prefix: '', walk: 'sits', idle: 'sits' }, { show: '', prefix: 'late-', walk: 'sits2', idle: 'sits2', after: ['gather', 3] }] } },
  // Hands and feet on the ceiling; without one it holds on to what stands there.
  inverted: { model: 'inverted', parts: [], foe: { pace: { crawls: 2.2, creeps: 0.95 }, die: 3, notice: 0.8, ceils: true, held: { drop: [1.1, 2.1], leap: [1.15, 1.95] }, phases: [{ show: '', prefix: '', walk: 'crawls', idle: 'clings' }] } },
  sweeper: { model: 'sweeper', parts: [], foe: { chore: { does: 'nudge', to: 1.5, every: 1.5, pace: 0.8 }, pace: { sweeps: 1.6, 'sweeps-left': 0.67, 'sweeps-right': 0.67 }, die: 3, phases: [{ show: '', prefix: '', walk: 'sweeps', idle: 'waits' }] } },
  knotter: { model: 'knotter', parts: [], foe: { pace: { shuffles: 1.7, 'shuffles-left': 0.85, 'shuffles-right': 0.85 }, die: 3, notice: 0.8, hauls: 'pulls', phases: [{ show: '', prefix: '', walk: 'shuffles', idle: 'knots' }] } },
  // Four from a beam. Let go, the lower three fall, and lie there as others.
  linked: { model: 'linked', parts: [], foe: { pace: {}, die: 4.4, notice: 1.2, hangs: true, hung: 8.86, aware: 'reaches', clasps: { reach: [1.35, 1.5] }, gone: { mesh: 'lower', from: { torn: 1.1, pulled: 1.3, die: 0 } }, phases: [{ show: '', prefix: '', walk: 'hangs', idle: 'hangs' }] } },
  'linked-one': { model: 'linkedone', parts: [], foe: { pace: { crawls: 1.3 }, die: 2.8, falls: 'fallen', phases: [{ show: '', prefix: '', walk: 'crawls', idle: 'lies' }] } },
  // Its back has grown to the iron of the wall: only the line of rust turns towards him.
  listener: { model: 'listener', parts: [], foe: { pace: {}, die: 3.6, fixed: true, aware: 'uneasy', phases: [{ show: '', prefix: '', walk: 'listens', idle: 'listens' }] } },
  // Once the bag on its back is torn it stays empty.
  scraper: { model: 'scraper', parts: [], foe: { pace: { steps: 1.2, stalks: 3.3, 'steps-left': 0.6, 'steps-right': 0.6, 'stalks-left': 1.48, 'stalks-right': 1.48 }, die: 3.2, notice: 0.7, runs: ['stalks', 2.2], phases: [{ show: 'sack', prefix: '', walk: 'steps', idle: 'scrapes' }, { show: 'flat', prefix: '', walk: 'steps', idle: 'scrapes', after: ['burst', 0.1] }] } },
  // It lies there until one comes too near. With a weight on its breast it stays down; without one it comes up again.
  unsettled: { model: 'unsettled', parts: [], foe: { pace: { walks: 0.8, 'walks-left': 0.48, 'walks-right': 0.48 }, die: 2.6, notice: 1.2, clasps: { hugs: [1.15, 1.7] }, phases: [{ show: '', prefix: '', walk: 'walks', idle: 'lies' }] } },
  planted: { model: 'planted', parts: [], foe: { chore: { does: 'settles', to: 2.4, every: 5, back: true, pace: 0.6 }, pace: {}, die: 3.6, notice: 1.2, aware: 'aware', phases: [{ show: '', prefix: '', walk: 'stands', idle: 'stands' }] } },
  copyist: { model: 'copyist', parts: [], foe: { chore: { does: 'dries', to: 2.7, every: 3.5, pace: 0.9 }, pace: { hurries: 2.5, 'hurries-left': 1.5, 'hurries-right': 1.5 }, die: 3.2, notice: 0.9, phases: [{ show: '', prefix: '', walk: 'hurries', idle: 'stands' }] } },
  'copyist-still': { model: 'copyist', parts: [], foe: { pace: { hurries: 2.5, 'hurries-left': 1.5, 'hurries-right': 1.5 }, die: 3.2, notice: 1.2, dozes: ['writes', 'looks-up'], phases: [{ show: '', prefix: '', walk: 'hurries', idle: 'stands' }] } },
  swallower: { model: 'swallower', parts: ['heavy', 'light'], foe: { pace: { walk: 1.2, 'walk-left': 0.8, 'walk-right': 0.8, 'light-fly': 4.2 }, carries: { gulp: 3.4 }, die: 5, notice: 2.4, phases: [{ show: 'heavy', prefix: '', walk: 'walk' }, { show: 'light', prefix: 'light-', walk: 'light-fly', idle: 'float', after: ['retch', 2.6] }] } },
};

/** People from files. Besides stay, talk and flinch: `takes`, once when something is given; `now`, every so many seconds while nobody speaks with them; `ends`, once when a talk is over; `gift`, once after the talk of that name, with the thing in the hand from the first to the second moment, and from then on the clips stay2 and talk2. */
export const PEOPLE: Record<string, { model: string; takes?: string; now?: [clip: string, every: number]; ends?: string; /** From this mark on he is on his feet. */ rises?: string; gift?: { talk: string; clip: string; mesh: string; seen: [from: number, to: number] }; /** From the mark `after` on, once one comes near him, he takes up in `clip` what lay before him: at `at` seconds `load` is seen instead of `block`. From then on `holds` and `talk2`; `heard`: the talk after which it is long done. */ bears?: { after: string; heard: string; clip: string; at: number; block: string; load: string }; /** Lies on the ground before him: a thing two metres long, so many of them in a row from there on. */ lays?: [name: string, count: number, from: number]; /** On the chain over the gap: chain-link.ts moves them. */ hung?: boolean; /** They walk up and down between these two x of their street (scene.ts, `strolls`). */ strolls?: [from: number, to: number] }> = {
  pair: { model: 'pair', hung: true }, 'pair-street': { model: 'pair', strolls: [0, 17] },
  bowls: { model: 'bowls', takes: 'give' }, scribe: { model: 'scribe', now: ['read', 14] }, ahead: { model: 'ahead' }, 'ahead-field': { model: 'ahead2', now: ['count', 16] }, 'ahead-foundry': { model: 'ahead2' }, 'ahead-beam': { model: 'ahead2', rises: 'ahead-beam-first' }, boaster: { model: 'boaster', now: ['point', 12] }, 'measurer-field': { model: 'measurer', now: ['pull', 18], lays: ['tape', 3, 0.9] }, measurer: { model: 'measurer', now: ['pull', 18], lays: ['tape', 2, 0.9] }, 'measurer-street': { model: 'measurer', now: ['pull', 18] }, keeper: { model: 'keeper', ends: 'bow' }, claimer: { model: 'claimer', bears: { after: 'low-bearer', heard: 'claimer-found', clip: 'lifts', at: 1.2, block: 'block', load: 'load' } }, grinder: { model: 'grinder', gift: { talk: 'grinder-gift', clip: 'gives', mesh: 'box', seen: [0.5, 2.25] } } };

/** Painted parts of the land by area (dress.ts), and the picture they are painted on. An area without them stays blocks. */
const GATE: Kit = {
  crates: 'p-crates', props: { crane: 'p-hoist' }, steps: 'p-steps', rail: 'p-rail', counter: 'p-counter', pan: 'p-pan', ladder: 'p-ladder', pier: 'p-corner', pillar: 'p-pillar', roads: [], pale: [[33.4, -132], [33.4, -124.2]], dim: [[-24.2, -116.8], [-24.2, -112], [-24.2, -107.2]],
  walls: {
    wall: { mid: ['p-wall-mid-a', 'p-wall-mid-b'], top: 'p-wall-top', high: 4, deep: 0.6, pier: true },
    earth: { mid: ['p-earth'], top: 'p-earth-top', high: 2.5, front: 0.12, deep: 0.8 }, cliff: { mid: ['p-cliff', 'p-cliff-b'], top: 'p-cliff-top', high: 3, front: 0.4, back: 0.36, deep: 0.8 },
    low: { mid: [], top: 'p-low', high: 1.1, deep: 0.5, tall: 2.1 },
  },
};
/** What has fallen on the plain, and the pillar from inside. Walls and rocks without parts of their own are those of the first area. */
const FIELD: Kit = {
  ...GATE, tips: [-83, -40, -48, 29],
  // The spade in the bed of earth.
  // A pale cloth lies on the table at the second lamp, so that one sees the chair before it; and the things on the empty plot.
  blocks: [...([[2.2, 0.02, 2.5, 0, 0.836], [0.02, 0.36, 2.5, 1.1, 0.66], [0.02, 0.3, 2.5, -1.1, 0.69]] as const).map(([w, h, d, x, y]) => ({ look: 'cloth', color: '#d9d3c4', size: [w, h, d] as [number, number, number], at: [-196 + x, y, -91.7] as [number, number, number] })), { look: 'wood', size: [0.05, 1, 0.05], at: [-191, 0.62, -100], turn: [0, 20, 7] }, { look: 'wood', size: [0.3, 0.05, 0.05], at: [-191.065, 1.13, -100], turn: [0, 20, 7] }, { look: 'junk', size: [0.24, 0.26, 0.04], at: [-190.94, 0.1, -100], turn: [0, 20, 7] }],
  props: {}, pale: [], dim: [], road: 'p-deck', roads: ['junk'], plate: [2, 0.24], pole: { look: 'rope', mid: 'p-rope', tip: 'p-knot', high: 10, foot: 5 }, cord: { look: 'cord', name: 'p-line' }, gable: 'p-gable',
  stands: [{ name: 'p-doormat', at: [-88.4, 0, 24], yaw: 90, looks: ['mat'], r: 1 }, { name: 'p-plot', at: [-193, 0.02, -100], yaw: 0, looks: ['chairs', 'wood', 'mud'], r: 3.4 }, { name: 'p-crate-open', at: [-95.3, 0, -81.4], yaw: 180, looks: ['wood', 'planks'], r: 3 }, { name: 'p-marks', at: [-146, 0.05, 32.4], yaw: 90, looks: ['leaf'], r: 1.2 }],
  heap: { face: 'p-heap', top: 'p-heap-top', other: ['p-heap-b', 'p-heap-m'], crests: ['p-crest-a', 'p-crest-b'], also: ['earth'] }, near: [{ look: 'wardrobe', name: 'p-wardrobe-shut', foe: 'shutin', r: 12 }],
  walls: { ...GATE.walls, earth: { ...GATE.walls.earth, bare: true } },
  things: { chairs: { name: 'p-chairs', size: [3.88, 1.1, 0.9] }, chair: { name: 'p-chair', size: [0.6, 1.1, 0.84], tall: true, thin: true }, leaf: { name: 'p-leaf', size: [1.1, 2.3, 0.16] }, wardrobe: { name: 'p-wardrobe', size: [1.1, 2.1, 0.6] }, bed: [{ name: 'p-bed', size: [2, 1.15, 3], tall: true }, { name: 'p-mattress', size: [5.13, 0.9, 3.9] }], table: { name: 'p-table', size: [3, 0.7, 3.6], tall: true }, clock: { name: 'p-clock', size: [0.6, 2, 0.6] } },
  turned: [[-59, -4.2, 90], [-98, 22.4, 90], [-98, 23.7, 90], [-98, 26.3, 90], [-105.4, 41.9, 180], [-103.7, 42.8, 180], [-111.6, 42.2, 180], [-158.2, -12.9, 90], [-158.4, -21.2, 90], [-163.4, -71.4, 90], [-163.5, -80.4, 90], [-91, -27.1, 270], [-90.7, -23.8, 270], [-95.5, -22.9, 90], [-98.2, -21.5, 0], [-108.8, 41.7, 160], [-158.6, -15, 100], [-158.6, -19, 100], [-163.7, -78.45, 90], [-163.7, -74.05, 90], ...[-121, -130, -139].flatMap((x): [number, number, number][] => [[x + 2.4, 41.1, 180], [x + 2.4, 9.9, 0], [x - 2.4, 39.5, 180], [x - 2.4, 11.5, 0]]), ...Array.from({ length: 9 }, (_, i): [number, number, number] => [-156.4, 27.7 + i * 0.9, 90])],
};
const SLITS = [-11.4, -4.4, 4.4, 11.4];
const PILLAR: Kit = {
  ...GATE, props: {}, pale: [], dim: [], pole: { look: 'needle', mid: 'p-needle', tip: 'p-needle-tip', high: 8, foot: 8, bright: true, wide: 3, tint: '#808080' }, climbs: [{ x: -17.5, z: 3, from: 33, to: 39, light: 0.66 }], porch: { from: [-28.6, 22, -3.7], to: [-20.9, 29.6, 3.7], floor: 0.58, wall: 1.3 }, tones: [[24, 0.3], [40, 0.42], [56, 0.58], [72, 0.76], [88, 0.92], [100, 1]], frame: 'p-frame', hangs: 'p-lamp-hang',
  walls: { ...GATE.walls, low: { mid: [], top: 'p-parapet', high: 1.1, deep: 0.4, tall: 2.1 } },
  skin: { shaft: { mid: ['p-shaft', 'p-shaft-b'], wide: 4, high: 6, at: [0, 0], out: 30, big: 2, laid: true, old: 34 } },
  things: { chair: FIELD.things!.chair, bed: FIELD.things!.bed, table: { name: 'p-table-level', size: [2.8, 1, 2] }, beam: [{ name: 'p-splinters', size: [3, 3.6, 0.4], walls: true }, { name: 'p-prop', size: [2.8, 0.32, 0.3], from: [1, 0.5], turn: 180 }], rope: { name: 'p-cord', size: [0.22, 2.4, 0.22], thin: true } },
  set: [['p-hollow', -1.7, 24, 0, 0], ...SLITS.flatMap((v): [string, number, number, number, number][] => [['p-slit', v, 105, 20, 180], ['p-slit', v, 105, -20, 0], ['p-slit', 20, 105, v, 270], ['p-slit', -20, 105, v, 90]])],
};
/** The racks on every storey, in the middle of their foot, which way one looks at them from, and what stands on their board. */
const RACKS: [x: number, y: number, z: number, yaw: number, six: string, wide?: number][] = [[88, 8, 59, 180, 'p-six-1'], [131, 8, 59, 270, 'p-six-gap', 6], [116, -8, 79, 180, 'p-six-2'], [87, -16, 41, 0, 'p-six-3'], [85, -32, 48, 90, 'p-six-4'], [152, -40, 47, 180, 'p-six-5']];
/** The ladles in the well, from above to below; the chain goes up from the ring of each to the bottom of the next, and from the first to the roof. */
const LADLES = [2, -9, -20, -31], RING = 2.12;
const chain = (from: number, to: number): NonNullable<Kit['set']> => { const n = Math.round((to - from) / 2), k = (to - from) / n; return Array.from({ length: n }, (_, i): [string, number, number, number, number, number] => ['p-chain', 112, from + i * k, 52, 0, k / 2]); };
/** What is painted on the picture of the foundry: there the light comes from below, off the white lead, and it is in the paint. */
const CAST = 'ladle chain rack rack3 six-1 six-2 six-3 six-4 six-5 six-gap basin trim block molds groove';
const FOUNDRY: Kit = {
  // The beams of the outer way in the casting hall lie on a long timber that goes from post to post.
  blocks: [{ look: 'beam', size: [26.6, 0.5, 0.72], at: [126, -26.26, 23.3] }, ...HEWN],
  // The rock is one smooth picture, hewn: only the parapets are parts.
  stand: { lead: { name: 'p-ingot', to: 0.3 } },
  ...GATE, walls: { low: GATE.walls.low }, props: {}, pale: [], dim: [], counter: undefined, pan: undefined,
  tints: { stone: '#969592', ledge: '#969592', steps: '#8b8a87', roof: '#64635f', under: '#64635f' },
  // Where one great back has leaned for years.
  prints: [{ image: 'backprint', at: [163.37, -38, 45.8], yaw: -90, size: 4 }],
  own: { names: (CAST + ' ingot').split(' ').map((n) => 'p-' + n), light: '#ebe9e5' },
  stands: [
    ...RACKS.map(([x, y, z, yaw, , wide]) => ({ name: wide ? 'p-rack' : 'p-rack3', at: [x, y, z] as [number, number, number], yaw, looks: ['shelf'], r: 0.5, y: true, scale: [(wide ?? 8) / 8, 1, 1] as [number, number, number] })),
    { name: 'p-ladle', at: [112, LADLES[0], 52], yaw: 0, looks: ['rope', 'lead'], r: 0.5 },
    { name: 'p-basin', at: [129.5, 8, 45], yaw: 270, looks: ['counter'], r: 0.5, scale: [1, 1, 1.27] }, { name: 'p-basin', at: [110, -24, 31.1], yaw: 270, looks: ['counter'], r: 0.5, y: true, scale: [0.75, 1, 0.93] }, { name: 'p-basin', at: [162.4, -40, 43], yaw: 270, looks: ['counter'], r: 0.5, scale: [0.7, 1, 0.67] },
    { name: 'p-molds', at: [110, -8, 75], yaw: 180, looks: ['counter'], r: 0.5 }, { name: 'p-block', at: [146, -40, 29], yaw: 0, looks: ['counter'], r: 0.5 }, { name: 'p-block', at: [157, -40, 43], yaw: 90, looks: ['counter'], r: 0.5 },
    ...[[111, -36, 29.5], [113, -36, 29.5], [115, -36, 29.5], [119, -36, 29.5], [121, -36, 29.5], [89, -32, 30], [91, -32, 30], [93, -32, 30]].map(([x, y, z]) => ({ name: 'p-trim', at: [x, y, z] as [number, number, number], yaw: 180, looks: ['counter'], r: 1.1, y: true })),
  ],
  set: [
    // On every board of a rack the same six, each at its place.
    ...RACKS.flatMap(([x, y, z, yaw, six, wide]) => (wide ? [1.05] : [1.05, 2.35, 3.65]).map((h): [string, number, number, number, number] => [six, x, y + h, z, yaw])), ...LADLES.slice(1).map((y): [string, number, number, number, number] => ['p-ladle', 112, y, 52, 0]),
    ...chain(LADLES[0] + RING, 24.3), ...LADLES.slice(1).flatMap((y, i) => chain(y + RING, LADLES[i])),
    ...Array.from({ length: 11 }, (_, i): [string, number, number, number, number] => ['p-groove', 168 + i * 4, -40, 36, 90]),
  ],
};
/** The posts of the street under the props: how far along it, the ground there, how many props stand one on the other. */
const POSTS = [[40, -90, 2], [24, -94, 3], [12, -94, 3], [4, -94, 3], [-20, -98, 4], [-30, -98, 4], [-40, -98, 4], [-50, -98, 4]] as const;
/** A city of lead: street upon street, all of it smooth and painted; the parts of its own hang on that. */
const LOW: Kit = { ...GATE, walls: { low: GATE.walls.low }, props: {}, pale: [], dim: [], counter: undefined, pan: undefined, wide: 2, hides: 175, treads: 0.22,
  // The windows in the ground are lit from below: neither a roof nor the shade takes anything from them.
  own: { names: ['p-pane', 'p-pane-clean'], light: '#ffffff' },
  // Props, one on the other, up to what they carry; and a wardrobe that has become one.
  set: [...POSTS.flatMap(([z, y, n]) => [353.7, 360.3].flatMap((x) => Array.from({ length: n }, (_, i): [string, number, number, number, number, number] => { const k = (-83.4 - y) / n; return ['p-brace', x, y + i * k, z + 0.3, (i % 4) * 90, k / 3.5]; }))), ['p-wardrobe', 362.3, -94, 9.2, 270, 1.24]],
  // Every two posts carry a beam from wall to wall, and there are thinner ones between; under each post lies a board; what goes over from post to post is a part (map/areas/low.mjs).
  blocks: [...POSTS.flatMap(([z, y]) => [{ look: 'beam', size: [13, 0.4, 0.5] as [number, number, number], at: [357, -83.195, z + 0.3] as [number, number, number] }, ...[353.7, 360.3].flatMap((x) => [{ look: 'planks', size: [0.95, 0.1, 0.8] as [number, number, number], at: [x, y + 0.045, z + 0.3] as [number, number, number], turn: [0, (z * 7) % 13 - 6, 0] as [number, number, number] }])]),
    ...[45, 35.5, 31, 27.6, 19, 15.8, 8.2, 0, -4.4, -8.7, -13, -16.5, -25, -35, -45, -55].map((z) => ({ look: 'beam', size: [13, 0.24, 0.26] as [number, number, number], at: [357, -83.115, z] as [number, number, number], turn: [0, z % 2 ? 0.7 : -0.5, 0] as [number, number, number] }))],
  // The lead that has been poured here is cold, and as grey as the street.
  // Single pigs, the same as in the foundry they come from.
  stand: { lead: { name: 'p-ingot', to: 0.3 } },
  tints: { lead: '#b2b2b1', steps: '#dedcd8', low: '#abaaa7', rail: '#abaaa7', beam: '#b9b7b3' },
  glow: { pics: ['masonry', 'oldstone'], at: [290, -9000, 0], radius: 900000, power: 0.55, color: '#ffffff' } };
/** Morning Scale Street: smooth houses that hang on ropes; doors, windows and beams are hung on them by houses.ts. What is farther off than from one side of the pillar to the other is behind it. */
const STREET: Kit = { ...GATE, walls: { low: GATE.walls.low }, props: {}, pale: [], dim: [], counter: undefined, pan: undefined, wide: 2, hides: 118, houses: HOUSES, slide: 'p-chute', board: 'p-board' };
/** Coping stones along the top of a wall at height `y`, no two alike and here and there one gone, so that it does not end in a ruled line. `low`, `more`: how high the lowest is, and how much higher the highest; `hang`: how far some reach down over the face. Without `gaps` they stand close and flush: a joint one can look into shines like a crack. */
const course = (look: string, x0: number, z0: number, x1: number, z1: number, y: number, wide: number, low = 0.22, more = 0.3, gaps = true, hang = 0): NonNullable<Kit['blocks']> => {
  const l: NonNullable<Kit['blocks']> = [], long = Math.hypot(x1 - x0, z1 - z0), ux = (x1 - x0) / long, uz = (z1 - z0) / long, turn = Math.atan2(-uz, ux) * 180 / Math.PI;
  for (let u = 0, i = 0; u < long - 0.3; i++) { const k = (n: number): number => ((i * 7 + n * 5 + Math.round(Math.abs(x0 + z0))) * 37 % 101) / 101, d = Math.min(long - u, 1.05 + k(1) * 0.95), h = low + k(2) * more, m = u + d / 2; u += d; if (gaps && k(3) > 0.86) continue; l.push({ look, size: [gaps ? d - 0.03 : d, h + 0.04 + hang * k(6), gaps ? wide + k(4) * 0.12 : wide], at: [x0 + ux * m, y + h / 2 - 0.02 - hang * k(6) / 2, z0 + uz * m], turn: [0, turn + (gaps ? (k(5) - 0.5) * 1.6 : 0), 0] }); }
  return l;
};
/** The ropes of the High Pan: from all sides under the dome they come together, are tied into one bundle and go down the well, darker and thicker the lower they are. Nine strands, each a ninth of a turn further from one tie to the next. */
const ROPES = ((): NonNullable<Kit['blocks']> => {
  const l: NonNullable<Kit['blocks']> = [], N = 9, STEPS = 7, [low, top] = [105, 159], X = -270, high = (top - low) / STEPS, hue = (k: number, i: number): string => { const m = 0.9 + ((i * 5) % N) / N * 0.22, a = [78, 70, 59], b = [158, 148, 130]; return '#' + a.map((c, j) => Math.round(Math.min(255, (c + (b[j] - c) * k) * m)).toString(16).padStart(2, '0')).join(''); };
  const line = (from: number[], to: number[], thick: number, color: string): void => { const d = to.map((q, i) => q - from[i]), long = Math.hypot(...d), e = d.map((q) => q / long), flat = Math.hypot(e[0], e[2]); l.push({ look: 'rope', round: [thick, thick, long], at: [0, 1, 2].map((i) => (from[i] + to[i]) / 2) as [number, number, number], turn: [0, Math.atan2(e[0], e[2]) * 180 / Math.PI - 90, -Math.atan2(flat, e[1]) * 180 / Math.PI], color }); };
  const at = (i: number, s: number): number[] => { const a = (i + s) * 2 * Math.PI / N, w = 0.88 - s / STEPS * 0.16; return [X + Math.cos(a) * w, low + s * high, Math.sin(a) * w]; };
  for (let s = 0; s < STEPS; s++) { for (let i = 0; i < N; i++) line(at(i, s), at(i, s + 1), 0.34 - s / STEPS * 0.05, hue((s + 0.5) / STEPS, i)); if (s) l.push({ look: 'rope', round: [1.24 - s / STEPS * 0.2, 1.24 - s / STEPS * 0.2, 0.5], at: [X, low + s * high, 0], color: hue(s / STEPS * 0.5, 3) }); }
  l.push({ look: 'rope', round: [1.12, 1.12, 0.9], at: [X, top, 0], color: hue(0.5, 3) });
  // One to every family: from high up on the walls to the tie.
  for (let i = 0; i < 16; i++) { const a = (i + 0.3 + (i % 3) * 0.14) * Math.PI / 8, c = Math.cos(a), s = Math.sin(a), k = 19.7 / Math.max(Math.abs(c), Math.abs(s)); line([X + c * 0.8, top, s * 0.8], [X + c * k, 163.4 + (i * 7 % 5) * 0.35, s * k], 0.07 + (i % 3) * 0.02, hue(0.8, i)); }
  return l;
})();
/** The white city: walls of plaster, floors of pale stone with clear joints, its own light from the south so that every house has a side in the shade. */
const HIGH: Kit = { ...GATE, walls: { low: GATE.walls.low }, props: {}, pale: [], dim: [], counter: undefined, pan: undefined, wide: 2, hides: 175, treads: 0.25,
  // The one rope that stays taut: out from under the winch, along the floor, over a worn roller and down.
  // Where his chair stood, facing the window: the floor under it has stayed whiter, with a rim of dirt round it. Seat, back, four feet.
  blocks: [...WHITE, ...ROPES, ...[[0.05, '#a8a298', 150.004], [0, '#fffefa', 150.008]].flatMap(([m, color, y]) => [[-258.1, 31, 0.6, 0.62], [-258.54, 31, 0.13, 0.74], ...[-1, 1].flatMap((d) => [[-257.76, 31 + d * 0.29, 0.1, 0.1]])].map(([x, z, w, d]) => ({ look: 'mark', color: color as string, size: [w + 2 * (m as number), 0.012, d + 2 * (m as number)] as [number, number, number], at: [x, y as number, z] as [number, number, number] }))), { look: 'rope', color: '#5f574b', size: [33.4, 0.09, 0.09], at: [-251.65, 100.06, 0] }, { look: 'beam', size: [0.3, 0.3, 6], at: [-234.98, 99.86, 0] }],
  tints: { roof: '#e2e0da', pierside: '#858585', worn: '#8f897f', 'tread-0': '#d6d0c5', 'tread-1': '#b4ac9f', 'tread-2': '#f6f1e8', shaft: '#c9c6bf', cliff: '#d5d2cb', low: '#f2f0ea', steps: '#e6e3dc', planks: '#d2cec5', rope: '#b9b2a5' },
  things: { wardrobe: FIELD.things!.wardrobe, bed: [(FIELD.things!.bed as Single[])[0]], table: FIELD.things!.table } };
/** The chain: nothing but iron, and boards where somebody lives. */
const CHAIN: Kit = { ...GATE, walls: { low: GATE.walls.low }, props: {}, pale: [], dim: [], counter: undefined, pan: undefined, wide: 2, treads: 0.3, blocks: [...LINKS, ...HUT], flight: 'p-ironsteps', rail: 'p-irongallery', span: 2,
  tints: { roof: '#b8b4ae', bright: '#ffffff', iron: '#e6e2dc', low: '#a8a49c', felt: '#736e66', straw: '#8f8672' }, things: { bed: [(FIELD.things!.bed as Single[])[0]], table: FIELD.things!.table } };
/** The Mud Bed: brown and wet, never black. Only the tips of the grass are green. */
const MUD: Kit = { ...GATE, walls: {}, props: {}, pale: [], dim: [], counter: undefined, pan: undefined, blocks: ROOTS,
  even: { looks: ['grass', 'mud', 'bank'], share: 0.6, flat: ['bank', 'water'] }, banks: { look: 'earth', t: 1.6, steps: [[2.5, 1.1, 'bank-0'], [7, 4.2, 'bank-1'], [14, 7.4, 'bank-2'], [26, 9.4, 'bank-3']] },
  tints: { grass: '#f4efef', 'bank-0': '#e6e0dc', 'bank-1': '#eeeae9', 'bank-2': '#f7f4f3', 'bank-3': '#ffffff', mud: '#e2dddb', earth: '#bfb3a2', water: '#fbf7f0', shaft: '#cfc9be', cliff: '#a99a86', beam: '#a08c76', root: '#94826e', blade: '#a3a274', stone: '#c9c4ba', lead: '#a8a7a5' } };
/** The top of the pillar, and the beam: old stone, paper up to the ceiling, then wood in iron and nothing else. */
const BEAM: Kit = { ...GATE, walls: { low: GATE.walls.low }, props: {}, pale: [], dim: [], counter: undefined, pan: undefined, treads: TREAD, blocks: BEAMS, even: { looks: [], share: 1, flat: ['roof-mist'] },
  tints: { shaft: '#dcd8d0', roof: '#8f8a82', /* seen from the beam nothing but haze */ 'roof-mist': '#ffffff', planks: '#cdc6ba', steps: '#d9d5cd', paper: '#fffaf0', beam: '#a39a90', pan: '#ffffff', iron: '#bfc6cb', ironstairs: '#c6cbce', low: '#b4b0a9', wood: '#a89d90', bright: '#ffffff', worn: '#c9c3b8', 'page-0': '#f6f0e4', 'page-1': '#e6ddcc', 'page-2': '#fffbf2', 'page-3': '#d8cebc' } };
export const KITS: Record<string, Kit> = { street: STREET, high: HIGH, chain: CHAIN, mud: MUD, beam: BEAM,
  // The corner between the end of the shed's wall and the post before it is broken: in the shade it looked like a gap.
  // Its one chair and the door of the pit have a small sheet of their own (art/odds.py): two large ones less before the first step.
  gate: { ...GATE, props: { ...GATE.props, 'p-chair': 'p-oddchair' }, blocks: [{ look: 'wall', size: [0.22, 3.6, 0.22], at: [11.105, 3.8, -187.755], turn: [0, 45, 0] },
    // Round the great yard; and where the brick of the lower yard begins on the rock.
    ...course('wall', -24, -97.6, -24, -66.8, 32, 1.12), ...course('wall', 16, -97.6, 16, -66.8, 32, 1.12), ...course('wall', -23.8, -66, 15.8, -66, 38, 1.32, 0.26, 0.4),
    ...[[-20, -17.2], [-10.8, 7.8], [14.2, 21.4]].flatMap(([a, b]) => course('wall', a, -159.62, b, -159.62, 1.7, 0.32, 0.33, 0.05, false, 0.55)), ...SPOKEN] }, field: FIELD, pillar: PILLAR, foundry: FOUNDRY, low: LOW };
export const SHEETS: Record<string, string> = { gate: 'gate', street: 'gate', field: 'gate', pillar: 'gate', foundry: 'gate', low: 'gate', high: 'gate', chain: 'gate', mud: 'gate', beam: 'gate' };
/** Parts that are painted on another picture than the rest of their area. */
const OTHER: Record<string, string> = Object.fromEntries(Object.entries({ cast: CAST + ' ingot', mudset: 'footstone lampfoot mound root-fine root-thick sunklead-a sunklead-b tuft-a tuft-b', beamset: 'axle beamend beampiece doorpaper horn kneelstone panpin panrim paperwall pointer', chainset: 'oval round brokensteps-high brokensteps-low grips scrapings bareboards felt flower hatch hatchleaf irongallery ironsteps pad-a pad-b pad-c strawmat', 'chainset-half': 'ropechair', 'hightown-half': 'floatmat', hightown: 'knot-slack knot-taut lamphook robe-a robe-b window-shut broom high-door high-leaf rimgap rimrail ring ropebasket winch higharch highround highblind', buried: 'eaves sinkfloor deadwall crossbeam firstcast-left firstcast-mid firstcast-right firstlead halfdoor lowwindow brace pane pane-clean pane-dark lowsign load oldfloor', lane: 'post tie window-lit window-head window-dark housedoor housedoor-bare housedoor-new-bare housescale housedoor-new airsteps rope-taut rope-up rope-slack eave shopwindow under cloth bell bellframe board skydoor chute greatscale grindstone hand hornstand landgate lasts sheet sheet-short sheet-small', gate: 'buttress buttress-high breach', parts: 'find find-pole find-sword find-lid find-scrap find-paper find-stud sign chest burden ladder rail basket pan counter gateleaf gateleaf-b bridge', drop: 'heap heap-b heap-m clock-b clock-c clock-d clock-e clock-f clock-g clock-h clock-i crest-a crest-b heap-top chairs chair leaf wardrobe bed clock gable mattress table mat mirror deck rope knot plot crate-open marks line', shaft: 'bracing parapet shaft shaft-b slit needle needle-tip hollow prop splinters lamp-hang frame cord nought nought-new table-level ringtable', highpan: 'highpan', odds: 'oddchair pitdoor', traces: 'leaf-names wardrobe-open doormat path path-b feet slivers bricks keepsakes powder', wardrobe: 'wardrobe-shut', things: 'crates gallery hoist scale scale-small net stack weights', walls: 'wall-mid-a wall-mid-b wall-top earth earth-top cliff cliff-b cliff-top low corner pillar holes', door: 'door' }).flatMap(([pic, names]) => names.split(' ').map((n) => ['p-' + n, pic])));
/** Rooms that are shut on all sides but for a door and a window: from outside one sees nothing of what is in here, x0 .. x1, z0 .. z1, and from inside nothing of the other areas, except at the height of the window, and there only the one that it looks out to. */
export const SHUT: Record<string, { x0: number; z0: number; x1: number; z1: number; window: [from: number, to: number]; sees: string; /** An opening in its side, which shows the land to whoever is at a height from `y0` to `y1` and looks towards it. */ gap?: { at: [number, number, number]; y0: number; y1: number } }> = { pillar: { x0: -33, z0: -33, x1: 33, z1: 33, window: [82, 92], sees: 'field', gap: { at: [-28, 27.6, 0], y0: 23, y1: 36 } } };
export const shutIn = (area: string, x: number, z: number): boolean => { const q = SHUT[area]; return !!q && x > q.x0 && x < q.x1 && z > q.z0 && z < q.z1; };
/** From where an area is seen when one is not in it: corners of the ground of its neighbours. Faces of rock and earth that show themselves to none of them are not drawn from afar. */
const FROM: Record<string, [x: number, z: number][]> = { gate: [[-230, -160], [-34, -160], [-24, -114], [-24, -110], [-45, 75], [-230, 75]] };
export const turnedAway = (area: string, name: string, x: number, z: number, yaw: number): boolean => !!FROM[area] && /^p-((cliff|earth)(-b)?-far$|face-)/.test(name) && FROM[area].every((q) => (q[0] - x) * Math.sin(yaw * Math.PI / 180) + (q[1] - z) * Math.cos(yaw * Math.PI / 180) < 0);
export const sheetOf = (area: string, part: string): string => OTHER[part] ?? SHEETS[area];
/** How things look that lie about, by their name in content/items.ts; all others are a small bundle. Names with held- are the weapons themselves. */
export const FINDS: Record<string, string> = { sword: 'find-sword', lid: 'find-lid', maul: 'held-maul', 'lead-cutter': 'held-lead-cutter', 'kindling-axe': 'held-kindling-axe', pole: 'find-pole', crumb: 'find-scrap', rivet: 'find-stud', 'slip-baker': 'find-paper', 'slip-last': 'find-paper', 'bearer-terms': 'find-paper', 'weigher-rules': 'find-paper', 'zero-sheet': 'find-paper' };
/** What stays from the beginning to the end of a play. Everything else comes and goes with the areas that use it, see needs() in scene.ts. */
const STAYS = ['sky', 'cord-bent', 'link', 'lead-coat', 'blot', 'pool-wide', 'pool-long', 'pool-ink', 'pools', 'hero', 'parts', 'lit', 'halo', 'stone', 'earth', 'rock', 'planks'];
export const ALWAYS = LATER.filter((n) => STAYS.includes(n) || n.startsWith('far-') || OTHER[n.replace(/-far$/, '')] === 'parts');

/** What floors and plain blocks are painted with, by their look: a picture that goes on without a seam, TILE metres wide. */
export const GROUND: Record<string, string> = { stone: 'stone', tiles: 'stone', steps: 'stone', pan: 'stone', earth: 'earth', mud: 'earth', rock: 'rock', cliff: 'rock', wall: 'rock', low: 'rock', pillar: 'rock', planks: 'planks', wood: 'planks', crate: 'planks', junk: 'planks', table: 'planks', beam: 'planks', plaster: 'stone', roof: 'planks', counter: 'planks', rail: 'rock', door: 'planks', berth: 'planks', shaft: 'rock' };
const LAND: Record<string, Record<string, string>> = { street: { house: 'plaster', wall: 'plaster', street: 'slabs', tiles: 'slabs', tread: 'slabs', roof: 'slates', shaft: 'oldstone', sheet: 'planks', rope: 'planks', hangstep: 'planks', window: 'planks', shelf: 'planks', slide: 'slabs' }, field: { earth: 'bareplain', path: 'bareplain' }, pillar: { ledge: 'ledge', stone: 'ledge', tiles: 'ledge', steps: 'ledge' }, foundry: { stone: 'ledge', ledge: 'ledge', steps: 'ledge', lead: 'whitelead', slide: 'whitelead', roof: 'oldstone' }, low: { pigs: 'low-paving', stone: 'low-paving', roof: 'low-paving', steps: 'low-paving', ledge: 'low-paving', lead: 'whitelead', house: 'masonry', pillar: 'oldstone', cliff: 'oldstone', berth: 'planks', shaft: 'oldstone' },
  high: { low: 'white', house: 'white', wall: 'white', shaft: 'white', cliff: 'white', roof: 'white', dome: 'white', stone: 'whitestone', ledge: 'whitestone', steps: 'whitestone', pillar: 'whitestone', worn: 'whitestone', tread: 'whitestone' },
  chain: { low: 'iron', iron: 'iron', ironstairs: 'iron', bright: 'iron', roof: 'iron', house: 'iron', wall: 'iron', felt: 'earth', straw: 'earth', rag: 'earth' },
  mud: { grass: 'meadow', mud: 'meadow', earth: 'earth', bank: 'meadow', water: '', root: 'earth', beam: 'earth', blade: 'earth', shaft: 'oldstone', cliff: 'crag', stone: 'stone', lead: 'whitelead' },
  beam: { shaft: 'oldstone', roof: 'oldstone', 'roof-mist': '', planks: 'planks', stone: 'stone', steps: 'stone', paper: 'plain', page: 'plain', beam: 'planks', pan: 'panface', iron: 'iron', ironstairs: 'iron', low: 'iron', bright: 'iron', worn: 'whitestone' } };
/** The picture for a look in an area, if there is one. */
export const groundOf = (area: string, look: string): string => { const one = look.split('-')[0]; return LAND[area]?.[look] ?? LAND[area]?.[one] ?? GROUND[look] ?? GROUND[one] ?? ''; };
/** The pictures that only this area lies on. */
export const landOf = (area: string): string[] => [...new Set(Object.values(LAND[area] ?? {}))].filter(Boolean);
/** Floors of stone and rock that look carved near by: how high each point lies, six centimetres from the joints up to the slabs. Walls, boards and earth stay flat. The numbers stand here in full, so that a change in the engine does not change this ground. */
export const CARVED: Record<string, ModelLook['relief']> = Object.fromEntries(['stone', 'rock', 'ledge', 'masonry', 'crag', 'oldstone', 'whitelead', 'slabs'].map((n) => [n, { height: n + '-h', depth: 0.06, reach: 14, steps: 16, shade: /^(masonry|oldstone)$/.test(n) ? 0.55 : n === 'crag' ? 0.4 : 0.3 }]));
/** How many metres wide a picture is laid. */
const TILE: Record<string, number | [number, number]> = { white: [10, 5], plain: 6, bareplain: [13, 6.5], meadow: 4, whitelead: 8, crag: 10, oldstone: 5, runs: 20, 'runs-old': 20, well: 20, iron: 6, /* once, from rim to rim */ panface: 22, 'low-paving': [5, 6.5], };
export const tileOf = (pic: string): number | [number, number] => TILE[pic] ?? 4;


/** The new walls: which picture lies on a wall of that look, and on the parts that keep their shape. */
const STONES = { corner: 'masonry', low: 'masonry', pillar: 'masonry', 'wall-top': 'masonry', 'cliff-top': 'crag', cliff: 'crag', 'cliff-b': 'crag', buttress: 'masonry', 'buttress-high': 'masonry', earth: 'crag' };
export const WALLPICS: Record<string, { looks: Record<string, string>; parts: Record<string, string>; /** The picture for rock that somebody has hewn: where there is a roof over it. */ hewn?: string; /** How light the rock is, from one height to the next. */ gloom?: [y: number, light: number][]; /** A road too narrow for two: x0, z0, x1, z1 and the height of its floor. At the height of the shoulders its walls are rubbed pale. */ rubbed?: [number, number, number, number, number] }> = {
  foundry: { looks: { shaft: 'crag', cliff: 'crag', pillar: 'oldstone', under: 'oldstone' }, parts: { low: 'oldstone' }, hewn: 'oldstone', gloom: [[-50, 0.98], [-34, 0.86], [-8, 0.76], [24, 0.7], [60, 0.7]], rubbed: [45, 6, 128, 31, -52] },
  // Street under street: the deeper, the darker, and the walls below the houses are the oldest.
  low: { looks: { house: 'masonry', wall: 'masonry', cliff: 'oldstone', pillar: 'oldstone', shaft: 'oldstone' }, parts: { low: 'masonry' }, gloom: [[-121, 0.5], [-106, 0.7], [-98, 0.8], [-82, 0.95], [-68, 1]] },
  street: { looks: {}, parts: { low: 'oldstone' } },
  gate: { looks: { wall: 'masonry', cliff: 'crag', earth: 'crag' }, parts: STONES }, field: { looks: { wall: 'masonry', cliff: 'crag', earth: 'crag' }, parts: STONES },
  high: { looks: { house: 'white', pierside: 'white', shaft: 'white', cliff: 'white' }, parts: { low: 'white' } }, chain: { looks: { iron: 'iron' }, parts: { low: 'iron' } },
  mud: { looks: { shaft: 'oldstone', cliff: 'crag', earth: 'earth' }, parts: {} }, beam: { looks: { shaft: 'oldstone' }, parts: { low: 'iron' } },
  pillar: { looks: { wall: 'oldstone', cliff: 'oldstone', shaft: 'oldstone', 'shaft-old': 'oldstone', under: 'oldstone' }, parts: Object.fromEntries(Object.keys(STONES).map((n) => [n, 'oldstone'])) },
};
