// Pull the Rug: a butler must not touch the guests who will not go home. Nobody said anything about the carpets.
//
// rules.ts   rooms, rugs, guests and one evening, without any drawing
// check.mjs  three made-up players walk every room; none may be too hard
// words.ts   every word in English, Japanese and Chinese
// art.ts     every picture, sprayed by program with brush.ts, until files take their place
// kit.ts     the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// view.ts    what is saved, and the room on the screen
// play.ts    one evening: input, sides of the screen, words, the end
// sheets.ts  front page, corridor, packing, pantry, house rules, the morning after
// make-sounds.mjs  works out the waltz in four parts and the noises

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { play } from './play';
import { map, morning, title } from './sheets';
import { SOUNDS } from './sounds';

const key = (n: number): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: String(n), keys: ['Digit' + n, 'Numpad' + n] });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: {},
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-ja.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV, n1: key(1), n2: key(2), n3: key(3) },
  scenes: { title: scene(title), map: scene(map), morning: scene(morning), play: scene(play) },
  start: 'title',
});
