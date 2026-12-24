// Echo Lap: a race of three laps against nobody but the laps that you have just driven.
//
// rules.ts    the race: wind, passing, plates, gates, the laps that come back; no pictures. tracks.ts the 15 tracks
// driver.ts   drives by itself: title, old grey car; check.mjs drives every track with every plan and prints the seconds
// view.ts     what a race looks like; ground.ts paints the land; play.ts one race; rooms.ts title, atlas, garage, trinkets, end
// pieces.ts   the pages that explain, the picture of three laps; kit.ts buttons, words, movement
// brush.ts    the painter; art.ts every picture by name (a file of that name in assets/ replaces it, files.mjs)
// words.ts    every word in English, Japanese and Chinese; sounds.ts every sound; progress.ts what is saved

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { playScene } from './play';
import { atlasScene, endScene, garageScene, titleScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';
type Enter = (ctx: Ctx) => void;

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, atlas: { enter: atlasScene as Enter, controls: 'none' }, garage: { enter: garageScene as Enter, controls: 'none' }, play: { enter: playScene as Enter, controls: 'none' }, end: { enter: endScene, controls: 'none' } },
});
