// Colours and the material of buttons and panels: smooth pieces of veneer with a dark joint around them.
import type { SkinStyle } from '../../../engine/api/skin';

export const SIZE: [number, number] = [720, 1280];
export const INK = '#38231a', SHADE = '#1c110d';
export const PAL = { soft: '#76543c', red: '#b03a28', good: '#3b7340', track: '#5a3d2e', cream: '#fff6e0', orange: '#e8822f', teal: '#2c8a86' };
export const LABEL: Record<string, string> = { main: '#fff6e0', side: INK, dull: '#7d6c60', gold: INK, on: INK, dark: '#fff6e0' };
const face = (color: string, color2: string): object => ({ color, color2, edge: 0, radius: 16, gloss: 0, highlight: 0, border: { color: '#38231a', width: 4 }, shadow: { color: '#1c110d70', dy: 4, blur: 5 } });
export const STYLE: SkinStyle = {
  font: 'text', button: { ...face('#f6e2bd', '#eacb98'), text: { size: 28, color: INK } }, buttons: { side: {} },
  panels: {
    main: face('#cd4f38', '#b53d2a'), side: face('#f6e2bd', '#eacb98'), dull: face('#b8a591', '#a8947f'), gold: face('#f7cc62', '#eab038'), on: face('#f3a257', '#e8822f'), dark: face('#5f3f2d', '#4a2f22'),
    card: { ...face('#f6e2bd', '#edd2a4'), radius: 24 }, dialog: { ...face('#f6e2bd', '#edd2a4'), radius: 24 }, bar: { color: '#4a2f22', color2: '#3d261c', radius: 0, edge: 0, gloss: 0, highlight: 0, border: { color: '#2a1a14', width: 3 } }, note: { color: '#fff6e0', color2: '#fff6e0', radius: 18, edge: 0, gloss: 0, highlight: 0 },
    strip: { color: '#2a1a14', color2: '#2a1a14', radius: 14, edge: 0, gloss: 0, highlight: 0 }, pick: { color: '#ffffff00', color2: '#ffffff00', gloss: 0, highlight: 0, radius: 20, edge: 0, border: { color: '#ffd257', width: 7 } },
  },
  dialog: { title: { color: INK, font: 'title' }, text: { color: INK } },
};
