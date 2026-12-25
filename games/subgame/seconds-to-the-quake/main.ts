// Count to the Second Wave: the gap between two shakes tells how far; circles tell where; then the telephone races the second wave.
//
// waves.ts    the rules without pictures; quakes.ts, storms.ts the numbers; check.mjs proves them and walks three kinds of people through all nights
// desk.ts     circles, map, list of calls; play.ts one night; storm.ts the washing after the end
// rooms.ts    title, office with shop, all nights, counting page, end
// kit.ts      buttons, words, movement; progress.ts what is saved; brush.ts the painter
// art.ts      every picture by name (a file of that name in assets/ replaces it, files.mjs); words.ts, sounds.ts

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { playScene } from './play';
import { countScene, endScene, nightsScene, officeScene, titleScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';
import { stormScene } from './storm';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';
type Enter = (ctx: Ctx) => void;
const plain = (enter: unknown): { enter: Enter; controls: 'none' } => ({ enter: enter as Enter, controls: 'none' });

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: { title: plain(titleScene), play: plain(playScene), office: plain(officeScene), nights: plain(nightsScene), storm: plain(stormScene), count: plain(countScene), end: plain(endScene) },
});
