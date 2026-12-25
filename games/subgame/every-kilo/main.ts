// Every Kilo: a hut on a ridge where everything has to be carried up on somebody's back, one summer of sixty days.
//
// rules.ts     load, guests, water, weather, good name: a summer as plain data; computer keepers
// check.mjs    computer keepers through all six summers
// words.ts     every word in English, Japanese and Chinese
// brush.ts     the painter; art.ts every picture, until files take their place
// play.ts      the frames, the path, the door, the tables, the night
// sheets.ts    front page, help, guest book, the other summers, the last page
// kit.ts       the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// state.ts     what is saved

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { hut, morning, walk } from './play';
import { end, title } from './sheets';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-en.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV },
  scenes: { title: scene(title), morning: scene(morning), walk: scene(walk), hut: scene(hut), end: scene(end) },
  start: 'title',
});
