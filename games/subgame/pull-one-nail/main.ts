// Pull One Nail: hang a picture so that it falls exactly when it should.
//
// rules.ts    the rope as a row of steps, what falls when nails go, the short codes
// levels.ts   the 23 pictures; ways.ts every shortest winding, written by check.mjs, which proves them all
// rope.ts     where the rope runs on the wall
// board.ts    nails, rope, picture and pillows, and how they move
// play.ts     a picture being hung; rooms.ts title, wall, ending, workshop; pieces.ts help and ropes
// brush.ts    the painter; art*.ts every picture by name (a file of that name in assets/ replaces it, files.mjs)
// words.ts    every word in English, Japanese and Chinese; sounds.ts every sound; progress.ts what is saved

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { playScene } from './play';
import { endScene, ownScene, titleScene, wallScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' }, wall: { enter: wallScene as (ctx: Ctx) => void, controls: 'none' },
    play: { enter: playScene as (ctx: Ctx) => void, controls: 'none' }, end: { enter: endScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' },
  },
});
