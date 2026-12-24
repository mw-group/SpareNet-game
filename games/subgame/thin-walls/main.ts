// Thin Walls: an old house, twenty tenants, and walls that hold nothing back. Who lives where decides who hears whom:
// a grudge if it wakes somebody, a pleasure if somebody likes it.
//
// rules.ts   tenants, how much of a sound a wall takes, grudges and rent, the months, puzzles, a finder of plans
// check.mjs  every month and every puzzle has a plan within its limit
// words.ts   every word in English, Japanese and Chinese
// art.ts     every picture, cut from paper by program with brush.ts, until files take their place
// kit.ts     the frame: buttons for finger, mouse, keys and pad, sheets, small animations
// view.ts    a house on the screen, its people at an hour, sounds on their way
// state.ts   what is saved, what a month does, the porter's advice
// house.ts   the page with the house
// sheets.ts  front page, end of a month, menu, help, empty houses, the concert
// make-sounds.mjs  works out the tenants' noises, all on one beat in one key

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { NAV, scene } from './kit';
import { house } from './house';
import { finale, puzzleSheet, title } from './sheets';
import { MUSIC, SOUNDS } from './sounds';

const key = (n: number): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: String(n), keys: ['Digit' + n, 'Numpad' + n] });
export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { en: 'sign.ttf', ja: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { en: 'body-ja.ttf', ja: 'body-ja.ttf', zh: 'body.ttf' } },
  },
  actions: { ...NAV, n1: key(1), n2: key(2), n3: key(3), n4: key(4) },
  scenes: { title: scene((s, data) => { title(s); if (data === 'puzzles') puzzleSheet(s); }), house: scene(house), finale: scene(finale) },
  start: 'title',
});
