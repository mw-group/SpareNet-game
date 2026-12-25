// Colours and the material of buttons and panels: dyed cotton with a line of wax round it.
import type { SkinStyle } from '../../../engine/api/skin';

export const SIZE: [number, number] = [1280, 720];
export const INK = '#2a2440', SHADE = '#1a2340';
export const PAL = { cotton: '#f8f1e0', indigo: '#1f3a6b', madder: '#c8452e', gold: '#eab13a', leaf: '#4f8a3c', soft: '#5d5874', low: '#e07a2c', good: '#3d7d38', track: '#d8ccb0' };
export const LABEL: Record<string, string> = { main: '#fff8e8', side: INK, dull: '#6f6a80', gold: INK, coral: '#fff8e8', leaf: '#fff8e8' };
const face = (color: string, color2: string, edgeColor = '#16294d'): object => ({ color, color2, edgeColor, edge: 5, radius: 20, gloss: 0, highlight: 0, border: { color: '#fff8e8', width: 4 }, shadow: { color: '#1a234050', dy: 5, blur: 7 } });
export const STYLE: SkinStyle = {
  font: 'text', button: { ...face('#f8f1e0', '#ecdfc2'), text: { size: 26, color: INK } }, buttons: { side: {} },
  panels: {
    main: face('#2a4c88', '#1f3a6b', '#101f3e'), side: face('#f8f1e0', '#ecdfc2', '#8a7a5c'), dull: face('#d5cfc4', '#c4bdb0', '#8d8678'), gold: face('#f3c456', '#e2a22e', '#8f6214'), coral: face('#d8583e', '#bb3c28', '#6d1f14'), leaf: face('#5f9a42', '#477a32', '#28481c'),
    card: { color: '#f8f1e0', color2: '#f0e5cb', radius: 22, edge: 5, edgeColor: '#16294d', border: { color: '#2a4c88', width: 5 }, shadow: { color: '#1a234050', dy: 7, blur: 12 } }, note: { color: '#fffaee', color2: '#fbf3dd', radius: 16, edge: 0, border: { color: '#2a4c88', width: 2 }, shadow: { color: '#1a234038', dy: 3, blur: 6 } }, dialog: { color: '#f8f1e0', color2: '#f0e5cb', radius: 22, edge: 5, edgeColor: '#16294d' },
    slot: { color: '#1f3a6bd0', color2: '#1f3a6bd0', radius: 14, edge: 0, border: { color: '#fff8e8', width: 3 } }, pick: { color: '#ffffff00', radius: 26, edge: 0, border: { color: '#f3c456', width: 7 } },
  },
  dialog: { title: { color: INK, font: 'title' }, text: { color: INK } },
};
