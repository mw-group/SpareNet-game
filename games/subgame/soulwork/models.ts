// Which bodies come from files. A sort that is not here is still made of blocks (puppet.ts, boxfoe.ts).
// The files are joined by art/join.mjs: one body with all its clips. They are fetched when the play begins, not with the title.

import type { Kit } from './dress';
import { PICTURES } from './far';

/** Files under assets/models. */
export const MODELS: Record<string, string> = {
  hero: 'models/hero.glb', leadback: 'models/leadback.glb', swallower: 'models/swallower.glb', 'held-lid': 'models/lid.glb', 'held-maul': 'models/maul.glb', 'held-pole': 'models/pole.glb', bowls: 'models/bowls.glb', scribe: 'models/scribe.glb', ahead: 'models/ahead.glb', keeper: 'models/keeper.glb', tethered: 'models/tethered.glb', hookarm: 'models/hookarm.glb',
  ...Object.fromEntries('find find-far find-pole find-pole-far find-sword find-sword-far find-lid find-lid-far find-scrap find-scrap-far find-paper find-paper-far find-stud find-stud-far buttress buttress-far buttress-high buttress-high-far breach breach-far net net-far stack stack-far weights weights-far sign sign-far chest chest-far burden burden-far ladder holes holes-far rail basket pan counter gateleaf gateleaf-b bridge arch arch-far lamp lamp-far pier pier-far road steps steps-far crates crates-far gallery gallery-far hoist hoist-far scale scale-far scale-small scale-small-far wall-mid-a wall-mid-a-far wall-mid-b wall-mid-b-far wall-top wall-top-far earth earth-far earth-top earth-top-far cliff cliff-far cliff-b cliff-b-far cliff-top cliff-top-far low low-far corner corner-far pillar pillar-far door door-far'.split(' ').map((n) => ['p-' + n, `parts/${n}.glb`])),
};
/** The pictures the painted parts share, one for each set (art/parts.mjs). */
export const IMAGES: Record<string, string> = { gate: 'sheets/gate.jpg', things: 'sheets/things.jpg', walls: 'sheets/walls.jpg', parts: 'sheets/parts.jpg', lit: 'sheets/lit.png', halo: 'sheets/halo.png', plain: 'sheets/plain.jpg', ledge: 'sheets/ledge.jpg', stone: 'sheets/stone.jpg', earth: 'sheets/earth.jpg', rock: 'sheets/rock.jpg', planks: 'sheets/planks.jpg',
  ...Object.fromEntries(PICTURES.map((n) => [n, `far/${n.slice(4)}.png`])) };
export const LATER = [...Object.keys(MODELS), ...Object.keys(IMAGES)];
export interface Shape {
  model: string;
  /** How high the file is, if the body in the game may have another height; else it is taken as it is. */
  tall?: number;
  /** Its meshes that can be shown and hidden. */
  parts: string[];
  /** A foe: its clips are called as its moves in content/foes.ts and are as long as those. */
  foe?: {
    /** Metres a second at which the feet of each clip do not slide. */
    pace: Record<string, number>;
    /** How long it takes to fall for good, if longer than 2.6 seconds. */
    die?: number;
    /** It hangs in the air by its clips: nothing lifts it besides, and dead it is not drawn into the ground: `rises` is the mesh that goes up and is gone at the end, the rest shrinks away. */
    rises?: string;
    /** How long it looks up when it notices somebody, if not 0.9 seconds. */
    notice?: number;
    /** From phase to phase another body: which mesh, how its clips begin, what it walks with. `after`: it is seen from that second of that move on. */
    phases?: { show: string; prefix: string; walk: string; idle?: string; after?: [move: string, t: number] }[];
  };
}
export const FIGURES: Record<string, Shape> = {
  hero: { model: 'hero', tall: 1.8, parts: ['sword'] },
  tethered: { model: 'tethered', parts: ['body', 'stone'], foe: { pace: { walk: 2.4 }, die: 3, rises: 'body' } },
  hookarm: { model: 'hookarm', parts: ['body', 'arm'], foe: { pace: { walk: 2.9 } } },
  leadback: { model: 'leadback', parts: [], foe: { pace: { walk: 1.5 } } },
  swallower: { model: 'swallower', parts: ['heavy', 'light'], foe: { pace: { walk: 1.7, 'light-fly': 4.2 }, die: 5, notice: 2.4, phases: [{ show: 'heavy', prefix: '', walk: 'walk' }, { show: 'light', prefix: 'light-', walk: 'light-fly', idle: 'float', after: ['retch', 2.6] }] } },
};

/** People from files. Besides stay, talk and flinch: `takes`, once when something is given; `now`, every so many seconds while nobody speaks with them; `ends`, once when a talk is over. */
export const PEOPLE: Record<string, { model: string; takes?: string; now?: [clip: string, every: number]; ends?: string }> = { bowls: { model: 'bowls', takes: 'give' }, scribe: { model: 'scribe', now: ['read', 14] }, ahead: { model: 'ahead' }, keeper: { model: 'keeper', ends: 'bow' } };

