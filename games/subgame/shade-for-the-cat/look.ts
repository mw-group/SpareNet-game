// Plates and letters: pieces of coloured paper, one a little below the other.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-zh.ttf' } };
const paper = (color: string, edgeColor: string, edge = 7, radius = 8): object => ({ color, color2: color, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: {
    main: paper(PAL.red, '#b83420'), side: paper(PAL.cream, '#e3c98c'), calm: paper(PAL.shade, '#1d3f8f'), sheet: paper(PAL.cream, PAL.sun, 12, 12), strip: paper(PAL.ink, PAL.ink, 0), card: paper('#ffffff', '#e9b94a', 7, 10), chosen: paper('#ffffff', PAL.red, 9, 10), tag: paper('#a5dff0', '#6bb9d6', 7, 10), faint: paper('#f4e6c4', '#f4e6c4', 0, 10), empty: { ...paper('#f3bd4c', '#f3bd4c', 0, 10) },
    mark: { ...paper('#ffffff00', '#ffffff00', 0, 14), color: PAL.ink, color2: PAL.ink },
  },
  dialog: { title: { color: PAL.ink }, text: { color: PAL.ink } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: '#ffffff' }, side: { color: PAL.ink }, calm: { color: '#ffffff' } });
