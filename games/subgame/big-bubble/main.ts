// Big Bubble, Little Bubble: large bubbles rise faster and swallow the small ones on their way; every guest wants exactly their size.
//
// rules.ts    how bubbles rise and join, guests, the frog, the fourteen waters; check.mjs plays them with three kinds of hands
// play.ts     one evening at one water; rooms.ts title, map, shop, photographs, the last evening; pieces.ts help
// brush.ts    the painter; art.ts every picture by name (a file of that name in assets/ replaces it, files.mjs)
// words.ts    every word in English, Japanese and Chinese; sounds.ts every sound; progress.ts what is saved

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { playScene } from './play';
import { albumScene, endScene, mapScene, shopScene, titleScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' }, map: { enter: mapScene, controls: 'none' }, shop: { enter: shopScene as (ctx: Ctx) => void, controls: 'none' }, album: { enter: albumScene, controls: 'none' },
    play: { enter: playScene as (ctx: Ctx) => void, controls: 'none' }, end: { enter: endScene, controls: 'none' },
  },
});
