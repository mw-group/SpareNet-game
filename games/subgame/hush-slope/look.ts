// Plates and letters: clean cut paper, thin light letters for titles, one red for what counts.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-en.ttf' } };
const flat = (color: string, edgeColor: string, edge: number, radius: number): object => ({ color, color2: color, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: flat('#1f3b5b', '#ffffff', 3, 4), side: flat('#fbfaf5', '#8095ab', 3, 4), card: flat('#fbfaf5', '#c3d0dd', 3, 4), sheet: flat('#fbfaf5', '#1f3b5b', 4, 5), slip: flat('#fbfaf5', '#c3d0dd', 2, 4), off: flat('#dfe6ed', '#c3d0dd', 2, 4), pale: flat('#e9eef3', '#c3d0dd', 2, 4), on: flat('#f0b878', '#f0b878', 0, 8), mark: flat('#d3423a', '#d3423a', 0, 9) },
  dialog: { title: { color: PAL.ink }, text: { color: PAL.ink } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: PAL.white }, side: { color: PAL.ink }, card: { color: PAL.ink }, slip: { color: PAL.ink }, off: { color: '#5f7690' } });
