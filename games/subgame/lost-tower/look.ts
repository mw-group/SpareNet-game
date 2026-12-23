// The Lost-Property Tower, the look: every picture with its size on screen (the files are three times larger), and where the board lies.
// How each one was asked for: ../art-tool/manifests/lost-tower.json. What the game should feel like: style.md.

import { COLS, ROWS } from './rules';

export const W = 720;
export const H = 1360;
export const CELL = 76;
/** The middle of the board. */
export const BY = 30;
export const cellX = (c: number): number => ((c % COLS) - (COLS - 1) / 2) * CELL;
export const cellY = (c: number): number => BY + ((ROWS - 1) / 2 - ((c / COLS) | 0)) * CELL;
export const cellAt = (x: number, y: number): number => {
  const cx = Math.floor(x / CELL + COLS / 2), cy = Math.floor((BY - y) / CELL + ROWS / 2);
  return cx < 0 || cy < 0 || cx >= COLS || cy >= ROWS ? -1 : cy * COLS + cx;
};

/** Pictures by name: width and height on screen. */
export const SIZES: Record<string, [width: number, height: number]> = {
  hero: [72, 80], 'hero-hit': [84, 80], mitten: [70, 66], brolly: [76, 70], boot: [68, 72], scarf: [74, 68], hat: [72, 68], case: [74, 68], stand: [150, 164],
  'key-brass': [60, 60], 'key-green': [60, 60], 'key-violet': [60, 60], 'door-brass': [76, 76], 'door-green': [76, 76], 'door-violet': [76, 76], gate: [76, 76],
  up: [76, 76], down: [76, 76], 'gem-red': [58, 58], 'gem-blue': [58, 58], 'potion-s': [54, 60], 'potion-b': [60, 68], sword2: [66, 66], shield2: [62, 66],
  button1: [56, 56], feather: [58, 62], note: [62, 54], coin: [44, 44], light: [44, 44], heart: [44, 44], 'ic-sword': [44, 44], 'ic-shield': [44, 44],
  moth: [84, 84], lantern: [68, 84], cook: [72, 84], king: [72, 84], linnet: [300, 360], gloam: [300, 360],
  top: [68, 70], soldier: [64, 74], jack: [72, 74], horse: [78, 72], kite: [76, 74], blocks: [76, 76], bear: [160, 160],
  blot: [72, 64], worm: [76, 66], quill: [72, 72], lamp: [68, 76], flap: [78, 66], globe: [70, 76], index: [164, 164],
  watch: [72, 66], metronome: [66, 76], fiddle: [78, 72], horn: [74, 74], cymbals: [74, 64], drum: [76, 72], clock: [140, 176],
  crab: [76, 64], mask: [74, 76], chain: [74, 70], mirror: [62, 78], armour: [72, 78], queen: [62, 80], 'gloam-b': [176, 180],
  hobb: [72, 84], odile: [72, 84], tock: [72, 84], princess: [68, 84], doll: [64, 80], end1: [640, 640], end2: [640, 640],
  wall1: [76, 76], wall2: [76, 76], wall3: [76, 76], wall4: [76, 76], wall5: [76, 76],
  floor1: [684, 836], floor2: [684, 836], floor3: [684, 836], floor4: [684, 836], floor5: [684, 836],
   crack: [70, 70], frame: [720, 900], panel: [360, 360], 'btn-red': [270, 92], 'btn-blue': [270, 92], 'btn-gold': [270, 92], bar: [300, 72],
  'b-undo': [92, 92], 'b-book': [92, 92], 'b-fly': [92, 92], 'b-save': [92, 92], 'b-menu': [92, 92], 'bg-title': [760, 1400],
};
/** How much of each edge stays as it is when a picture is stretched: left, top, right, bottom. */
export const EDGES: Record<string, [number, number, number, number]> = { btn: [44, 42, 44, 44], panel: [50, 50, 50, 50], bar: [32, 30, 32, 30], frame: [130, 130, 130, 130] };

export const IMAGES: Record<string, string> = {};
for (const name of Object.keys(SIZES)) IMAGES[name] = name + '.png';

/** Pictures the title needs; everything else is fetched when it comes near. */
const FIRST = ['bg-title', 'hero', 'note', 'panel', 'bar', 'btn-red', 'btn-blue', 'btn-gold', 'mitten', 'ic-sword', 'key-green', 'b-undo'];
const ZONES = [
  ['mitten', 'brolly', 'scarf', 'hat', 'boot', 'case', 'stand', 'king', 'cook', 'wall1', 'floor1'],
  ['top', 'soldier', 'jack', 'horse', 'kite', 'blocks', 'bear', 'hobb', 'wall2', 'floor2'],
  ['blot', 'worm', 'quill', 'lamp', 'flap', 'globe', 'index', 'odile', 'wall3', 'floor3'],
  ['watch', 'metronome', 'fiddle', 'horn', 'cymbals', 'drum', 'clock', 'tock', 'wall4', 'floor4'],
  ['crab', 'mask', 'chain', 'mirror', 'armour', 'queen', 'gloam-b', 'gloam', 'princess', 'linnet', 'wall5', 'floor5'],
];
export const END = ['king', 'princess', 'doll'];
export const LATER = Object.keys(SIZES).filter((n) => !FIRST.includes(n));
const everywhere = LATER.filter((n) => !END.includes(n) && !n.startsWith('end') && !ZONES.some((z) => z.includes(n)));
/** What the floors of a zone show. */
export const imagesOf = (zone: number): string[] => [...everywhere, ...ZONES[zone]];

export const INK = '#33241c';
export const BROWN = '#7c4a28';
export const CREAM = '#fff6e2';
export const GOLD = '#ffd15c';
export const HIGH = '#ffab5e';
export const RED = '#e2574a';
export const BLUE = '#7fb6ff';
export const GREEN = '#a9e27a';
export const L = { back: -30, floor: -20, wall: -10, thing: 0, hero: 10, effect: 20, number: 24, frame: 28, hud: 30, fly: 60, shade: 100, panel: 104 };
