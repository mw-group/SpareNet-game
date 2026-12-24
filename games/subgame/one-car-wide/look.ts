// Plates and letters: dark night paper with a lamp behind it.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-zh.ttf' } };
const flat = (color: string, edgeColor = color, edge = 0, radius = 16): object => ({ color, color2: color, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: flat(PAL.lamp, '#c4822e', 7, 22), side: flat('#33507c', '#1a2a50', 6, 20), sheet: flat('#1a2549', '#f0c070', 5, 24), dark: flat('#0f1732e6', '#0f1732e6', 0, 16), held: flat('#ffe2a0', '#c4822e', 3, 30), pad: flat('#223763e8', '#0f1732', 6, 30), paper: flat(PAL.cream, '#cdb98e', 5, 10), tag: flat(PAL.cream, PAL.cream, 0, 6), mark: flat(PAL.red, PAL.red, 0, 24) },
  dialog: { title: { color: PAL.cream }, text: { color: PAL.cream } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: PAL.ink }, side: { color: PAL.cream } });
