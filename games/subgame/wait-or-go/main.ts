// Wait or Go: a country bus, eight weeks, and the same question at every stop.
//
// rules.ts     the line, the people, one run as plain data; a computer driver; twelve set days
// check.mjs    made-up drivers through all weeks
// words.ts     every word in English, Japanese and Chinese
// brush.ts     the painter; art.ts every picture, until files take their place
// drive.ts     the run: bus, stops, people, the road
// sheets.ts    front page, notebook, Saturday, workshop, timetable, a day of one's own, the end
// kit.ts       the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// state.ts     what is saved

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { drive } from './drive';
import { NAV, scene } from './kit';
import { ending, own, title, weekend } from './sheets';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-en.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV },
  scenes: { title: scene(title), drive: scene(drive), weekend: scene(weekend), own: scene(own), ending: scene(ending) },
  start: 'title',
});
