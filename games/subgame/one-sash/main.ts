// One Sash: five runners, one strip of cloth, and the art of not hurrying.
//
// rules.ts     runners, roads, one leg as plain data; training; a bot
// check.mjs    made-up players through all ten races
// words.ts     every word in English, Japanese and Chinese
// brush.ts     the painter; art.ts every picture, until files take their place
// race.ts      the road: running, the others, the hand-over
// sheets.ts    front page, the ten labels, order, result, training, small scenes, the next year, the end
// kit.ts       the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// state.ts     what is saved

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { race } from './race';
import { ending, map, order, result, spring, title, weekly } from './sheets';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-en.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV, dash: { kind: 'button', label: 'Sprint', keys: ['NumpadEnter'] } },
  scenes: { title: scene(title), map: scene(map), order: scene(order), race: scene(race), result: scene(result), week: scene(weekly), spring: scene(spring), ending: scene(ending) },
  start: 'title',
});
