// The Cat Has Not Decided: ask until the cat, which always gives the most annoying true answer, has only one room left.
//
// rules.ts    rooms as bits, what the cat answers, how many questions are needed, the short codes; houses.ts the 24 houses; check.mjs proves them
// view.ts     a house as it is seen; play.ts one cat being looked for, and the look back; turn.ts the player is the cat
// rooms.ts    title, street, the last evening; own.ts a house of one's own; pieces.ts music and help
// brush.ts    the painter; art.ts every picture by name (a file of that name in assets/ replaces it, files.mjs)
// words.ts    every word in English, Japanese and Chinese; sounds.ts every sound; progress.ts what is saved

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { playScene } from './play';
import { ownScene } from './own';
import { endScene, streetScene, titleScene } from './rooms';
import { turnScene } from './turn';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' }, street: { enter: streetScene as (ctx: Ctx) => void, controls: 'none' }, turn: { enter: turnScene as (ctx: Ctx) => void, controls: 'none' },
    play: { enter: playScene as (ctx: Ctx) => void, controls: 'none' }, end: { enter: endScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' },
  },
});
