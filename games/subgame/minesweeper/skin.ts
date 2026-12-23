// How everything flat looks: dark walnut, ivory stone, glazed bars with a brass rim. The pictures come from
// ../art-tool/manifests/minesweeper.json, the cells of the field from blender/cells.py.
import type { TextDef } from '../../../engine/api/core';
import type { Face, SkinStyle } from '../../../engine/api/skin';

export const PAL = { paper: '#fbf3df', ink: '#33261e', dim: '#7c6a58', haze: '#cdbfa6', gold: '#f0c673', red: '#b83f2a', teal: '#2f6a68', line: '#d8cbaf' };
export type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
export const FONTS: Record<string, string | Record<string, string>> = { title: { ja: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/number.ttf' }, text: 'fonts/text.ttf', number: 'fonts/number.ttf' };
export const SHADE = { color: '#1a0f0ac0', dy: -2, blur: 3 };
/** A picture cut in nine: `edges` are the shown widths of its corners, `file` how much larger the file is. */
const cut = (image: string, edges: [number, number, number, number], file = 3): Face => ({ image, inset: edges.map((n) => n * file) as [number, number, number, number], scale: 1 / file });
export const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    main: cut('btn-main', [34, 26, 34, 26]), side: cut('btn-side', [34, 26, 34, 26]), panel: cut('panel', [48, 48, 48, 48]), rail: cut('rail', [40, 40, 40, 40]),
    // Behind what keys and gamepad have chosen.
    mark: { color: '#ffe9b0', color2: '#eebb62', radius: 18 },
    slot: { color: '#e6dabf', color2: '#efe5cd', radius: 12, border: { color: '#cbb98f', width: 1.5 } },
    lit: { color: '#3c7f7b', color2: '#2c6361', radius: 12, border: { color: '#e0b765', width: 2 } },
    dark: { color: '#1e1511e8', color2: '#1e1511e8', radius: 12, border: { color: '#a98647', width: 1.5 } },
  },
};
