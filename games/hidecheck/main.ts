// Check game for changing the on-screen controls inside a scene: a tap in the upper left corner (the middle of
// the screen is 0, 0 and y runs upward) goes on to the next choice: all, none, only the jump button.

import { defineGame } from '../../engine/api/core';

const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));
const CHOICES: ('all' | 'none' | string[])[] = ['all', 'none', ['jump']];
let at = 0;

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {
    move: { kind: 'stick', label: 'Move' },
    jump: { kind: 'button', label: 'Jump', keys: ['Space'] },
    fire: { kind: 'button', label: 'Fire', keys: ['KeyF'] },
  },
  start: 'play',
  scenes: {
    play: {
      enter() {
        at = 0;
      },
      update(ctx) {
        const p = ctx.input.pointer;
        if (p.pressed && p.x < -280 && p.y > 170) {
          at = (at + 1) % CHOICES.length;
          const which = CHOICES[at];
          ctx.input.controls(which);
          say('choice', { which });
        } else if (p.pressed) say('pointer', { x: Math.round(p.x), y: Math.round(p.y) });
        for (const n of ['jump', 'fire']) {
          if (ctx.input.pressed(n)) say('pressed', { n });
          if (ctx.input.released(n)) say('released', { n });
        }
      },
    },
  },
});
