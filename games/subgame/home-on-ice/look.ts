// Plates and letters: cream felt with a seam, mustard for the thing to press.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-en.ttf' } };
const flat = (color: string, edgeColor: string, edge: number, radius: number, color2 = color): object => ({ color, color2, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: flat('#e6b450', '#a8702a', 4, 26, '#d79c36'), side: flat('#f8f0de', '#c3a988', 3, 22, '#eddfc4'), card: flat('#fbf5e6', '#c3a988', 3, 24, '#f0e4cc'), sheet: flat('#fbf5e6', '#c3a988', 4, 34, '#f3e8d2'), slip: flat('#fbf5e6f2', '#c3a98800', 0, 22), note: flat('#fffaf0f7', '#c3a988', 3, 26), off: flat('#e2dac9', '#cfc4b0', 3, 22), pale: flat('#e6efec', '#c9dad8', 2, 20), on: flat('#ffe9b8', '#d08a2c', 4, 22, '#f8d891'), mark: flat('#b8432c', '#b8432c', 0, 30) },
  dialog: { title: { color: PAL.brown }, text: { color: PAL.brown } },
} as SkinStyle;
const ink = PAL.brown; Object.assign(LABEL, { main: { color: '#40291c' }, side: { color: ink }, card: { color: ink }, slip: { color: ink }, off: { color: '#94887a' }, on: { color: ink } });
