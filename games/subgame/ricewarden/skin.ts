// How everything flat looks: sluice boards tied with straw rope, stained cedar and straw paper. The pictures come from
// ../art-tool/manifests/ricewarden.json, see art.md.
import type { TextDef } from '../../../engine/api/core';
import type { Face, SkinStyle } from '../../../engine/api/skin';

export const PAL = { paper: '#fff8e6', ink: '#23323c', dim: '#cfdde0', gold: '#ffe08a', main: '#d9583c', mainInk: '#7a2415', bar: '#8fcf5a', water: '#4fb8e0', bad: '#ffb08a' };
export type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
export const FONTS: Record<string, string | Record<string, string>> = {
  title: { ja: 'fonts/title.ttf', en: 'fonts/number.ttf', zh: 'fonts/title-zh.ttf' },
  text: 'fonts/text.ttf',
  number: 'fonts/number.ttf',
};
export const SHADE = { color: '#0a1c24b0', dy: -2, blur: 3 };
export const GILT: Letters = { gradient: ['#ffffff', '#ffe9b8'], outline: { color: '#1f4a5c', width: 5 } };
export const LABEL: Letters = { gradient: ['#ffffff', '#fff0cc'], spacing: 1 };
/** A picture cut in nine: `edges` are the shown widths of its corners, `file` how much larger the file is. */
const cut = (image: string, edges: [number, number, number, number], file = 3): Face => ({ image, inset: edges.map((n) => n * file) as [number, number, number, number], scale: 1 / file });
export const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    main: cut('btn-main', [34, 26, 34, 26]), side: cut('btn-side', [34, 26, 34, 26]), tile: cut('tile', [34, 34, 34, 34], 2), panel: cut('panel', [54, 54, 54, 54], 2),
    plaque: cut('plaque', [22, 20, 22, 20]), frame: cut('bar', [16, 8, 16, 8]),
    // Behind what is chosen, 1 in warm and 2 in cool light; a ring where the hill must be seen through it.
    mark: { color: '#fff3c4', color2: '#ffc45e', radius: 20 }, mark2: { color: '#d9f4ff', color2: '#6cc8f0', radius: 20 },
    ring: cut('ring', [28, 28, 28, 28], 2), ring2: cut('ring2', [28, 28, 28, 28], 2),
  },
  bar: { back: { color: '#14262e', radius: 3 }, fill: { radius: 3, gloss: 0.4 }, padding: 1 },
};
