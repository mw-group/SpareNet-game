// One Thing Apart: put the musicians into a line in which two neighbours differ by exactly one thing.
//
// rules.ts    who may stand beside whom, joining pieces, all orders, the short codes
// parades.ts  the 28 parades and the prices; check.mjs proves them all
// men.ts      a musician as he is seen; play.ts the square and the street; march.ts the parade walks and plays
// tune.ts     what everybody plays; notes.mjs works out the notes; sounds.ts every sound
// rooms.ts    title, town, tune book, the last night, a parade of one's own; pieces.ts help
// brush.ts    the painter; art.ts every picture by name (a file of that name in assets/ replaces it, files.mjs)
// words.ts    every word in English, Japanese and Chinese; progress.ts what is saved

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { playScene } from './play';
import { bookScene, endScene, ownScene, titleScene, townScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' }, town: { enter: townScene as (ctx: Ctx) => void, controls: 'none' }, book: { enter: bookScene as (ctx: Ctx) => void, controls: 'none' },
    play: { enter: playScene as (ctx: Ctx) => void, controls: 'none' }, end: { enter: endScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' },
  },
});
