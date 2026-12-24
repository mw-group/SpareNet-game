// Topple Behind Me: Pim runs down the street by herself; you stand dominoes at her feet, and after four seconds
// the first one is pushed. Far apart they are slow and weak, close together strong and fast.
//
// rules.ts   the run, the dominoes by formula, the twelve streets, the shop, without any drawing
// check.mjs  plays every street to the bell; never tapping and wild tapping must fail
// words.ts   every word in English, Japanese and Chinese
// art.ts     every picture, printed by program with brush.ts, until files take their place
// kit.ts     the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// view.ts    the street on screen, Pim, what is saved
// play.ts    one run
// sheets.ts  front page, fan of streets, shop, help

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { play } from './play';
import { finale, map, title } from './sheets';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-ja.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  // A stick does not remember a tap shorter than a frame, so the jump is a button of its own.
  actions: { ...NAV, hop: { kind: 'button', label: 'Jump', keys: ['ArrowUp', 'KeyW'] } },
  scenes: { title: scene(title), map: scene(map), finale: scene(finale), play: scene(play) },
  start: 'title',
});
