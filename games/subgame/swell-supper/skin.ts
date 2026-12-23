// How everything flat looks: enamel plates and brass of an old ferry, navy canvas, paper slips.
// The pictures come from ../art-tool/manifests/swell-supper.json, see art.md.
import type { TextDef } from '../../../engine/api/core';
import type { Face, SkinStyle } from '../../../engine/api/skin';

export const W = 960, H = 540;
export const PAL = { ink: '#17324a', paper: '#fff8e8', gold: '#ffcf5c', dim: '#c9d6da', main: '#dd5330', side: '#1d6680', print: '#2b4456', red: '#d0432a', faint: '#8da0a8', good: '#58b368' };
/** The colour of each cook: ring on the floor, frame of what is in front, name. */
export const CREW = ['#f0a63a', '#4fc3d9', '#ef7f8f', '#8fce6a'];
const FOODS = ['fish', 'tomato', 'potato', 'leek', 'rice', 'egg', 'prawn', 'noodle'];
export const IMAGES: Record<string, string> = Object.fromEntries(
  ['btn-main', 'btn-side', 'panel', 'plaque', 'ticket', 'tile', ...FOODS.map((f) => 'f-' + f), ...Array.from({ length: 10 }, (_, i) => 'dish' + i), 'b-cut', 'b-pot', 'b-pan', 'ic-solo', 'ic-group', 'ic-net', 'ic-star', 'ic-star0', 'ic-cup', 'harbour', 'face0', 'face1', 'face2', 'face3'].map((n) => [n, `img/${n}.png`]),
);
export const FONTS: Record<string, string | Record<string, string>> = {
  title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' },
  text: 'fonts/text.ttf',
  number: 'fonts/title.ttf',
};
export type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
export const SHADE = { color: '#0c1c2ab0', dy: -2, blur: 3 };
export const GILT: Letters = { gradient: ['#fffdf2', '#ffdf9a'], outline: { color: '#17324a', width: 6 } };
export const LABEL: Letters = { gradient: ['#ffffff', '#ffeec9'], spacing: 1 };
export const PRINT: Letters = { shadow: { color: '#00000000', dy: 0, blur: 0 } };

const cut = (image: string, edges: [number, number, number, number], file = 3): Face => ({ image, inset: edges.map((n) => n * file) as [number, number, number, number], scale: 1 / file });
export const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    main: cut('btn-main', [36, 28, 36, 28]), side: cut('btn-side', [36, 28, 36, 28]), tile: cut('tile', [30, 30, 30, 30], 2), panel: cut('panel', [54, 54, 54, 54], 2),
    plaque: cut('plaque', [26, 22, 26, 22]), ticket: cut('ticket', [18, 24, 18, 24], 2), strip: { color: '#17324aee', color2: '#122a40ee', radius: 14, border: { color: '#f7efdc', width: 2 } }, mark: { color: '#fff3c4', color2: '#ffc45e', radius: 24 },
  },
  bar: { back: { color: '#17324a', radius: 4 }, fill: { radius: 4, gloss: 0.45 }, padding: 1 },
};
