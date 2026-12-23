// How everything looks: sizes, names of the pictures, plates, letters. Pictures: ../art-tool/manifests/glass-acre.json.
import type { SheetDef, TextDef } from '../../../engine/api/core';
import type { Face, SkinStyle } from '../../../engine/api/skin';
import { H, W } from './ground';

export const SW = 1280, SH = 720;
/** Points of the screen for one cell, and where the box stands. */
export const CELL = 4, LEFT = -(W * CELL) / 2, TOP = 324, FLOOR = TOP - H * CELL;
export const px = (x: number): number => LEFT + x * CELL;
export const py = (y: number): number => TOP - y * CELL;
export const cx = (x: number): number => (x - LEFT) / CELL;
export const cy = (y: number): number => (TOP - y) / CELL;

export const PAL = { ink: '#4a3423', soft: '#6d533c', paper: '#fffaf0', leaf: '#5f8f4e', leafInk: '#2f5126', warm: '#c4722f', bad: '#b5573c' };
export const IMAGES: Record<string, string> = Object.fromEntries(['btn-main', 'btn-side', 'panel', 'tray', 'base', 'lid', 'sails', 'bridge', 'room', 'sky'].map((n) => [n, `img/${n}.png`]));
const sheet = (name: string, cols: number, rows: number, w: number, h: number): SheetDef => ({ file: `img/${name}.png`, frameWidth: w, frameHeight: h, anims: Object.fromEntries(Array.from({ length: cols * rows }, (_, i) => ['f' + i, { frames: [i], fps: 1 }])) });
export const BEAST_SHEETS = ['beasts1', 'beasts2', 'birds', 'insects', 'small', 'swimmers', 'cold'];
export const SHEETS: Record<string, SheetDef> = {
  ...Object.fromEntries(BEAST_SHEETS.map((n) => [n, sheet(n, 4, 4, 252, 204)])),
  plants: sheet('plants', 4, 4, 216, 288), trees: sheet('trees', 4, 2, 400, 460), builds: sheet('builds', 4, 2, 340, 340), tools: sheet('tools', 4, 4, 216, 216),
};
export const FONTS: Record<string, string | Record<string, string>> = { title: { en: 'fonts/title.ttf', ja: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: 'fonts/text.ttf' };

export type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
export const LABEL: Letters = { gradient: ['#ffffff', '#f4ecd2'] };
export const TITLE: Letters = { gradient: ['#fffdf4', '#ffe9b0'], outline: { color: '#4a3423', width: 7 }, shadow: { color: '#2a1a0e80', dy: -4, blur: 5 } };
const cut = (image: string, edges: [number, number, number, number], file: number): Face => ({ image, inset: edges.map((n) => n * file) as [number, number, number, number], scale: 1 / file });
export const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    main: cut('btn-main', [34, 26, 34, 26], 3), side: cut('btn-side', [34, 26, 34, 26], 3), panel: cut('panel', [54, 54, 54, 54], 2), tray: cut('tray', [40, 34, 40, 34], 2),
    base: cut('base', [60, 20, 60, 20], 2), lid: cut('lid', [40, 8, 40, 8], 2),
    mark: { color: '#fff2bf', color2: '#ffc95e', radius: 18 }, slot: { color: '#fff6e0', color2: '#ecdcb8', radius: 14, border: { color: '#b98f4f', width: 2 } }, plaque: { color: '#fffaf0f2', color2: '#f3e6c8f2', radius: 18, border: { color: '#b98f4f', width: 2 }, shadow: { color: '#2a1a0e55', dy: 3, blur: 6 } },
    glass: { color: '#e8fbff20', color2: '#e8fbff08', radius: 4, border: { color: '#f4ffff66', width: 3 } }, post: { color: '#c79a4e', color2: '#8f6428', radius: 4, border: { color: '#6b4718', width: 1 } },
  },
  bar: { back: { color: '#4a3423', radius: 8 }, fill: { radius: 6 }, padding: 3 },
};
