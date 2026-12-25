// Plates and letters: pieces of the same old paper with a thin ink edge; the main button is ink itself.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-en.ttf' } };
const flat = (color: string, edgeColor: string, edge: number, radius: number): object => ({ color, color2: color, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: flat('#3a322a', '#17130f', 5, 8), side: flat('#faf3df', '#6b5a3c', 4, 8), card: flat('#faf3df', '#8c7a58', 3, 8), sheet: flat('#f3e6c5', '#3a322a', 6, 10), slip: flat('#faf3df', '#b9a372', 2, 6), off: flat('#ded0a8', '#b9a372', 3, 8), slot: flat('#d9c79c', '#d9c79c', 0, 4), pale: flat('#e9dcb8', '#c9b98c', 2, 6), on: flat('#cf9744', '#3a322a', 5, 10), mark: flat('#cf9744', '#cf9744', 0, 12) },
  dialog: { title: { color: PAL.ink }, text: { color: PAL.ink } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: '#faf3df' }, side: { color: PAL.ink }, card: { color: PAL.ink }, slip: { color: PAL.ink }, off: { color: '#8c7a58' } });
