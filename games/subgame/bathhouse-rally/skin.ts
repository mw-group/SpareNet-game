// How everything flat looks: lacquered wood, indigo cloth, smoked cedar signs, thick paper.
// The pictures come from ../art-tool/manifests/bathhouse-rally.json, see art.md.
import type { TextDef } from '../../../engine/api/core';
import type { Face, SkinStyle } from '../../../engine/api/skin';

export const W = 540, H = 960;
export const PAL = { ink: '#16223f', paper: '#fff8ea', gold: '#ffd257', dim: '#c8d2e6', main: '#d8432f', mainInk: '#6b1712', side: '#24407c', print: '#3f2c26', red: '#cc3a2a', faint: '#a58c74', top: '#ffb066', back: '#8fd6ff', good: '#b8f0c8' };
export const IMAGES: Record<string, string> = Object.fromEntries(
  ['btn-main', 'btn-side', 'tile', 'panel', 'plaque', 'sheet', 'tag', 'ic-solo', 'ic-two', 'ic-net', 'ic-cup', 'face0', 'face1', 'face2', 'face3', 'hall0', 'hall1', 'hall2', 'hall3'].map((n) => [n, `img/${n}.png`]),
);
export const FONTS: Record<string, string | Record<string, string>> = {
  title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' },
  text: 'fonts/text.ttf',
  number: 'fonts/title.ttf',
};

export type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
export const SHADE = { color: '#120c18b0', dy: -2, blur: 3 };
/** Big letters: warm cream with a deep red edge. */
export const GILT: Letters = { gradient: ['#fffdf2', '#ffd98a'], outline: { color: '#6b1712', width: 6 } };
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
  bar: { back: { color: '#1b1420', radius: 4 }, fill: { radius: 4, gloss: 0.45 }, padding: 1 },
};
