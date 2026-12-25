// Your Side of the Card: a card game in which everybody sees the backs of the others and nobody the own one.
//
// rules.ts   the table: weights, prices, pointing at two, laying, claiming, twenty tables, the people of the computer; no drawing
// game.ts    a match on the screen: pointing, laying, claiming, showing, passing the device round, the sheets between
// home.ts    front page, the road, the bell seller, the tea stall, a table of one's own, the last evening
// art.ts     every picture, engraved like a banknote (brush.ts), or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md); check.mjs plays all tables

import { defineGame } from '../../../engine/api/core';
import { game } from './game';
import { HAVE } from './have';
import { end, fire, road, setup, smith, title } from './home';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-ja': 'body-ja.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: { move: { kind: 'stick', label: 'Choose', keys: 'arrows' }, move2: { kind: 'stick', label: 'Choose', keys: 'wasd' }, use: { kind: 'button', label: 'Take', keys: ['Enter', 'Space'] }, claim: { kind: 'button', label: 'My best', keys: ['KeyC'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, done: { kind: 'button', label: 'Down, or point', keys: ['KeyF'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] } },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, road: { enter: road, controls: 'none' }, smith: { enter: smith, controls: 'none' }, fire: { enter: fire, controls: 'none' }, setup: { enter: setup, controls: 'none' }, game: { enter: game, controls: 'none' }, end: { enter: end, controls: 'none' } },
});
