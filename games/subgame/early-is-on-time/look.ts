// Colours and the material of buttons and panels: night-blue paper slips with a thin gold line; the one that matters is lantern orange.
import type { SkinStyle } from '../../../engine/api/skin';

export const SIZE: [number, number] = [1280, 720];
export const INK = '#fbeecb', SHADE = '#0a142e';
export const PAL = { soft: '#b9c6d8', bad: '#ff9d7e', good: '#a6e0b0', gold: '#f3cf80', cream: '#fff1cc', sky: '#a9dcf2', dark: '#3a1c10' };
export const LABEL: Record<string, string> = { main: '#3a1c10', side: INK, dull: '#a9b4c8', on: '#3a1c10', gold: '#3a1c10' };
const face = (color: string, color2: string, line: string, radius = 12, width = 2): object => ({ color, color2, edge: 0, radius, gloss: 0, highlight: 0, border: { color: line, width }, shadow: { color: '#050b1c90', dy: 4, blur: 8 } });
export const STYLE: SkinStyle = {
  font: 'text', button: { ...face('#2c477c', '#243c6c', '#efcb7c'), text: { size: 28, color: INK } }, buttons: { side: {} },
  panels: {
    main: face('#ffb45c', '#f08a3c', '#fff1cc', 14, 3), side: face('#2c477c', '#243c6c', '#efcb7c'), dull: face('#25365c', '#213052', '#6f7f9c'), on: face('#f3cf80', '#e2b45c', '#fff1cc'), gold: face('#f3cf80', '#e2b45c', '#fff1cc'), card: face('#1a2c56', '#16264a', '#efcb7c', 16), dialog: face('#1a2c56', '#16264a', '#efcb7c', 16), note: face('#13213ff2', '#13213ff2', '#8f8152', 10, 1.5), row: face('#13213fe6', '#13213fe6', '#c3d3de', 22, 1.5), round: face('#13213ff4', '#13213ff4', '#efcb7c', 158, 3), water: face('#17506a', '#143f5c', '#c3d3de', 8),
    pick: { color: '#ffffff00', color2: '#ffffff00', gloss: 0, highlight: 0, radius: 16, edge: 0, border: { color: '#ffffff', width: 5 } },
  },
  dialog: { title: { color: INK, font: 'title' }, text: { color: INK } },
};
