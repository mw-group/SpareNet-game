// Plates and letters: cream tickets with a dark ink edge.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-zh.ttf' } };
const flat = (color: string, edgeColor = color, edge = 0, radius = 16): object => ({ color, color2: color, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: flat(PAL.red, '#8f1a1c', 6, 24), side: flat(PAL.cream, '#c9b58e', 5, 20), sheet: flat(PAL.cream, PAL.ink, 6, 26), strip: flat('#1f2a4ae6', '#1f2a4ae6', 0, 18), say: flat('#ffffff', PAL.ink, 4, 18), on: flat('#ffe08a', '#b97f22', 5, 18), sky: flat('#bfe6ea', '#7fb9c4', 4, 12), late: flat('#f7c9b4', '#d98a6e', 4, 12), mark: flat(PAL.gold, PAL.gold, 0, 28) },
  dialog: { title: { color: PAL.ink }, text: { color: PAL.ink } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: '#fff8e8' }, side: { color: PAL.ink }, on: { color: PAL.ink } });
