// Single File: people and monsters climb a mountain in one queue; whoever is in front acts on places, not on persons.
//
// rules.ts   the queue, the fifteen stages, the road over the clouds, what is kept; no drawing. check.mjs proves every stage with it
// play.ts    one climb; menus.ts title, map, lining up, moves, the gate at the end
// art.ts     every picture, painted by program with brush.ts, or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share, and the people (Fig)
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { Scene } from './common';
import { HAVE } from './have';
import { gate, map, pick, school, title } from './menus';
import { Play, type Trip } from './play';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'both' },
    use: { kind: 'button', label: 'Swap', keys: ['Space'] }, go: { kind: 'button', label: 'Go', keys: ['Enter'] },
    undo: { kind: 'button', label: 'Step back', keys: ['Backspace', 'KeyU'] }, look: { kind: 'button', label: 'Look', keys: ['KeyZ'] },
    pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'title',
  scenes: {
    title: { enter: title, controls: 'none' }, map: { enter: map, controls: 'none' }, pick: { enter: pick, controls: 'none' }, school: { enter: school, controls: 'none' }, gate: { enter: gate, controls: 'none' },
    climb: { enter: (ctx, data) => { const t = data as Trip; void new Play(new Scene(ctx, t.cloud || t.n % 5 === 4 ? 'big' : 'road'), t); }, controls: 'none' },
  },
});
