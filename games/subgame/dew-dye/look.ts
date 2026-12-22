// Dew & Dye, the look: everything drawn from shapes around its centre.
// A name listed in IMAGES is drawn from its file instead.

/** Pictures by name. A name that is missing here is drawn from shapes. */
export const IMAGES: Record<string, string> = {
  r: 'r.png', y: 'y.png', b: 'b.png', o: 'o.png', p: 'p.png', g: 'g.png', w: 'w.png',
  l: 'l.png', awake: 'awake.png', s: 's.png',
  flower: 'flower.png', leaf: 'leaf.png', star: 'star.png', nostar: 'nostar.png',
};

/** One shape: circle [x, y, radius, colour] or box [x, y, width, height, colour, corner radius, angle]. */
export type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string];

const INK = '#2f3b3a';
/** Base, shade and light of every colour of dew. */
export const DEW: Record<string, [string, string, string]> = {
  r: ['#f0605f', '#c23f49', '#ffb3ae'], y: ['#ffd447', '#d9a21e', '#fff3bd'], b: ['#4f97ea', '#2f6bbb', '#bcdcff'],
  o: ['#ff9640', '#d06a1b', '#ffd9b0'], p: ['#a274dd', '#7549b0', '#dfc9fb'], g: ['#57bd68', '#358a49', '#c4efc9'],
  w: ['#e3f4f7', '#a9cfd8', '#ffffff'],
};

// Each primary has its own mark, and a mixed drop carries the marks of both its colours, so the
// colours can be told apart without seeing them: red a dot, yellow a level bar, blue an upright bar.
const DOT: Part = ['c', 0, 0, 9, '#ffffff'];
const LEVEL: Part = ['r', 0, 0, 34, 7, '#ffffff', 3];
const UP: Part = ['r', 0, 0, 7, 34, '#ffffff', 3];
const MARKS: Record<string, Part[]> = { r: [DOT], y: [LEVEL], b: [UP], o: [LEVEL, DOT], p: [UP, DOT], g: [LEVEL, UP], w: [] };

const dew = (k: string): Part[] => [['c', 0, -1, 37, DEW[k][1]], ['c', 0, 1, 34, DEW[k][0]], ['c', -13, 17, 7, DEW[k][2]], ...MARKS[k]];
const bug = (awake: boolean): Part[] => [
  ...(awake ? [['r', -25, 4, 16, 40, '#d8eef5', 8, 38], ['r', 25, 4, 16, 40, '#d8eef5', 8, -38]] as Part[] : []),
  ['c', 0, 13, 13, INK], ['c', 0, -5, 21, '#e2453f'], ['r', 0, -5, 3, 40, INK, 1], ['c', -10, 1, 4.5, INK], ['c', 10, 1, 4.5, INK], ['c', -8, -14, 4, INK], ['c', 8, -14, 4, INK],
  ...(awake ? [['c', -5, 17, 4, '#ffffff'], ['c', 5, 17, 4, '#ffffff'], ['c', -5, 17, 2, INK], ['c', 5, 17, 2, INK]] as Part[] : [['r', -5, 17, 7, 2, '#ffffff', 1], ['r', 5, 17, 7, 2, '#ffffff', 1]] as Part[]),
];

const ART: Record<string, Part[]> = {
  r: dew('r'), y: dew('y'), b: dew('b'), o: dew('o'), p: dew('p'), g: dew('g'), w: dew('w'),
  s: [['c', 0, -1, 37, '#6d7580'], ['c', 0, 2, 34, '#98a1ab'], ['r', -9, 12, 24, 9, '#b9c1c9', 4, 18], ['r', 10, -11, 18, 5, '#7c858f', 2, -20], ['c', -13, -9, 3, '#7c858f']],
  l: [['c', 0, -1, 37, '#b9d9a8'], ['c', 0, 1, 34, '#f4fbe9'], ...bug(false)],
  awake: bug(true),
  flower: [...[0, 1, 2, 3, 4, 5, 6, 7].map((i): Part => ['c', Math.cos(i * 0.785) * 46, Math.sin(i * 0.785) * 46, 24, i % 2 ? '#ffb7cf' : '#ff9dbd']), ['c', 0, 0, 44, '#ffe08a'], ['r', 0, 62, 26, 34, '#ffe08a', 9], ['r', 0, 74, 34, 10, '#f3bf4d', 5]],
  leaf: [['r', 0, 0, 92, 92, '#6fb765', 40], ['r', 0, 0, 92, 5, '#569c4f', 2, 45]],
  star: [['r', 0, 0, 34, 34, '#ffc93c', 5], ['r', 0, 0, 34, 34, '#ffc93c', 5, 45]],
  nostar: [['r', 0, 0, 34, 34, '#cfd9c4', 5], ['r', 0, 0, 34, 34, '#cfd9c4', 5, 45]],
};

/** Size on screen of every picture, whatever the size of its file. */
export const SIZES: Record<string, { width: number; height: number }> = {};
for (const name of Object.keys(ART)) SIZES[name] = { width: 76, height: 76 };
SIZES.flower = { width: 150, height: 170 };
SIZES.leaf = { width: 100, height: 100 };
SIZES.star = SIZES.nostar = { width: 50, height: 50 };

export function look(name: string): Part[] {
  return IMAGES[name] ? [['i', name]] : ART[name] ?? [];
}
