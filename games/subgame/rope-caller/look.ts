// Colours and the material of buttons and panels: painted cardboard.
import type { SkinStyle } from '../../../engine/api/skin';

export const SIZE: [number, number] = [1280, 720];
export const INK = '#3a2a30', SHADE = '#3a2a24';
export const PAL = { card: '#fbf0d8', kraft: '#b98a56', red: '#d8452e', gold: '#e9b23a', teal: '#2a7f86', navy: '#2b3556', cream: '#fff8e8', low: '#8a8078', good: '#3f8a4a' };
export const LABEL: Record<string, string> = { main: '#fff8e8', side: INK, dull: '#9a8468', gold: INK, teal: '#fff8e8' };
const face = (color: string, edgeColor: string): object => ({ color, color2: color, edgeColor, edge: 8, radius: 10, gloss: 0, highlight: 0, border: { color: '#fbf0d8', width: 4 }, shadow: { color: '#3a241850', dy: 6, blur: 7 } });
export const STYLE: SkinStyle = {
  font: 'text', button: { ...face('#f6e2b4', '#a87a48'), text: { size: 26, color: INK } }, buttons: { side: {} },
  panels: {
    main: face('#d8452e', '#8f2b1c'), side: face('#f6e2b4', '#a87a48'), dull: face('#e0cca4', '#b89a6c'), gold: face('#e9b23a', '#a87820'), teal: face('#2a7f86', '#1a545a'),
    card: { color: '#fbf0d8', color2: '#f4e2ba', radius: 12, edge: 6, edgeColor: '#b98a56', shadow: { color: '#3a241850', dy: 8, blur: 12 } }, note: { color: '#fffaf0', color2: '#fff2d8', radius: 10, edge: 0, shadow: { color: '#3a241840', dy: 4, blur: 7 } }, dialog: { color: '#fbf0d8', color2: '#f4e2ba', radius: 12, edge: 6, edgeColor: '#b98a56' },
    slot: { color: '#8a603440', color2: '#8a603440', radius: 10, edge: 0 }, pick: { color: '#ffffff00', radius: 16, edge: 0, border: { color: '#fffaf0', width: 6 } },
  },
  dialog: { title: { color: INK, font: 'title' }, text: { color: INK } },
};
