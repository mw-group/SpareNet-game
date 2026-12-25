// Plates and letters: enamel signs with a black line, yellow for the thing to press.
import type { SkinStyle } from '../../../engine/api/skin';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-en.ttf' } };
const INK = '#2b2630', flat = (color: string, edge = 3, radius = 14, edgeColor = INK): object => ({ color, color2: color, gloss: 0, highlight: 0, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: flat('#f2bd3a', 4, 18), side: flat('#fdf8ea', 3, 16), card: flat('#fdf8ea', 3, 16), sheet: flat('#f3e6c4', 4, 22), slip: flat('#fdf8eaf2', 3, 14), note: flat('#fdf8ea', 3, 30), off: flat('#d9d1bd', 3, 16, '#a59c8a'), pale: flat('#d9eff2', 2.5, 12), view: flat('#a9dbe8', 3, 14), on: flat('#ffe28a', 3, 16), mark: flat('#b5312f', 0, 22), slot: flat('#d9eff2', 3, 37), paper: flat('#fdf8ea', 2, 6), pip: flat('#4fb35c', 2, 5), gap: flat('#d9d1bd', 2, 5) },
  dialog: { title: { color: INK }, text: { color: INK } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: INK }, side: { color: INK }, card: { color: INK }, slip: { color: INK }, off: { color: '#8d8577' }, on: { color: INK } });
