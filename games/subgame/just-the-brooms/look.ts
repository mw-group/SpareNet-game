// Just the Brooms: sizes, layers, plates and the saved state. Six yarns: charcoal, cream, berry, ice blue, deep blue, rose.
import type { Color, Ctx } from '../../../engine/api/core';
import type { SkinStyle } from '../../../engine/api/skin';
import type { Call, Stone } from './stone';

export const W = 960, H = 540;
/** The middle of the sheet on the screen. */
export const MID = -22;
export const LAYER = { back: -200, ice: -100, line: -90, track: -80, mark: -20, stone: 0, man: 20, board: 60, crowd: 58, small: 120, hud: 200, note: 210, shade: 300, sheet: 302, text: 306 };
export const C = { ink: '#2b313c', cream: '#f6ecdb', white: '#fffaf0', berry: '#b52a4a', deep: '#2f5d78', ice: '#b9d6e3', soft: '#5b6572', rose: '#e6a5ae' };
export const INK: Color = C.ink, BOLD = false, SHADE: Color = '#1c212a';
export const NOTE = { y: -236, width: 760, size: 24, color: C.white };
export const ON: Record<string, Color> = { main: C.white, side: C.ink, quiet: C.ink, strip: C.white, picked: C.white, closed: C.soft };
const flat = (color: string, border: string, width = 4, radius = 8, edge = 0, edgeColor = '#1c212a') => ({ color, color2: color, radius, border: { color: border, width }, edge, edgeColor, gloss: 0, highlight: 0 });
export const STYLE: SkinStyle = { font: 'text', panels: {
  paper: flat('#f6ecdb', '#b52a4a', 7, 14), main: flat('#b52a4a', '#f6ecdb', 4, 12, 7, '#701a30'), side: flat('#fffaf0', '#2b313c', 4, 10, 5, '#8a949f'), quiet: flat('#e7dcc8', '#8a949f', 3, 8), row: flat('#fffaf0', '#8a949f', 3, 8), picked: flat('#2f5d78', '#1c3a4c', 4, 8), strip: flat('#2b313cf2', '#f6ecdb', 3, 10), pick: flat('#ffffff00', '#e38a1e', 7, 12), bar: flat('#fffaf0', '#2b313c', 4, 10), closed: flat('#d5cdbf', '#a9a69e', 3, 8), small: flat('#edf4f6', '#2b313c', 4, 6), us: flat('#b52a4a', '#f6ecdb', 3, 8), them: flat('#2b313c', '#f6ecdb', 3, 8),
} };
/** The stone that cost most: how it was thrown, what was swept, what would have been best. */
export interface Dear { l: Stone[]; v: number; a: number; spin: number; swept: [number, number, number][]; best: [number, number]; loss: number; call: Call }
export interface Game { i: number; two: boolean; seed: number; ends: number[]; last: 0 | 1; k: number; l: Stone[]; hold: number; dear: Dear | null }
/** One season: matches won and lost, the captain's trust, rows on the handle. */
export interface Season { won: number[]; lost: number[]; trust: number; cut: number[]; game: Game | null }
export interface Store { solo: Season; two: Season; lesson: boolean; rub: boolean; hat: number; met: boolean; seen: string[]; daily: { day: number; got: number; best: number } | null; days: number }
const season = (): Season => ({ won: [], lost: [], trust: 0, cut: [], game: null });
export const load = (ctx: Ctx): Store => ({ solo: season(), two: season(), lesson: false, rub: false, hat: 0, met: false, seen: [], daily: null, days: 0, ...ctx.save.get<Partial<Store>>('brooms', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('brooms', s);
export const ahead = (s: Season): number => { for (let i = 0; i < 10; i++) if (!s.won[i]) return i; return 9; };
export const cuts = (s: Season): number => s.cut.filter(Boolean).length;
export const hats = (s: Store): number => 1 + Math.max(s.solo.won.filter(Boolean).length, s.two.won.filter(Boolean).length);
