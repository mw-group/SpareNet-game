// What is remembered: the tower under way, what the keeper left, the yard, and how often no tea was spilled at either end.
import type { Ctx } from '../../../engine/api/core';
import { start, STOREYS, type Gear, type Work } from './hook';

export type Role = 'drive' | 'rig' | 'duo';
export interface Tower { work: Work; gear: Gear; money: number; tides: number; clock: number; parts: number; cups: number }
export interface Memory { role: Role | ''; tower: Tower | null; best: number[]; built: number; lit: number; dark: boolean; yard: { kind: string; x: number; y: number }[]; seen: string[]; count: { drive: [number, number]; rig: [number, number] } }
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...{ role: '', tower: null, best: STOREYS.map(() => -1), built: 0, lit: 0, dark: false, yard: [], seen: [], count: { drive: [0, 0], rig: [0, 0] } }, ...ctx.save.get<Partial<Memory>>('tower', {}) }) as Memory; }
export function keep(ctx: Ctx): void { ctx.save.set('tower', memory(ctx)); }
/** Whether something was explained before; with `set` it is from now on. */
export function seen(ctx: Ctx, key: string, set = false): boolean { const m = memory(ctx), was = m.seen.includes(key); if (set && !was) { m.seen.push(key); keep(ctx); } return was; }
/** Another tower begins with the footing stones; everything won before stays. */
export function found(ctx: Ctx): Tower { const m = memory(ctx); m.tower = { work: start(0), gear: { winch: 0, wrench: 0, trolley: 0 }, money: 0, tides: 1, clock: 0, parts: 0, cups: 0 }; m.dark = false; keep(ctx); return m.tower; }
