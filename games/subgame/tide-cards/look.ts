// Tide Solitaire, the look: every picture with its size on screen. The files are three times larger.
// How each one was asked for: ../art-tool/manifests/tide-cards.json. What the game should feel like: style.md.

/** Card size on the beach. */
export const CARD_W = 100;
export const CARD_H = 140;

/** Pictures by name: width and height on screen. */
export const SIZES: Record<string, [width: number, height: number]> = {
  'bg-beach': [760, 1400], 'bg-title': [760, 1400], bar: [760, 150], tray: [760, 580], sea: [760, 900], foam: [840, 84], slot: [152, 206],
  card: [CARD_W, CARD_H + 4], back: [CARD_W, CARD_H + 4], shell: [78, 70], bucket: [96, 92], starfish: [66, 66], crab: [106, 76],
  'suit-spade': [36, 38], 'suit-heart': [36, 34], 'suit-club': [36, 38], 'suit-diamond': [32, 40],
  'arrow-up': [34, 38], 'arrow-down': [34, 38], pearl: [32, 32], nopearl: [32, 32], star: [54, 54], nostar: [54, 54],
  panel: [360, 360], banner: [460, 104], tile: [122, 116], chip: [300, 60],
  'btn-red': [270, 92], 'btn-green': [270, 92], 'btn-blue': [270, 92], 'btn-plum': [270, 92], 'btn-gold': [270, 92], 'btn-menu': [76, 76],
};

/** How much of each edge stays as it is when a picture is stretched: left, top, right, bottom. */
export const EDGES: Record<string, [number, number, number, number]> = {
  btn: [46, 44, 46, 44], panel: [54, 54, 54, 54], banner: [84, 46, 84, 46], chip: [30, 28, 30, 28],
};

export const IMAGES: Record<string, string> = {};
for (const name of Object.keys(SIZES)) IMAGES[name] = name + '.png';

/** One part of a group: a picture [name, x, y, width, height], a circle [x, y, radius, colour] or a box [x, y, width, height, colour, corner radius, angle]. */
export type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string, number?, number?, number?, number?];

export const RED_SUIT = '#c9243a';
export const BLACK_SUIT = '#1b2436';

export const look = (name: string): Part[] => [['i', name]];

const SUITS = ['suit-spade', 'suit-heart', 'suit-club', 'suit-diamond'];
/** A suit: 0 spades, 1 hearts, 2 clubs, 3 diamonds. */
export function suit(n: number, x: number, y: number, k = 1): Part[] {
  const [w, h] = SIZES[SUITS[n]];
  return [['i', SUITS[n], x, y, w * k, h * k]];
}
export const RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K'];
