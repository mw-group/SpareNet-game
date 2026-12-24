// The Hearsay Atlas: people tell where things stand, some misremember; lay felt patches on the map, then walk there and see.
//
// rules.ts   grounds, marks, sentences, the search for the one answer, walking and seeing, nameless pages; no drawing. check.mjs proves it
// isles.ts   the twelve isles of the first book; pages.ts the second book (make-pages.mjs finds it)
// isle.ts    one isle: people talk, patches, walking, the end; menus.ts title, atlas, sewing box
// art.ts     every picture, stitched by program with brush.ts, or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { Scene } from './common';
import { HAVE } from './have';
import { Island } from './isle';
import { atlas, basket, second, title } from './menus';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both' }, use: { kind: 'button', label: 'Take or lay', keys: ['Space', 'Enter'] }, go: { kind: 'button', label: 'Set out', keys: ['KeyG'] },
    undo: { kind: 'button', label: 'Take off', keys: ['Backspace'] }, who: { kind: 'button', label: 'Next person', keys: ['KeyF'] }, next: { kind: 'button', label: 'Next patch', keys: ['KeyE', 'Tab'] }, doubt: { kind: 'button', label: 'Doubt', keys: ['KeyQ'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'title',
  scenes: {
    title: { enter: title, controls: 'none' }, atlas: { enter: atlas, controls: 'none' }, second: { enter: second, controls: 'none' }, basket: { enter: basket, controls: 'none' },
    isle: { enter: (ctx) => { const s = new Scene(ctx, 'isle'); if (s.kept.trip) void new Island(s); else ctx.goto('atlas'); }, controls: 'none' },
  },
});
