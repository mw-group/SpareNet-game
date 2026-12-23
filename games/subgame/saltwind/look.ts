// What everything looks like: pictures, colours of the hours, enamel plates and buttons.

import type { SkinStyle } from '../../../engine/api/skin';
import type { Mood } from '../../../engine/api/stage3d';
import type { Sky } from './missions';
import { BUTTONS } from './words';

/** Pictures painted for the game. One that is missing is drawn from plain shapes. */
const PAINTED: string[] = ['panel', 'btn', 'btn_main', 'dash', 'badge', 'star', 'paper', 'cloud1', 'cloud2', 'cloud3', 'fire1', 'fire2', 'smoke1', 'smoke2'];
/** Pictures drawn by make-pictures.py. */
const EXACT = ['dial_speed', 'dial_height', 'dial_climb', 'dial_back', 'dial_card', 'dial_plane', 'dial_horizon', 'needle', 'chart', 'waves', 'shine'];
export const IMAGES: Record<string, string> = Object.fromEntries([...PAINTED, ...EXACT].map((n) => [n, `${n}.png`]));
export const has = (name: string): boolean => name in IMAGES;

export const CLOUDS = ['cloud1', 'cloud2', 'cloud3'];

export const COLORS = { ink: '#1d3348', cream: '#fff6e0', red: '#d8492f', blue: '#24506e', gold: '#f0b13c', pale: '#4c6579' };

/** Colours of the sky at each hour; `lamps` says whether lamps burn, `rain` how hard it rains. */
export const HOURS: Record<Sky, { mood: Mood; lamps: boolean; rain: number }> = {
  noon: { mood: { sky: { top: '#2f86cc', horizon: '#cfe9f1', bottom: '#c4e2ea' }, fog: { color: '#cfe9f1', near: 110, far: 900 } }, lamps: false, rain: 0 },
  morning: { mood: { sky: { top: '#5aa2d8', horizon: '#ffeccb', bottom: '#f7e3c6' }, fog: { color: '#ffeccb', near: 90, far: 860 }, tint: '#fff3e2' }, lamps: false, rain: 0 },
  evening: { mood: { sky: { top: '#5d7fbd', horizon: '#ffc78e', bottom: '#f3b887' }, fog: { color: '#ffc78e', near: 90, far: 860 }, tint: '#ffdcb8' }, lamps: false, rain: 0 },
  dusk: { mood: { sky: { top: '#2f3f7a', horizon: '#e79a83', bottom: '#cf8a80' }, fog: { color: '#e79a83', near: 80, far: 820 }, tint: '#c0a6bb' }, lamps: true, rain: 0 },
  night: { mood: { sky: { top: '#101c40', horizon: '#3a4d80', bottom: '#31436f' }, fog: { color: '#3a4d80', near: 80, far: 900 }, tint: '#8a95bd' }, lamps: true, rain: 0 },
  rain: { mood: { sky: { top: '#7f929f', horizon: '#b7c5ca', bottom: '#aebcc2' }, fog: { color: '#b7c5ca', near: 30, far: 430 }, tint: '#c8d2d6' }, lamps: true, rain: 0.7 },
  storm: { mood: { sky: { top: '#414d62', horizon: '#76848f', bottom: '#6d7a86' }, fog: { color: '#76848f', near: 25, far: 380 }, tint: '#98a4b2' }, lamps: true, rain: 1 },
};

/** A painted plate, stretched between its corners. Files are three times the size on the screen. */
const board = (image: string, inset: [number, number, number, number]) => (has(image) ? { image, scale: 1 / 3, inset: inset.map((v) => v * 3) as [number, number, number, number], edge: 0, gloss: 0 } : {});
const own = { image: undefined, edge: 0, gloss: 0, shadow: undefined };
const word = (size: number, color: string, outline: string, width = 3) => ({ size, color, outline: { color: outline, width } });

export const ENAMEL: SkinStyle = {
  font: 'sign',
  button: { color: '#2f6688', color2: '#1f4763', edge: 5, edgeColor: '#122c40', radius: 14, gloss: 0.25, border: { color: '#fff1d0', width: 2 }, shadow: { color: '#0a1a2866', dy: 4, blur: 6 }, ...board('btn', [22, 18, 22, 22]), text: word(24, '#fff6e0', '#122c40'), sound: 'tap' },
  buttons: {
    primary: { color: '#ea6242', color2: '#c53a26', edgeColor: '#7c1f16', ...board('btn_main', [22, 18, 22, 22]), text: word(28, '#fffaf0', '#7c1f16', 4) },
    small: { edge: 4, radius: 11, text: word(19, '#fff6e0', '#122c40') },
    dot: { image: undefined, edge: 4, radius: 11, text: word(19, '#fff6e0', '#122c40') },
    pick: { image: undefined, color: '#fffaf0', color2: '#eadfc4', edge: 3, edgeColor: '#b7a67e', gloss: 0, radius: 9, border: { color: '#7d8b8f', width: 2 }, shadow: undefined, text: { size: 17, color: '#1d3348', outline: undefined } },
    picked: { image: undefined, color: '#f7bd4e', color2: '#e69a2c', edge: 3, edgeColor: '#9a5f14', gloss: 0.2, radius: 9, border: { color: '#fff6e0', width: 2 }, shadow: undefined, text: { size: 17, color: '#3a2208', outline: undefined } },
  },
  panel: { color: '#fdf3da', color2: '#efe0bd', radius: 16, border: { color: '#24506e', width: 3 }, shadow: { color: '#0a1a2866', dy: 6, blur: 10 }, ...board('panel', [28, 28, 28, 28]) },
  panels: {
    plate: { ...own, color: '#1f4763', color2: '#173850', radius: 10, border: { color: '#fff1d0', width: 2 } },
    glass: { ...own, color: '#12283acc', color2: '#12283acc', radius: 12, border: { color: '#fff1d088', width: 2 } },
    card: { ...own, color: '#fffaf0', color2: '#f1e6cb', radius: 10, border: { color: '#9fb0b6', width: 2 } },
    dash: { color: '#5a3b28', color2: '#3b2519', radius: 16, border: { color: '#b98f45', width: 2 }, ...board('dash', [30, 24, 30, 20]) },
  },
  dialog: { title: { size: 32, color: '#1d3348' }, text: { size: 21, color: '#3f566a' } },
  controls: {
    button: { image: undefined, color: '#2f6688', color2: '#1f4763', border: { color: '#fff1d0', width: 3 }, text: word(26, '#fff6e0', '#122c40', 4) },
    buttons: {
      gasUp: { label: { ...BUTTONS.gasUp }, color: '#ea6242', color2: '#c53a26', text: { size: 40, color: '#fffaf0' } }, gasDown: { label: { ...BUTTONS.gasDown }, text: { size: 40, color: '#fffaf0' } },
      flaps: { label: { ...BUTTONS.flaps } }, view: { label: { ...BUTTONS.view } }, drop: { label: { ...BUTTONS.drop }, color: '#f0b13c', color2: '#cf8420' },
    },
    stick: { base: { color: '#12283a66', color2: '#12283a66', border: { color: '#fff1d099', width: 3 } }, knob: { color: '#ea6242', color2: '#b93422', border: { color: '#fff1d0', width: 3 } } },
    alpha: 0.8,
  },
};
