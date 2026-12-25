// More or Less a Cat: one draws, the others type what they see. Online for up to eight, at one device, or alone.
//
// content/    the words in three languages and what the computer draws; the platform keeps them
// deck.ts     fetching words and dealing them out; judge.ts whether a guess is right, close or wrong, and the blanks
// match.ts    turns, times and points, changed only by events; check-match.mjs plays it without a picture
// doodles.ts  how the computer draws, line by line
// play.ts     the table: board, colours, guesses, sent and shown; wall.ts the drawings at the end
// menu.ts     title, rules at one device, how to play; lobby.ts the room of an online game
// cast.ts     the eight cats; look.ts pictures and plates; words.ts every word on the screen; ui.ts small helpers

import { defineGame } from '../../../engine/api/core';
import { lobby } from './lobby';
import { IMAGES } from './look';
import { alone, help, setup, title } from './menu';
import { play } from './play';
import { MUSIC, SOUNDS } from './sounds';
import { wall } from './wall';

export default defineGame({
  screen: { width: 540, height: 960, orientation: 'portrait' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { ja: 'fonts/sign.ttf', en: 'fonts/sign.ttf', zh: 'fonts/sign-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' }, title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' } },
  },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'arrows' },
    ok: { kind: 'button', label: 'OK', keys: ['Enter'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape'] },
  },
  scenes: { title, setup, alone, help, lobby, play, wall },
  start: 'title',
});
