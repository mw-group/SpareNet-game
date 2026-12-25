// One Gun, Many Towers: one old gun that never moves, and towers that do not shoot but change the shot that flies past.
//
// rules.ts   twenty fields, six towers, how a shot flies and what it does, a wave step by step; no drawing. check.mjs plays them all
// field.ts   a field: building in peace, the test shot, the wave; home.ts title, map, the shed with the gun, the last evening
// art.ts     every picture, tin toys (brush.ts), or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { field } from './field';
import { HAVE } from './have';
import { end, map, mend, title } from './home';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-ja': 'body-ja.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'both' }, use: { kind: 'button', label: 'Build', keys: ['Enter'] }, away: { kind: 'button', label: 'Remove', keys: ['KeyX', 'Delete'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, pick: { kind: 'button', label: 'Next tower', keys: ['Tab'] }, come: { kind: 'button', label: 'Let them come', keys: ['Space'] }, test: { kind: 'button', label: 'Test shot', keys: ['KeyT'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
    k1: { kind: 'button', label: 'Bend', keys: ['Digit1'] }, k2: { kind: 'button', label: 'Heavy', keys: ['Digit2'] }, k3: { kind: 'button', label: 'Frost', keys: ['Digit3'] }, k4: { kind: 'button', label: 'Fork', keys: ['Digit4'] }, k5: { kind: 'button', label: 'Fire', keys: ['Digit5'] }, k6: { kind: 'button', label: 'Back tower', keys: ['Digit6'] },
  },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, field: { enter: field, controls: 'none' }, map: { enter: map, controls: 'none' }, mend: { enter: mend, controls: 'none' }, end: { enter: (ctx) => { void end(ctx); }, controls: 'none' } },
});
