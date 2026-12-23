// All words of the game, in three languages, each written by itself: words-zh.ts, words-ja.ts and words-en.ts.
import type { Ctx } from '../../../engine/api/core';
import type { Bug, Device } from './rules';
import { EN } from './words-en';
import { JA } from './words-ja';
import { ZH } from './words-zh';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }
/** A text may hold three: for a finger | for keys | for a gamepad. */
export function pick(ctx: Ctx, text: string): string { const all = text.split('|'); return all[{ touch: 0, keys: 1, pad: 2 }[ctx.input.device]] ?? all[1] ?? all[0]; }

export interface Words {
  title: string; subtitle: string; start: string; two: string; online: string; rank: string; back: string;
  hills: string; hill: string; hard: [string, string, string]; wave: string; last: string; begin: string; call: string; calm: string;
  pause: string; resume: string; retry: string; next: string; home: string; won: string; lost: string; lostWhy: string; kept: string; washed: string; end: string;
  build: string; better: string; sell: string; top: string; poor: string; twoHint: string;
  devices: Record<Device, [name: string, does: string]>;
  bugs: Record<Bug, [name: string, how: string]>;
  hints: { sides: string; gate: string; wash: string; field: string; pad: string; pond: string; dry: string; jam: string };
  goesOn: string; leave: string; toRoom: string;
  create: string; join: string; code: string; share: string; connecting: string; waiting: string; host: string; ready: string; notReady: string; sayReady: string; allReady: string; someWait: string; hostStarts: string; broken: string; again: string; left: string; you: string; player: string;
  troubles: Record<string, string>;
}
export const TEXT: Record<Lang, Words> = { zh: ZH, ja: JA, en: EN };
