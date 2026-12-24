// The Toll Stair: ten landings down, at every door one thing you know stays behind and gives its weight to a neighbour.
//
// rules.ts   what you know, who waits, one turn, doors, the way up, what is kept; no drawing. check.mjs walks the stairs with it
// play.ts    one trip; menus.ts the top of the stairs, the seals, the end of a trip
// art.ts     every picture, cut like lino by program with brush.ts, or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share, and the cards (Leaf)
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { Scene } from './common';
import { HAVE } from './have';
import { end, seals, title } from './menus';
import { Climb, setOut } from './play';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'both' }, use: { kind: 'button', label: 'Use', keys: ['Space', 'Enter'] }, shuffle: { kind: 'button', label: 'Shuffle once', keys: ['KeyR'] },
    undo: { kind: 'button', label: 'Take back', keys: ['Backspace'] }, go: { kind: 'button', label: 'Go on', keys: ['KeyE'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'title',
  scenes: {
    title: { enter: title, controls: 'none' }, seals: { enter: seals, controls: 'none' }, end: { enter: end, controls: 'none' },
    stairs: { enter: (ctx) => { const s = new Scene(ctx, 'stairs'); void new Climb(s, s.kept.trip ?? setOut(s, false)); }, controls: 'none' },
  },
});
