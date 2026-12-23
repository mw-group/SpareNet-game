// How everything flat looks: buttons of polished ball resin with brass rims, enamel signs, paper score cards.
// The pictures come from ../art-tool/manifests/rumble-alley.json, see art.md.
import type { TextDef } from '../../../engine/api/core';
import type { Face, SkinStyle } from '../../../engine/api/skin';

export const W = 540, H = 960;
export const PAL = { ink: '#2a1a16', paper: '#fff8ea', gold: '#ffd257', dim: '#d8c6ad', main: '#c8322f', mainInk: '#5d1210', side: '#0d3b48', print: '#4a3026', red: '#c8322f', faint: '#a98f74' };
export const IMAGES: Record<string, string> = Object.fromEntries(
  ['btn-main', 'btn-side', 'tile', 'panel', 'plaque', 'sheet', 'ic-solo', 'ic-group', 'ic-net', 'ic-ball', 'ic-cup', 'face0', 'face1', 'face2', 'face3', 'alley0', 'alley1', 'alley2', 'alley3', 'sign'].map((n) => [n, `img/${n}.png`]),
);
export const FONTS: Record<string, string | Record<string, string>> = {
  title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' },
  text: 'fonts/text.ttf',
  number: 'fonts/title.ttf',
};

export type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
export const SHADE = { color: '#1d0f0ab0', dy: -2, blur: 3 };
/** Big letters: warm cream with a dark cherry edge. */
export const GILT: Letters = { gradient: ['#fffdf2', '#ffd98a'], outline: { color: '#5d1210', width: 6 } };
/** The words on buttons. */
export const LABEL: Letters = { gradient: ['#ffffff', '#ffeec9'], spacing: 1 };
/** Dark print on paper, without any shadow. */
export const PRINT: Letters = { shadow: { color: '#00000000', dy: 0, blur: 0 } };

/** A picture cut in nine: `edges` are the shown widths of its corners, `file` how much larger the file is. */
const cut = (image: string, edges: [number, number, number, number], file = 3): Face => ({ image, inset: edges.map((n) => n * file) as [number, number, number, number], scale: 1 / file });
export const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    main: cut('btn-main', [36, 28, 36, 28]), side: cut('btn-side', [36, 28, 36, 28]), tile: cut('tile', [30, 30, 30, 30], 2), panel: cut('panel', [54, 54, 54, 54], 2),
    plaque: cut('plaque', [26, 22, 26, 22]), sheet: cut('sheet', [16, 16, 16, 16]), mark: { color: '#fff3c4', color2: '#ffc45e', radius: 24 },
  },
  bar: { back: { color: '#1d0f0a', radius: 4 }, fill: { radius: 4, gloss: 0.45 }, padding: 1 },
};
