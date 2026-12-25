// Hoop and Stick: sizes, layers, plates and the saved state. Painted boards in cream and barn red.
import type { Color, Ctx } from '../../../engine/api/core';
import type { SkinStyle } from '../../../engine/api/skin';
import type { RingId, ToolId } from './hoop';

export const W = 540, H = 960;
export const LAYER = { back: -60, ground: -50, hud: 200, note: 210, shade: 300, sheet: 302, text: 306 };
export const C = { ink: '#3b2320', cream: '#f7ebd1', red: '#b8392c', gold: '#e3a42f', green: '#2f5f4c', soft: '#8a6a55', pale: '#fff8e6' };
export const INK: Color = C.ink, BOLD = false, SHADE: Color = '#2a1714';
export const NOTE = { y: 300, width: 470, size: 24, color: C.pale };
export const ON: Record<string, Color> = { main: C.pale, side: C.ink, quiet: C.ink, strip: C.pale, picked: C.pale };
const flat = (color: string, border: string, width = 4, radius = 20, edge = 0, edgeColor = '#3b2320') => ({ color, color2: color, radius, border: { color: border, width }, edge, edgeColor, gloss: 0, highlight: 0 });
export const STYLE: SkinStyle = { font: 'text', panels: {
  paper: flat('#f7ebd1', '#b8392c', 6, 26), main: flat('#b8392c', '#7f2220', 3, 24, 7, '#5c1816'), side: flat('#efd6a0', '#c08a35', 3, 22, 6, '#9a6a28'), quiet: flat('#ecdcb8', '#d2ba8b', 2, 18), row: flat('#fff8e6', '#e0c795', 3, 18), picked: flat('#2f5f4c', '#1e4033', 3, 18), strip: flat('#3b2320f2', '#e3a42f', 3, 18), pick: flat('#ffffff00', '#e3a42f', 7, 26), bar: flat('#f7ebd1f5', '#b8392c', 4, 20), track: flat('#d9bf8c', '#d9bf8c', 0, 5), done: flat('#2f5f4c', '#2f5f4c', 0, 5),
} };
export interface Store { at: number; coins: number; own: ToolId[]; ring: RingId; best: number[]; clean: number[]; flag: number; skies: boolean; sky: number; steady: boolean; turned: boolean; hints: string[]; ended: boolean }
export const load = (ctx: Ctx): Store => ({ at: 0, coins: 0, own: [], ring: 'bucket', best: [], clean: [], flag: 0, skies: false, sky: 0, steady: false, turned: false, hints: [], ended: false, ...ctx.save.get<Partial<Store>>('street', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('street', s);
