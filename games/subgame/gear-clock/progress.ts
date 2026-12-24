// The Gear and Clock Shop, what is saved, and what the clocks on the wall show.
import type { Ctx } from '../../../engine/api/core';
export interface Progress { done: number; coins: number; /** Level of loupe, tray, chalk, cushion. */ tools: number[]; winds: Record<string, number>; clean: number[]; tasks: number[]; week: number; ended: boolean; told: string[] }
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { done: p.done ?? 0, coins: p.coins ?? 0, tools: p.tools ?? [0, 0, 0, 0], winds: p.winds ?? {}, clean: p.clean ?? [], tasks: p.tasks ?? [], week: p.week ?? 0, ended: p.ended ?? false, told: p.told ?? [] }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
const PRICE = [18, 28, 40, 54, 70, 88, 108, 130];
export const price = (p: Progress): number => PRICE[p.tools.reduce((a, b) => a + b, 0)] ?? 0;
export const canBuy = (p: Progress): boolean => price(p) > 0 && p.coins >= price(p);
export const wage = (n: number): number => 18 + 4 * n;
export const thisWeek = (): number => Math.floor((Date.now() / 864e5 + 3) / 7);
/** Where the hands of a clock on the wall stand, in rounds from the top; the first carries the figure. */
export function now(id: string): number[] {
  const d = new Date(), ms = d.getTime(), s = d.getSeconds() + d.getMilliseconds() / 1000, m = d.getMinutes() + s / 60, h = d.getHours() + m / 60, day = d.getDay() + h / 24, days = (ms - d.getTimezoneOffset() * 6e4) / 864e5, year = d.getFullYear(), long = (new Date(year + 1, 0, 1).getTime() - new Date(year, 0, 1).getTime());
  switch (id) { case 'frog': return [h / 12]; case 'snail': return [m / 60]; case 'mill': return [s / 60]; case 'record': return [(ms / 9000) % 1]; case 'shift': return [(h % 6) / 6]; case 'station': return [h / 12, m / 60]; case 'cricket': return [m / 60, s / 60]; case 'ferry': return [(ms / 44.7e6) % 1]; case 'moon': return [(((ms - 947182440000) / 864e5) % 29.530589) / 29.530589]; case 'animals': return [s / 60]; case 'smiths': return [((ms / 1000) % 24) / 24]; case 'week': return [day / 7]; case 'mail': return [((days + 4) % 14) / 14]; case 'tea': return [(h * 7 / 24) % 1]; case 'sun': return [(ms - new Date(year, 0, 1).getTime()) / long]; default: return [(ms / 14000) % 1]; }
}
