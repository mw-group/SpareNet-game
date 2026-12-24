// Glow Way Home: the same way twice. Going in there is light, and a little glowing powder to pour; coming back there
// is only the powder, and what one remembers.
//
// rules.ts   the fifteen caves, the run in and out, the well, the stall, without any drawing
// check.mjs  runs every cave: remembering everything brings enough home, never steering does not
// words.ts   every word in English, Japanese and Chinese
// art.ts     every picture, scratched by program with brush.ts, until files take their place
// kit.ts     the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// view.ts    the cave on screen, the girl, what is saved
// play.ts    one run
// village.ts front page, village, stall, well, help, the end

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { play } from './play';
import { MUSIC, SOUNDS } from './sounds';
import { finale, title, village } from './village';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-ja.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  // Lanes are buttons of their own: a stick does not remember a tap shorter than a frame.
  actions: { ...NAV, left: { kind: 'button', label: 'Left', keys: ['ArrowLeft', 'KeyA'] }, right: { kind: 'button', label: 'Right', keys: ['ArrowRight', 'KeyD'] }, blow: { kind: 'button', label: 'Whistle', keys: ['KeyE'] } },
  scenes: { title: scene(title), village: scene(village), finale: scene(finale), play: scene(play) },
  start: 'title',
});
