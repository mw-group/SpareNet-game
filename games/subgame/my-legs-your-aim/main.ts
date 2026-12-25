// My Legs, Your Aim: two people, two hats with cork guns, and each gun obeys the other one's hands.
//
// rules.ts   twenty rooms, legs, guns, guests, a wave step by step, and the partner made of wood; no drawing. check.mjs plays them all
// room.ts    a room: before it, fingers, mouse, keys and gamepads, the three waves, the best moment again, the end
// home.ts    front page, the house, the hatter, the wardrobe on the top floor
// art.ts     every picture, comic panels with thick lines (brush.ts), or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { HAVE } from './have';
import { end, map, shop, title } from './home';
import { room } from './room';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-ja': 'body-ja.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Walk', keys: 'wasd' }, aim: { kind: 'stick', label: 'Aim the other gun', keys: 'none' }, fire: { kind: 'button', label: 'Shoot', keys: ['Space'] }, left: { kind: 'button', label: 'Turn left', keys: ['KeyF'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, right: { kind: 'button', label: 'Turn right', keys: ['KeyG'] }, fireR: { kind: 'button', label: 'Shoot', keys: [] }, follow: { kind: 'button', label: 'Walk to the mouse', keys: ['Mouse2'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
    move2: { kind: 'stick', label: 'Walk', keys: 'arrows', player: 2 }, aim2: { kind: 'stick', label: 'Aim the other gun', keys: 'none', player: 2 }, fire2: { kind: 'button', label: 'Shoot', keys: ['Enter'], player: 2 }, left2: { kind: 'button', label: 'Turn left', keys: ['Comma'], player: 2 }, back2: { kind: 'button', label: 'Back', keys: [], player: 2 }, right2: { kind: 'button', label: 'Turn right', keys: ['Period'], player: 2 }, fireR2: { kind: 'button', label: 'Shoot', keys: [], player: 2 },
  },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, room: { enter: room, controls: 'none' }, map: { enter: map, controls: 'none' }, shop: { enter: shop, controls: 'none' }, end: { enter: (ctx) => { void end(ctx); }, controls: 'none' } },
});
