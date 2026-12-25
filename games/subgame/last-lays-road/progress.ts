// Last One Lays the Road, what is saved.
import type { Ctx } from '../../../engine/api/core';
import { NONE, PRICE, STAGES, type Block, type Card, type Kind, type Make, type Parts } from './race';
export interface Cup { stage: number; heat: number; make: Make; pts: number[]; road: Block[] }
export interface Progress { done: number; coins: number; parts: Parts; make: Make; paint: number; deck: Card[]; solved: number[]; said: number[]; byCar: number[]; roads: Kind[][]; told: string[]; tries: number; cup: Cup | null; ended: boolean; party: { people: number; makes: Make[]; rule: number; road: number } }
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { done: p.done ?? 0, coins: p.coins ?? 0, parts: { ...NONE, ...p.parts }, make: p.make ?? 3, paint: p.paint ?? 0, deck: p.deck ?? ['plank', 'ice', 'spring', 'mud', 'log', 'ramp'], solved: p.solved ?? [], said: p.said ?? [], byCar: p.byCar ?? [0, 0, 0, 0], roads: p.roads ?? [], told: p.told ?? [], tries: p.tries ?? 0, cup: p.cup ?? null, ended: p.ended ?? false, party: p.party ?? { people: 2, makes: [0, 1, 2, 3], rule: 0, road: 0 } }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
export const finished = (p: Progress): boolean => p.done >= STAGES.length;
export const PART = ['motor', 'wheel', 'leg', 'lamp'] as const;
export const cost = (p: Progress, k: keyof Parts): number => PRICE[k][p.parts[k]] ?? 0;
export const canBuy = (p: Progress): boolean => PART.some((k) => cost(p, k) > 0 && cost(p, k) <= p.coins);
/** Every block met so far. */
export const known = (p: Progress): Card[] => STAGES[Math.min(p.done, STAGES.length - 1)].cards;
/** From the eighth stop on everybody brings six blocks. */
export const OWN = 7;
export const PAINTS = 5;
export const paints = (p: Progress): number => 1 + Math.floor(p.solved.length / 6);
