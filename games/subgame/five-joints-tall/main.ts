// Five Joints Tall: how tall you are is how much you can take, what you can do and who comes for you.
//
// rules.ts        twelve waters, animals, walking, kicking, stepping aside, adding and taking off joints, without drawing
// check.mjs       made-up players cross every water with different ways of choosing their height
// words.ts        every word in English, Japanese and Chinese
// art.ts          every picture, printed by program with brush.ts, until files take their place
// kit.ts          the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// view.ts         sky, shores, somebody on stilts, animals on the water
// state.ts        what is saved
// wade.ts         one water: input, view, what is said
// sheets.ts       front page, river, shop, help, the lamp
// make-sounds.mjs the sounds of bamboo and animals

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { lamp, map, title } from './sheets';
import { MUSIC, SOUNDS } from './sounds';
import { wade } from './wade';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-ja.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV, kickk: { kind: 'button', label: 'J', keys: ['KeyJ'] }, stepk: { kind: 'button', label: 'K', keys: ['KeyK', 'ShiftLeft'] } },
  scenes: { title: scene(title), map: scene(map), wade: scene(wade), lamp: scene(lamp) },
  start: 'title',
});
