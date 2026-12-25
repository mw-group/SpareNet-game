// Behind the Flats: he runs and cannot stop; you push painted scenery on stage so that there is always a way through.
//
// rules.ts     flats, plays, one show as plain data; a bot; the rack a manager would suggest
// check.mjs    made-up stage hands through all sixteen plays
// words.ts     every word in English, Japanese and Chinese
// brush.ts     the painter; art.ts every picture, until files take their place
// stage.ts     the little theatre: boards, troubles, flats, the star, the curtain
// show.ts      one evening: hand, script, claps, result
// sheets.ts    front page, posters, picking the rack, workshop, help, the end
// kit.ts       the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// state.ts     what is saved

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { PUSHES } from './rules';
import { ending, map, pick, shop, title } from './sheets';
import { show } from './show';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-en.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV, ...Object.fromEntries(PUSHES.map((p, i) => [p, { kind: 'button' as const, label: String(i + 1), keys: ['Digit' + (i + 1), 'Numpad' + (i + 1)] }])), swapm: { kind: 'button', label: 'Swap', keys: ['Mouse2'] } },
  scenes: { title: scene(title), map: scene(map), pick: scene(pick), show: scene(show), shop: scene(shop), ending: scene(ending) },
  start: 'title',
});
