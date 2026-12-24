// Two for Every Cut: a vine on an old wall grows by itself; you only have scissors, and every cut gives two shoots.
//
// rules.ts   the wall, both plants, the search for the fewest turns, codes, without any drawing
// levels.ts  the 24 walls; check.mjs plays them all to the end
// words.ts   every word in English, Japanese and Chinese
// art.ts     every picture, painted by program with brush.ts, until files take their place
// kit.ts     the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// view.ts    the wall on screen, the strokes of the plants, what is saved
// play.ts    one wall
// sheets.ts  front page, street, shed, walls of one's own

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { play } from './play';
import { build, ownStreet, street, title } from './sheets';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV, wait: { kind: 'button', label: 'Grow', keys: ['Enter'] } },
  scenes: { title: scene(title), street: scene(street), play: scene(play), own: scene(ownStreet), build: scene(build) },
  start: 'title',
});
