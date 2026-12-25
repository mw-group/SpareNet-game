// Round Again: one circular road, and every lap you add something to it that you will have to jump yourself.
//
// rules.ts     things, villages, one day of running, what is offered; a pilot; players for the checking script
// check.mjs    made-up players through all villages, and a perfect hand at every speed
// words.ts     every word in English, Japanese and Chinese
// brush.ts     the painter; art.ts every picture, until files take their place
// ring.ts      the turning board and Nico on it
// kit.ts       the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// state.ts     what is saved
// day.ts       one day: run a lap, choose, run
// sheets.ts    front page, villages, shop, album, help, the end

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { day } from './day';
import { NAV, scene } from './kit';
import { album, ending, map, title } from './sheets';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-en.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV, jump: { kind: 'button', label: 'Jump', keys: ['ArrowUp', 'KeyW'] }, slide: { kind: 'button', label: 'Slide', keys: ['ArrowDown', 'KeyS'] } },
  scenes: { title: scene(title), map: scene(map), day: scene(day), album: scene(album), ending: scene(ending) },
  start: 'title',
});
