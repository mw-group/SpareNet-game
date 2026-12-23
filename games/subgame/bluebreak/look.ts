// Bluebreak, the look: every picture with its size on screen (the files are larger), colours, the order of drawing.
// How each picture was asked for: art/list.py. What the game should feel like: style.md.

export const W = 720;
export const H = 1360;
/** Pictures by name: width and height on screen. */
export const SIZES: Record<string, [width: number, height: number]> = {
  plane1: [92, 92], plane2: [92, 92],
  brolly: [72, 72], can: [92, 88], buoy: [78, 78], gull: [96, 66], pinwheel: [84, 84], kite: [90, 92], flake: [80, 80], blower: [96, 90],
  lens: [84, 84], scarab: [90, 90], coil: [82, 88], cloud: [104, 80], ray: [112, 90], shell: [86, 86], clockbird: [96, 78], vane: [88, 92], bellows: [150, 130], balloon: [84, 104],
  boss1: [380, 300], boss2: [360, 330], boss3: [300, 280], 'boss3-turn': [420, 420], boss4: [360, 340], boss5: [380, 330], boss6: [390, 310], boss7: [320, 320], 'boss7-turn': [450, 450], boss8: [340, 340], 'boss8-turn': [470, 470],
  ground1: [720, 1440], ground2: [720, 1440], ground3: [720, 1440], ground4: [720, 1440], ground5: [720, 1440], ground6: [720, 1440], ground7: [720, 1440], ground8: [720, 1440],
  'bg-title': [760, 1400], 'bg-end': [760, 1400], 'it-needle': [58, 58], 'it-fan': [58, 58], 'it-seek': [58, 58], 'it-bomb': [58, 62], 'it-heart': [58, 58], sun: [34, 34], medal: [96, 96],
  panel: [360, 360], 'btn-orange': [270, 92], 'btn-blue': [270, 92], 'btn-navy': [270, 92], 'b-pause': [76, 76], 'b-bomb': [128, 128], puff: [420, 260],
};
/** How much of each edge stays as it is when a picture is stretched: left, top, right, bottom. */
export const EDGES: Record<string, [number, number, number, number]> = { btn: [44, 42, 44, 44], panel: [46, 46, 46, 46] };

/** What a stage shows beside the things that are always there. */
export const FOES = [['brolly', 'can'], ['buoy', 'gull'], ['pinwheel', 'kite'], ['flake', 'blower'], ['lens', 'scarab'], ['coil', 'cloud'], ['ray', 'shell'], ['clockbird', 'vane']];
export const imagesOf = (stage: number): string[] => {
  const of = (n: number): string[] => FOES[n - 1] ?? [];
  // A few machines of the places before come along.
  return ['ground' + stage, 'boss' + stage, ...(SIZES[`boss${stage}-turn`] ? [`boss${stage}-turn`] : []), 'bellows', 'balloon', 'puff', ...of(stage), ...of(stage - 1), ...(stage === 8 ? [...of(4), ...of(6)] : [])];
};
export const IMAGES: Record<string, string> = {};
for (const name of Object.keys(SIZES)) IMAGES[name] = name + '.png';
const FIRST = ['plane1', 'plane2', 'bg-title', 'it-needle', 'it-fan', 'it-seek', 'it-bomb', 'it-heart', 'sun', 'medal', 'panel', 'btn-orange', 'btn-blue', 'btn-navy', 'b-pause', 'b-bomb'];
/** Fetched when their stage begins. */
export const LATER = Object.keys(SIZES).filter((n) => !FIRST.includes(n));

export const INK = '#1d3047';
export const DUSK = '#52677e';
export const CREAM = '#fff8e8';
export const GOLD = '#ffd25a';
export const SKY = '#8ed8ff';
export const RED = '#ff8a7a';
export const L = { ground: -40, veil: -30, puff: -20, foe: 0, shot: 10, item: 14, plane: 20, spark: 30, bullet: 40, heart: 44, hud: 60, word: 70, shade: 100, panel: 104 };
