// Which Stamp Went First: stamp the pictures of a little book again, finding out what was stamped before what.
//
// rules.ts    twelve shapes, stamping, all ways to a picture, the short codes; levels.ts the 24 samples; check.mjs proves them
// play.ts     one sample being stamped; rooms.ts title, the little book, the morning, a sample of one's own; pieces.ts help
// art.ts      every picture as dots, by name (a file of that name in assets/ replaces it, files.mjs); letters.ts the title as dots
// words.ts    every word in English, Japanese and Chinese; sounds.ts every sound; progress.ts what is saved

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { playScene } from './play';
import { bookScene, endScene, ownScene, titleScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' }, book: { enter: bookScene as (ctx: Ctx) => void, controls: 'none' },
    play: { enter: playScene as (ctx: Ctx) => void, controls: 'none' }, end: { enter: endScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' },
  },
});
