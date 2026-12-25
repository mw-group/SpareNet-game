// Plates and letters: rough paper cards with a soft brown edge, handwriting on all of them.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-en.ttf' } };
const flat = (color: string, edgeColor: string, edge: number, radius: number): object => ({ color, color2: color, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: flat('#d8493c', '#8f2a28', 6, 20), side: flat('#fff8e6', '#cdb58a', 6, 20), sheet: flat(PAL.paper, '#c9ad7c', 8, 26), slip: flat('#fffdf4', '#d9c7a2', 4, 14), off: flat('#d8d2b8', '#aca588', 5, 20), slot: flat('#d9c9a6', '#d9c9a6', 0, 8), pale: flat('#eee2c4', '#eee2c4', 0, 14), on: flat('#f6d743', '#c99a26', 6, 20), mark: flat('#f6b93a', '#f6b93a', 0, 26) },
  dialog: { title: { color: PAL.ink }, text: { color: PAL.ink } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: '#fffaf0' }, side: { color: PAL.ink }, slip: { color: PAL.ink }, off: { color: '#6d654e' } });
