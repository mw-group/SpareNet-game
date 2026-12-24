// Plates and letters: enamelled road signs and dark glass.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-zh.ttf' } };
const flat = (color: string, edgeColor = color, edge = 0, radius = 12): object => ({ color, color2: color, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: flat(PAL.blue, '#123f70', 6), side: flat(PAL.white, '#b9c3c2', 6), warm: flat('#d97f16', '#94520a', 6), sheet: flat(PAL.white, '#aebbbb', 8, 18), glass: flat('#142830d8', '#142830d8', 0, 14), alarm: flat('#a32c20e8', '#a32c20e8', 0, 14), card: flat('#ffffff', '#c4cdcb', 5, 12), row: flat('#e4e9e6', '#e4e9e6', 0, 8), chosen: flat('#ffe2ac', '#e09a30', 5, 8), mark: flat(PAL.amber, PAL.amber, 0, 18) },
  dialog: { title: { color: PAL.ink }, text: { color: PAL.ink } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: '#ffffff' }, warm: { color: '#ffffff' }, side: { color: PAL.ink } });
