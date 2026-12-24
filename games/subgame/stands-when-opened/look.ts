// Plates and letters: slips of thick paper on a dark table.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-zh.ttf' } };
const flat = (color: string, edgeColor = color, edge = 0, radius = 12): object => ({ color, color2: color, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: flat(PAL.sun, '#b97f22', 6, 10), side: flat('#fbf7ec', '#b9ad90', 5, 10), sheet: flat('#fbf7ec', '#b9ad90', 8, 8), slip: flat('#fffdf4', '#d8ceb4', 4, 6), dark: flat('#1f3640ee', '#1f3640ee', 0, 10), tab: flat('#d9d2be', '#a89e84', 4, 8), now: flat(PAL.coral, '#a2402c', 4, 8), mark: flat(PAL.coral, PAL.coral, 0, 16) },
  dialog: { title: { color: PAL.ink }, text: { color: PAL.ink } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: PAL.ink }, side: { color: PAL.ink }, tab: { color: PAL.ink }, now: { color: '#fffdf4' } });
