// What everything looks like: pictures, the light over each desk, paper cards and rubber buttons.

import type { SkinStyle } from '../../../engine/api/skin';
import type { Mood } from '../../../engine/api/stage3d';
import type { TrackId } from './tracks';
import { BUTTONS } from './words';

export const COLORS = { ink: '#26304a', cream: '#fffaf0', orange: '#e8574a', petrol: '#3f7fc4', gold: '#ffc43c', pale: '#66718c' };

/** Pictures painted for the game (art-tool/manifests/blotter-rally.json), and maps drawn by make-maps.py. */
const PAINTED: string[] = ['panel', 'btn', 'btn_main', 'cup', 'post_mat', 'post_books', 'post_ink', 'post_paint', 'post_atlas', 'post_lamp'];
const MADE = ['soft', 'dust', 't_eraser', 't_plane', 't_note', 't_ink', 't_band', 't_clip', 't_bubble', 't_key', 'map-mat', 'map-books', 'map-ink', 'map-paint', 'map-atlas', 'map-lamp'];
export const IMAGES: Record<string, string> = Object.fromEntries([...PAINTED, ...MADE].map((n) => [n, `${n}.png`]));
export const has = (name: string): boolean => name in IMAGES;

export interface Air {
  mood: Mood;
  /** What the wheels throw up beside the paper. */
  fluff: string;
  music: 'morning' | 'journey' | 'midnight';
}
export const AIR: Record<TrackId, Air> = {
  mat: { mood: { sky: { top: '#5f9fb8', horizon: '#a9cfcb', bottom: '#8fb9b4' }, fog: { color: '#b9d8d0', near: 110, far: 640 } }, fluff: '#a8dcc0', music: 'morning' },
  books: { mood: { sky: { top: '#8a4636', horizon: '#dc9468', bottom: '#b9714e' }, fog: { color: '#e8a778', near: 110, far: 640 }, tint: '#fff0dc' }, fluff: '#e08a80', music: 'journey' },
  ink: { mood: { sky: { top: '#5d7fae', horizon: '#a9bdd6', bottom: '#8fa5c2' }, fog: { color: '#b9cbe0', near: 110, far: 640 } }, fluff: '#e6eef8', music: 'journey' },
  paint: { mood: { sky: { top: '#4f9c90', horizon: '#a5d0b8', bottom: '#8abba4' }, fog: { color: '#b8dcc6', near: 110, far: 640 } }, fluff: '#c4dde8', music: 'morning' },
  atlas: { mood: { sky: { top: '#48687f', horizon: '#9db4b6', bottom: '#869fa6' }, fog: { color: '#c3c9b4', near: 110, far: 640 }, tint: '#fff2dc' }, fluff: '#f4e8c4', music: 'journey' },
  lamp: { mood: { sky: { top: '#0f1226', horizon: '#39345c', bottom: '#1c1a30' }, fog: { color: '#2c2848', near: 60, far: 460 }, tint: '#c2bce8' }, fluff: '#6d6690', music: 'midnight' },
};

/** A painted plate, stretched between its corners. Files are three times the size on the screen. */
const board = (image: string, inset: [number, number, number, number]) => (has(image) ? { image, scale: 1 / 3, inset: inset.map((v) => v * 3) as [number, number, number, number], edge: 0, gloss: 0 } : {});
const own = { image: undefined, edge: 0, gloss: 0, shadow: undefined };
const word = (size: number, color: string, outline: string, width = 3) => ({ size, color, outline: { color: outline, width } });

/** Paper cards and rubber buttons. */
export const METAL: SkinStyle = {
  font: 'sign',
  button: { color: '#3f7fc4', color2: '#3268a8', edge: 5, edgeColor: '#1f4478', radius: 22, gloss: 0.2, border: { color: '#fffaf0', width: 2 }, shadow: { color: '#20263a66', dy: 4, blur: 6 }, ...board('btn', [24, 18, 24, 22]), text: word(23, '#fffaf0', '#1f4478'), sound: 'tap' },
  buttons: {
    primary: { color: '#ee6a5c', color2: '#dd4a3e', edgeColor: '#8f2a24', ...board('btn_main', [24, 18, 24, 22]), text: word(27, '#fffaf0', '#8f2a24', 4) },
    small: { edge: 4, radius: 16, text: word(18, '#fffaf0', '#1f4478') },
    dot: { image: undefined, edge: 4, radius: 14, text: word(19, '#fffaf0', '#1f4478') },
    pick: { image: undefined, color: '#fffaf0', color2: '#ece1c8', edge: 3, edgeColor: '#b4a688', gloss: 0, radius: 10, border: { color: '#8d98b4', width: 2 }, shadow: undefined, text: { size: 17, color: COLORS.ink, outline: undefined } },
    picked: { image: undefined, color: '#f9c251', color2: '#eca02f', edge: 3, edgeColor: '#9a5f14', gloss: 0.15, radius: 10, border: { color: '#fffaf0', width: 2 }, shadow: undefined, text: { size: 17, color: '#3a2208', outline: undefined } },
    card: { image: undefined, color: '#fffaf0', color2: '#fffaf0', edge: 0, gloss: 0, highlight: 0, radius: 10, border: { color: '#26304a', width: 2 }, shadow: { color: '#20263a55', dy: 4, blur: 6 }, press: 'shrink' },
    cardOn: { image: undefined, color: '#f7b733', color2: '#f7b733', edge: 0, gloss: 0, highlight: 0, radius: 10, border: { color: '#fffaf0', width: 3 }, shadow: { color: '#20263a55', dy: 4, blur: 6 }, press: 'shrink' },
  },
  panel: { color: '#fffaf0', color2: '#f6ecd6', radius: 18, border: { color: '#3f7fc4', width: 5 }, shadow: { color: '#20263a66', dy: 6, blur: 10 }, ...board('panel', [28, 28, 28, 28]) },
  panels: {
    slot: { ...own, color: '#fffaf0e6', color2: '#ffeec4e6', radius: 18, border: { color: '#26304a', width: 3 } },
    glass: { ...own, color: '#26304ab8', color2: '#26304ab8', radius: 12, border: { color: '#fffaf055', width: 2 } },
    row: { ...own, color: '#fffaf0', color2: '#fffaf0', radius: 8, border: { color: '#3f7fc4', width: 2 } }, rowMe: { ...own, color: '#fbd27c', color2: '#fbd27c', radius: 8, border: { color: '#3f7fc4', width: 2 } },
  },
  dialog: { title: { size: 32, color: COLORS.ink }, text: { size: 20, color: COLORS.pale } },
  controls: {
    button: { image: undefined, color: '#3f7fc4', color2: '#3268a8', border: { color: '#fffaf0', width: 3 }, text: word(22, '#fffaf0', '#1f4478', 4) },
    buttons: { slideA: { label: { ...BUTTONS.slide }, color: '#ee6a5c', color2: '#dd4a3e' }, useA: { label: { ...BUTTONS.use }, color: '#f2b33d', color2: '#dd9a24' } },
    stick: { base: { color: '#26304a66', color2: '#26304a66', border: { color: '#fffaf099', width: 3 } }, knob: { color: '#ee6a5c', color2: '#d2453a', border: { color: '#fffaf0', width: 3 } } },
    alpha: 0.8,
  },
};
