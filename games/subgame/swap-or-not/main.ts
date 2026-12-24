// Swap or Not: pairs of socks fall into two drawers; one button swaps left and right; what is left stays until tomorrow.
//
// rules.ts    the pairs, the drawers, runs, the collapse, the hint; loads.ts the fixed socks of 42 days; check.mjs proves every day
// play.ts     one day at the dryer; rooms.ts title, calendar, closing time; pieces.ts help and which socks a season uses
// brush.ts    the painter; art.ts every picture by name (a file of that name in assets/ replaces it, files.mjs)
// words.ts    every word in English, Japanese and Chinese; sounds.ts every sound; progress.ts what is saved

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { playScene } from './play';
import { calendarScene, endScene, titleScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, calendar: { enter: calendarScene as (ctx: Ctx) => void, controls: 'none' }, play: { enter: playScene as (ctx: Ctx) => void, controls: 'none' }, end: { enter: endScene as (ctx: Ctx) => void, controls: 'none' } },
});
