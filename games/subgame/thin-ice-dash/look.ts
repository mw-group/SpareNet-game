// Thin Ice: sizes, layers, plates and the saved state. Wax crayon on pale grey-blue paper: ice white, apricot, holly green.
import type { Color, Ctx } from '../../../engine/api/core';
import type { SkinStyle } from '../../../engine/api/skin';
import type { Kind } from './ice';

export const W = 540, H = 960;
/** A cell on the screen, and the height of the row the camera looks at. */
export const CW = 68, CH = 61, BASE = -178;
export const LAYER = { back: -200, ice: -100, over: -90, bank: -80, far: 120, hud: 200, note: 210, shade: 300, sheet: 302, text: 306 };
export const C = { ink: '#26323c', soft: '#5f7280', white: '#fbfdfd', paper: '#d5e0e8', holly: '#22664a', apricot: '#e8904a', berry: '#c23f3a', deep: '#23405f' };
export const SCARF = ['#c8413b', '#2f7f5a', '#e0a126', '#7a5bb0', '#3b3f46', '#e07f9c'];
/** How much slower than the plan everything runs on the screen, so that thumbs keep up. */
export const PACE = 0.85;
export const INK: Color = C.ink, BOLD = false, SHADE: Color = '#16222c';
export const NOTE = { y: 346, width: 470, size: 24, color: C.white };
export const ON: Record<string, Color> = { main: C.white, side: C.ink, quiet: C.ink, strip: C.white, picked: C.white };
const flat = (color: string, color2: string, border: string, width = 4, radius = 16, edge = 0, edgeColor = '#26323c') => ({ color, color2, radius, border: { color: border, width }, edge, edgeColor, gloss: 0, highlight: 0 });
export const STYLE: SkinStyle = { font: 'text', panels: {
  paper: flat('#f4f8fa', '#e6eef3', '#26323c', 4, 26), main: flat('#2b7a59', '#22664a', '#173f30', 4, 30, 7, '#173f30'), side: flat('#fbfdfd', '#e6eff4', '#26323c', 3, 22, 5, '#8aa2b2'), quiet: flat('#d5e0e8', '#c6d5df', '#7f95a4', 3, 16), row: flat('#fbfdfd', '#f0f5f8', '#8aa2b2', 3, 16), picked: flat('#f0a765', '#e8904a', '#8c4d1c', 4, 16), strip: flat('#26323cf4', '#26323cf4', '#fbfdfd', 3, 22), pick: flat('#ffffff00', '#ffffff00', '#e8904a', 7, 26), bar: flat('#fbfdfd', '#e9f1f5', '#26323c', 4, 24), closed: flat('#bccbd6', '#b1c2ce', '#8aa2b2', 3, 16), track: flat('#b9cbd8', '#b9cbd8', '#26323c', 2, 6),
} };
export interface Store {
  fish: number; leaps: number; have: number[]; kind: Kind;
  /** For every lake: crossings, a dry crossing, best time, failures in a row. */
  done: number[]; dry: number[]; best: number[]; lost: number[];
  /** For every animal: which lakes it has crossed. */
  by: number[][]; pond: boolean; seen: string[]; cups: number;
  daily: { day: number; time: number; kind: Kind; leaps: number; steps: string } | null; days: number;
  /** Animals of the people at one machine. */
  pals: Kind[]; many: number;
}
export const load = (ctx: Ctx): Store => ({ fish: 0, leaps: 2, have: [1, 0, 0, 1, 0], kind: 0, done: [], dry: [], best: [], lost: [], by: [[], [], [], [], []], pond: false, seen: [], cups: 0, daily: null, days: 0, pals: [0, 2, 3, 4], many: 2, ...ctx.save.get<Partial<Store>>('thinice', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('thinice', s);
export const ahead = (s: Store): number => { for (let i = 0; i < 16; i++) if (!s.done[i]) return i; return 15; };
/** What an animal wears: one thing after each of lakes 4, 8, 12 and 16. */
export const wears = (s: Store, k: Kind): number[] => [0, 1, 2, 3].filter((n) => s.by[k]?.[n * 4 + 3]);
