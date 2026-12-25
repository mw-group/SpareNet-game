// Fold and Meet: sizes, layers, plates and the saved state. Cut paper with straight corners, ink and vermilion.
import type { Color, Ctx } from '../../../engine/api/core';
import type { SkinStyle } from '../../../engine/api/skin';
import type { Kind, Turn } from './cloth';

export const W = 540, H = 960, CELL = 82, BY = 96;
export const LAYER = { back: -60, cloth: 0, ground: 2, bug: 6, flap: 30, sign: 50, drag: 80, hud: 200, note: 210, shade: 300, sheet: 302, text: 306 };
export const C = { ink: '#2c2b30', red: '#c9452f', dark: '#96301f', indigo: '#2f4b73', gold: '#b9812a', pine: '#3f6140', soft: '#7a7264', white: '#fffaf0' };
export const INK: Color = C.ink, BOLD = false, SHADE: Color = '#1c1a20';
export const NOTE = { y: -424, width: 470, size: 24, color: C.white };
export const ON: Record<string, Color> = { main: C.white, side: C.ink, quiet: C.ink, strip: C.white, picked: C.white };
const flat = (color: string, color2: string, border: string, width = 3, radius = 5, edge = 0, edgeColor = '#96301f') => ({ color, color2, radius, border: { color: border, width }, edge, edgeColor, gloss: 0, highlight: 0.2 });
export const STYLE: SkinStyle = { font: 'text', panels: {
  paper: flat('#fbf4e4', '#f4e8cd', '#2c2b30', 3, 8), main: flat('#d4543c', '#c23f2a', '#7d2517', 3, 8, 6), side: flat('#fffaf0', '#f3e7cb', '#2c2b30', 2, 6, 5, '#8d8370'), quiet: flat('#ece3cd', '#e2d6ba', '#b6a88a', 2, 5), row: flat('#fffaf0', '#f8efda', '#c9b994', 2, 5), picked: flat('#3a5a87', '#2f4b73', '#1d3250', 2, 5), strip: flat('#2c2b30f2', '#232228f2', '#d9a441', 2, 6), pick: flat('#ffffff00', '#ffffff00', '#d9a441', 6, 10), bar: flat('#fbf4e4f4', '#f4e8cdf4', '#2c2b30', 2, 6), closed: flat('#d9d0ba', '#cfc5ac', '#b9ad90', 2, 5), mine: flat('#fbf4e4', '#f4e0b4', '#c9452f', 4, 6),
} };
export interface Game { i: number; kinds: Kind[]; first: 0 | 1; turns: Turn[] }
export interface Store { won: number[]; lost: number[]; plain: number[]; sugar: number; owned: Kind[]; on: Kind[]; back: number; trim: number; trims: number[]; lesson: boolean; next: 0 | 1; game: Game | null; solved: number[]; start: number }
export const load = (ctx: Ctx): Store => ({ won: [], lost: [], plain: [], sugar: 0, owned: [], on: [], back: -1, trim: 0, trims: [0], lesson: false, next: 0, game: null, solved: [], start: 0, ...ctx.save.get<Partial<Store>>('cloth', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('cloth', s);
/** The player to meet next: the first one on the road who was never beaten, on a cloth that is open. */
export const ahead = (s: Store): number => { for (let i = 0; i < 18; i++) if (!s.won[i]) return i; return 17; };
export const opened = (s: Store, cloth: number): boolean => cloth === 0 || !!s.won[cloth * 2 - 2];
