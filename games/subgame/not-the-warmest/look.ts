// Colours and the material of buttons and panels: dark plates with a scraped pale edge; what can be done glows like a lamp.
import type { SkinStyle } from '../../../engine/api/skin';

export const SIZE: [number, number] = [1280, 720];
export const INK = '#e8eef0', SHADE = '#04070d';
export const PAL = { pale: '#e8eef0', low: '#9fb2c0', warm: '#ffc75a', hot: '#ff9a3c', cold: '#a9d4ec', night: '#0c1320', bad: '#ff9d86' };
export const LABEL: Record<string, string> = { main: '#241204', side: INK, dull: '#8493a2', on: '#ffe3a0' };
const face = (color: string, color2: string, line: string, edge = '#070b13'): object => ({ color, color2, edgeColor: edge, edge: 4, radius: 8, gloss: 0, highlight: 0, border: { color: line, width: 2 }, shadow: { color: '#00000070', dy: 4, blur: 7 } });
export const STYLE: SkinStyle = {
  font: 'text', button: { ...face('#2a3a4e', '#1e2b3c', '#6f879a'), text: { size: 26, color: INK } }, buttons: { side: {} },
  panels: {
    main: face('#ffcf6a', '#e79a34', '#fff0c0', '#6a3a10'), side: face('#2f4157', '#212f42', '#7e96a8'), dull: face('#1a2432', '#151d29', '#36475a'), on: face('#4a3a26', '#35291c', '#ffc75a'),
    card: { color: '#141d2af2', color2: '#0f1622f2', radius: 10, edge: 0, border: { color: '#5d7588', width: 2 }, shadow: { color: '#00000080', dy: 6, blur: 12 } }, note: { color: '#0c1320e8', color2: '#0c1320e8', radius: 8, edge: 0, border: { color: '#40566a', width: 1 } }, dialog: { color: '#1a2534', color2: '#131c29', radius: 10, edge: 0, border: { color: '#5d7588', width: 2 } },
    slot: { color: '#05080ee0', color2: '#05080ee0', radius: 7, edge: 0, border: { color: '#5d7588', width: 2 } }, pick: { color: '#ffffff00', radius: 12, edge: 0, border: { color: '#ffd98a', width: 5 } },
  },
  dialog: { title: { color: INK, font: 'title' }, text: { color: INK } },
};
