// Hand-Me-Downs: sizes, layers, plates and the saved state. Engraved cards of 1900: dark green, gold, ivory.
import type { Color, Ctx } from '../../../engine/api/core';
import type { SkinStyle } from '../../../engine/api/skin';
import type { Game } from './cards';

export const W = 960, H = 540;
export const LAYER = { back: -60, win: -40, seat: -20, table: 0, hand: 20, up: 60, hud: 100, talk: 130, note: 210, shade: 300, sheet: 302, text: 306 };
export const C = { ink: '#1d3a30', deep: '#16302a', gold: '#8a6422', red: '#ae4a1c', blue: '#2a5682', moss: '#3d6b3a', plum: '#6a3f76', ivory: '#fbf4e0', soft: '#5c6a5c' };
export const INK: Color = C.ink, BOLD = true, SHADE: Color = '#0f231d';
export const NOTE = { y: -96, width: 560, size: 23, color: C.ivory };
export const ON: Record<string, Color> = { main: C.ivory, side: C.ink, quiet: C.ink, strip: C.ivory, picked: C.ivory };
const flat = (color: string, border: string, width = 3, radius = 12, edge = 0, edgeColor = '#0f231d') => ({ color, color2: color, radius, border: { color: border, width }, edge, edgeColor, gloss: 0, highlight: 0 });
export const STYLE: SkinStyle = { font: 'text', panels: {
  paper: flat('#f7eed8', '#bd9444', 5, 22), main: flat('#b5552a', '#e2c477', 4, 24, 5), side: flat('#fbf4e0', '#1d3a30', 3, 20, 4), quiet: flat('#e9dcb9', '#a8925c', 2, 14), row: flat('#fbf4e0', '#bd9444', 2, 14), picked: flat('#2b5444', '#e2c477', 3, 14), strip: flat('#16302af0', '#e2c477', 2, 20), pick: flat('#ffffff00', '#e0a234', 6, 24), bar: flat('#f7eed8', '#bd9444', 3, 18), mine: flat('#fdf3cf', '#e0a234', 5, 18), closed: flat('#cfc7a8', '#9a9474', 2, 14), talk: flat('#fdf8e8', '#1d3a30', 2, 16),
} };
export interface Snap { g: Game; mine: number[] }
export interface Running { i: number; odd: number; g: Game; snaps: Snap[]; from: number[]; story: [number, number, number] | null }
export interface Store { won: number[]; lost: number[]; tops: number[]; coin: number; gifts: number[]; back: number; backs: number[]; lesson: boolean; deal: number; game: Running | null; week: Record<string, number>; start: number; kind: boolean; met: number[] }
export const load = (ctx: Ctx): Store => ({ won: [], lost: [], tops: [], coin: 0, gifts: [], back: 0, backs: [0], lesson: false, deal: 0, game: null, week: {}, start: 0, kind: false, met: [], ...ctx.save.get<Partial<Store>>('handmedowns', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('handmedowns', s);
export const TABLES = 14;
/** The table to sit at next: the first one never won. */
export const ahead = (s: Store): number => { for (let i = 0; i < TABLES; i++) if (!s.won[i]) return i; return TABLES - 1; };
export const opened = (s: Store, i: number): boolean => i === 0 || !!s.won[i - 1];
/** Best in every season of this table at one time or another. */
export const whole = (s: Store, i: number): boolean => s.tops[i] === (i > 1 ? 15 : [3, 7][i]);
