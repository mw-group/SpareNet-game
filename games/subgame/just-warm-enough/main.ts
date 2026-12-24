// Just Warm Enough: pour cup into cup until the last one has exactly the degree a guest wants.
//
// rules.ts    cups, pouring, serving, the shares of a cup, the short codes
// tables.ts   the 24 tables and the prices; check.mjs proves them all
// board.ts    the table as it is seen; play.ts one table being poured and served
// rooms.ts    title, grove, shelf, ending, a table of one's own; pieces.ts music and help
// brush.ts    the painter; art.ts every picture by name (a file of that name in assets/ replaces it, files.mjs)
// words.ts    every word in English, Japanese and Chinese; sounds.ts every sound; progress.ts what is saved

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { playScene } from './play';
import { endScene, ownScene, shelfScene, titleScene, woodScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' }, wood: { enter: woodScene, controls: 'none' }, shelf: { enter: shelfScene, controls: 'none' },
    play: { enter: playScene as (ctx: Ctx) => void, controls: 'none' }, end: { enter: endScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' },
  },
});
