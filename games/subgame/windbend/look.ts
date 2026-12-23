// What everything looks like: pictures, the light over each track, painted metal plates and buttons.

import type { SkinStyle } from '../../../engine/api/skin';
import type { Mood } from '../../../engine/api/stage3d';
import type { TrackId } from './tracks';
import { BUTTONS } from './words';

export const COLORS = { ink: '#12333c', cream: '#fff3dc', orange: '#ee6c35', petrol: '#1d5563', gold: '#f7b733', pale: '#557078' };

/** Pictures painted for the game (art-tool/manifests/windbend.json), and maps drawn by make-maps.py. */
const PAINTED: string[] = ['panel', 'btn', 'btn_main', 'cup', 'emblem', 'dust', 'spray', 'post_cape', 'post_cedar', 'post_mesa', 'post_harbour', 'post_pass', 'post_terraces'];
const MADE = ['waves', 'soft', 'map-cape', 'map-cedar', 'map-mesa', 'map-harbour', 'map-pass', 'map-terraces'];
export const IMAGES: Record<string, string> = Object.fromEntries([...PAINTED, ...MADE].map((n) => [n, `${n}.png`]));
export const has = (name: string): boolean => name in IMAGES;

export interface Air {
  mood: Mood;
  /** Falling water or snow around the viewer, 0 to 1. */
  rain?: number; snow?: number;
  /** Height and colour of the water around the land. */
  sea?: { y: number; color: string; waves: string };
  /** Colours of what the wheels throw up beside the road. */
  soil: string;
  /** Colour of the clouds; none in fog. */
  clouds?: string;
  /** Lamps burn: they lay pools of light on the road. */
  lamps?: string;
  music: 'sun' | 'mist' | 'night';
}
export const AIR: Record<TrackId, Air> = {
  cape: { mood: { sky: { top: '#2f8fd6', horizon: '#d3eef3', bottom: '#8fd0d8' }, fog: { color: '#d3eef3', near: 90, far: 440 } }, sea: { y: 0, color: '#1f93ad', waves: '#5cc4cf90' }, soil: '#cdbf8e', clouds: '#ffffff', music: 'sun' },
  cedar: { mood: { sky: { top: '#9fc3b4', horizon: '#d7e6d6', bottom: '#c4d8c6' }, fog: { color: '#d3e3d3', near: 12, far: 190 }, tint: '#eef6ea' }, soil: '#8d8462', music: 'mist' },
  mesa: { mood: { sky: { top: '#6d6fb8', horizon: '#ffc387', bottom: '#f0a36c' }, fog: { color: '#fbbd86', near: 90, far: 440 }, tint: '#ffe4cb' }, soil: '#dc9a66', clouds: '#ffd9b8', music: 'sun' },
  harbour: { mood: { sky: { top: '#0e1b38', horizon: '#33507a', bottom: '#22385c' }, fog: { color: '#2f4a72', near: 30, far: 300 }, tint: '#a4b3dc' }, sea: { y: 1, color: '#1c3558', waves: '#3d618f80' }, soil: '#7d8aa0', rain: 1, lamps: '#ffb45c', music: 'night' },
  pass: { mood: { sky: { top: '#7fb2d8', horizon: '#eaf3f8', bottom: '#dbe9f1' }, fog: { color: '#e6f0f6', near: 40, far: 330 } }, soil: '#ffffff', snow: 1, music: 'mist' },
  terraces: { mood: { sky: { top: '#5fa3cc', horizon: '#ffe6ae', bottom: '#f3d79a' }, fog: { color: '#fbe3b0', near: 90, far: 440 }, tint: '#fff3da' }, soil: '#b99e6a', clouds: '#fff4d8', music: 'sun' },
};

/** A painted plate, stretched between its corners. Files are three times the size on the screen. */
const board = (image: string, inset: [number, number, number, number]) => (has(image) ? { image, scale: 1 / 3, inset: inset.map((v) => v * 3) as [number, number, number, number], edge: 0, gloss: 0 } : {});
const own = { image: undefined, edge: 0, gloss: 0, shadow: undefined };
const word = (size: number, color: string, outline: string, width = 3) => ({ size, color, outline: { color: outline, width } });

export const METAL: SkinStyle = {
  font: 'sign',
  button: { color: '#28697a', color2: '#1a4b58', edge: 5, edgeColor: '#0e2d36', radius: 22, gloss: 0.2, border: { color: '#fff3dc', width: 2 }, shadow: { color: '#0a1d2466', dy: 4, blur: 6 }, ...board('btn', [24, 18, 24, 22]), text: word(23, '#fff3dc', '#0e2d36'), sound: 'tap' },
  buttons: {
    primary: { color: '#f5854a', color2: '#e0572a', edgeColor: '#8b2f14', ...board('btn_main', [24, 18, 24, 22]), text: word(27, '#fffaf0', '#8b2f14', 4) },
    small: { edge: 4, radius: 16, text: word(18, '#fff3dc', '#0e2d36') },
    dot: { image: undefined, edge: 4, radius: 14, text: word(19, '#fff3dc', '#0e2d36') },
    pick: { image: undefined, color: '#fffaf0', color2: '#ece1c8', edge: 3, edgeColor: '#b4a688', gloss: 0, radius: 10, border: { color: '#7d9298', width: 2 }, shadow: undefined, text: { size: 17, color: COLORS.ink, outline: undefined } },
    picked: { image: undefined, color: '#f9c251', color2: '#eca02f', edge: 3, edgeColor: '#9a5f14', gloss: 0.15, radius: 10, border: { color: '#fffaf0', width: 2 }, shadow: undefined, text: { size: 17, color: '#3a2208', outline: undefined } },
    card: { image: undefined, color: '#fff3dc', color2: '#fff3dc', edge: 0, gloss: 0, highlight: 0, radius: 10, border: { color: '#12333c', width: 2 }, shadow: { color: '#0a1d2455', dy: 4, blur: 6 }, press: 'shrink' },
    cardOn: { image: undefined, color: '#f7b733', color2: '#f7b733', edge: 0, gloss: 0, highlight: 0, radius: 10, border: { color: '#fffaf0', width: 3 }, shadow: { color: '#0a1d2455', dy: 4, blur: 6 }, press: 'shrink' },
  },
  panel: { color: '#fff3dc', color2: '#f1e0bd', radius: 18, border: { color: '#1d5563', width: 5 }, shadow: { color: '#0a1d2466', dy: 6, blur: 10 }, ...board('panel', [28, 28, 28, 28]) },
  panels: {
    glass: { ...own, color: '#0f2a33b8', color2: '#0f2a33b8', radius: 12, border: { color: '#fff3dc55', width: 2 } },
    row: { ...own, color: '#fffaf0', color2: '#fffaf0', radius: 8 }, rowMe: { ...own, color: '#fbd27c', color2: '#fbd27c', radius: 8 },
  },
  dialog: { title: { size: 32, color: COLORS.ink }, text: { size: 20, color: COLORS.pale } },
  controls: {
    button: { image: undefined, color: '#28697a', color2: '#1a4b58', border: { color: '#fff3dc', width: 3 }, text: word(22, '#fff3dc', '#0e2d36', 4) },
    buttons: { slideA: { label: { ...BUTTONS.slide }, color: '#f5854a', color2: '#e0572a' }, brakeA: { label: { ...BUTTONS.brake } } },
    stick: { base: { color: '#0f2a3366', color2: '#0f2a3366', border: { color: '#fff3dc99', width: 3 } }, knob: { color: '#f5854a', color2: '#d9531f', border: { color: '#fff3dc', width: 3 } } },
    alpha: 0.8,
  },
};
