// The Unfallen Snow: the game as it is saved, and what is worked out from it.

import type { Ctx } from '../../../engine/api/core';
import { GOODS } from './goods';
import { levelOf, type Gear, type HeroId, type Member } from './rules';

export interface Game {
  place: string; x: number; chapter: number;
  party: HeroId[];
  gear: Record<string, Gear>;
  bag: Record<string, number>;
  coins: number; xp: number;
  flags: Record<string, 1>;
  /** What to do next, in all three languages. */
  goal: [string, string, string] | null;
  /** 0 gentle, 1 normal, 2 harsh. */
  force: number;
}
export const FORCE = [0.7, 1, 1.3];
const START: Record<HeroId, Gear> = {
  iori: { weapon: 'needle1', coat: 'coat1', charm: '' }, doran: { weapon: 'mallet1', coat: 'coat1', charm: '' },
  piri: { weapon: 'spool1', coat: 'coat1', charm: '' }, pell: { weapon: 'stamp1', coat: 'coat1', charm: '' },
};

export const newGame = (place: string, x: number): Game => ({
  place: place, x: x, chapter: 1, party: ['iori'], gear: JSON.parse(JSON.stringify(START)) as Record<string, Gear>, bag: { needle1: 1, coat1: 1 }, coins: 15, xp: 0, flags: {}, goal: null, force: 1,
});
export const has = (g: Game, flag: string): boolean => !!g.flags[flag];
export const level = (g: Game): number => levelOf(g.xp);
export const members = (g: Game): Member[] => g.party.map((id) => ({ id: id, gear: g.gear[id] }));
export function put(g: Game, name: string, n = 1): void {
  g.bag[name] = (g.bag[name] ?? 0) + n;
  if (g.bag[name] <= 0) delete g.bag[name];
}
export const things = (g: Game, kind: string): string[] => Object.keys(g.bag).filter((n) => GOODS[n]?.kind === kind);
/** While an event runs nothing is written down, so that it is never saved half done. */
export const event = { on: false };
export function save(ctx: Ctx, g: Game): void { if (!event.on) ctx.save.set('game', g); }
export const load = (ctx: Ctx): Game | null => ctx.save.get<Game | null>('game', null);

/** How texts are shown; kept apart from the story so far. */
export interface Taste { speed: number; fast: number; force: number }
export const taste = (ctx: Ctx): Taste => ({ speed: 1, fast: 1, force: 1, ...ctx.save.get<Partial<Taste>>('taste', {}) });
