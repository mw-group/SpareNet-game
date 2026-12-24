// Nine-Day Kiln: put pots into an old wood kiln, give each of nine days its fire, go away, come back, take the bricks
// down. Where a pot stood and what was burned decide its colour; there is no chance in it.
//
// rules.ts   heat, ash and closeness of every place, seventeen colours, prices, orders, themes, without any drawing
// check.mjs  every colour, order and theme has an answer; three kinds of potters from the first firing to the last tool
// words.ts   every word in English, Japanese and Chinese
// art.ts     every picture, kneaded by program with brush.ts, until files take their place
// kit.ts     the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// state.ts   what is saved; sealing, opening, selling
// yard.ts    the page with the kiln: plan, burn, open
// sheets.ts  front page, settling, orders, shop, small kiln, fire book, pupil, show, help

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { title } from './sheets';
import { MUSIC, SOUNDS } from './sounds';
import { yard } from './yard';

const key = (n: number): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: String(n), keys: ['Digit' + n, 'Numpad' + n] });
export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-ja.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV, n1: key(1), n2: key(2), n3: key(3), n4: key(4) },
  scenes: { title: scene(title), yard: scene(yard) },
  start: 'title',
});
