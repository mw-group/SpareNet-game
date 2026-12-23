// What everything looks like: pictures, the three places, plates and buttons like the painted boards of a beach hut.

import type { SkinStyle } from '../../../engine/api/skin';
import type { Mood } from '../../../engine/api/stage3d';
import { BUTTONS, type PLACES } from './words';

export const COLORS = { ink: '#1d2b4f', cream: '#fff3dc', coral: '#f2553a', blue: '#2b4fc7', gold: '#ffc53d', pale: '#5f6d8c', plum: '#8b1f6b' };
/** The colour of each team, on rings, scores and names. */
export const TEAM = ['#ff5a3c', '#2f63e6'];

/** Pictures painted for the game (art-tool/manifests/ebb-court.json). */
const PAINTED: string[] = ['panel', 'btn', 'btn_main', 'emblem', 'post_bank', 'post_wreck', 'post_lamps', 'sand', 'cloud1', 'cloud2', 'cup'];
export const IMAGES: Record<string, string> = Object.fromEntries([...PAINTED, 'soft'].map((n) => [n, `${n}.png`]));
export const has = (name: string): boolean => name in IMAGES;

export type PlaceId = keyof typeof PLACES;
export const ORDER: PlaceId[] = ['bank', 'wreck', 'lamps'];
/** A thing of the scenery: model, x, z, turn, size, height. */
type Row = [name: string, x: number, z: number, ry?: number, size?: number, y?: number];
export interface Place { mood: Mood; light: [number, number]; sand: string; wet: string; edge: string; sea: string; foam: string; lines: string; dust: string; shade: string; music: string; /** Colour of the clouds. */ cloud?: string; /** Lamps that lay light on the sand. */ glow?: string; set: Row[] }
export const PLACE: Record<PlaceId, Place> = {
  bank: {
    mood: { sky: { top: '#2f9be0', horizon: '#d8f3f4', bottom: '#8fdcdc' }, fog: { color: '#d8f3f4', near: 58, far: 150 } }, light: [0.34, 0.78], sand: '#f4d79b', wet: '#d6b57c', edge: '#a9e6de', sea: '#2cb5bf', foam: '#ffffffb0', lines: '#1f7f97', dust: '#f6e6c2', shade: '#3a2a4a', music: 'day', cloud: '#ffffff',
    set: [['hut', 10.5, 11, 200, 1.1], ['palm', -12.5, 9, 0, 1], ['palm2', -9.6, 11, 90, 1], ['palm2', 15.4, 9.5, 200, 1.1], ['canoe', -6.2, 9.4, 14, 1.05], ['canoe2', -3.0, 10.6, -8, 1], ['parasol', 4.6, 8.3, 10, 1], ['parasol2', 1.2, 9.3, -14, 1], ['bench', -10.2, 6.7, 24, 1], ['rock', -16, 6.5, 40, 1.1], ['rock', 14.6, 6.2, 190, 0.8], ['isle', -34, 74, 0, 1.6, -1], ['isle', 26, 92, 90, 2, -1], ['star', -8.8, -4.6, 20, 1.2], ['star', 9.4, 5.2, 70, 1]],
  },
  wreck: {
    mood: { sky: { top: '#5a5fb4', horizon: '#ffc58f', bottom: '#f39a78' }, fog: { color: '#ffc794', near: 58, far: 150 }, tint: '#ffe9d4' }, light: [0.4, 0.7], sand: '#f0c08e', wet: '#c98f6a', edge: '#ffd6b0', sea: '#d0707a', foam: '#ffe9d0a0', lines: '#7a2c58', dust: '#f4c79a', shade: '#4a2140', music: 'dusk', cloud: '#ffdcc4',
    set: [['wreck', -3.5, 13, 9, 1.05, -0.3], ['rock2', 15.5, 11, 0, 1.25, -0.5], ['rock2', -17.5, 12, 120, 1.1, -0.5], ['rock', 9.4, 7.8, 60, 0.9], ['rock', -14, 6.4, 200, 0.8], ['bench', 6.6, 8.4, -14, 1], ['arch', 26, 58, -14, 1.5, -1], ['isle2', -38, 84, 30, 1.6, -1], ['canoe2', -11.6, 8.2, 24, 1], ['star', 8.9, -4.7, 10, 1.1]],
  },
  lamps: {
    mood: { sky: { top: '#141c46', horizon: '#5a6fae', bottom: '#2c4380' }, fog: { color: '#4a5f9e', near: 58, far: 150 }, tint: '#c4cbee' }, light: [0.26, 0.76], sand: '#a9acc8', wet: '#7d84ad', edge: '#7fc9dc', sea: '#2a4f8e', foam: '#bfe8ff70', lines: '#ffe9a8', dust: '#c9cce6', shade: '#10142e', music: 'night', glow: '#ffc06a',
    set: [['pier', -3, 12.5, 0, 1.1], ['pier', 19, 12.5, 0, 1.1], ['hut', -14, 14.8, 160, 1.05, 0.3], ['post', -8.6, 5.6, 0, 1], ['post', 8.6, 5.6, 180, 1], ['post', -2.6, 10.4, 0, 0.95], ['post', 3.6, 10.4, 180, 0.95], ['post', 13.4, 8.8, 180, 1], ['canoe', 7.4, 9.2, 10, 1.05], ['rock3', -13.5, 7.5, 30, 1], ['rock3', 15.6, 6.6, 200, 0.8], ['isle3', -30, 80, 0, 1.7, -1], ['isle3', 34, 96, 80, 2, -1], ['bench', 0.6, 8.0, 0, 1]],
  },
};

