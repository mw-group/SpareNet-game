// Colours and the material of buttons and panels: cream paper with a marbled edge of teal and gold.
import type { SkinStyle } from '../../../engine/api/skin';

export const SIZE: [number, number] = [1280, 720];
export const INK = '#1c2a44', SHADE = '#081a2c';
export const PAL = { soft: '#55586e', madder: '#b8452c', good: '#2f7a52', track: '#d3cbb2' };
export const LABEL: Record<string, string> = { main: '#fff8e4', side: INK, dull: '#6a6c7c', gold: INK, coral: '#fff8e4' };
const face = (color: string, color2: string, edgeColor: string): object => ({ color, color2, edgeColor, edge: 5, radius: 30, gloss: 0.1, highlight: 0, shadow: { color: '#05142460', dy: 5, blur: 8 } });
export const STYLE: SkinStyle = {
  font: 'text', button: { ...face('#f7efd9', '#e6dabb', '#9a8a62'), text: { size: 26, color: INK } }, buttons: { side: {} },
  panels: {
    main: face('#2f8f86', '#1f6a6c', '#0f3d44'), side: face('#f7efd9', '#e6dabb', '#9a8a62'), dull: face('#cfcbbd', '#bcb8aa', '#85817a'), gold: face('#f6d579', '#e4b045', '#8f6a1e'), coral: face('#e27052', '#c24e34', '#74291a'),
    card: { color: '#f7efd9', color2: '#efe4c6', radius: 30, edge: 6, edgeColor: '#1f6a6c', shadow: { color: '#05142460', dy: 7, blur: 12 } }, note: { color: '#fffaeb', color2: '#f8f0d8', radius: 27, edge: 0, shadow: { color: '#05142450', dy: 3, blur: 7 } }, dialog: { color: '#f7efd9', color2: '#efe4c6', radius: 30, edge: 6, edgeColor: '#1f6a6c' },
    slot: { color: '#0c2740d8', color2: '#0c2740d8', radius: 26, edge: 0, border: { color: '#5fa8a0', width: 2 } }, pick: { color: '#ffffff00', color2: '#ffffff00', gloss: 0, highlight: 0, radius: 34, edge: 0, border: { color: '#ffe9a0', width: 6 } },
  },
  dialog: { title: { color: INK, font: 'title' }, text: { color: INK } },
};
