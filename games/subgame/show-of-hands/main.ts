// Show of Hands: a pirate captain decides nothing; every morning the crew votes.
//
// rules.ts     the crew, the proposals, one vote, one day, eight routes; made-up captains
// check.mjs    made-up captains on all eight routes
// words.ts     every word in English, Japanese and Chinese
// brush.ts     the painter; art.ts every picture, until files take their place
// play.ts      the table and the vote
// sheets.ts    front page, rose window of routes, hats, night talks, a friend's code, shore, help
// kit.ts       the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// state.ts     what is saved

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { table } from './play';
import { bunk, chart, end, shore, title } from './sheets';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-en.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV },
  scenes: { title: scene(title), table: scene(table), chart: scene(chart), bunk: scene(bunk), shore: scene(shore), end: scene(end) },
  start: 'title',
});
