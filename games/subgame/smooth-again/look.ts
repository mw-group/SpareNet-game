// Plates and letters of the poster: flat paper, square corners just softened, a hard edge below.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-zh.ttf' } };
const flat = (color: string, edgeColor: string, edge: number, radius: number): object => ({ color, color2: color, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: flat(PAL.coral, '#9c3322', 7, 10), side: flat(PAL.cream, '#b8a57c', 6, 10), sheet: flat(PAL.cream, '#c9b78e', 8, 12), slip: flat(PAL.white, '#c9bfa4', 4, 8), tab: flat('#cfd9d2', '#98a9a6', 5, 10), off: flat('#a9bab8', '#7f9492', 5, 10), navy: flat(PAL.navy, '#0b1c2c', 5, 10), teal: flat(PAL.teal, '#0f4d58', 6, 10), slot: flat('#0f2538', '#0f2538', 0, 6), pale: flat('#e6d9b8', '#e6d9b8', 0, 6), fill: flat(PAL.sun, PAL.sun, 0, 5), good: flat(PAL.aqua, PAL.aqua, 0, 5), mark: flat(PAL.sun, PAL.sun, 0, 16) },
  dialog: { title: { color: PAL.navy }, text: { color: PAL.navy } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: PAL.white }, side: { color: PAL.navy }, slip: { color: PAL.navy }, tab: { color: PAL.navy }, off: { color: '#40565c' }, navy: { color: PAL.cream }, teal: { color: PAL.white } });
