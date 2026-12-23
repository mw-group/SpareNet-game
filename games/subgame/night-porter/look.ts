// Seven Keys Till Dawn, the look: every picture with its size on the flat screen, colours, the style of buttons and
// panels. How each picture was asked for: art/list.py.

import type { SkinStyle } from '../../../engine/api/skin';

export const W = 1280;
export const H = 720;

export const INK = '#33291f';
export const CREAM = '#f6ead0';
export const GOLD = '#e8c274';
export const ROSE = '#d98f8a';
export const PALE = '#b9c2b0';
const EDGE = '#141a14';

/** Pictures of the flat screen: width and height. */
export const SIZES: Record<string, [width: number, height: number]> = {
  'bg-title': [1280, 720], 'end-out': [1280, 720], 'end-stay': [1280, 720], 'end-eight': [1280, 720], 'end-down': [1280, 720], 'btn-menu': [76, 76], 'btn-book': [76, 76], vignette: [1280, 720], glow: [128, 128],
  'i-glasses': [84, 84], 'i-glove': [84, 84], 'i-photo': [84, 84], 'i-train': [84, 84], 'i-watch': [84, 84], 'i-score': [84, 84], 'i-ticket': [84, 84], 'i-key': [84, 84],
};
/** Pictures that are cut in nine parts, and those of the house itself. */
const NINE = ['panel', 'paper', 'btn-green', 'btn-rose', 'btn-cream'];
export const HOUSE = ['w-lobby', 'w-hall1', 'w-hall2', 'w-dining', 'w-room', 'w-panel', 't-parquet', 't-carpet', 't-red', 't-tile', 't-boards', 't-ceiling', 'art0', 'art1', 'art2', 'art3', 'art4', 'art5', 'art6', 'art7', 'art9', 'view', 'flame', 'embers', 'n1', 'n2', 'n3', 'n4', 'n5', 'n6', 'n7'];
export const IMAGES: Record<string, string> = {};
for (const name of [...Object.keys(SIZES), ...NINE, ...HOUSE]) IMAGES[name] = name + '.png';
export const ENDS = ['end-out', 'end-stay', 'end-eight', 'end-down'];

/** The files hold three pixels for every pixel on screen. */
const cut = (l: number, t: number, r: number, b: number): [number, number, number, number] => [l * 3, t * 3, r * 3, b * 3];
const button = (image: string, color: string) => ({ image: image, inset: cut(46, 42, 46, 44), scale: 1 / 3, press: 'shrink' as const, sound: 'tap', text: { size: 30, color: color, ...(color === INK ? {} : { outline: { color: EDGE, width: 3 } }) } });

export const STYLE: SkinStyle = {
  font: 'sign',
  button: button('btn-green', CREAM),
  buttons: { rose: button('btn-rose', CREAM), cream: button('btn-cream', INK) },
  panel: { image: 'panel', inset: cut(52, 52, 52, 52), scale: 1 / 3 },
  panels: { paper: { image: 'paper', inset: cut(46, 46, 46, 46), scale: 1 / 3 } },
  dialog: { title: { color: GOLD, outline: { color: EDGE, width: 3 } }, text: { color: CREAM } },
  controls: {
    alpha: 0.6,
    button: { image: undefined, color: '#2f4230', color2: '#1c2a1f', border: { color: '#a98a52', width: 3 }, edge: 5, edgeColor: '#0f1610', gloss: 0.18, text: { size: 24, color: CREAM, outline: { color: EDGE, width: 2 } } },
    buttons: { use: { color: '#7c4742', color2: '#512c2b', label: { en: 'Use', ja: '調べる', zh: '动手' } }, run: { label: { en: 'Hurry', ja: '急ぐ', zh: '快走' } } },
    stick: { base: { color: '#17201788', border: { color: '#a98a5299', width: 3 } }, knob: { color: '#4a604b', color2: '#2c3d2e', border: { color: '#a98a52', width: 3 } } },
  },
};
export const EDGE_COLOR = EDGE;

/** Headings on paper. */
export const BROWN = '#7a4a3c';
