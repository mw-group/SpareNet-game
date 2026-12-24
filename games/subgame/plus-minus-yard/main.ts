// Plus Minus Yard: a gun that breaks nothing. It puts a plus or a minus on things, and signs do the rest.
//
// rules.ts   the yard without a screen: forces, crashes, machines, parts      levels.ts  the fifteen yards
// puzzles.ts the thirty six-shot yards, written by make-puzzles.mjs           words.ts   every word, three languages
// art.ts     every picture, drawn by program until a file replaces it         kit.ts     writing, menus, saved progress
// play.ts    the yard on screen                                               pages.ts   title, tags, workbench, book, time card
// Proof after a change of rules or levels: check-yards.mjs, check-night.mjs, make-puzzles.mjs.
import { defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { W, H } from './kit';
import { enterBench, enterBook, enterResult, enterTitle, enterYards } from './pages';
import { enterPlay } from './play';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { num: 'fonts/num.ttf', sign: { ja: 'fonts/sign-ja.ttf', en: 'fonts/sign-en.ttf', zh: 'fonts/sign-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-en.ttf', zh: 'fonts/body-zh.ttf' } },
  },
  // The order gives the pad: A, X, B, Y, RB, LB, RT.
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'arrows' }, aim: { kind: 'stick', label: 'Aim', keys: 'none' },
    fire: { kind: 'button', label: 'Fire', keys: ['Space', 'Enter'] }, waste: { kind: 'button', label: 'Skip a sign', keys: ['KeyS'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, flip: { kind: 'button', label: 'Turn the sign', keys: ['KeyF'] },
    earth: { kind: 'button', label: 'Earth wire', keys: ['KeyG'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape', 'KeyP'] }, shoot: { kind: 'button', label: 'Fire', keys: [] },
  },
  start: 'title',
  scenes: {
    title: { enter: enterTitle, controls: 'none' }, yards: { enter: enterYards, controls: 'none' }, bench: { enter: enterBench, controls: 'none' },
    book: { enter: enterBook, controls: 'none' }, play: { enter: enterPlay, controls: 'none' }, result: { enter: enterResult, controls: 'none' },
  },
});
