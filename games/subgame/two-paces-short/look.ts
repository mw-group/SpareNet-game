// Colours and the material of buttons and panels: old photograph mounts, warm grey card with a cream edge.
import type { SkinStyle } from '../../../engine/api/skin';

export const SIZE: [number, number] = [1280, 720];
export const INK = '#352c26', SHADE = '#0f0c0a';
export const PAL = { soft: '#76685a', red: '#a8402e', good: '#4c6b4a', title: '#5a4636', cream: '#f4ead4', blue: '#3c5c78', lamp: '#f0c080' };
export const LABEL: Record<string, string> = { main: '#f8eeda', side: INK, dull: '#8a7d6e', gold: INK, on: INK };
const face = (color: string, color2: string, radius = 10): object => ({ color, color2, edge: 0, radius, gloss: 0, highlight: 0, shadow: { color: '#0a0705a0', dy: 5, blur: 9 } });
const flat = (color: string, radius = 10): object => ({ color, color2: color, radius, edge: 0, gloss: 0, highlight: 0 });
export const STYLE: SkinStyle = {
  font: 'text', button: { ...face('#ecdfc6', '#dccba9'), text: { size: 28, color: INK } }, buttons: { side: {} },
  panels: {
    main: face('#9a5a40', '#82462f'), side: face('#ecdfc6', '#dccba9'), dull: face('#c4b8a4', '#b6a994'), gold: face('#ecc98c', '#dcae66'), on: face('#d4d6b4', '#bfc398'), card: face('#f4ead4', '#e8dabc', 14), dialog: face('#f4ead4', '#e8dabc', 14), note: flat('#f4ead4f2'), dark: flat('#1a1410e0'), bar: flat('#2a211acc', 12), sheet: face('#efe4cc', '#e4d6b8', 6), room: flat('#f8f0de', 2), roomOff: flat('#ddd0b6', 2), roomOn: flat('#f2d9a4', 2), floor: flat('#d8c9aa', 0), wall: flat('#3f342b', 1), here: flat('#c9d2bc', 2),
    pick: { color: '#ffffff00', color2: '#ffffff00', gloss: 0, highlight: 0, radius: 14, edge: 0, border: { color: '#a8402e', width: 5 } },
  },
  dialog: { title: { color: INK, font: 'title' }, text: { color: INK } },
};
