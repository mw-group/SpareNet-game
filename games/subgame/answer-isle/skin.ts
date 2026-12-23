// How everything flat looks: painted boat planks for buttons, sailcloth for the panels. Pictures: ../art-tool/manifests/answer-isle.json.
import type { SheetDef, TextDef } from '../../../engine/api/core';
import type { Face, SkinStyle } from '../../../engine/api/skin';
import { SHEETS } from './look';

export const IMAGES: Record<string, string> = Object.fromEntries(['btn-main', 'btn-side', 'panel', 'plaque'].map((n) => [n, `img/${n}.png`]));
/** Every icon is a still "movement" of its sheet, named after the thing. */
export const ICONS: Record<string, SheetDef> = Object.fromEntries(Object.entries(SHEETS).map(([s, names]) => [s, { file: `img/${s}.png`, frameWidth: 192, frameHeight: 192, anims: Object.fromEntries(names.map((n, i) => [n, { frames: [i], fps: 1, loop: false }])) }]));
export const FONTS: Record<string, string | Record<string, string>> = { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: 'fonts/text.ttf' };

export type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
export const LABEL: Letters = { gradient: ['#ffffff', '#fff1d6'], spacing: 1 };
export const TITLE: Letters = { gradient: ['#ffffff', '#fff0c4'], outline: { color: '#1f5f78', width: 7 }, shadow: { color: '#0d334480', dy: -4, blur: 4 } };

const cut = (image: string, edges: [number, number, number, number], file = 3): Face => ({ image, inset: edges.map((n) => n * file) as [number, number, number, number], scale: 1 / file });
export const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    main: cut('btn-main', [34, 26, 34, 26]), side: cut('btn-side', [34, 26, 34, 26]), panel: cut('panel', [54, 54, 54, 54], 2), plaque: cut('plaque', [22, 20, 22, 20]),
    mark: { color: '#fff3c4', color2: '#ffc45e', radius: 22 }, cell: { color: '#f3e4c2', color2: '#ecd8ae', radius: 14, border: { color: '#d9bd8a', width: 2 } }, bubble: { color: '#ffffff', color2: '#fff6e4', radius: 20, border: { color: '#3b2f3a30', width: 2 }, shadow: { color: '#00000030', dy: 3, blur: 4 } },
  },
  bar: { back: { color: '#3b2f3a', radius: 9 }, fill: { radius: 7, gloss: 0.4 }, padding: 3 },
};
