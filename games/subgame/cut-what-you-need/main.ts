// Cut Only What You Need: guard a field of reeds taller than yourself; what you cut you see, and are seen.
//
// rules.ts     the field, what comes, who sees whom, cutting, wages: a day as plain data; made-up cutters
// check.mjs    made-up cutters through all ten fields
// words.ts     every word in English, Japanese and Chinese
// brush.ts     the painter; art.ts every picture, until files take their place
// play.ts      the day in the reeds and its evening
// sheets.ts    front page, village, board, tool shed, cut fields, help, the rain
// kit.ts       the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// state.ts     what is saved

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { field } from './play';
import { end, title, village } from './sheets';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-en.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV, alt: { kind: 'button', label: 'X', keys: ['KeyX', 'KeyJ', 'KeyR'] } },
  scenes: { title: scene(title), field: scene(field), village: scene(village), end: scene(end) },
  start: 'title',
});
