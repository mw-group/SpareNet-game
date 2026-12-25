// Mind the Ladder: sizes, layers, the slant of the street, plates and the saved state. An old cartoon in cream and ink;
// the ladder is the only red thing, the left man is teal and square, the right man mustard and round.
import type { Color, Ctx } from '../../../engine/api/core';
import type { SkinStyle } from '../../../engine/api/skin';

export const W = 540, H = 960;
/** The slanting view: a lane at distance z is F / z wide and lies EYE lanes under the horizon; the men run at Z0, things come at V lanes a second. */
export const F = 476, Z0 = 7, EYE = 7.65, HORIZON = 285, V = 5;
export const wide = (z: number): number => F / z;
export const rowY = (z: number): number => HORIZON - EYE * wide(z);
export const LAYER = { back: -200, road: -150, mark: -100, hud: 200, note: 210, film: 260, shade: 300, sheet: 302, text: 306 };
export const C = { ink: '#211c19', paper: '#f3e8cd', soft: '#7b7164', white: '#fffaf0', teal: '#3f7f7b', gold: '#b87f1c', red: '#d63a24' };
export const INK: Color = C.ink, BOLD = false, SHADE: Color = '#171310';
export const NOTE = { y: 330, width: 470, size: 24, color: C.white };
export const ON: Record<string, Color> = { main: C.paper, side: C.ink, quiet: C.ink, strip: C.white, picked: C.white };
const flat = (color: string, color2: string, border: string, width = 4, radius = 16, edge = 0, edgeColor = '#211c19') => ({ color, color2, radius, border: { color: border, width }, edge, edgeColor, gloss: 0, highlight: 0 });
export const STYLE: SkinStyle = { font: 'text', panels: {
  paper: flat('#f6ecd4', '#eee0c0', '#211c19', 5, 22), main: flat('#322b26', '#211c19', '#f3e8cd', 3, 26, 7, '#8f8677'), side: flat('#fffaf0', '#efe3c8', '#211c19', 4, 20, 5), quiet: flat('#e4d8bc', '#d9ccae', '#8f8677', 3, 14), row: flat('#fffaf0', '#f6ecd6', '#8f8677', 3, 14), picked: flat('#4b8f8a', '#3f7f7b', '#211c19', 4, 14), strip: flat('#211c19f4', '#211c19f4', '#f3e8cd', 3, 20), pick: flat('#ffffff00', '#ffffff00', '#d9a441', 7, 22), bar: flat('#f6ecd4', '#eee0c0', '#211c19', 4, 20), closed: flat('#cfc3a8', '#c4b799', '#a39880', 3, 14), track: flat('#cfc3a8', '#cfc3a8', '#211c19', 2, 6),
} };
export interface Store { /** Runs, best number of bumps, stamps, without help, fewest lanes, failures in a row. */ done: number[]; hits: number[]; stamp: number[]; bare: number[]; least: number[]; lost: number[]; off: number[][]; duo: boolean; one: boolean; seen: string[]; rush: number[]; start: number }
export const load = (ctx: Ctx): Store => ({ done: [], hits: [], stamp: [], bare: [], least: [], lost: [], off: [], duo: false, one: false, seen: [], rush: [], start: 0, ...ctx.save.get<Partial<Store>>('ladder', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('ladder', s);
export const ahead = (s: Store): number => { for (let i = 0; i < 16; i++) if (!s.done[i]) return i; return 15; };
