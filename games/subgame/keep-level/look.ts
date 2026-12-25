// Keep Level: sizes, layers, plates and the saved state. A geometric poster in black, white, red and grass green.
import type { Color, Ctx } from '../../../engine/api/core';
import type { SkinStyle } from '../../../engine/api/skin';
import type { Kind } from './flag';

export const W = 960, H = 540;
export const LAYER = { sky: -70, stand: -60, ground: -50, line: 120, me: 130, hud: 200, note: 210, shade: 300, sheet: 302, text: 306 };
export const C = { ink: '#17181a', white: '#f4efe3', red: '#d8281f', green: '#3c8a48', deep: '#26633a', yellow: '#f3b90c', soft: '#6b675f', pale: '#e4dccb' };
export const INK: Color = C.ink, BOLD = false, SHADE: Color = '#0d0e10';
export const NOTE = { y: -196, width: 640, size: 23, color: C.white };
export const ON: Record<string, Color> = { main: C.white, side: C.ink, quiet: C.ink, strip: C.white, picked: C.white };
const flat = (color: string, border: string, width = 4, edge = 0, edgeColor = '#17181a') => ({ color, color2: color, radius: 2, border: { color: border, width }, edge, edgeColor, gloss: 0, highlight: 0 });
export const STYLE: SkinStyle = { font: 'text', panels: {
  paper: flat('#f4efe3', '#17181a', 5), main: flat('#d8281f', '#17181a', 4, 6), side: flat('#ffffff', '#17181a', 4, 5), quiet: flat('#e4dccb', '#17181a', 2), row: flat('#ffffff', '#17181a', 2), picked: flat('#17181a', '#17181a', 2), strip: flat('#17181af2', '#17181a', 0), pick: flat('#ffffff00', '#f3b90c', 7), bar: flat('#17181a', '#17181a', 0), green: flat('#3c8a48', '#17181a', 4), measure: flat('#f3b90c', '#f3b90c', 0),
} };
export interface Side { at: number; best: number[]; straight: number[] }
export interface Store { sides: [Side, Side]; side: 0 | 1; tapes: number; hints: string[]; missed: Partial<Record<Kind, number>>; day: string; score: number; top: number; ended: boolean }
const side = (): Side => ({ at: 0, best: [], straight: [] });
export const load = (ctx: Ctx): Store => ({ sides: [side(), side()], side: 0, tapes: 0, hints: [], missed: {}, day: '', score: 0, top: 0, ended: false, ...ctx.save.get<Partial<Store>>('line', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('line', s);
