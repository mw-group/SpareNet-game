// Colours and the material of buttons and panels: thick cream paper on a table, a blue shadow under it.
import type { SkinStyle } from '../../../engine/api/skin';

export const SIZE: [number, number] = [1280, 720];
export const INK = '#2f3a5c', SHADE = '#1d2844';
export const PAL = { soft: '#6b7288', red: '#c23a2a', good: '#2f7d48', violet: '#8a2c96', cream: '#fffbe8', blue: '#2a68c8' };
export const LABEL: Record<string, string> = { main: '#fffbe8', side: INK, dull: '#70777c', gold: INK, on: INK };
const face = (color: string, color2: string): object => ({ color, color2, edge: 0, radius: 18, gloss: 0, highlight: 0, shadow: { color: '#28386880', dy: 5, blur: 7 } });
const flat = (color: string, radius = 16): object => ({ color, color2: color, radius, edge: 0, gloss: 0, highlight: 0 });
export const STYLE: SkinStyle = {
  font: 'text', button: { ...face('#fffaea', '#f1e6c8'), text: { size: 28, color: INK } }, buttons: { side: {} },
  panels: {
    main: face('#f27a34', '#dd5a22'), side: face('#fffaea', '#f1e6c8'), dull: face('#ccd0c6', '#bcc2ba'), gold: face('#ffe08a', '#f5c24a'), on: face('#d9ecc0', '#b9d892'), card: { ...face('#fffbee', '#f6ecd2'), radius: 24 }, dialog: { ...face('#fffbee', '#f6ecd2'), radius: 24 }, note: flat('#fffbeeee', 18), paper: { ...face('#fffdf6', '#fbf4e0'), radius: 8 }, frame: { ...face('#fbf6e4', '#efe4c4'), radius: 26 },
    fits: { color: '#ffffff00', color2: '#ffffff00', gloss: 0, highlight: 0, radius: 30, edge: 0, border: { color: '#ffc62e', width: 9 } }, pick: { color: '#ffffff00', color2: '#ffffff00', gloss: 0, highlight: 0, radius: 24, edge: 0, border: { color: '#2a68c8', width: 6 } },
  },
  dialog: { title: { color: INK, font: 'title' }, text: { color: INK } },
};
