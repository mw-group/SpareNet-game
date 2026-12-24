// What is remembered between visits.
import type { Ctx } from '../../../engine/api/core';
import { FOLKS, START, empty, type Folk, type Town } from './village';

export interface Story { town: Town; basket: string[]; coins: number; /** Index of the nail in NAIL. */ nail: number; day: number; /** Steps finished; 14 when the lighthouse is lit. */ step: number; /** Days in a row without the bell, and whether it rang today. */ quiet: number; rang: boolean; wishes: Folk[]; all: boolean; /** Weight of the guests of this day; how often they left a charm. */ guest: number; guests: number; /** First day with a stage. */ showFrom: number }
export interface Kept { story: Story; second: { town: Town; basket: string[] }; solved: number[]; tips: string[]; sound: boolean }
export const newStory = (): Story => ({ town: empty(1), basket: ['hut1', 'bread'], coins: START - 90, nail: 0, day: 0, step: 0, quiet: 0, rang: false, wishes: [], all: false, guest: 0, guests: 0, showFrom: -1 });
/** The second nail: every house, eighteen people, six beams, a few stones. */
export function newSecond(): Kept['second'] { const town = empty(6); FOLKS.forEach((f, i) => { town.home[f] = 1 + (i % 7); }); return { town, basket: ['hut1', 'hut2', 'hut3', 'hut4', 'hut5', 'hut6', 'hut7', 'bread', 'water', 'garden', 'garden2', 'hen', 'hen2', 'tailor', 'tea', 'school', 'post', 'bell', 'mill', 'bath', 'stage', 'light', 's1-1', 's1-2', 's2-1', 's2-2', 's3-1', 's3-2'] }; }
export const fresh2 = (): Kept => ({ story: newStory(), second: newSecond(), solved: [], tips: [], sound: true });
export function load(ctx: Ctx): Kept { const k = { ...fresh2(), ...ctx.save.get<Partial<Kept>>('village', {}) }; k.story = { ...newStory(), ...k.story }; return k; }
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('village', k);
export const lit = (k: Kept): boolean => k.story.step >= 14;
