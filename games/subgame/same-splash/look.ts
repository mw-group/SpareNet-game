// One Splash: sizes, layers, plates and the saved state. Glazed enamel in cream, coral and deep aqua.
import type { Color, Ctx } from '../../../engine/api/core';
import type { SkinStyle } from '../../../engine/api/skin';
import { MOVES, START } from './dive';

export const W = 540, H = 960;
export const LAYER = { back: -60, wall: -50, tower: -20, diver: 10, water: 40, splash: 50, hud: 200, note: 210, shade: 300, sheet: 302, text: 306 };
export const C = { ink: '#22424a', cream: '#fbf1dc', coral: '#ee7a5c', dark: '#b9482f', deep: '#1f6f78', aqua: '#6cc3bd', gold: '#f0b64a', soft: '#68827f', navy: '#4b4f91', white: '#fffaf0' };
export const INK: Color = C.ink, BOLD = false, SHADE: Color = '#123038';
export const NOTE = { y: 262, width: 460, size: 24, color: C.white };
export const ON: Record<string, Color> = { main: C.white, side: C.ink, quiet: C.ink, strip: C.white, picked: C.white };
const flat = (color: string, color2: string, border: string, width = 4, radius = 18, edge = 0, edgeColor = '#b9482f') => ({ color, color2, radius, border: { color: border, width }, edge, edgeColor, gloss: 0, highlight: 0.25 });
export const STYLE: SkinStyle = { font: 'text', panels: {
  paper: flat('#fdf6e6', '#f6e7c6', '#1f6f78', 5, 30), main: flat('#f28b6c', '#e76f50', '#fffaf0', 4, 30, 7), side: flat('#fffaf0', '#f3e6c8', '#1f6f78', 3, 26, 6, '#1f6f78'), quiet: flat('#e3efe6', '#cfe4dd', '#8dbdb6', 2, 18), row: flat('#fffdf6', '#fbf3df', '#cdb98d', 2, 16), picked: flat('#2a808a', '#1f6f78', '#174f57', 2, 18), strip: flat('#1f6f78f4', '#195c64f4', '#fffaf0', 3, 20), pick: flat('#ffffff00', '#ffffff00', '#f0b64a', 7, 30), bar: flat('#fdf6e6f2', '#f6e7c6f2', '#1f6f78', 3, 20), closed: flat('#d6e3dc', '#cbdbd3', '#a9c4bb', 2, 16),
} };
export interface Store { at: number; best: number[]; open: number[]; stamps: number[]; avg: number[]; runs: number[]; medals: number[]; caps: [number, number]; pool: number; last: number[]; lesson: boolean; flip: boolean; turns: boolean; own: { h: number; n: number; back: boolean }[]; ownBest: number }
export const load = (ctx: Ctx): Store => ({ at: 0, best: [], open: [...START], stamps: MOVES.map(() => 0), avg: MOVES.map(() => 0), runs: MOVES.map(() => 0), medals: [], caps: [0, 0], pool: 0, last: [...START], lesson: false, flip: false, turns: false, own: [{ h: 1, n: 1.5, back: true }, { h: 2, n: 2.5, back: false }, { h: 3, n: 3.5, back: true }], ownBest: 0, ...ctx.save.get<Partial<Store>>('pool', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('pool', s);
