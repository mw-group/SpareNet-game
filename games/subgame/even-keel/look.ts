// Even Keel: sizes, layers, plates and the saved state. Block print: navy, orange, cream, white cuts.
import type { Color, Ctx } from '../../../engine/api/core';
import type { SkinStyle } from '../../../engine/api/skin';
import type { Kind, Move } from './keel';

export const W = 960, H = 540;
export const LAYER = { back: -60, sail: -10, hull: 0, box: 10, ring: 30, swell: 38, sea: 40, loose: 42, quay: 60, sign: 62, drag: 90, hud: 200, note: 210, shade: 300, sheet: 302, text: 306 };
export const C = { ink: '#1d3150', deep: '#132238', orange: '#c84f1d', rust: '#a63f18', cream: '#f1e3c6', white: '#fdf6e6', sea: '#33587c', ochre: '#eeb23a', pine: '#2f5a4b', soft: '#5f6b78' };
export const INK: Color = C.ink, BOLD = true, SHADE: Color = '#132238';
export const NOTE = { y: 172, width: 500, size: 23, color: C.white };
export const ON: Record<string, Color> = { main: C.white, side: C.ink, quiet: C.ink, strip: C.white, picked: C.white };
const flat = (color: string, border: string, width = 3, radius = 3, edge = 0, edgeColor = '#132238') => ({ color, color2: color, radius, border: { color: border, width }, edge, edgeColor, gloss: 0, highlight: 0 });
export const STYLE: SkinStyle = { font: 'text', panels: {
  paper: flat('#f6ebd2', '#1d3150', 5, 4), main: flat('#dd5f2b', '#132238', 4, 4, 6), side: flat('#fdf6e6', '#1d3150', 3, 4, 4), quiet: flat('#e7d8b8', '#1d3150', 2, 3), row: flat('#fdf6e6', '#1d3150', 2, 3), picked: flat('#33587c', '#132238', 3, 3), strip: flat('#132238f2', '#fdf6e6', 2, 4), pick: flat('#ffffff00', '#eeb23a', 7, 7), bar: flat('#fdf6e6', '#1d3150', 3, 4), closed: flat('#d3cbb4', '#8f927f', 2, 3), mine: flat('#fdf6e6', '#dd5f2b', 5, 4), other: flat('#fdf6e6', '#33587c', 5, 4),
} };
export interface Game { i: number; kinds: Kind[]; first: 0 | 1; waves: number[]; moves: Move[] }
export interface Store { won: number[]; lost: number[]; nail: number[]; coin: number; owned: Kind[]; on: Kind[]; sail: number; sails: number[]; lesson: boolean; next: 0 | 1; game: Game | null; solved: number[]; start: number }
export const load = (ctx: Ctx): Store => ({ won: [], lost: [], nail: [], coin: 0, owned: [], on: [], sail: 0, sails: [0], lesson: false, next: 0, game: null, solved: [], start: 0, ...ctx.save.get<Partial<Store>>('keel', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('keel', s);
/** The owner to meet next: the first one never beaten. */
export const ahead = (s: Store): number => { for (let i = 0; i < 16; i++) if (!s.won[i]) return i; return 15; };
export const opened = (s: Store, pier: number): boolean => pier === 0 || !!s.won[pier * 2 - 2];
