// Colours and the material of buttons and panels: enamel between golden wires.
import type { SkinStyle } from '../../../engine/api/skin';

export const SIZE: [number, number] = [1280, 720];
export const INK = '#1c2a4c', SHADE = '#10203c';
export const PAL = { gold: '#c9973c', pale: '#f0d48a', cream: '#f8f0dc', lapis: '#25519c', sea: '#2a9c96', leaf: '#2c8a5c', coral: '#d6573f', plum: '#6a3f72', low: '#7a7f92', good: '#1f7a50' };
export const LABEL: Record<string, string> = { main: '#fff8e4', side: INK, dull: '#7c8398', gold: INK, coral: '#fff8e4', sea: '#fff8e4' };
const face = (color: string, color2: string, edgeColor = '#8a6420'): object => ({ color, color2, edgeColor, edge: 5, radius: 16, gloss: 0.22, highlight: 0, border: { color: '#d8aa4e', width: 4 }, shadow: { color: '#0c1a3460', dy: 5, blur: 7 } });
export const STYLE: SkinStyle = {
  font: 'text', button: { ...face('#f8f0dc', '#e6dcbc'), text: { size: 26, color: INK } }, buttons: { side: {} },
  panels: {
    main: face('#2f62b4', '#1f468c'), side: face('#f8f0dc', '#e8dfc2'), dull: face('#c9cdd2', '#b4bac4', '#7c7460'), gold: face('#f2cf74', '#dcaa40'), coral: face('#e06a50', '#bf452f'), sea: face('#36aaa2', '#1f807c'),
    card: { color: '#f8f0dc', color2: '#efe5c8', radius: 20, edge: 5, edgeColor: '#8a6420', border: { color: '#d8aa4e', width: 5 }, shadow: { color: '#0c1a3460', dy: 7, blur: 12 } }, note: { color: '#fffaec', color2: '#fbf2d8', radius: 14, edge: 0, border: { color: '#d8aa4e', width: 2 }, shadow: { color: '#0c1a3440', dy: 3, blur: 6 } }, dialog: { color: '#f8f0dc', color2: '#efe5c8', radius: 20, edge: 5, edgeColor: '#8a6420' },
    slot: { color: '#16305ca0', color2: '#16305ca0', radius: 12, edge: 0, border: { color: '#d8aa4e', width: 2 } }, pick: { color: '#ffffff00', radius: 22, edge: 0, border: { color: '#fff3c0', width: 6 } },
  },
  dialog: { title: { color: INK, font: 'title' }, text: { color: INK } },
};
