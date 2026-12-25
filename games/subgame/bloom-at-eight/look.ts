// Open at Eight: sizes, layers, plates and the saved state. Cut paper planes in dusk blue, lamp yellow for what matters.
import type { Color, Ctx } from '../../../engine/api/core';
import type { SkinStyle } from '../../../engine/api/skin';
import type { Spot, Tool } from './garden';

export const W = 960, H = 540;
export const LAYER = { back: -60, tint: -40, plot: -30, band: 60, hud: 70, note: 80, shade: 100, sheet: 102, text: 106 };
export const C = { ink: '#16243f', night: '#132346', blue: '#24426e', teal: '#2f6d74', leaf: '#5aa27c', pale: '#e9f1f5', soft: '#a9bfd4', lamp: '#ffcf6b', coral: '#ff8f76', rose: '#d95f86' };
export const INK: Color = C.pale, BOLD = false, SHADE: Color = '#0a1430';
export const NOTE = { y: -238, width: 760, size: 24, color: C.pale };
export const ON: Record<string, Color> = { main: C.ink, side: C.pale, quiet: C.pale, lampon: C.ink };
const flat = (color: string, border: string, width = 3, radius = 10, edge = 0, edgeColor = '#0a1430') => ({ color, color2: color, radius, border: { color: border, width }, edge, edgeColor, gloss: 0, highlight: 0 });
export const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    paper: flat('#1b3156f7', '#5d83a8', 3, 14), main: flat('#ffcf6b', '#ffe9b5', 3, 10, 6, '#b97a35'), side: flat('#2f5583', '#7fa6c6', 3, 10, 5, '#16294a'), quiet: flat('#22406a', '#4c719a', 2, 10), dark: flat('#0e1c3ce6', '#3b5c86', 2, 10), row: flat('#223f68', '#3b5c86', 2, 10), lampon: flat('#ffcf6b', '#ffe9b5', 2, 10),
    pick: flat('#ffffff00', '#ff8f76', 6, 14), strip: flat('#0e1c3cf0', '#7fa6c6', 2, 12), line: flat('#3b5c86', '#3b5c86', 0, 1),
  },
};

export interface Store { at: number; coins: number; own: Tool[]; best: number[]; full: number[]; pages: number[]; hints: string[]; mine: { spots: Spot[]; long: number } | null; ghost: Record<number, Record<number, number>>; ordered: Record<number, number[]>; ended: boolean }
export const load = (ctx: Ctx): Store => ({ at: 0, coins: 0, own: [], best: [], full: [], pages: [], hints: [], mine: null, ghost: {}, ordered: {}, ended: false, ...ctx.save.get<Partial<Store>>('garden', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('garden', s);
