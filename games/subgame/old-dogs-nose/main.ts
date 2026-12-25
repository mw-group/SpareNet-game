// What the Old Dog Knows: something is gone every morning, and an old dog finds out by comparing how fresh the smells are.
//
// rules.ts   twelve mornings hour by hour, rain, what a nose can conclude, made-up mornings, no drawing; check.mjs plays them all
// town.ts    a morning: places, wisps, sniffing, the nose notes, leading somebody; home.ts title, year, kennel, evenings, the end
// art.ts     every picture, chalk on dark paper (brush.ts), or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { HAVE } from './have';
import { end, evening, kennel, title, year } from './home';
import { MUSIC, SOUNDS } from './sounds';
import { town } from './town';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-ja': 'body-ja.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'both' }, use: { kind: 'button', label: 'Sniff, go, take', keys: ['Enter', 'Space'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, notes: { kind: 'button', label: 'Nose notes', keys: ['Tab', 'KeyN'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, town: { enter: town, controls: 'none' }, year: { enter: year, controls: 'none' }, kennel: { enter: kennel, controls: 'none' }, evening: { enter: (ctx) => { void evening(ctx); }, controls: 'none' }, end: { enter: (ctx) => { void end(ctx); }, controls: 'none' } },
});
