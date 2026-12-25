// Trading Sides: both armies are on hire. After three steps each, the two players change seats and lead the other one.
//
// rules.ts     the board, one step, the change of sides, players made of numbers, looking back
// weekly.ts    a hundred boards made by weekly.mjs; check.mjs made-up players on all boards
// words.ts     every word in English, Japanese and Chinese
// brush.ts     the painter; art.ts every picture, until files take their place
// floor.ts     the board on the screen; play.ts the table
// sheets.ts    front page, the road, the bag, two players, boards of the week, after a game, end, help
// kit.ts       the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// state.ts     what is saved

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { table } from './play';
import { end, result, road, title } from './sheets';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait', fill: true },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-en.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV },
  scenes: { title: scene(title), road: scene(road), table: scene(table), result: scene(result), end: scene(end) },
  start: 'title',
});