/** Painted parts of the land by area (dress.ts), and the picture they are painted on. An area without them stays blocks. */
const GATE: Kit = {
  crates: 'p-crates', props: { crane: 'p-hoist' }, steps: 'p-steps', rail: 'p-rail', counter: 'p-counter', pan: 'p-pan', ladder: 'p-ladder', pier: 'p-corner', pillar: 'p-pillar', roads: [], pale: [[33.4, -132], [33.4, -124.2]],
  walls: {
    wall: { mid: ['p-wall-mid-a', 'p-wall-mid-b'], top: 'p-wall-top', high: 4, deep: 0.6, pier: true },
    earth: { mid: ['p-earth'], top: 'p-earth-top', high: 2.5, front: 0.12, deep: 0.8 }, cliff: { mid: ['p-cliff', 'p-cliff-b'], top: 'p-cliff-top', high: 3, front: 0.4, back: 0.36, deep: 0.8 },
    low: { mid: [], top: 'p-low', high: 1.1, deep: 0.5, tall: 2.1 },
  },
};
// The second and the third area borrow the walls and rocks of the first until their own parts are there.
export const KITS: Record<string, Kit> = { gate: GATE, field: { ...GATE, props: {}, pale: [] }, pillar: { ...GATE, props: {}, pale: [] } };
export const SHEETS: Record<string, string> = { gate: 'gate', field: 'gate', pillar: 'gate' };
/** Parts that are painted on another picture than the rest of their area. */
const OTHER: Record<string, string> = Object.fromEntries(Object.entries({ gate: 'buttress buttress-high breach', parts: 'find find-pole find-sword find-lid find-scrap find-paper find-stud sign chest burden ladder rail basket pan counter gateleaf gateleaf-b bridge', things: 'crates gallery hoist scale scale-small net stack weights', walls: 'wall-mid-a wall-mid-b wall-top earth earth-top cliff cliff-b cliff-top low corner pillar door holes' }).flatMap(([pic, names]) => names.split(' ').map((n) => ['p-' + n, pic])));
/** Rooms that are shut on all sides but for a door and a window: from outside one sees nothing of what is in here, x0 .. x1, z0 .. z1, and from inside nothing of the other areas, except at the height of the window. */
export const SHUT: Record<string, { x0: number; z0: number; x1: number; z1: number; window: [from: number, to: number] }> = { pillar: { x0: -33, z0: -33, x1: 33, z1: 33, window: [82, 92] } };
export const shutIn = (area: string, x: number, z: number): boolean => { const q = SHUT[area]; return !!q && x > q.x0 && x < q.x1 && z > q.z0 && z < q.z1; };
export const sheetOf = (area: string, part: string): string => OTHER[part] ?? SHEETS[area];
/** How things look that lie about, by their name in content/items.ts; all others are a small bundle. Names with held- are the weapons themselves. */
export const FINDS: Record<string, string> = { sword: 'find-sword', lid: 'find-lid', maul: 'held-maul', pole: 'find-pole', crumb: 'find-scrap', rivet: 'find-stud', 'slip-baker': 'find-paper', 'slip-last': 'find-paper', 'bearer-terms': 'find-paper', 'weigher-rules': 'find-paper', 'zero-sheet': 'find-paper' };
/** What stays from the beginning to the end of a play. Everything else comes and goes with the areas that use it, see needs() in scene.ts. */
const STAYS = ['hero', 'parts', 'lit', 'halo', 'stone', 'earth', 'rock', 'planks'];
export const ALWAYS = LATER.filter((n) => STAYS.includes(n) || n.startsWith('held-') || n.startsWith('far-') || OTHER[n.replace(/-far$/, '')] === 'parts');

/** What floors and plain blocks are painted with, by their look: a picture that goes on without a seam, TILE metres wide. */
export const GROUND: Record<string, string> = { stone: 'stone', tiles: 'stone', steps: 'stone', pan: 'stone', earth: 'earth', mud: 'earth', rock: 'rock', cliff: 'rock', wall: 'rock', low: 'rock', pillar: 'rock', planks: 'planks', wood: 'planks', crate: 'planks', roof: 'planks', counter: 'planks', rail: 'rock', door: 'planks' };
const LAND: Record<string, Record<string, string>> = { field: { earth: 'plain' }, pillar: { ledge: 'ledge', stone: 'ledge', tiles: 'ledge', steps: 'ledge' } };
/** The picture for a look in an area, if there is one. */
export const groundOf = (area: string, look: string): string => { const one = look.split('-')[0]; return LAND[area]?.[one] ?? GROUND[look] ?? GROUND[one] ?? ''; };
/** The pictures that only this area lies on. */
export const landOf = (area: string): string[] => [...new Set(Object.values(LAND[area] ?? {}))];
/** How many metres wide a picture is laid. */
export const tileOf = (pic: string): number => (pic === 'plain' ? 6 : 4);
