// Plates and letters: cream tin with a black folded edge, a slanting shop sign for titles, red for the one thing to press.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-en.ttf' } };
const flat = (color: string, edgeColor: string, edge: number, radius: number, color2 = color): object => ({ color, color2, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: flat('#dc3f36', '#24211f', 4, 12, '#c42a23'), side: flat('#fbf4e2', '#24211f', 3, 12, '#efe2c2'), card: flat('#fbf4e2', '#24211f', 3, 10, '#f3e8cd'), sheet: flat('#f8efd9', '#24211f', 5, 16), slip: flat('#fbf4e2', '#24211f', 2, 10), off: flat('#d5d6c8', '#7d8078', 2, 10), pale: flat('#dcebdf', '#4f9482', 2, 8), map: flat('#a9c49a', '#24211f', 3, 8), on: flat('#eeb736', '#24211f', 2, 16), mark: flat('#24211f', '#24211f', 0, 16), dark: flat('#1f4a43', '#24211f', 3, 10) },
  dialog: { title: { color: PAL.black }, text: { color: PAL.black } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: '#fffaf0' }, side: { color: PAL.black }, card: { color: PAL.black }, slip: { color: PAL.black }, off: { color: '#5d605a' }, on: { color: PAL.black } });
