// Paper Duel, the look: every picture with its size on screen. The files are three times larger.
// How each one was asked for: ../art-tool/manifests/paper-duel.json. What the game should feel like: style.md.

/** Pictures by name: width and height on screen. */
export const SIZES: Record<string, [width: number, height: number]> = {
  'bg-desk': [760, 1400], 'bg-shelf': [760, 460], 'title-sheet': [640, 600], slot: [206, 256], ruler: [760, 104],
  'card-green': [150, 224], 'card-blue': [150, 224], 'card-plum': [150, 224], 'card-grey': [150, 224], 'card-back': [150, 224],
  coin: [52, 52], 'tag-green': [84, 44], 'tag-red': [84, 44], 'tag-blue': [84, 44],
  'btn-red': [270, 92], 'btn-blue': [270, 92], 'btn-plum': [270, 92], 'btn-green': [270, 92], 'btn-pause': [76, 76],
  panel: [360, 360], banner: [460, 100], note: [352, 108], bubble: [250, 170],
  fold: [44, 44], 'aim-hit': [72, 72], 'aim-cut': [72, 72], 'aim-blow': [72, 72], shield: [60, 64], anger: [60, 64], dart: [72, 40],
};
const DRAWINGS = 'crane frog plane hat crease heart drizzle candle ink scissors wind bookworm cat kettle shredder dog fish butterfly fox rabbit snail wasp hedgehog swan turtle penguin owl peacock whale dragon tape glue confetti unfold letter carbon spare gold weight soggy press parade';
for (const name of DRAWINGS.split(' ')) SIZES[name] = [100, 100];

/** How much of each edge stays as it is when a picture is stretched: left, top, right, bottom. */
export const EDGES: Record<string, [number, number, number, number]> = {
  btn: [46, 44, 46, 44], panel: [56, 56, 56, 56], banner: [84, 44, 84, 44], note: [56, 40, 56, 40],
};

export const IMAGES: Record<string, string> = {};
for (const name of Object.keys(SIZES)) IMAGES[name] = name + '.png';

/** One part of a group: a picture [name, x, y, width, height], a circle [x, y, radius, colour] or a box [x, y, width, height, colour, corner radius, angle]. */
export type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string, number?, number?, number?, number?];

export const look = (name: string): Part[] => [['i', name]];
