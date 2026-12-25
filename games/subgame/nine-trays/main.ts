// Nine Trays High: noodles on the shoulder, a bicycle, a street. The higher the stack, the better the pay and the worse the ride.
//
// ride.ts     the road, the leaning stack, the others; sixteen routes; no pictures. check.mjs rides them with robots of three skills
// view.ts     the road as seen from behind the bicycle, strip by strip; play.ts the stacking, the ride, the counting at the door
// rooms.ts    title, street, workshop, what they said, the end; kit.ts buttons, words, movement; progress.ts what is saved
// brush.ts    the painter; art.ts every picture by name (a file of that name in assets/ replaces it, files.mjs)
// words.ts    every word in English, Japanese and Chinese; sounds.ts every sound

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { resultScene, rideScene } from './play';
import { endScene, shopScene, streetScene, titleScene, truthScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';
type Enter = (ctx: Ctx) => void;
const plain = (enter: unknown): { enter: Enter; controls: 'none' } => ({ enter: enter as Enter, controls: 'none' });

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: { title: plain(titleScene), ride: plain(rideScene), result: plain(resultScene), street: plain(streetScene), shop: plain(shopScene), truths: plain(truthScene), end: plain(endScene) },
});
