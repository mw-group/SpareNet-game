// Plates and letters: flat pats of light clay, all corners round.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-zh.ttf' } };
const pat = (color: string, color2: string, edgeColor: string, edge: number, radius: number): object => ({ color, color2, gloss: 0, highlight: 0.12, radius, edge, edgeColor });
export const STYLE = {
  font: 'text',
  panels: { main: pat('#ea7f46', '#dc6a34', '#a8481f', 7, 26), side: pat('#fbf3e0', '#efe3c6', '#c4ae86', 6, 22), sheet: pat('#fbf3e0', '#f3e8cf', '#c4ae86', 9, 34), slip: pat('#fffaf0', '#f8efdb', '#d8c7a2', 4, 18), board: pat('#f3ead6ee', '#eadfc4ee', '#b9a67f', 5, 20), slot: pat('#8f8168', '#85775f', '#8f8168', 0, 14), done: pat('#fff6dc', '#ffeec2', '#d9b65a', 3, 14), tab: pat('#ddd0b1', '#d3c5a3', '#ab9a76', 4, 20), off: pat('#cfc6b2', '#c7bda7', '#aaa08a', 4, 22), dark: pat('#4a3b33', '#4a3b33', '#4a3b33', 0, 16), mark: pat('#4a3b33', '#4a3b33', '#4a3b33', 0, 28) },
  dialog: { title: { color: PAL.ink }, text: { color: PAL.ink } },
} as SkinStyle;
Object.assign(LABEL, { main: { color: '#fffaf0' }, side: { color: PAL.ink }, slip: { color: PAL.ink }, tab: { color: PAL.ink }, off: { color: '#7d7362' } });
