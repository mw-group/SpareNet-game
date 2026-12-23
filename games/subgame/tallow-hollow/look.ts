// The Last Night of Tallow Hollow, the look: every picture with its size on the flat screen, colours, the style of
// buttons and panels. How each picture was asked for: ../art-tool/manifests/tallow-hollow.json.

import type { SkinStyle } from '../../../engine/api/skin';

export const W = 1280;
export const H = 720;

export const INK = '#2b2030';
export const CREAM = '#fff1d0';
export const GOLD = '#ffc95c';
export const RED = '#e0604c';
export const PALE = '#c3bfd6';
const EDGE = '#1a1220';

/** Pictures of the flat screen: width and height. */
export const SIZES: Record<string, [width: number, height: number]> = {
  'bg-title': [1280, 720], ada: [200, 200], 'icon-heart': [64, 64], 'icon-pistol': [150, 80], 'icon-coach': [190, 70], 'icon-arc': [160, 90], 'icon-key': [60, 60], 'btn-menu': [76, 76], vignette: [1280, 720], glow: [128, 128],
};
/** Pictures that are cut in nine parts, laid over walls or stand in the place itself. */
const OTHER = ['panel', 'paper', 'bar', 'btn-red', 'btn-gold', 'btn-blue', 't-cobble', 't-planks', 't-stone', 't-tile', 't-dirt', 't-iron', 't-concrete', 't-roof', 'w-brick', 'w-plaster', 'w-stone', 'w-metal', 'w-timber', 'window-lit', 'window-dark', 'window-church', 'poster-candle', 'flame'];
export const IMAGES: Record<string, string> = {};
for (const name of [...Object.keys(SIZES), ...OTHER]) IMAGES[name] = name + '.png';
/** Walls, floors and windows of the town: not needed for the title. */
export const WALLS = OTHER.filter((n) => /^(t|w|window|poster)-|^flame$/.test(n));

/** The files hold three pixels for every pixel on screen. */
const cut = (l: number, t: number, r: number, b: number): [number, number, number, number] => [l * 3, t * 3, r * 3, b * 3];
const button = (image: string, color: string) => ({ image: image, inset: cut(46, 42, 46, 44), scale: 1 / 3, press: 'shrink' as const, sound: 'tap', text: { size: 30, color: color, ...(color === INK ? {} : { outline: { color: EDGE, width: 3 } }) } });

export const STYLE: SkinStyle = {
  font: 'sign',
  button: button('btn-blue', CREAM),
  buttons: { red: button('btn-red', CREAM), gold: button('btn-gold', INK) },
  panel: { image: 'panel', inset: cut(52, 52, 52, 52), scale: 1 / 3 },
  panels: { paper: { image: 'paper', inset: cut(46, 46, 46, 46), scale: 1 / 3 }, bar: { image: 'bar', inset: cut(30, 28, 30, 28), scale: 1 / 3 } },
  dialog: { title: { color: GOLD, outline: { color: EDGE, width: 3 } }, text: { color: CREAM } },
  bar: { back: { color: '#120d18cc', radius: 9, border: { color: '#b98b45', width: 2 } }, fill: { color: '#ffd069', color2: '#d9822b', radius: 6, gloss: 0.35 }, padding: 3 },
  controls: {
    alpha: 0.72,
    button: { image: undefined, color: '#3a3150', color2: '#221c33', border: { color: '#c99a4f', width: 3 }, edge: 5, edgeColor: '#120e1c', gloss: 0.18, text: { size: 24, color: CREAM, outline: { color: EDGE, width: 2 } } },
    buttons: {
      fire: { color: '#a63c34', color2: '#6e2226', label: { en: 'Fire', ja: '撃つ', zh: '射击' } }, use: { label: { en: 'Use', ja: '使う', zh: '使用' } },
      reload: { label: { en: 'Load', ja: '装填', zh: '装弹' } }, swap: { label: { en: 'Gun', ja: '持替', zh: '换枪' } },
    },
    stick: { base: { color: '#1d182b88', border: { color: '#c99a4f99', width: 3 } }, knob: { color: '#5b4d78', color2: '#372e4e', border: { color: '#c99a4f', width: 3 } } },
  },
};
export const EDGE_COLOR = EDGE;
