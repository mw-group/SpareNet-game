// After the Bloom: a truck full of hives follows the flowers from the bay in the south to the last heath in the north.
//
// rules.ts     fields, weather, hives, money: a year as plain data; computer travellers
// check.mjs    made-up travellers through all six years
// words.ts     every word in English, Japanese and Chinese
// brush.ts     the painter; art.ts every picture, until files take their place
// play.ts      the map, the hive, five days at a time
// sheets.ts    front page, logbook, winter, shop, the piece of land, a road of one's own
// kit.ts       the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// state.ts     what is saved

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { road } from './play';
import { ending, route, title, winter } from './sheets';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait', fill: true },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-en.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV },
  scenes: { title: scene(title), road: scene(road), winter: scene(winter), route: scene(route), ending: scene(ending) },
  start: 'title',
});
