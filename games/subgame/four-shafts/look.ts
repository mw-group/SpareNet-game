// Plates and letters: whitewashed wood, a red tab, morning air.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-zh.ttf' } };
const flat = (color: string, edgeColor = color, edge = 0, radius = 12): object => ({ color, color2: color, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: flat(PAL.madder, '#8a2a1e', 6, 14), side: flat(PAL.milk, '#c3b79c', 5, 14), sheet: flat('#eef4f2', PAL.ink, 4, 18), note: flat('#fffdf6f2', '#fffdf6f2', 0, 10), dark: flat('#2b3148', '#2b3148', 0, 10), tag: flat(PAL.milk, PAL.milk, 0, 5), next: flat('#ffd86a', '#ffd86a', 0, 5), cell: flat('#fffdf4', '#b9ad94', 3, 10), given: flat('#ffffff55', '#ffffff55', 0, 10), mark: flat('#ff8a2a', '#ff8a2a', 0, 18) },
  dialog: { title: { color: PAL.ink }, text: { color: PAL.ink } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: PAL.milk }, side: { color: PAL.ink } });
