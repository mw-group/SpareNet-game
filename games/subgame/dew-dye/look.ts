// Dew & Dye, the look: every picture with its size on screen. The files are three times larger.
// How each one was asked for: ../art-tool/manifests/dew-dye.json. The style: art.md.
//
// Each primary colour has its own white mark, and a mixed drop carries the marks of both its colours, so
// the colours can be told apart without seeing them: red a dot, yellow a level bar, blue an upright bar.

/** Pictures by name: width and height on screen. */
export const SIZES: Record<string, [width: number, height: number]> = {
  r: [76, 76], y: [76, 76], b: [76, 76], o: [76, 76], p: [76, 76], g: [76, 76], w: [76, 76], l: [76, 76], awake: [76, 76], bugBody: [36, 62], bugShell: [26, 44], bugWing: [52, 28], bugLeg: [24, 12], s: [76, 76],
  flower: [150, 170], leaf: [100, 100], star: [50, 50], nostar: [50, 50],
  'bg-garden': [760, 1400], 'bg-title': [760, 1400], bar: [760, 150], branch: [780, 110], bigleaf: [540, 146], stem: [22, 150],
  track: [430, 62], knob: [72, 74], panel: [360, 360], banner: [460, 104], tile: [116, 140],
  'btn-red': [270, 92], 'btn-green': [270, 92], 'btn-blue': [270, 92], 'btn-moss': [270, 92], 'btn-gold': [270, 92], 'btn-menu': [76, 76],
};

/** How much of each edge stays as it is when a picture is stretched: left, top, right, bottom. */
export const EDGES: Record<string, [number, number, number, number]> = {
  btn: [46, 44, 46, 44], panel: [60, 60, 60, 60], banner: [84, 46, 84, 46], track: [34, 28, 34, 28],
};

export const IMAGES: Record<string, string> = {};
for (const name of Object.keys(SIZES)) IMAGES[name] = name + '.png';

/** One part of a group: a picture [name, x, y, width, height], a circle [x, y, radius, colour] or a box [x, y, width, height, colour, corner radius, angle]. */
export type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string, number?, number?, number?, number?];

/** Base, shade and light of every colour of dew, for splashes and the aiming line. */
export const DEW: Record<string, [string, string, string]> = {
  r: ['#f0605f', '#c23f49', '#ffb3ae'], y: ['#ffd447', '#d9a21e', '#fff3bd'], b: ['#4f97ea', '#2f6bbb', '#bcdcff'],
  o: ['#ff9640', '#d06a1b', '#ffd9b0'], p: ['#a274dd', '#7549b0', '#dfc9fb'], g: ['#57bd68', '#358a49', '#c4efc9'],
  w: ['#e3f4f7', '#a9cfd8', '#ffffff'], l: ['#d9f0c8', '#9cc98a', '#ffffff'], s: ['#98a1ab', '#6d7580', '#c9d0d6'],
};

export const look = (name: string): Part[] => [['i', name]];
