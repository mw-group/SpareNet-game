// Upstairs Billiards, the look: every picture with its size on the flat screen, colours, the style of buttons and
// panels. How each picture was asked for: ../art-tool/manifests/upstairs-billiards.json; the balls: blender/flat.py.

import type { SkinStyle } from '../../../engine/api/skin';

export const W = 1280;
export const H = 720;

export const INK = '#33200f';
export const CREAM = '#fff0d2';
export const GOLD = '#ffcf6e';
export const RED = '#ff8a72';
export const PALE = '#d8c9a8';
const EDGE = '#1d110a';

/** Pictures of the flat screen: width and height. */
export const SIZES: Record<string, [width: number, height: number]> = {
  'bg-title': [1280, 720], 'btn-menu': [64, 64], 'btn-view': [64, 64], 'cue-gauge': [50, 375], trophy: [176, 192], chalk: [60, 60], star: [40, 40], 'star-off': [40, 40], spin: [116, 116],
  'face-mina': [132, 132], 'face-gan': [132, 132], 'face-ryo': [132, 132], 'face-you': [132, 132], 'face-guest': [132, 132],
};
for (let i = 0; i < 16; i++) SIZES['icon-' + i] = [32, 32];
const OTHER = ['panel', 'plate', 'btn-red', 'btn-gold', 'btn-green', 'shade', 'shade-top', 'shadow'];
export const IMAGES: Record<string, string> = {};
for (const name of [...Object.keys(SIZES), ...OTHER]) IMAGES[name] = name + '.png';

/** Everything made in Blender, see blender/. */
export const CLOTHS = ['green', 'blue', 'wine', 'sand'];
export const CUES = ['maple', 'ebony', 'sea', 'plum'];
export const MODELS: Record<string, string> = { table: 'table.glb', lamp: 'lamp.glb', room: 'room.glb' };
for (let i = 0; i < 16; i++) MODELS['ball-' + i] = `ball-${i}.glb`;
for (const c of CLOTHS) MODELS['felt-' + c] = `felt-${c}.glb`;
for (const c of CUES) MODELS['cue-' + c] = `cue-${c}.glb`;

/** The files hold three pixels for every pixel on screen. */
const cut = (l: number, t: number, r: number, b: number): [number, number, number, number] => [l * 3, t * 3, r * 3, b * 3];
const button = (image: string, color: string) => ({ image: image, inset: cut(46, 42, 46, 44), scale: 1 / 3, press: 'shrink' as const, sound: 'tap', text: { size: 30, color: color, ...(color === INK ? {} : { outline: { color: EDGE, width: 3 } }) } });

export const STYLE: SkinStyle = {
  font: 'sign',
  button: button('btn-green', CREAM),
  buttons: { red: button('btn-red', CREAM), gold: button('btn-gold', CREAM) },
  panel: { image: 'panel', inset: cut(52, 52, 52, 52), scale: 1 / 3 },
  panels: { plate: { image: 'plate', inset: cut(34, 30, 34, 30), scale: 1 / 3 } },
  dialog: { title: { color: GOLD, outline: { color: EDGE, width: 3 } }, text: { color: CREAM } },
  bar: { back: { color: '#120a06cc', radius: 9, border: { color: '#b98b45', width: 2 } }, fill: { color: '#ffd069', color2: '#d9822b', radius: 6, gloss: 0.35 }, padding: 3 },
};
export const EDGE_COLOR = EDGE;
