// Talk Them Home: people in the fog see the rocks, you see the chart, and all there is between you is a radio.
//
// rules.ts   fourteen charts, what a sailor sees and says, how a boat moves, which squares still fit, made-up nights; no drawing. check.mjs plays them all
// radio.ts   a night: chart, questions, moves, answers, the candle; home.ts title, log book, shelf, the morning at the end
// art.ts     every picture, green lines on a dark screen (brush.ts), or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { HAVE } from './have';
import { book, end, shelf, title } from './home';
import { radio } from './radio';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-ja': 'body-ja.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'both' }, use: { kind: 'button', label: 'Press', keys: ['Enter'] }, say: { kind: 'button', label: 'Say it', keys: ['Space'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, ship: { kind: 'button', label: 'Other ship', keys: ['Tab'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
    q1: { kind: 'button', label: 'Ask north', keys: ['Digit1'] }, q2: { kind: 'button', label: 'Ask east', keys: ['Digit2'] }, q3: { kind: 'button', label: 'Ask south', keys: ['Digit3'] }, q4: { kind: 'button', label: 'Ask west', keys: ['Digit4'] }, q5: { kind: 'button', label: 'Ask the depth', keys: ['Digit5'] }, q6: { kind: 'button', label: 'Ask for the bell', keys: ['Digit6'] },
  },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, radio: { enter: radio, controls: 'none' }, book: { enter: book, controls: 'none' }, shelf: { enter: shelf, controls: 'none' }, end: { enter: (ctx) => { void end(ctx); }, controls: 'none' } },
});
