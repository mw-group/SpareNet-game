// Colours and the material of buttons and panels: wet sand, clay, sea.
import type { SkinStyle } from '../../../engine/api/skin';

export const SIZE: [number, number] = [720, 1280];
export const INK = '#4a2f2a', SHADE = '#24505c';
export const PAL = { sand: '#f2d6a2', wet: '#d9b27c', sea: '#3fa7b0', deep: '#1f7480', foam: '#e9fbf6', cream: '#fff5e0', crab: '#f58a5a', shell: '#e9c7ad', brave: '#d9483c', neat: '#e0a426', friendly: '#e87a9a', dreamy: '#6f74c8' };
export const TINT = [PAL.brave, PAL.neat, PAL.friendly, PAL.dreamy];
export const LABEL: Record<string, string> = { main: '#fff8ea', side: INK, dull: '#9c7f66', sea: '#f2fffb' };
const face = (color: string, color2: string, edgeColor: string): object => ({ color, color2, edgeColor, edge: 7, radius: 24, gloss: 0.18, highlight: 0.4, shadow: { color: '#6a3a2040', dy: 5, blur: 8 } });
export const STYLE: SkinStyle = {
  font: 'text', button: { ...face('#fff0d0', '#f7dcae', '#c99a64'), text: { size: 28, color: INK } }, buttons: { side: {} },
  panels: {
    main: face('#f4794c', '#e2603c', '#a63d28'), side: face('#fff0d0', '#f7dcae', '#c99a64'), dull: face('#ecd6b0', '#e2c89c', '#c9a878'), sea: face('#48b3ba', '#36979f', '#1f6a74'),
    card: { color: '#fff7e6', color2: '#fdebcb', radius: 30, edge: 0, border: { color: '#e4c08a', width: 4 }, shadow: { color: '#5a302040', dy: 7, blur: 14 } },
    talk: { color: '#fffaf0', color2: '#fff2da', radius: 24, edge: 0, shadow: { color: '#5a302038', dy: 5, blur: 10 } }, dialog: { color: '#fff7e6', color2: '#fdebcb', radius: 30, edge: 0 },
    slot: { color: '#c9985e60', color2: '#b9854c60', radius: 22, edge: 0 }, pick: { color: '#ffffff22', radius: 26, edge: 0, border: { color: '#fff6c8', width: 6 } }, hold: { color: '#ffffff00', radius: 20, edge: 0, border: { color: '#fff6c8', width: 5 } },
  },
  dialog: { title: { color: INK, font: 'title' }, text: { color: INK } },
};
