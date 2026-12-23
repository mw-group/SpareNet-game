// Hedgehog's Basket, the look: every picture with its size on screen. The files are three times larger.
// How each one was asked for: ../art-tool/manifests/hedgehog-basket.json. The style: art.md.

/** Pictures by name: width and height on screen. */
export const SIZES: Record<string, [width: number, height: number]> = {
  'bg-moss': [760, 1400], 'bg-title': [760, 1400], plank: [760, 140], tray: [760, 360], frame: [240, 240], soil: [94, 94], open: [94, 94],
  leaf0: [90, 90], leaf1: [90, 90], leaf2: [90, 90], leaf3: [90, 90], good: [68, 66], bad: [68, 72], sign: [66, 82], stone: [82, 66],
  'chip-good': [46, 46], 'chip-bad': [50, 50], 'chip-secret': [46, 46], cross: [70, 70],
  hogBody: [150, 124], hogNap: [150, 124], hogLeg: [34, 34], hogArm: [40, 22], hogBall: [124, 120], basket: [66, 66], heart: [40, 36], noheart: [40, 36], star: [50, 50], nostar: [50, 50],
  bubble: [366, 122], panel: [360, 360], banner: [460, 104], tile: [122, 116], 'p-leaf': [40, 40],
  'btn-red': [270, 92], 'btn-green': [270, 92], 'btn-brown': [270, 92], 'btn-plum': [270, 92], 'btn-gold': [270, 92], 'btn-menu': [76, 76],
};

/** How much of each edge stays as it is when a picture is stretched: left, top, right, bottom. */
export const EDGES: Record<string, [number, number, number, number]> = {
  btn: [46, 44, 46, 44], frame: [40, 40, 40, 40], panel: [54, 54, 54, 54], banner: [84, 46, 84, 46],
};

export const IMAGES: Record<string, string> = {};
for (const name of Object.keys(SIZES)) IMAGES[name] = name + '.png';

/** One part of a group: a picture [name, x, y, width, height], a circle [x, y, radius, colour] or a box [x, y, width, height, colour, corner radius, angle]. */
export type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string, number?, number?, number?, number?];

/** Width of a place at scale 1. Small boards are drawn larger. */
export const CELL = 94;

export const look = (name: string): Part[] => [['i', name]];

/** The ground of a number: round for good mushrooms, a diamond for poisonous ones, none for a zero. */
export function chip(kind: 'good' | 'bad', state: 'full' | 'zero' | 'unknown', x = 0): Part[] {
  return state === 'zero' ? [] : [['i', state === 'unknown' ? 'chip-secret' : 'chip-' + kind, x, 0]];
}
