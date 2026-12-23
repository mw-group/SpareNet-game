// Market Kickabout, the look: every picture with its size on the flat screen, colours, the style of buttons and
// panels, the models. How each picture was asked for: ../art-tool/manifests/market-kickabout.json; models: blender/.

import type { SkinStyle, TouchButtonStyle } from '../../../engine/api/skin';

export const W = 1280;
export const H = 720;

export const INK = '#4a2c1c';
export const CREAM = '#fff4dc';
export const GOLD = '#ffd15c';
export const RED = '#c5341f';
export const DUST = '#8a6a50';
const EDGE = '#2b1610';
export const EDGE_COLOR = EDGE;

export type Stall = 'fish' | 'greens' | 'bakery' | 'flowers';
export const STALLS: Stall[] = ['fish', 'greens', 'bakery', 'flowers'];
/** Colour of a stall in marks, numbers and scraps of paper. */
export const TINT: Record<Stall, string> = { fish: '#4db2f2', greens: '#7fd052', bakery: '#ffa640', flowers: '#ff77b8' };
/** Colour of the mark under the figure each person moves. */
export const MINE = ['#ffe14a', '#5ff0ff', '#ff8ad8', '#a6ff6a'];

/** Pictures of the flat screen: width and height. */
export const SIZES: Record<string, [width: number, height: number]> = {
  'btn-menu': [66, 66], cup: [198, 224], 'cup-off': [210, 219], 'badge-fish': [132, 132], 'badge-greens': [132, 132], 'badge-bakery': [132, 132], 'badge-flowers': [132, 132],
  'do-pass': [96, 96], 'do-shoot': [96, 96], 'do-run': [96, 96],
};
const OTHER = ['panel', 'plate', 'btn-red', 'btn-blue', 'btn-wood', 'net', 'shadow', 'shadow-ball'];
export const IMAGES: Record<string, string> = {};
for (const name of [...Object.keys(SIZES), ...OTHER]) IMAGES[name] = name + '.png';

export const MODELS: Record<string, string> = { yard: 'yard.glb', ball: 'ball.glb' };
for (const s of STALLS) for (let i = 0; i < 4; i++) MODELS[s + i] = `${s}${i}.glb`;
/** The two stalls that play behind the title; the figures of the others, and the lost cup, come while one reads it. */
export const FIRST: [Stall, Stall] = ['fish', 'greens'];
export const LATER = [...STALLS.filter((s) => !FIRST.includes(s)).flatMap((s) => [0, 1, 2, 3].map((i) => s + i)), 'cup-off'];

/** The files hold three pixels for every pixel on screen. */
const cut = (l: number, t: number, r: number, b: number): [number, number, number, number] => [l * 3, t * 3, r * 3, b * 3];
const button = (image: string) => ({ image: image, inset: cut(46, 42, 46, 44), scale: 1 / 3, press: 'shrink' as const, sound: 'tap', text: { size: 30, color: CREAM, outline: { color: EDGE, width: 4 } } });
const touch = (icon: string): TouchButtonStyle => ({ image: icon, label: '', press: 'shrink' });

export const STYLE: SkinStyle = {
  font: 'sign',
  button: button('btn-wood'),
  buttons: { red: button('btn-red'), blue: button('btn-blue') },
  panel: { image: 'panel', inset: cut(52, 52, 52, 52), scale: 1 / 3 },
  panels: { plate: { image: 'plate', inset: cut(34, 30, 34, 30), scale: 1 / 3 } },
  dialog: { title: { color: INK }, text: { color: INK } },
  controls: {
    buttons: { passA: touch('do-pass'), shootA: touch('do-shoot'), runA: touch('do-run') },
    stick: { base: { color: '#2b161055', color2: '#2b161055', border: { color: '#fff4dc88', width: 4 }, gloss: 0 }, knob: { color: '#ffb35a', color2: '#d9702a', border: { color: '#fff4dc', width: 3 }, gloss: 0.3 } },
    alpha: 0.86,
  },
  bar: { back: { color: '#2b1610cc', radius: 8 }, fill: { color: '#ffd069', color2: '#e2822b', radius: 6, gloss: 0.35 }, padding: 3 },
};
