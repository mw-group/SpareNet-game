// Plates and letters: dark glass over the picture, thin letters for titles, one pale plate for the thing to press.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-en.ttf' } };
const flat = (color: string, edgeColor: string, edge: number, radius: number, color2 = color): object => ({ color, color2, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: flat('#f7efdc', '#f0c56b', 3, 16, '#ecdcbc'), side: flat('#2f2960', '#8d7fc0', 2, 14, '#262150'), card: flat('#2c2659', '#6d60a6', 2, 14, '#231e4a'), sheet: flat('#211c47', '#8d7fc0', 2, 18, '#1b173b'), slip: flat('#1f1a42e6', '#1f1a4200', 0, 14), dark: flat('#151130', '#151130', 0, 12), off: flat('#211d40', '#3f386c', 2, 14), pale: flat('#3a3370', '#3a3370', 0, 10), on: flat('#4a3f86', '#f0c56b', 3, 14, '#3a3170'), mark: flat('#f0c56b', '#f0c56b', 0, 18) },
  dialog: { title: { color: PAL.pale }, text: { color: PAL.pale } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: '#2a2550' }, side: { color: PAL.pale }, card: { color: PAL.pale }, slip: { color: PAL.pale }, off: { color: '#8f87b8' }, on: { color: PAL.pale } });
