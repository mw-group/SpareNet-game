// What is remembered: shells of each night, oil, what was bought, the long nights.
import type { Ctx } from '../../../engine/api/core';
import { NIGHTS, SEAS, type Owned, type SeaKind } from './nights';

/** `shells`: bit 1 enough boats, 2 all of them, 4 nobody woken. */
export interface Memory { shells: Record<string, number>; best: Record<string, number>; tries: Record<string, number>; oil: number; own: Owned; long: Record<string, { boats: number; score: number }>; music: boolean; left: boolean; told: boolean; last: number }
const PLAIN: Memory = { shells: {}, best: {}, tries: {}, oil: 0, own: { turn: 0, wick: 0, horn: 0 }, long: {}, music: true, left: false, told: false, last: 0 };
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...(JSON.parse(JSON.stringify(PLAIN)) as Memory), ...ctx.save.get<Partial<Memory>>('light', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('light', memory(ctx)); }
export const bits = (n = 0): number => (n & 1) + ((n >> 1) & 1) + ((n >> 2) & 1);
export const won = (m: Memory, i: number): boolean => !!((m.shells[i] ?? 0) & 1);
export const isOpen = (m: Memory, i: number): boolean => i === 0 || won(m, i - 1);
export const allWon = (m: Memory): boolean => NIGHTS.every((_, i) => won(m, i));
/** The first night not yet won, or -1. */
export const nextNight = (m: Memory): number => NIGHTS.findIndex((_, i) => !won(m, i));
/** Every week another sea is pointed out. */
export const seaOfWeek = (): SeaKind => SEAS[Math.floor((Date.now() / 86400000 - 4) / 7) % SEAS.length];
