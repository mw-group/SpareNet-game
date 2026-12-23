// What everything looks like: a mint green fridge door with paper on it, magnets and crayon.

import type { SkinStyle } from '../../../engine/api/skin';
import { CATS } from './cast';

export const COLORS = { ink: '#2f3b46', cream: '#fffaf0', red: '#e5554a', teal: '#2f8f86', gold: '#f3b52f', pale: '#6d7d86', mint: '#b9e0d2', paper: '#fffdf8' };
/** Pictures painted for the game (art-tool/manifests/more-or-less.json). */
const PAINTED: string[] = [...CATS.map((c) => `cat_${c.id}`), 'back', 'panel', 'btn', 'btn_main', 'i_eraser', 'i_undo', 'i_bin', 'i_pen', 'i_heart', 'i_crown', 'i_eye', 'mag_star', 'mag_fish'];
export const IMAGES: Record<string, string> = Object.fromEntries(PAINTED.map((n) => [n, `${n}.png`]));
export const has = (name: string): boolean => name in IMAGES;
export const catPicture = (cat: number): string => `cat_${CATS[cat].id}`;

const board = (image: string, inset: [number, number, number, number]) => (has(image) ? { image, scale: 1 / 3, inset: inset.map((v) => v * 3) as [number, number, number, number], edge: 0, gloss: 0 } : {});
const own = { image: undefined, edge: 0, gloss: 0, highlight: 0 };
const word = (size: number, color: string, outline: string, width = 3) => ({ size, color, outline: { color: outline, width } });
const key = { ...own, edge: 3, radius: 12, shadow: undefined };

export const DOOR: SkinStyle = {
  font: 'sign',
  button: { color: '#35a095', color2: '#2a857c', edge: 5, edgeColor: '#1b5b55', radius: 20, gloss: 0.15, border: { color: '#fffaf0', width: 2 }, shadow: { color: '#1b3a3666', dy: 4, blur: 6 }, ...board('btn', [26, 18, 26, 22]), text: word(23, '#fffaf0', '#1b5b55'), sound: 'tap' },
  buttons: {
    primary: { color: '#ee6457', color2: '#d9483d', edgeColor: '#8f2a24', ...board('btn_main', [26, 18, 26, 22]), text: word(28, '#fffaf0', '#8f2a24', 4) },
    small: { text: word(18, '#fffaf0', '#1b5b55') },
    key: { ...key, color: '#fffaf0', color2: '#eee6d2', edgeColor: '#a9b8ae', border: { color: '#7fa79d', width: 2 }, text: { size: 18, color: COLORS.ink, outline: undefined } },
    keyOn: { ...key, color: '#ffd05c', color2: '#f2b02f', edgeColor: '#a5701a', border: { color: '#fffaf0', width: 2 }, text: { size: 18, color: '#3a2a10', outline: undefined } },
    card: { ...key, color: '#fffdf6', color2: '#fbf3df', edge: 5, edgeColor: '#c3b48e', border: { color: '#e8dcbd', width: 2 }, shadow: { color: '#1b3a3655', dy: 4, blur: 6 }, text: { size: 30, color: COLORS.ink, outline: undefined } },
    bare: { ...own, color: '#fffaf000', color2: '#fffaf000', border: undefined, shadow: undefined, press: 'shrink' },
  },
  panel: { color: '#fffaf0', color2: '#f8efdc', radius: 20, border: { color: '#7fb8ab', width: 5 }, shadow: { color: '#1b3a3666', dy: 6, blur: 10 }, ...board('panel', [56, 46, 56, 46]) },
  panels: {
    paper: { ...own, color: COLORS.paper, color2: COLORS.paper, radius: 5, border: { color: '#dfe6df', width: 2 }, shadow: { color: '#1b3a3670', dy: 5, blur: 9 } },
    glass: { ...own, color: '#22524cc8', color2: '#22524cc8', radius: 14, border: { color: '#ffffff44', width: 2 }, shadow: undefined },
    row: { ...own, color: '#fffaf0d9', color2: '#fffaf0d9', radius: 12, border: undefined, shadow: undefined },
    rowOn: { ...own, color: '#ffd873', color2: '#ffd873', radius: 12, border: undefined, shadow: undefined },
  },
  dialog: { title: { size: 32, color: COLORS.ink }, text: { size: 20, color: COLORS.pale } },
};
