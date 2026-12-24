// Aim Below: lighting the lamps on the bottom of eighteen lakes with thrown poles, while the water lies about where they are.
//
// rules.ts   the lie of the water, the throw, what is kept; no drawing. check.mjs proves every lake with it
// lakes.ts   the eighteen lakes
// play.ts    one lake; menus.ts title, map with tools, the river at the end
// art.ts     every picture, painted by program with brush.ts, or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { Scene } from './common';
import { HAVE } from './have';
import { map, river, title } from './menus';
import { Play } from './play';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Drift', keys: 'both' }, aim: { kind: 'stick', label: 'Aim', keys: 'none' },
    use: { kind: 'button', label: 'Throw', keys: ['Space', 'Enter'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape', 'Backspace'] },
    fine: { kind: 'button', label: 'Fine', keys: ['ShiftLeft', 'ShiftRight'] },
  },
  start: 'title',
  scenes: {
    title: { enter: title, controls: 'none' }, map: { enter: map, controls: 'none' }, river: { enter: river, controls: 'none' },
    lake: { enter: (ctx, data) => { const d = (data ?? {}) as { n?: number; look?: boolean }; void new Play(new Scene(ctx, 'lake'), d.n ?? 0, !!d.look); }, controls: 'none' },
  },
});
