// Plates and letters: slips of the same paper with a cut edge; the main button is a block full of dark indigo.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-en.ttf' } };
const flat = (color: string, edgeColor: string, edge: number, radius: number): object => ({ color, color2: color, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: flat('#17305a', '#0c1a33', 5, 4), side: flat('#f2ead6', '#17305a', 4, 4), card: flat('#f2ead6', '#3d6796', 4, 4), sheet: flat('#f2ead6', '#17305a', 7, 6), slip: flat('#f2ead6', '#a8c3d6', 3, 4), off: flat('#dbe3e0', '#a8c3d6', 3, 4), slot: flat('#a8c3d6', '#a8c3d6', 0, 3), pale: flat('#dbe3e0', '#a8c3d6', 2, 4), on: flat('#d9472f', '#d9472f', 0, 8), mark: flat('#f0a24a', '#f0a24a', 0, 10) },
  dialog: { title: { color: PAL.ink }, text: { color: PAL.ink } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: '#f2ead6' }, side: { color: PAL.ink }, card: { color: PAL.ink }, slip: { color: PAL.ink }, off: { color: '#6d86a0' } });
