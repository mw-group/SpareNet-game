// Hammer and Anvil: one of you only butts, the other only holds; what is caught between breaks.
//
// rules.ts     the yards, the household things, the two: a yard as plain data; made-up players and the mason
// check.mjs    made-up pairs through all ten streets
// words.ts     every word in English, Japanese and Chinese
// brush.ts     the painter; art.ts every picture, until files take their place
// play.ts      a street, from yard to yard
// sheets.ts    front page, shop, gear, the door with the nails, help, the last page
// kit.ts       the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// state.ts     what is saved

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { street } from './play';
import { end, shop, title } from './sheets';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-en.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  // Two at one machine: letters and Space on the left, arrows and Enter on the right, or a gamepad each.
  actions: {
    ...NAV,
    one: { kind: 'stick', label: '1', keys: 'wasd' }, oneAct: { kind: 'button', label: '1', keys: ['Space', 'KeyF'] },
    twoS: { kind: 'stick', label: '2', keys: 'arrows', player: 2 }, twoAct: { kind: 'button', label: '2', keys: ['Enter', 'KeyL'], player: 2 },
  },
  scenes: { title: scene(title), shop: scene(shop), street: scene(street), end: scene(end) },
  start: 'title',
});
