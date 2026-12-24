// Feed It First: thin beasts drop one horn, fat ones a whole armful, and the gate at the top wants to be paid.
//
// rules.ts   roads, beasts, rice, charms, one clearing with walking, warnings and blows, without any drawing
// check.mjs  three made-up players walk all six roads with different ways of feeding
// words.ts   every word in English, Japanese and Chinese
// art.ts     every picture, felted by program with brush.ts, until files take their place
// kit.ts     the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// state.ts   what is saved
// walk.ts    one walk up a road: input, clearings, horns, the way on
// sheets.ts  front page, mountain, packing, tea house, gates, album, shelf, help, the bell

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { map, title, top } from './sheets';
import { MUSIC, SOUNDS } from './sounds';
import { walk } from './walk';

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-ja.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV, hitk: key('J', 'KeyJ'), rollk: key('K', 'KeyK', 'ShiftLeft'), feedk: key('F', 'KeyF'), eatk: key('E', 'KeyE') },
  scenes: { title: scene(title), map: scene(map), walk: scene(walk), top: scene(top) },
  start: 'title',
});
