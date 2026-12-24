// Rob East, Mend West: a town with only so many bricks, and visitors who look before they walk.
//
// rules.ts     towns, who goes where, carts, helpers, towns made from a number, without drawing
// check.mjs    finds a way through every town and lets made-up mayors keep them
// words.ts     every word in English, Japanese and Chinese
// brush.ts     the painter: shapes and shading into pixels; art.ts every picture, until files take their place
// kit.ts       the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// state.ts     what is saved
// siege.ts     one town, day by day
// sheets.ts    front page, map, store, help, towns without a name, the end

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { ending, map, title } from './sheets';
import { siege } from './siege';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-en.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV, enter: { kind: 'button', label: 'Dusk', keys: ['Enter'] }, undo: { kind: 'button', label: 'Undo', keys: ['KeyZ'] }, look: { kind: 'button', label: 'Look', keys: ['Tab'] } },
  scenes: { title: scene(title), map: scene(map), siege: scene(siege), ending: scene(ending) },
  start: 'title',
});
