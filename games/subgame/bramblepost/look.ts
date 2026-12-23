// Bramblepost, the look: every picture with its size on the flat screen, colours, the style of buttons and panels, the
// models. How each picture was asked for: ../art-tool/manifests/bramblepost.json; models: blender/.

import type { SkinStyle, TouchButtonStyle } from '../../../engine/api/skin';

export const W = 1280, H = 720;
export const INK = '#3d2a24', CREAM = '#fff6e0', GOLD = '#ffd25a', RED = '#c23a22', DUST = '#7d6656', EDGE_COLOR = '#2a1b1c';

/** Pictures of the flat screen: width and height. */
export const SIZES: Record<string, [width: number, height: number]> = {
  seal: [96, 96], 'seal-off': [96, 96], stamp: [96, 96], letter: [96, 96], bird: [96, 96], 'btn-map': [96, 96], 'btn-menu': [96, 96],
  'do-jump': [96, 96], 'do-light': [96, 96], 'do-dodge': [96, 96], 'do-heavy': [96, 96], 'do-horn': [96, 96], 'do-use': [96, 96],
  'm-box': [64, 64], 'm-hero': [64, 64], 'm-goal': [64, 64], title: [1280, 720], map: [600, 600],
};
const OTHER = ['btn-red', 'btn-blue', 'btn-paper', 'panel', 'plate', 'talk', 'grain', 'waves', 'shadow', 'cloud-a', 'cloud-b', 'cloud-c'];
export const IMAGES: Record<string, string> = {};
for (const n of [...Object.keys(SIZES), ...OTHER]) IMAGES[n] = n + '.png';

export const MODELS: Record<string, string> = {};
const names = 'hero odila tobit pim hanne runa ansgar maren thornling stump kite horn oak pine birch old bush fern reed wheat cabbage tuft mead briar dummy flower-a flower-b flower-c snag rock-a rock-b rock-c house-a house-b house-c station mill sails tower light wall-long wall-low wall-end pillar stub plinth hall hall-roof menhir well cart stall fence hut crate hay letterbox sign bridge pier chest chest-open bell bell-cup heart bloom door-hall gate bird wing far-oak far-pine far-birch far-snag far-house-a far-house-b far-house-c';
for (const n of names.split(' ')) MODELS[n] = n + '.glb';
for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) for (const l of 'amb') MODELS[`land-${i}${j}${l}`] = `land-${i}${j}${l}.glb`;
/** Not needed for the title: fetched while it is shown. */
export const LATER = [...Object.keys(MODELS), 'grain', 'waves', 'shadow', 'map', 'cloud-a', 'cloud-b', 'cloud-c'];

/** The files hold three pixels for every pixel on screen. */
const cut = (l: number, t: number, r: number, b: number): [number, number, number, number] => [l * 3, t * 3, r * 3, b * 3];
const button = (image: string) => ({ image, inset: cut(46, 42, 46, 44), scale: 1 / 3, press: 'shrink' as const, sound: 'tap', text: { size: 30, color: CREAM, outline: { color: EDGE_COLOR, width: 4 } } });
const touch = (icon: string): TouchButtonStyle => ({ image: icon, label: '', press: 'shrink' });

export const STYLE: SkinStyle = {
  font: 'sign',
  button: button('btn-paper'),
  buttons: { red: button('btn-red'), blue: button('btn-blue') },
  panel: { image: 'panel', inset: cut(52, 52, 52, 52), scale: 1 / 3 },
  panels: { plate: { image: 'plate', inset: cut(34, 30, 34, 30), scale: 1 / 3 }, talk: { image: 'talk', inset: cut(40, 40, 40, 40), scale: 1 / 3 } },
  dialog: { title: { color: INK }, text: { color: INK } },
  controls: {
    buttons: { jump: touch('do-jump'), light: touch('do-light'), dodge: touch('do-dodge'), heavy: touch('do-heavy'), horn: touch('do-horn') },
    stick: { base: { color: '#1a203644', color2: '#1a203644', border: { color: '#fff6e088', width: 4 }, gloss: 0 }, knob: { color: '#4f86c6', color2: '#2f5e9c', border: { color: '#fff6e0', width: 3 }, gloss: 0.3 } },
    alpha: 0.84,
  },
};
