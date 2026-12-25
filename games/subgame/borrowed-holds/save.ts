// What stays: how far, how strong, the climb that was left half way.
import type { Ctx } from '../../../engine/api/core';
import type { Game, Trick } from './rules';
import { load, store } from './ui';

export interface Run { n: number; k: number; g: Game; undo: number; back: Game[] }
/** A wall of one's own: `x, y, kind` on the grid. */
export interface Own { holds: [x: number, y: number, kind: number][]; ok: boolean }
export interface Save { begun: boolean; beaten: number; lv: number; cash: number; played: number[]; climbs: number; slips: number; tricks: Trick[]; seen: string[]; run: Run | null; solved: boolean[]; own: Own[]; ended: boolean; clock: boolean }
export const FRESH: Save = { begun: false, beaten: 0, lv: 0, cash: 0, played: Array.from({ length: 12 }, () => 0), climbs: 0, slips: 0, tricks: [], seen: [], run: null, solved: Array.from({ length: 40 }, () => false), own: Array.from({ length: 3 }, () => ({ holds: [], ok: false })), ended: false, clock: false };
export const open = (ctx: Ctx): Save => load(ctx, FRESH);
export const keep = (ctx: Ctx, k: Save): void => store(ctx, k);
