// Won't You Stay for Tea: an army marches past, and all you can do is ask it to sit down.
//
// rules.ts        roads, shops, people, coins and the clock in steps of a tenth of a second, without drawing
// check.mjs       made-up landladies keep every road
// words.ts        every word in English, Japanese and Chinese
// pix.ts, art.ts  every picture, set dot by dot until files take their place
// kit.ts          the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// state.ts        what is saved
// march.ts        one road from the first soldier to the snow
// sheets.ts       front page, mountain, helpers, winter room, help, the end
// make-sounds.mjs the straw sandals of a crowd

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { march } from './march';
import { ending, map, title, winter } from './sheets';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'body-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-ja.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV, bowk: { kind: 'button', label: 'B', keys: ['KeyB'] }, askk: { kind: 'button', label: 'N', keys: ['KeyN'] }, fastk: { kind: 'button', label: 'F', keys: ['KeyF'] } },
  scenes: { title: scene(title), map: scene(map), march: scene(march), winter: scene(winter), ending: scene(ending) },
  start: 'title',
});