/** A painted plate, stretched between its corners. Files are three times the size on the screen. */
const board = (image: string, inset: [number, number, number, number]) => (has(image) ? { image, scale: 1 / 3, inset: inset.map((v) => v * 3) as [number, number, number, number], edge: 0, gloss: 0 } : {});
const own = { image: undefined, edge: 0, gloss: 0, shadow: undefined };
const word = (size: number, color: string, outline: string, width = 3) => ({ size, color, outline: { color: outline, width } });

export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: '#2f86b4', color2: '#1f5f8c', edge: 5, edgeColor: '#143a5e', radius: 14, gloss: 0.15, border: { color: '#fff3dc', width: 3 }, shadow: { color: '#14204466', dy: 4, blur: 6 }, ...board('btn', [26, 18, 26, 22]), text: word(24, '#fff3dc', '#143a5e'), sound: 'tap' },
  buttons: {
    primary: { color: '#ff7a52', color2: '#e8482c', edgeColor: '#8c2a24', ...board('btn_main', [26, 18, 26, 22]), text: word(28, '#fffaf0', '#8c2a24', 4) },
    small: { edge: 4, radius: 12, text: word(19, '#fff3dc', '#143a5e') },
    dot: { image: undefined, edge: 4, radius: 12, text: word(21, '#fff3dc', '#143a5e') },
    pick: { image: undefined, color: '#fffaf0', color2: '#f0e4c8', edge: 3, edgeColor: '#b8a582', gloss: 0, radius: 9, border: { color: '#8393b3', width: 2 }, shadow: undefined, text: { size: 19, color: COLORS.ink, outline: undefined } },
    picked: { image: undefined, color: '#ffd152', color2: '#f5b52c', edge: 3, edgeColor: '#a06a12', gloss: 0.12, radius: 9, border: { color: '#1d2b4f', width: 3 }, shadow: undefined, text: { size: 19, color: '#3a2208', outline: undefined } },
    pickNum: { image: undefined, color: '#fffaf0', color2: '#f0e4c8', edge: 3, edgeColor: '#b8a582', gloss: 0, radius: 9, border: { color: '#8393b3', width: 2 }, shadow: undefined, text: { size: 23, font: 'num', color: COLORS.ink, outline: undefined } },
    pickedNum: { image: undefined, color: '#ffd152', color2: '#f5b52c', edge: 3, edgeColor: '#a06a12', gloss: 0.12, radius: 9, border: { color: '#1d2b4f', width: 3 }, shadow: undefined, text: { size: 23, font: 'num', color: '#3a2208', outline: undefined } },
    card: { image: undefined, color: '#fff3dc', color2: '#fff3dc', edge: 0, gloss: 0, highlight: 0, radius: 10, border: { color: '#1d2b4f', width: 2 }, shadow: { color: '#14204455', dy: 4, blur: 6 }, press: 'shrink' },
    cardOn: { image: undefined, color: '#ffc53d', color2: '#ffc53d', edge: 0, gloss: 0, highlight: 0, radius: 10, border: { color: '#fffaf0', width: 4 }, shadow: { color: '#14204466', dy: 4, blur: 6 }, press: 'shrink' },
  },
  panel: { color: '#fff3dc', color2: '#f3e2be', radius: 14, border: { color: '#1f5f8c', width: 6 }, shadow: { color: '#14204466', dy: 6, blur: 10 }, ...board('panel', [30, 30, 30, 30]) },
  panels: {
    glass: { ...own, color: '#14244ac4', color2: '#14244ac4', radius: 12, border: { color: '#fff3dc66', width: 2 } },
    coral: { ...own, color: '#ff6a48', color2: '#e8482c', radius: 10, border: { color: '#fff3dc', width: 3 } }, blue: { ...own, color: '#3f74f0', color2: '#2449b8', radius: 10, border: { color: '#fff3dc', width: 3 } },
    row: { ...own, color: '#fffaf0', color2: '#fffaf0', radius: 8 }, rowMe: { ...own, color: '#ffdf8c', color2: '#ffdf8c', radius: 8 },
  },
  dialog: { title: { size: 32, color: COLORS.ink }, text: { size: 20, color: COLORS.pale } },
  controls: {
    button: { image: undefined, color: '#2f86b4', color2: '#1f5f8c', border: { color: '#fff3dc', width: 3 }, text: word(23, '#fff3dc', '#143a5e', 4) },
    buttons: { hitA: { label: { ...BUTTONS.hit }, color: '#ff7a52', color2: '#e8482c' }, softA: { label: { ...BUTTONS.soft } } },
    stick: { base: { color: '#14244a66', color2: '#14244a66', border: { color: '#fff3dc99', width: 3 } }, knob: { color: '#ff7a52', color2: '#e8482c', border: { color: '#fff3dc', width: 3 } } },
    alpha: 0.8,
  },
};
